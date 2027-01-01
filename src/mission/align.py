"""Records the goal that the user and the lead agreed on, and shows it."""
from mission.facts import Aligned, Mission, add, shared
from mission.handoff import Agreement, agreement, handoff
from mission.notices import aligned
from notice import Notice
from state import Session


def align(session: Session, now: Mission, agreed: Agreement | None) -> list[Notice]:
    """One notice when the agreement is new or has changed, so that the user also sees a goal that was moved later."""
    last = next((f for f in reversed(now.facts) if isinstance(f, Aligned)), None)
    if not agreed or last and Agreement(last.goal, last.done_when, last.excluded, last.assumed) == agreed:
        return []
    add(session, Aligned(goal=agreed.goal, done_when=agreed.done_when, excluded=agreed.excluded, assumed=agreed.assumed))
    return [aligned(now, agreed)]


def recorded(session: Session) -> Agreement | None:
    """The agreement in the handoff, which may be older than the mission."""
    file = handoff(session)
    return agreement(file.read_text(errors="replace")) if file.is_file() else None


def written(session: Session, now: Mission) -> Agreement | None:
    """The same, but only when this mission must have written it."""
    file, opened = handoff(session), now.opened.at
    return recorded(session) if file.is_file() and file.stat().st_mtime >= opened and not shared(session, opened) else None

