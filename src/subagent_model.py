"""Reads the two variables of Claude Code that decide which model subagents run on."""
from collections.abc import Mapping
from dataclasses import dataclass
from typing import NewType

MODEL, FORCE = "CLAUDE_CODE_SUBAGENT_MODEL", "CLAUDE_CODE_SUBAGENT_MODEL_FORCE"
ModelName = NewType("ModelName", str)  # a full name, or an alias such as `opus`


@dataclass(frozen=True)
class SubagentModel:
    default: ModelName | None  # None: the model of the main session
    forced: bool               # also for agents that name a model

    def __str__(self) -> str:
        if not self.forced:
            return f"each agent runs on the model it names, the others on {self.default or 'the model of the main session'}"
        if self.default:
            return f"every agent runs on {self.default}, whatever model it names"
        return f"every agent runs on the model of the main session, because {FORCE} is set without a model"


def subagent_model(env: Mapping[str, object]) -> SubagentModel:
    """Follows Claude Code: `inherit` counts as not set, and only these words switch the force on."""
    model = str(env.get(MODEL, "")).strip()
    return SubagentModel(None if model in ("", "inherit") else ModelName(model), str(env.get(FORCE, "")).strip().lower() in ("1", "true", "yes", "on"))
