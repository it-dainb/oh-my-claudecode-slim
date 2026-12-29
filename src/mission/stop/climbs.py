"""Finds improvement loops that this session left unfinished."""
from mission.loops import unfinished
from mission.stop.block import Block
from state import Session


def open_climbs(session: Session) -> Block | None:
    loops, reasons = unfinished(session), []
    if loops.text.strip():
        names = ", ".join(x.split()[0] for x in loops.text.splitlines())
        reasons.append(f"The climb {names} is neither DONE nor FLAT. Run `climb status` on it and go on with the next idea. If the user asked you to stop, "
                       "a limit of the user is reached, or only the user can unblock it, run `climb pause NAME \"why\"` and tell the user.")
    if loops.problem:
        reasons.append(f"`climb` broke, so another loop may be unfinished. Repair it or tell the user: {loops.problem[-140:]}")
    return Block(loops.text + loops.problem, "\n".join(reasons)) if reasons else None
