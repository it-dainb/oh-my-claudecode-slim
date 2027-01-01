"""Reads what Claude Code gives a status line. Any field may be missing, so each one that does not fit is left out."""
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, NewType, TypeVar

from hook import PromptId
from record import Mismatch, value
from state import Session, SessionId

Percent = NewType("Percent", float)
Tokens = NewType("Tokens", int)
Dollars = NewType("Dollars", float)
Seconds = NewType("Seconds", float)
Moment = NewType("Moment", float)  # seconds since 1970
T = TypeVar("T")


class Window(Enum):
    """The limits of a subscription, as Claude Code names them."""
    FIVE_HOURS = "five_hour"
    WEEK = "seven_day"


class Lifetime(Enum):
    """How long an unused cache lasts."""
    SHORT = "5m"
    LONG = "1h"


@dataclass(frozen=True)
class Context:
    used: Tokens
    share: Percent           # of the size at which Claude Code compacts
    window: Tokens | None    # what the model can hold


@dataclass(frozen=True)
class Limit:
    """One limit of the subscription."""
    used: Percent
    resets: Moment


@dataclass(frozen=True)
class Cache:
    expires: Moment
    lifetime: Lifetime | None
    size: Tokens             # what the next message loads again once it expired


@dataclass(frozen=True)
class Reading:
    session: Session
    prompt: PromptId
    model: str
    effort: str
    context: Context | None
    five_hours: Limit | None
    week: Limit | None
    cost: Dollars            # at list price, 0 when unknown
    cache: Cache | None
    compacts_at: Tokens | None  # as the user set it


def parse(raw: dict[str, Any], settings: dict[str, Any]) -> Reading:
    """Raises Mismatch without a session or folder, because nothing can be shown then."""
    session, cwd = at(raw, str, "session_id"), at(raw, str, "workspace", "current_dir") or at(raw, str, "cwd")
    if not session or not cwd:
        raise Mismatch("Claude Code named no session or folder")
    used, share = at(raw, int, "context_window", "total_input_tokens"), at(raw, float, "context_window", "used_percentage")
    window, compacts = at(raw, int, "context_window", "context_window_size"), at(settings, int, "autoCompactWindow")
    expires, size = at(raw, float, "prompt_cache", "expires_at"), at(raw, int, "prompt_cache", "recache_tokens_if_cold")
    return Reading(
        Session(SessionId(session), Path(cwd)), PromptId(at(raw, str, "prompt_id") or ""),
        at(raw, str, "model", "display_name") or "", at(raw, str, "effort", "level") or "",
        Context(Tokens(used), Percent(share), Tokens(window) if window else None) if used and share is not None else None,
        limit(raw, Window.FIVE_HOURS), limit(raw, Window.WEEK), Dollars(at(raw, float, "cost", "total_cost_usd") or 0),
        Cache(Moment(expires), at(raw, Lifetime, "prompt_cache", "ttl"), Tokens(size)) if expires and size else None, Tokens(compacts) if compacts else None)


def limit(raw: dict[str, Any], window: Window) -> Limit | None:
    used, resets = at(raw, float, "rate_limits", window.value, "used_percentage"), at(raw, float, "rate_limits", window.value, "resets_at")
    return Limit(Percent(used), Moment(resets)) if used is not None and resets else None


def at(raw: object, kind: type[T], *path: str) -> T | None:
    """The field under these keys. None when it is missing or has another type."""
    for key in path:
        raw = raw.get(key) if isinstance(raw, dict) else None
    try:
        found: T = value(kind, raw)
        return found
    except Mismatch:
        return None
