"""The goal of a climb and the rows of its ledger."""
from dataclasses import dataclass, field
from enum import Enum
from typing import NewType

from climb.locks import Locks
from climb.scoring import Direction, Judgement, Scores, Verdict
from shell import Command
from state import SessionId
from versions import Commit


ClimbName = NewType("ClimbName", str)


class Cause(Enum):
    """Why a baseline was measured."""
    START = "start"
    RELOCK = "relock"             # the evaluation or its data changed


@dataclass
class Goal:
    eval: Command                 # prints the scores of the tuning data
    confirm: Command              # prints the scores of unseen data, empty without such data
    direction: Direction
    target: float
    flat: int                     # so many tries without a gain end the climb
    lock: Locks = field(default_factory=dict)   # path to the hash of its content


@dataclass(frozen=True, kw_only=True)
class Row:
    note: str
    n: int = -1                   # set when the row is written, like the two below
    at: str = ""
    session: SessionId = SessionId("")


@dataclass(frozen=True, kw_only=True)
class Scored(Row):
    """A saved version with its scores."""
    items: Scores
    commit: Commit


@dataclass(frozen=True, kw_only=True)
class Base(Scored):
    cause: Cause
    noise: float


@dataclass(frozen=True, kw_only=True)
class Try(Scored):
    judgement: Judgement
    void: bool                    # files changed during the run, so it says nothing about the idea

    @property
    def kept(self) -> bool:
        return self.judgement.verdict is Verdict.KEEP


@dataclass(frozen=True, kw_only=True)
class Confirm(Row):
    of: int                       # the row whose version was scored
    held: float                   # the average on unseen data


@dataclass(frozen=True, kw_only=True)
class Lesson(Row):
    """A cause or trap that every later session must know."""


@dataclass(frozen=True, kw_only=True)
class Pause(Row):
    """The loop waits. The note says for what."""
