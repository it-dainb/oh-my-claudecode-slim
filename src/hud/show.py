"""Prints the status line for the input on stdin."""
import json, os, sys, time
from typing import Any

from claude_home import SETTINGS
from hud.always import always
from hud.layout import Part, Tone, rows
from hud.reading import Moment, parse
from hud.warnings import warnings
from hud.work import work

MARGIN = 4     # Claude Code keeps some columns for itself
WIDTH = 120    # when it does not say how wide the terminal is


def main() -> int:
    """Never fails, because Claude Code then shows an empty line without a reason."""
    try:
        now, at = parse(json.load(sys.stdin), settings()), Moment(time.time())
        columns = os.environ.get("COLUMNS", "")
        width = max(20, (int(columns) if columns.isdecimal() else WIDTH) - MARGIN)
        print("\n".join([*rows(always(now, at), width), *(line for row in work(now) for line in rows(row, width)),
                         *(line for text in warnings(now, at) for line in rows([Part(text, Tone.CARE)], width))]))
    except Exception as e:
        print(f"omc-slim status line broke: {e!r:.80}")
    return 0


def settings() -> dict[str, Any]:
    try:
        found = json.loads(SETTINGS.read_text(encoding="utf-8"))
        return found if isinstance(found, dict) else {}
    except (OSError, ValueError):
        return {}
