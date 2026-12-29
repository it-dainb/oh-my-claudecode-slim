"""Remembers how the files looked when a worker started."""
import json, re
from dataclasses import asdict, dataclass
from pathlib import Path

from hook import AgentId
from record import build
from repository import RepoFile, Root
from state import STATE
from versions import Commit
from worker.changes import Stamp


@dataclass
class Watch:
    root: Root
    base: Commit                    # the commit at the start, empty in a new repository
    files: dict[RepoFile, Stamp]
    blocks: int = 0              # how often the worker was sent back


def path(agent: AgentId) -> Path:
    return STATE / (re.sub(r"\W", "_", agent) + ".json")


def write(agent: AgentId, watch: Watch) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    path(agent).write_text(json.dumps(asdict(watch)))


def load(agent: AgentId) -> Watch | None:
    if not path(agent).exists():
        return None
    return build(Watch, json.loads(path(agent).read_text()))


def forget(agent: AgentId) -> None:
    path(agent).unlink(missing_ok=True)
