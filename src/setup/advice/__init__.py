"""The rules: which settings work against omc-slim, and which ones save cost. One file per plugin."""
from setup.advice import cache_tax, claude_code, lead, oh_my_claudecode, ponytail
from setup.advice.change import Change, Remove, Topic, Weight
from setup.advice.lead import chosen
from setup.settings import Json

__all__ = ["Change", "Remove", "Topic", "Weight", "advice", "chosen", "notes"]


def advice(data: Json) -> list[Change]:
    """Every change that would still make a difference."""
    return [c for part in (claude_code, oh_my_claudecode, ponytail, cache_tax, lead) for c in part.changes(data)]


def notes(data: Json, memory: str) -> list[str]:
    """What the user should know and decide without this command. MEMORY is the user's CLAUDE.md."""
    return claude_code.notes(data) + oh_my_claudecode.notes(data, memory) + cache_tax.notes(data)
