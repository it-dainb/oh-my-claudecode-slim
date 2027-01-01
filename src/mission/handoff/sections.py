"""Cuts a Markdown text into sections."""
import re
from enum import Enum


class Section(Enum):
    """The headings of a handoff that hooks read."""
    GOAL = "Goal"
    NEXT = "Next"


def section(text: str, wanted: Section) -> list[str]:
    """The lines below the first heading that starts with this word, up to the next heading of the same or a higher level."""
    level, out = 0, []
    for line in text.splitlines():
        if heading := re.match(r"(#+)\s+(.*)", line):
            if level and len(heading[1]) <= level:
                break
            if not level and re.match(rf"{wanted.value}\b", heading[2], re.IGNORECASE):
                level = len(heading[1])
                continue
        if level:
            out.append(line)
    return out
