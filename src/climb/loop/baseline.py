"""Measures where a climb starts, at first and after the evaluation changed."""
import contextlib, statistics, sys

from climb.changes import CHANGED, differ, some, unseen
from climb.ledger import Base, Cause, Damaged, Try, home, lessons, load, save_goal, standing
from climb.loop.climb import Climb
from climb.scoring import average, mean
from versions import save


def baseline(c: Climb, cause: Cause, note: str) -> None:
    measured = c.measure(2)
    commit, runs = measured.commit, measured.runs
    if runs[0] != runs[1]:  # Two runs say too little about noise.
        runs += [c.score() for _ in range(3)]
    if any(r.keys() != runs[0].keys() for r in runs):
        sys.exit("Two runs of the evaluation scored different items. Fix the evaluation first.")
    files = c.changed(commit, after=True)
    if files:
        sys.exit(CHANGED.format(some(files)))
    hidden = unseen(c.goal.lock)
    if hidden:
        print(f"Git ignores these, so climb does not see changes in them: {some(hidden, 40)}. "
              f"For those that the evaluation reads, run `climb relock {c.name} \"why\" --lock PATH` in the root folder of the repository. Let git track those that you tune.")
    noise = 2 * statistics.stdev(mean(r.values()) for r in runs)
    save_goal(c.folder, c.goal)
    c.write(Base(cause=cause, note=note, noise=noise, items=average(runs), commit=commit))


def start(c: Climb) -> None:
    baseline(c, Cause.START, "baseline")
    old: list[str] = []
    for f in sorted(home().glob("*/ledger.jsonl")):
        with contextlib.suppress(Damaged):
            old += lessons(load(f.parent).rows) if f.parent != c.folder else []
    if old:
        print("Learned in earlier climbs of this project:", *old[-20:], sep="\n")


def relock(c: Climb, note: str) -> None:
    """Start again from a new baseline. The note keeps what was changed together with the evaluation."""
    best, last = standing(c.rows).best, c.last()
    note += (f" [right after {last.judgement.verdict.value} #{last.n}]" if isinstance(last, Try) and not last.kept else "")
    files = differ(best.commit, save())
    baseline(c, Cause.RELOCK, note + (f" [changed since #{best.n}: {some(files)}]" if files else ""))
