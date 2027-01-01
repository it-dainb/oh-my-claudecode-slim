"""Short answers for the session hooks, over all climbs of a project."""
import json, sys, time
from dataclasses import asdict, dataclass

from climb.ledger import ClimbName, Damaged, failures, home, lessons, load, paused, standing
from climb.report.state import ClimbState, state, steps
from climb.report.status import Progress, quietly
from climb.scoring import mean
from slim_folder import Unusable
from state import SessionId

RECENT = 14 * 86400  # seconds


@dataclass(frozen=True)
class Driven:
    climbs: list[ClimbState]
    broken: list[str]       # recent ledgers that cannot be read


def driven(session: SessionId) -> Driven:
    """The climbs whose last step came from this session. Raises Unusable when no climb can run here."""
    climbs: list[ClimbState] = []
    broken: list[str] = []
    ledgers = sorted(home().glob("*/ledger.jsonl"))
    for f in ledgers:
        try:
            stored = load(f.parent)
        except Damaged as e:
            if time.time() - f.stat().st_mtime <= RECENT:
                broken.append(f"The ledger {f} cannot be read, so its loop may be unfinished: {e}")
            continue
        if session and steps(stored.rows)[-1].session == session:
            climbs.append(state(ClimbName(f.parent.name), stored))
    return Driven(climbs, broken)


def hold(session: SessionId) -> None:
    """Print one JSON object per climb that this session drives. Edits after DONE are new work.
    A recent ledger that cannot be read gives an error after the other lines."""
    try:
        found = driven(session)
    except Unusable:  # `climb brief` has said why.
        return
    for c in found.climbs:
        print(json.dumps(asdict(c)))
    if found.broken:
        sys.exit("\n".join(found.broken))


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
