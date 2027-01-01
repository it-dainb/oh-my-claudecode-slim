"""The rows about the mission and the climbs of this session. They read records only and work out no stage, so they are quick."""
import os, time
from enum import Enum

from climb.report import ClimbState, driven, notice
from hud.layout import Part, Tone, span
from hud.reading import Reading
from mission.facts import Noticed, Role, facts_in, load, own_files
from mission.reports import first_reports, running
from notice import Status, clean
from slim_folder import Unusable
from state import Session
from turn import TurnEnd, last_end

TITLE = 60
TONES = {Status.NEEDS_YOU: Tone.CARE, Status.DONE: Tone.GOOD}


class Turn(Enum):
    """Nothing was told yet about a turn that goes on."""
    WORKING = "WORKING"


def work(now: Reading) -> list[list[Part]]:
    end = last_end(now.session)
    over = end if end and now.prompt in ("", end.prompt) else None  # A resumed session has no message yet.
    return [row for row in (mission(now.session, over), *(climb(c, over) for c in climbs(now.session))) if row]


def mission(session: Session, over: TurnEnd | None) -> list[Part]:
    """The newest mission of the session. One that is done goes away with the next message of the user."""
    files = own_files(session)
    at = load(files[-1]) if files else None
    if not at or at.closed and not (over and at.id in over.news):
        return []
    told = next((f for f in reversed(facts_in(files[-1])) if isinstance(f, Noticed) and f.at >= at.opened.at), None) if over else None
    agents = len(first_reports(at.facts, *Role))
    back = f"{agents - running(at.facts, *Role)} of {agents} agents back" if agents else ""
    until = told.at if told and told.status is Status.DONE else time.time()
    return [Part(clean(at.title, TITLE), Tone.NAME), Part(at.id), state(told.status if told else None), Part(back), Part(span(until - at.opened.at))]


def climb(at: ClimbState, over: TurnEnd | None) -> list[Part]:
    told = notice(at, waiting=not over or over.waiting)
    if told.status is Status.DONE and not (over and at.name in over.news):
        return []
    return [Part(clean(f"climb {at.name}", TITLE), Tone.NAME), state(told.status), Part(clean(told.text, 2 * TITLE))]


def climbs(session: Session) -> list[ClimbState]:
    try:
        os.chdir(session.cwd)  # Climb looks in the current folder.
        return driven(session.id).climbs
    except (Unusable, OSError):  # The user was told at the start of the session, or the folder is gone.
        return []


def state(status: Status | None) -> Part:
    return Part(status.value, TONES.get(status, Tone.PLAIN)) if status else Part(Turn.WORKING.value)
