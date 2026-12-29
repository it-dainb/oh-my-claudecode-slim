"""Reads the input that Claude Code gives a hook. After this, no other module handles raw JSON."""
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, NewType

from record import value
from state import Session, SessionId

AgentId = NewType("AgentId", str)
AgentType = NewType("AgentType", str)  # an open set, because users add their own agents
PREFIX = "omc-slim:"


class SlimAgent(Enum):
    """The agents of this plugin."""
    READER = "reader"
    WORKER = "worker"
    RESEARCHER = "researcher"
    REVIEWER = "reviewer"


class Event(Enum):
    """What hooks/hooks.json asks for."""
    SESSION = "session"
    STRUCTURE = "structure"
    LAUNCH = "launch"
    HOLD = "hold"
    WORKER_START = "start"
    WORKER_STOP = "stop"
    REVIEWER_START = "review_start"
    REVIEWER_STOP = "review_stop"


class ClaudeEvent(Enum):
    """Claude Code's own names. An answer must repeat the name."""
    SESSION_START = "SessionStart"
    BEFORE_TOOL = "PreToolUse"
    STOP = "Stop"
    AGENT_START = "SubagentStart"
    AGENT_STOP = "SubagentStop"


class NewStart(Enum):
    """The ways a session starts with its folder where the user put it. Any other start continues after a compaction."""
    STARTUP = "startup"
    RESUME = "resume"
    CLEAR = "clear"


@dataclass(frozen=True)
class Launch:
    """An agent that the lead wants to start."""
    agent: SlimAgent | None  # None for any other agent
    prompt: str
    named: bool


@dataclass(frozen=True)
class HookInput:
    session: Session
    event: ClaudeEvent
    agent_id: AgentId
    agent_type: AgentType  # empty for the lead
    compacted: bool        # the session goes on after a compaction
    waiting: bool          # something in the background will wake the session
    launch: Launch


def parse(raw: dict[str, Any]) -> HookInput:
    tool = value(dict[str, Any], raw.get("tool_input") or {})
    return HookInput(
        session=Session(SessionId(value(str, raw["session_id"])), Path(raw["cwd"])),
        event=ClaudeEvent(raw["hook_event_name"]),
        agent_id=AgentId(text(raw, "agent_id")),
        agent_type=AgentType(text(raw, "agent_type")),
        compacted=raw.get("source") not in {s.value for s in NewStart},
        waiting=bool(raw.get("background_tasks") or raw.get("session_crons")),
        launch=Launch(slim_agent(text(tool, "subagent_type")), text(tool, "prompt"), bool(tool.get("name"))),
    )


def text(raw: dict[str, Any], key: str) -> str:
    """The text of a field, empty when it is missing. Anything but text is refused."""
    return str(value(str, "" if raw.get(key) is None else raw[key]))


def slim_agent(name: str) -> SlimAgent | None:
    """An agent file copied out of the plugin has no prefix. Only `worker` is unusual enough to be taken for ours then."""
    own = name.removeprefix(PREFIX)
    return SlimAgent(own) if own in {a.value for a in SlimAgent} and (own != name or own == SlimAgent.WORKER.value) else None
