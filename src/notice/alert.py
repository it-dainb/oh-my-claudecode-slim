"""Rings the terminal of the user."""
from notice.text import Notice, Status, clean

ALERTED = (Status.NEEDS_YOU, Status.DONE)


def alert(notices: list[Notice]) -> str:
    """A desktop notification (OSC 777) and a bell, for the first notice that is worth one. Empty without such a notice."""
    for n in notices:
        if n.status in ALERTED:
            title, body = (clean(x, 120).replace(";", ",") for x in (f"{n.status.value}: {n.title or n.name}", n.text))
            return f"\033]777;notify;{title};{body}\007\007"
    return ""
