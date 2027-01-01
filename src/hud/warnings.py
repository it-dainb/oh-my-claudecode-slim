"""The warnings on which the user can act. Without one there is no row."""
from hud.layout import size, span
from hud.reading import Lifetime, Limit, Moment, Percent, Reading, Seconds, Tokens, Window

LENGTH = {Window.FIVE_HOURS: Seconds(5 * 3600), Window.WEEK: Seconds(7 * 86400)}
NAME = {Window.FIVE_HOURS: "5h", Window.WEEK: "week"}
SURE = Percent(50)             # an average over less says little about the rest
NEARLY_FULL = Percent(85)
SOON = Seconds(10 * 60)
LARGE = Tokens(50_000)         # loading less again costs little


def warnings(now: Reading, time: Moment) -> list[str]:
    out = [limit(Window.FIVE_HOURS, now.five_hours, time), limit(Window.WEEK, now.week, time)]
    if now.context and now.context.share >= NEARLY_FULL:
        out.append(f"context {now.context.share:.0f}% full, hand over or compact soon")
    if now.cache and now.cache.size >= LARGE:
        left = now.cache.expires - time
        if left <= 0:
            out.append(f"cache expired, {size(now.cache.size)} will load again")
        elif left <= SOON and now.cache.lifetime is Lifetime.LONG:  # The short one is always about to expire.
            out.append(f"cache expires in {span(left)}, then {size(now.cache.size)} load again")
    return [f"! {w}" for w in out if w]


def limit(window: Window, at: Limit | None, time: Moment) -> str:
    """Empty when the limit lasts until its reset at the average pace so far."""
    if not at or at.used < SURE or at.resets <= time:
        return ""
    left, name = at.resets - time, NAME[window]
    if at.used >= 100:
        return f"{name} limit reached, resets in {span(left)}"
    full = (LENGTH[window] - left) * (100 - at.used) / at.used
    return f"{name} limit full in about {span(full)} at this pace, {span(left - full)} before the reset" if 0 < full < left else ""
