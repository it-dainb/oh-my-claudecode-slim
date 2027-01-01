"""The status line of omc-slim. It shows the limits, the context and where a mission stands."""
from plugin_link import COMMAND, OWN, target
from setup.advice.change import Change, StatusLine, Topic, Weight, section
from setup.settings import Json

EVERY = 10  # seconds between two runs


def changes(data: Json) -> list[Change]:
    now = section(data, "statusLine")
    if now.get("command") == COMMAND:
        every = now.get("refreshInterval")  # The user may have changed it.
        return [] if target() == OWN else [Change(Topic.HUD, Weight.SCREEN, ("statusLine",), StatusLine(COMMAND, every if isinstance(every, int) else EVERY),
                                                  "The status line of omc-slim is set, but its link to the plugin is missing or names another version. This repairs the link.")]
    return [Change(Topic.HUD, Weight.SCREEN, ("statusLine",), StatusLine(COMMAND, EVERY),
                   "Shows project, model, context and plan limits, the state of a mission or climb, and a warning when you should act. It uses no tokens. " + replaces(now))]


def replaces(now: dict[str, object]) -> str:
    """The old command is not printed, because it can hold anything."""
    if not now:
        return "You have no status line now."
    return "It replaces the one of oh-my-claudecode." if from_omc(now) else "It REPLACES A STATUS LINE OF YOUR OWN. The backup of the settings keeps that one."


def from_omc(now: dict[str, object]) -> bool:
    return any(name in str(now) for name in ("oh-my-claudecode", "omc-hud"))
