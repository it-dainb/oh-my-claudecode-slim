"""What one call of climb asks for."""
from dataclasses import dataclass
from enum import Enum

from climb.ledger import ClimbName
from climb.scoring import Direction
from repository import RepoFile
from shell import Command


class Step(Enum):
    START = "start"
    TRY = "try"
    CONFIRM = "confirm"
    LEARN = "learn"
    PAUSE = "pause"
    RELOCK = "relock"
    STATUS = "status"
    LOG = "log"
    BRIEF = "brief"
    HOLD = "hold"


SCORING = (Step.START, Step.TRY, Step.CONFIRM, Step.RELOCK)


@dataclass(frozen=True)
class Request:
    step: Step
    name: ClimbName
    note: str
    eval: Command | None       # None when not given
    confirm: Command | None    # None when not given, empty for "none"
    target: float | None
    lock: list[RepoFile]       # relative to the root of the repository
    direction: Direction
    flat: int
