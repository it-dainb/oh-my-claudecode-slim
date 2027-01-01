"""Shows missions of the project, also those of other sessions."""
import sys
from pathlib import Path

from mission.facts import Mission, MissionId, Noticed, facts_in, load, stored
from mission.jobs import last_line
from notice import Status, clean
from state import Session


def listed(session: Session) -> str:
    """One line per mission, the newest first."""
    found = [(now, last_notice(f)) for f in reversed(stored(session)) if (now := load(f))]
    return "\n".join(f"{now.id:<16}{(last.status if last else Status.STARTED).value:<11}{clean(now.title, 60)}" for now, last in found) or "This project has no missions."


def shown(session: Session, name: MissionId) -> str:
    """What the user saw last of this mission, and the newest log line of each job it waits for."""
    file = next((f for f in stored(session) if f.stem == name), None)
    if not file:
        sys.exit(f"This project has no mission {clean(name, 40)}. `mission list` shows all.")
    last = last_notice(file)
    return "\n".join([last.text, *job_lines(last)]) if last else f"Nothing was shown about {name} yet."


def current(now: Mission, files: list[Path]) -> list[str]:
    """The log lines of the jobs that an open mission waits for."""
    last = next((last_notice(f) for f in files if f.stem == now.id), None)
    return job_lines(last) if last else []


def last_notice(file: Path) -> Noticed | None:
    return next((f for f in reversed(facts_in(file)) if isinstance(f, Noticed)), None)


def job_lines(last: Noticed) -> list[str]:
    return [f"LOG       {clean(j.description, 80)}: {last_line(j) or 'cannot be read'}" for j in last.jobs if j.log]
