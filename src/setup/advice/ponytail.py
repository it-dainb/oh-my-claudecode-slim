"""ponytail asks for the smallest change that works. It suits the lead, and the worker has its rules already."""
from setup.advice.change import Change, Plugin, Topic, Weight, running, section
from setup.settings import Json


def changes(data: Json) -> list[Change]:
    if not running(data, Plugin.PONYTAIL) or "PONYTAIL_SUBAGENT_MATCHER" in section(data, "env"):
        return []
    return [Change(Topic.PONYTAIL, Weight.CONFLICT, ("env", "PONYTAIL_SUBAGENT_MATCHER"), "^(?!omc-slim:)",
                   "ponytail adds its rules to every agent. The omc-slim worker already carries them, and the reader and reviewer write no code. The lead and other agents keep them.")]
