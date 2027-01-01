"""Which model the subagents run on. Only the model and the force variable together move an agent that names its own."""
from collections.abc import Mapping

from setup.advice.change import Change, Remove, Topic, Weight, section
from setup.settings import Json
from subagent_model import FORCE, MODEL, ModelName, SubagentModel, subagent_model

DEFAULT = ModelName("sonnet")


def changes(data: Json) -> list[Change]:
    """Both choices, without the parts that are set already."""
    at = now(data)
    own, every = Topic.AGENTS_OWN, Topic.AGENTS_SONNET
    out: list[Change] = []
    if at.forced:
        out.append(Change(own, Weight.AGENTS, ("env", FORCE), Remove.KEY,
                          "Each agent runs on the model it names, so the omc-slim reader uses the cheaper Haiku. Agents that name a dearer model, such as Opus, cost more."))
    if not at.default:
        out.append(Change(own, Weight.AGENTS, ("env", MODEL), DEFAULT,
                          "Only a default: agents that name no model run on Sonnet and not on the model of the lead. Agents that name one keep it, so the reader stays on Haiku."))
    if at.default != DEFAULT:
        out.append(Change(every, Weight.AGENTS, ("env", MODEL), DEFAULT, "The model for every agent. Without the next setting it is only a default."))
    if not at.forced:
        out.append(Change(every, Weight.AGENTS, ("env", FORCE), "1",
                          "Every agent runs on Sonnet, also those that name Haiku or Opus. Bulk reading then costs more than on Haiku. "
                          "Needs Claude Code 2.1.257. Forks, and skills that inherit the model, stay on the model of the session."))
    return out


def now(data: Json) -> SubagentModel:
    return subagent_model(section(data, "env"))


def notes(data: Json, env: Mapping[str, str]) -> list[str]:
    """ENV is the environment of this command. It can hold values that the user settings do not."""
    here = subagent_model(env)
    if here == now(data) or not (MODEL in env or FORCE in env):
        return []
    return [f"In this session {here}. That differs from the settings file. The values come from before the last change, from your shell profile or from project settings. "
            f"If a new session still shows this, look for {MODEL} and {FORCE} there."]
