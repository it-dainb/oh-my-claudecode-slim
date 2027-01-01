"""The rules: which settings work against omc-slim, and which ones save cost. One file per plugin."""
from collections.abc import Mapping

from setup.advice import cache_tax, claude_code, hud, lead, oh_my_claudecode, ponytail, subagents
from setup.advice.change import Change, Pair, Remove, Topic, Weight
from setup.settings import Json

__all__ = ["Change", "Pair", "Remove", "Topic", "Weight", "PAIRS", "advice", "chosen", "notes", "subagents"]

PAIRS = (Pair(Topic.AGENTS_OWN, Topic.AGENTS_SONNET), Pair(Topic.LEAD_OPUS, Topic.LEAD_SONNET))


def advice(data: Json) -> list[Change]:
    """Every change that would still make a difference."""
    return [c for part in (claude_code, oh_my_claudecode, ponytail, cache_tax, subagents, lead, hud) for c in part.changes(data)]


def chosen(data: Json, pair: Pair) -> Topic | None:
    """The choice of the pair that is fully set already."""
    left = {c.topic for c in advice(data)}
    return next((t for t in (pair.one, pair.other) if t not in left), None)


def notes(data: Json, memory: str, env: Mapping[str, str]) -> list[str]:
    """What the user should know and decide without this command. MEMORY is the user's CLAUDE.md, ENV the environment."""
    return subagents.notes(data, env) + claude_code.notes(data) + oh_my_claudecode.notes(data, memory) + cache_tax.notes(data)
