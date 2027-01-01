"""The form of a notice."""
from dataclasses import dataclass
from enum import Enum

MAX_LINE = 300


class Subject(Enum):
    MISSION = "MISSION"
    CLIMB = "CLIMB"


class Status(Enum):
    STARTED = "STARTED"
    ALIGNED = "ALIGNED"
    RUNNING = "RUNNING"
    NEEDS_YOU = "NEEDS YOU"
    DONE = "DONE"


class Label(Enum):
    """The other words that start a line."""
    DONE_WHEN = "DONE WHEN"
    NOT = "NOT"
    ASSUMED = "ASSUMED"
    WAITS = "WAITS"
    NEXT = "NEXT"
    SKIPPED = "SKIPPED"


@dataclass(frozen=True)
class Line:
    label: Label
    text: str


@dataclass(frozen=True)
class Notice:
    """One status of one mission or climb. Empty parts are left out of the message."""
    subject: Subject
    name: str                       # a mission ID or the name of a climb
    status: Status
    text: str
    title: str = ""
    lines: tuple[Line, ...] = ()
    minutes: int | None = None      # since the start, and no reason to show the same facts again


def clean(text: str, limit: int = MAX_LINE) -> str:
    """One line without control characters, which a title or a file name could use to change the terminal."""
    line = " ".join("".join(c if c.isprintable() else " " for c in text).split())
    return line if len(line) <= limit else line[:limit - 1].rstrip() + "…"


def facts(notice: Notice) -> str:
    """The message without the time."""
    return layout(notice, notice.text)


def render(notice: Notice) -> str:
    return layout(notice, " · ".join(x for x in (notice.text, "" if notice.minutes is None else f"{notice.minutes} min") if x))


def layout(notice: Notice, first: str) -> str:
    rows = [(notice.subject.value, " · ".join(x for x in (clean(notice.title), clean(notice.name)) if x)), (notice.status.value, clean(first)),
            *((x.label.value, clean(x.text)) for x in notice.lines)]
    return "\n".join(f"{label:<10}{text}" for label, text in rows if text)
