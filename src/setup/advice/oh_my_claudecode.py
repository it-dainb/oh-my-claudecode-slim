"""oh-my-claudecode brings hooks and working rules of its own, which run against those of omc-slim."""
from setup.advice.change import Change, Plugin, Topic, Weight, running, section
from setup.advice.hud import from_omc
from setup.settings import Json


def changes(data: Json) -> list[Change]:
    return [Change(Topic.OTHER_PLUGIN, Weight.CONFLICT, ("enabledPlugins", p), False,
                   "Two sets of hooks and working rules run together. This turns the other plugin off in all projects, with its commands and git guard.")
            for p in running(data, Plugin.OH_MY_CLAUDECODE)]


def notes(data: Json, memory: str) -> list[str]:
    """MEMORY is the user's CLAUDE.md."""
    out = []
    if "oh-my-claudecode" in memory:
        out.append("Your CLAUDE.md holds instructions for oh-my-claudecode. They go on steering the lead after that plugin is off.")
    if from_omc(section(data, "statusLine")):
        out.append("Your status line comes from oh-my-claudecode. It may stop working without that plugin. `hud` replaces it.")
    return out
