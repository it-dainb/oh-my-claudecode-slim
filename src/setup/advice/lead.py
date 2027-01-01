"""The model and effort with which the main session starts. The user picks one, because each has its price."""
from enum import Enum

from setup.advice.change import Change, Topic, Weight, section
from setup.settings import Json
from subagent_model import ModelName


class Effort(Enum):
    """The values of `/effort` that we measured."""
    MEDIUM = "medium"
    HIGH = "high"


def changes(data: Json) -> list[Change]:
    """Both choices, without the parts that are set already."""
    offered = (
        pick(Topic.LEAD_OPUS, ModelName("opus"), ModelName("claude-opus-5-6"), Effort.MEDIUM, "Best when requirements are unclear or a mistake is costly.")
        + pick(Topic.LEAD_SONNET, ModelName("sonnet"), ModelName("claude-sonnet-5-6"), Effort.HIGH,
               "In our test on 8 real tasks it cost about a third less than Opus on medium with another plugin, took about twice as long, and was about as good. It narrowly missed our quality rule."))
    return [c for c in offered if current(data, c) != c.new]


def pick(topic: Topic, alias: ModelName, full: ModelName, effort: Effort, why: str) -> list[Change]:
    return [Change(topic, Weight.LEAD, ("model",), alias, why),
            Change(topic, Weight.LEAD, ("modelSettings", full, "effortLevel"), effort.value, "The effort at which we measured this model. `/effort` changes it for later sessions too.")]


def current(data: Json, c: Change) -> object:
    at: object = data
    for p in c.path:
        at = at.get(p) if isinstance(at, dict) else None
    # `opus[1m]` and a full name of the same model count as set.
    return c.new if c.path == ("model",) and isinstance(at, str) and str(c.new) in at else at
