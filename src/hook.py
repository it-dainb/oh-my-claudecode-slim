"""Reads the input that Claude Code gives a hook. After this, no other module handles raw JSON."""
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, NewType

from record import value
from state import Session, SessionId

AgentId = NewType("AgentId", str)
PromptId = NewType("PromptId", str)    # one message of the user, empty before the first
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
    OPEN = "open"
    LAUNCH = "launch"
    HOLD = "hold"
    WORKER_START = "start"
    WORKER_STOP = "stop"
    REVIEWER_START = "review_start"
    REVIEWER_STOP = "review_stop"


class ClaudeEvent(Enum):
    """Claude Code's own names. An answer must repeat the name."""
    SESSION_START = "SessionStart"
    COMMAND = "UserPromptExpansion"  # the user typed a command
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
class Waiting:
    """Something in the background that will wake the session."""
    kind: str                # an open set of Claude Code
    description: str
    command: str             # empty for anything but a shell job


@dataclass(frozen=True)
class SkillCall:
    """A skill that the user typed as a command, or that the model loads."""
    name: str                # with the prefix of its plugin
    arguments: str


@dataclass(frozen=True)
class HookInput:
    session: Session
    event: ClaudeEvent
    prompt: PromptId
    agent_id: AgentId
    agent_type: AgentType  # empty for the lead
    compacted: bool        # the session goes on after a compaction
    waiting: tuple[Waiting, ...]
    launch: Launch
    skill: SkillCall
    last_message: str      # what the lead said at the end of its turn


def parse(raw: dict[str, Any]) -> HookInput:
    tool = value(dict[str, Any], raw.get("tool_input") or {})
    return HookInput(
        session=Session(SessionId(value(str, raw["session_id"])), Path(raw["cwd"])),
        event=ClaudeEvent(raw["hook_event_name"]),
        prompt=PromptId(text(raw, "prompt_id")),
        agent_id=AgentId(text(raw, "agent_id")),
        agent_type=AgentType(text(raw, "agent_type")),
        compacted=raw.get("source") not in {s.value for s in NewStart},
        waiting=waits(raw),
        launch=Launch(slim_agent(text(tool, "subagent_type")), text(tool, "prompt"), bool(tool.get("name"))),
        skill=SkillCall(text(raw, "command_name") or text(tool, "skill"), text(raw, "command_args") or text(tool, "args")),
        last_message=text(raw, "last_assistant_message"),
    )


def waits(raw: dict[str, Any]) -> tuple[Waiting, ...]:
    tasks = [t if isinstance(t, dict) else {} for t in raw.get("background_tasks") or []]
    return (*(Waiting(text(t, "type") or "background task", text(t, "description"), text(t, "command")) for t in tasks),
            *(Waiting("scheduled wake-up", "", "") for _ in raw.get("session_crons") or []))


def text(raw: dict[str, Any], key: str) -> str:
    """The text of a field, empty when it is missing. Anything but text is refused."""
    return str(value(str, "" if raw.get(key) is None else raw[key]))


def slim_agent(name: str) -> SlimAgent | None:
    """An agent file copied out of the plugin has no prefix. Only `worker` is unusual enough to be taken for ours then."""
    own = name.removeprefix(PREFIX)
    return SlimAgent(own) if own in {a.value for a in SlimAgent} and (own != name or own == SlimAgent.WORKER.value) else None
