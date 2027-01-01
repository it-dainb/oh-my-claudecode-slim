"""One proposed change of a setting, and how it is made."""
from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, NewType

from setup.settings import Json, Unreadable


InstalledPlugin = NewType("InstalledPlugin", str)  # "name@marketplace"


class Plugin(Enum):
    """The plugins that the rules know, by the name that their marketplaces use."""
    CACHE_TAX = "cache-tax"
    OH_MY_CLAUDECODE = "oh-my-claudecode"
    PONYTAIL = "ponytail"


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
    HUD = "hud"


class Weight(Enum):
    CONFLICT = "conflict"   # omc-slim does not work as intended without it
    LEAD = "lead"           # one of several ways to start the main session
    AGENTS = "agents"       # one of two ways to choose the model of the subagents
    SCREEN = "screen"       # what the user sees
    OPTION = "option"       # a choice with a cost of its own


@dataclass(frozen=True)
class StatusLine:
    """The names are those of Claude Code."""
    command: str
    refreshInterval: int    # seconds
    type: str = "command"

    def __repr__(self) -> str:
        return f"`{self.command}` every {self.refreshInterval} s"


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
    new: str | int | bool | StatusLine | Remove
    why: str

    def __str__(self) -> str:
        return f"remove {'.'.join(self.path)}" if isinstance(self.new, Remove) else f"set {'.'.join(self.path)} = {self.new!r}"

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
            at[key] = asdict(self.new) if isinstance(self.new, StatusLine) else self.new


def section(data: Json, name: str) -> dict[str, Any]:
    """The object under this key, empty when it is missing or something else."""
    found = data.get(name)
    return found if isinstance(found, dict) else {}


def running(data: Json, plugin: Plugin) -> list[InstalledPlugin]:
    """The names under which this plugin is on, each with its marketplace."""
    return [InstalledPlugin(p) for p, on in section(data, "enabledPlugins").items() if on is True and p.startswith(plugin.value + "@")]
