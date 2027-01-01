"""Looks at the improvement loops that this session drives."""
from dataclasses import dataclass

from climb.report import Progress, notice
from mission.loops import driven
from mission.stop.block import Block
from notice import Notice
from state import Session


@dataclass(frozen=True)
class Climbs:
    block: Block | None      # set when a loop is unfinished
    notices: list[Notice]


def look(session: Session, waiting: bool) -> Climbs:
    answer, reasons = driven(session), []
    unfinished = [c for c in answer.climbs if c.progress is Progress.GO_ON and not c.paused]
    if unfinished:
        reasons.append(f"The climb {', '.join(c.name for c in unfinished)} is neither DONE nor FLAT. Run `climb status` on it and go on with the next idea. If the user asked you to stop, "
                       "a limit of the user is reached, or only the user can unblock it, run `climb pause NAME \"why\"` and tell the user.")
    if answer.problem:
        reasons.append(f"`climb` broke, so another loop may be unfinished. Repair it or tell the user: {answer.problem[-140:]}")
    key = " ".join(f"{c.name} {c.steps}" for c in unfinished) + answer.problem
    return Climbs(Block(key, "\n".join(reasons)) if reasons else None, [notice(c, waiting) for c in answer.climbs])
