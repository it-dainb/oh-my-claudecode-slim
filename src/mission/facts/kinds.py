"""The kinds of facts that hooks and commands record about a mission."""
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import NewType

from hook import AgentId
from repository import Root
from shell import Command
from versions import Commit

Fingerprint = NewType("Fingerprint", str)  # one exact state of the project files, empty when they could not be saved


class Role(Enum):
    WORKER = "worker"
    REVIEWER = "reviewer"


class Stage(Enum):
    NONE = "none"          # no mission is open
    WORK = "work"
    CHECK = "check"
    REVIEW = "review"
    CLOSE = "close"
    DONE = "done"


class Asked(Enum):
    """Who chose the command of a check."""
    LEAD = "lead"          # for the goal of the mission
    PROJECT = "project"    # the finish gate, with the check of the project


class Method(Enum):
    """How a proof took the change away."""
    REVERTED = "reverted"  # changed files went back to their old state
    REMOVED = "removed"    # some of the files were new, so they were removed
    BROKEN = "broken"      # a deliberate break


@dataclass(frozen=True, kw_only=True)
class Fact:
    at: float = field(default_factory=time.time)


@dataclass(frozen=True, kw_only=True)
class Opened(Fact):
    root: Root
    start: Commit          # the files before the first worker


@dataclass(frozen=True, kw_only=True)
class Briefed(Fact):
    goal: str
    root: Root             # where the lead was, which can differ from the root of the mission


@dataclass(frozen=True, kw_only=True)
class Started(Fact):
    agent: AgentId
    role: Role


@dataclass(frozen=True, kw_only=True)
class Ended(Fact):
    agent: AgentId
    role: Role
    seen: Commit           # the files that a reviewer reported on, empty for a worker


@dataclass(frozen=True, kw_only=True)
class Checked(Fact):
    command: Command
    exit_code: int
    asked: Asked
    files: Fingerprint


@dataclass(frozen=True, kw_only=True)
class Proved(Fact):
    command: Command
    fails_without_change: bool
    method: Method
    files: Fingerprint


@dataclass(frozen=True, kw_only=True)
class Skipped(Fact):
    stage: Stage
    why: str


@dataclass(frozen=True, kw_only=True)
class Paused(Fact):
    why: str


@dataclass(frozen=True, kw_only=True)
class Closed(Fact):
    """The lead ended its turn with nothing missing."""
