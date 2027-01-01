"""The text form of the status line: amounts, colours, and rows that fit the terminal."""
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum

SEPARATOR = " · "


class Tone(Enum):
    """The terminal code of a colour. The words say the same, for a reader who does not see it."""
    PLAIN = ""
    NAME = "1"
    GOOD = "32"
    CARE = "33"
    ALARM = "1;31"


@dataclass(frozen=True)
class Part:
    text: str
    tone: Tone = Tone.PLAIN


def rows(parts: Sequence[Part], width: int) -> list[str]:
    """Parts that do not fit go on in a new row, because Claude Code cuts a long one."""
    out: list[list[Part]] = []
    room = 0
    for part in (p for p in parts if p.text):
        need = len(SEPARATOR) + len(part.text)
        if need > room:
            out.append([])
            room = width + len(SEPARATOR)
        out[-1].append(part)
        room -= need
    return [f"\033[2m{SEPARATOR}\033[0m".join(paint(p) for p in row) for row in out]


def paint(part: Part) -> str:
    return f"\033[{part.tone.value}m{part.text}\033[0m" if part.tone.value else part.text


def size(tokens: int) -> str:
    return f"{tokens / 1e6:.3g}M" if tokens >= 999_500 else f"{round(tokens / 1000)}K"


def span(seconds: float) -> str:
    minutes = max(0, round(seconds / 60))
    if minutes < 60:
        return f"{minutes}m"
    return f"{minutes // 60}h {minutes % 60}m" if minutes < 48 * 60 else f"{round(minutes / 1440)}d"
