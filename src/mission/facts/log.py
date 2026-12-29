"""Writes and reads the facts of one session. The model never writes a stage here."""
import fcntl, json
from dataclasses import asdict

from mission.facts.kinds import Briefed, Checked, Closed, Ended, Fact, Opened, Paused, Proved, Skipped, Started
from record import build
from state import Session, StateFile, session_file

KINDS: dict[str, type[Fact]] = {k.__name__: k for k in (Opened, Briefed, Started, Ended, Checked, Proved, Skipped, Paused, Closed)}


def add(session: Session, fact: Fact) -> None:
    with session_file(session, StateFile.FACTS).open("a") as log:
        fcntl.flock(log, fcntl.LOCK_EX)
        log.write(json.dumps({"kind": type(fact).__name__, **asdict(fact)}, default=lambda e: e.value) + "\n")


def read(session: Session) -> list[Fact]:
    """All facts of the session in order. A damaged line is left out, so one bad write cannot switch the gates off."""
    log, out = session_file(session, StateFile.FACTS), []
    for line in log.read_text().splitlines() if log.exists() else []:
        try:
            row = json.loads(line)
            out.append(build(KINDS[row.pop("kind")], row))
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return out


def mission(facts: list[Fact]) -> tuple[Opened, list[Fact]] | None:
    """The open mission and the facts since it was opened. It closes when the lead ends its turn with nothing missing."""
    for i in range(len(facts) - 1, -1, -1):
        fact = facts[i]
        if isinstance(fact, Closed):
            return None
        if isinstance(fact, Opened):
            return fact, facts[i + 1:]
    return None
