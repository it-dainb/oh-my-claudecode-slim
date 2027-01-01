"""Short answers for the session hooks, over all climbs of a project."""
import contextlib, io, sys, time

from climb.ledger import ClimbName, Damaged, Goal, Lesson, Pause, Row, failures, home, lessons, load, paused, standing
from climb.report.status import Progress, report
from climb.scoring import mean
from state import SessionId

RECENT = 14 * 86400  # seconds


def quietly(name: ClimbName, goal: Goal, rows: list[Row]) -> Progress:
    with contextlib.redirect_stdout(io.StringIO()):
        return report(name, goal, rows, False)


def hold(session: SessionId) -> None:
    """Print one line per climb that this session drives and that is not done, flat or paused. Edits after DONE are new work.
    A recent ledger that cannot be read gives an error after the other lines."""
    broken: list[str] = []
    for f in sorted(home().glob("*/ledger.jsonl")):
        try:
            stored = load(f.parent)
            goal, rows = stored.goal, stored.rows
        except Damaged as e:
            if time.time() - f.stat().st_mtime <= RECENT:
                broken.append(f"The ledger {f} cannot be read, so its loop may be unfinished: {e}")
            continue
        steps = [r for r in rows if not isinstance(r, (Lesson, Pause))]
        if quietly(ClimbName(f.parent.name), goal, rows) is Progress.GO_ON and session and steps[-1].session == session and not paused(rows):
            print(f"{f.parent.name} {len(steps)}")
    if broken:
        sys.exit("\n".join(broken))


def brief() -> None:
    """Unfinished climbs, for a session that starts or was compacted. Kept short, because hook output is limited."""
    for f in sorted(home().glob("*/ledger.jsonl"), key=lambda f: -f.stat().st_mtime):
        if time.time() - f.stat().st_mtime > RECENT:
            continue
        name = ClimbName(f.parent.name)
        try:
            stored = load(f.parent)
            goal, rows = stored.goal, stored.rows
            progress = quietly(name, goal, rows)
            if progress is Progress.DONE:
                continue
            best, waits = standing(rows).best, paused(rows)
            print(f"Climb {name}: best {goal.direction * mean(best.items.values()):.4g}, target {goal.target:g}{', FLAT' if progress is Progress.FLAT else ''}{', waiting: ' + waits[:200] if waits else ''}. "
                  f"Run `climb status {name}` before you go on.")
            print("Learned:", *lessons(rows, 180)[-6:][::-1], "Failed:", *failures(rows, 120)[-5:][::-1], sep="\n")
        except Exception as e:
            print(f"The climb ledger {f} cannot be read: {e!r}. Repair or move it.")
