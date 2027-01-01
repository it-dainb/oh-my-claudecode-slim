"""The full status of one climb."""
import contextlib, io
from collections.abc import Sequence
from enum import IntEnum

from climb.changes import some
from climb.ledger import Base, Cause, ClimbName, Confirm, Goal, Row, Try, failures, lessons, standing
from climb.scoring import mean
from repository import RepoFile


class Progress(IntEnum):
    """Also the exit code of `climb status`."""
    DONE = 0
    GO_ON = 1
    FLAT = 3


def report(name: ClimbName, goal: Goal, rows: list[Row], full: bool, files: Sequence[RepoFile] = ()) -> Progress:
    """Print where the climb stands. FILES differ from the best version."""
    sign = goal.direction
    at = standing(rows)
    base, best = at.base, at.best
    now, held = mean(best.items.values()), [r for r in rows if isinstance(r, Confirm)]
    seen, tries = [r for r in held if r.of == best.n], [r for r in rows if isinstance(r, Try)]
    flat = sum(r.n > best.n and not r.void for r in tries)
    print(f"{name}: best {sign * now:.4g} (#{best.n}: {best.note}), start {sign * mean(base.items.values()):.4g}, target {goal.target:g}. "
          f"{len(tries)} tries, {sum(r.kept for r in tries)} kept, {flat} since the best.")
    if held:
        unseen = ", ".join(f"{sign * r.held:.4g} for #{r.of}" for r in held)
        print(f"Held-out, in order: {unseen}. Report the last one, not the tuned score.")
    relocks = [r.note for r in rows if isinstance(r, Base) and r.cause is Cause.RELOCK]
    if relocks:
        print(f"The evaluation was changed {len(relocks)} time(s): {'; '.join(relocks)}. Scores before and after do not compare.")
    failed = failures(rows, 200)
    if full and failed:
        print("Already tried without success:", *failed[-15:], sep="\n")
    if full and lessons(rows):
        print("Learned:", *lessons(rows)[-20:], sep="\n")
    if files:
        print(f"These files differ from the best version #{best.n}, so the scores above are not for them: {some(files)}.")
    reached = not files and now >= sign * goal.target
    if reached and goal.confirm and not seen:
        print("Target reached on the tuning data. Run `climb confirm` before you say so.")
    elif reached and (not goal.confirm or seen[-1].held >= sign * goal.target):
        print("DONE." if goal.confirm else "DONE on the tuning data only. There is no held-out set, so say that the result on new data is unknown.")
        return Progress.DONE
    elif reached:
        print("The held-out score misses the target, so the gain is partly fitted to the tuning data. Open that set, tune on it too, and confirm on the next one.")
    if flat >= goal.flat:
        print(f"FLAT for {flat} tries. Stop changing the same thing. Look at the errors, change the level of the idea, or tell the user what looks reachable.")
        return Progress.FLAT
    if full and not reached:
        print("Next: sort the errors into classes, change one thing for the largest class, then run `climb try`.")
    return Progress.GO_ON


def quietly(name: ClimbName, goal: Goal, rows: list[Row]) -> Progress:
    with contextlib.redirect_stdout(io.StringIO()):
        return report(name, goal, rows, False)
