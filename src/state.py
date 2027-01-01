"""Names the small files that the hooks keep per session."""
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import NewType

SessionId = NewType("SessionId", str)
STATE = Path.home() / ".claude" / "state" / "omc-slim"


@dataclass(frozen=True)
class Session:
    """The Claude Code session that a hook or command works for, and the folder it is in now."""
    id: SessionId
    cwd: Path


class StateFile(Enum):
    HANDOFF = "handoff"    # the path of the handoff file, fixed at session start
    STARTED_IN = "started_in"    # the folder of the session, for projects without git
    MISSIONS = "missions"  # the paths of the mission files of this session, the newest last
    SHOWN = "shown"        # the notices that the user saw last
    WARNED = "warned"      # said once that no mission can be kept
    OPENING = "opening"    # a lock, so that parallel launches open one mission
    TURN_END = "turn_end"  # how the last turn ended, for the status line
    STOPPED_CLIMB = "stopped_climb"        # the state in which the lead was last sent back to a loop
    STOPPED_MISSION = "stopped_mission"    # the same for the mission


def session_file(session: Session, kind: StateFile) -> Path:
    """The path of one state file of the session. Its folder exists afterwards."""
    STATE.mkdir(parents=True, exist_ok=True)
    return STATE / f"{kind.value}_{re.sub(r'[^0-9A-Za-z]', '_', session.id)}"
