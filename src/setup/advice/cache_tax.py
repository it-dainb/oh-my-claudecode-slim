"""cache-tax keeps the prompt cache warm in a break. Its spending limit needs a price for the model in use."""
import json
from typing import Any, NamedTuple

from setup.advice.change import Change, InstalledPlugin, Plugin, Topic, Weight, running, section
from setup.settings import Json


class Price(NamedTuple):
    """Dollars per million tokens, stored as a list in the order that cache-tax reads."""
    cache_read: float
    cache_write: float  # for one hour
    output: float


# List prices of December 2026.
# cache-tax 2.6.3 has no row for these models. Remove a row here once cache-tax ships it.
PRICES = {"opus-5-6": Price(0.2, 8, 20), "sonnet-5-6": Price(0.1, 4, 10)}
LIMIT = 2


def changes(data: Json) -> list[Change]:
    return [c for p in running(data, Plugin.CACHE_TAX) for c in for_plugin(p, options(data, p))]


def options(data: Json, plugin: InstalledPlugin) -> dict[str, Any]:
    return section(Json(section(Json(section(data, "pluginConfigs")), plugin)), "options")


def for_plugin(plugin: InstalledPlugin, now: dict[str, Any]) -> list[Change]:
    out, at = [], ("pluginConfigs", plugin, "options")
    rows = own_prices(now.get("prices"))
    if rows is not None and (missing := {m: p for m, p in PRICES.items() if not any(m in name.replace(".", "-") for name in rows)}):
        out.append(Change(Topic.WARM_PRICES, Weight.OPTION, (*at, "prices"), json.dumps({**rows, **missing}),
                          "cache-tax 2.6.3 does not know the price of these models, so its spending limit for a break does not work and its costs show n/a. "
                          "These are list prices, so change them when Anthropic does."))
    if now.get("pingFloor") == 0:
        out.append(Change(Topic.WARM_LIMIT, Weight.OPTION, (*at, "pingFloor"), LIMIT,
                          "0 turns the spending limit off. 2 stops the pings of a break at half the price of writing the cache again."))
    return out


def own_prices(raw: object) -> dict[str, Any] | None:
    """The rows of the user, or None when they cannot be read and should be left alone."""
    if raw in (None, ""):
        return {}
    try:
        found = json.loads(raw) if isinstance(raw, str) else raw
    except ValueError:
        return None
    return found if isinstance(found, dict) else None


def notes(data: Json) -> list[str]:
    if running(data, Plugin.CACHE_TAX):
        return []
    return ["cache-tax is not on. It keeps the cache warm while you are away from a long session, which saves the most when you often return after more than an hour. "
            "It costs a little in every break. Install it from the marketplace karanb192/claude-code-mods if that fits you."]
