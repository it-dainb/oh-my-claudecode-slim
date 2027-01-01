"""One proposed change of a setting, and how it is made."""
from dataclasses import dataclass
from enum import Enum
from typing import Any

from setup.settings import Json, Unreadable


class Topic(Enum):
    """The name by which the user approves a change."""
    OTHER_PLUGIN = "other-plugin"
    PONYTAIL = "ponytail"
    WARM_PRICES = "warm-prices"
    WARM_LIMIT = "warm-limit"
    SUBAGENT_CACHE = "subagent-cache"
    COMPACT = "compact"
    HEADLESS = "headless"
    AGENTS_OWN = "agents-own"
    AGENTS_SONNET = "agents-sonnet"
    LEAD_OPUS = "lead-opus"
    LEAD_SONNET = "lead-sonnet"


class Weight(Enum):
    CONFLICT = "conflict"   # omc-slim does not work as intended without it
    LEAD = "lead"           # one of several ways to start the main session
    AGENTS = "agents"       # one of two ways to choose the model of the subagents
    OPTION = "option"       # a choice with a cost of its own


class Remove(Enum):
    """Stands for a key that goes away."""
    KEY = "remove"


@dataclass(frozen=True)
class Pair:
    """Two topics that exclude each other."""
    one: Topic
    other: Topic


@dataclass(frozen=True)
class Change:
    topic: Topic
    weight: Weight
    path: tuple[str, ...]
    new: str | int | bool | Remove
    why: str

    def apply(self, data: Json) -> None:
        *parents, key = self.path
        at: dict[str, Any] = data
        for p in parents:
            at = at.setdefault(p, {})
            if not isinstance(at, dict):
                raise Unreadable(f"`{p}` in the settings is no object. Nothing was changed.")
        if isinstance(self.new, Remove):
            at.pop(key, None)
        else:
            at[key] = self.new


def section(data: Json, name: str) -> dict[str, Any]:
    found = data.get(name)
    return found if isinstance(found, dict) else {}


def running(data: Json, plugin: str) -> list[str]:
    """The names under which this plugin is on, each with its marketplace."""
    return [p for p, on in section(data, "enabledPlugins").items() if on is True and p.startswith(plugin + "@")]
