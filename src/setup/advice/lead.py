"""The model and effort with which the main session starts. The user picks one, because each has its price."""
from setup.advice.change import Change, Topic, Weight, section
from setup.settings import Json


def changes(data: Json) -> list[Change]:
    """Both choices, without the parts that are set already."""
    offered = (
        pick(Topic.LEAD_OPUS, "opus", "claude-opus-5-6", "medium", "Best when requirements are unclear or a mistake is costly.")
        + pick(Topic.LEAD_SONNET, "sonnet", "claude-sonnet-5-6", "high",
               "In our test on 8 real tasks it cost about a third less than Opus on medium with another plugin, took about twice as long, and was about as good. It narrowly missed our quality rule."))
    return [c for c in offered if current(data, c) != c.new]


def pick(topic: Topic, model: str, full: str, effort: str, why: str) -> list[Change]:
    return [Change(topic, Weight.LEAD, ("model",), model, why),
            Change(topic, Weight.LEAD, ("modelSettings", full, "effortLevel"), effort, "The effort at which we measured this model. `/effort` changes it for later sessions too.")]


def current(data: Json, c: Change) -> object:
    at: object = data
    for p in c.path:
        at = at.get(p) if isinstance(at, dict) else None
    # `opus[1m]` and a full name of the same model count as set.
    return c.new if c.path == ("model",) and isinstance(at, str) and str(c.new) in at else at


def chosen(data: Json) -> Topic | None:
    """The choice that is fully set already."""
    left = {c.topic for c in changes(data)}
    return next((t for t in (Topic.LEAD_OPUS, Topic.LEAD_SONNET) if t not in left), None)
