"""Opens a mission when the user types its command, when the lead loads its skill, or with the first brief."""
import fcntl
from collections.abc import Iterator
from contextlib import contextmanager

from hook import PREFIX, ClaudeEvent, HookInput
from mission.facts import Briefed, Checked, Mission, Opened, Role, Skipped, Stage, Started, add, create, mission
from mission.files import Change, change, saved, top
from mission.handoff import GOAL_OF_BRIEF
from mission.notices import started, tell
from mission.reports import running
from notice import Answer, Notice, answer, clean
from slim_folder import Unusable, place
from state import Session, StateFile, session_file

SKILL = PREFIX + "mission"
MAX_TITLE = 60


@contextmanager
def alone(session: Session) -> Iterator[None]:
    """Workers launched in one message arrive together, and must open one mission."""
    with session_file(session, StateFile.OPENING).open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def open_by_skill(call: HookInput) -> None:
    """A goal that the user types is a new mission, unless agents of the open one still run."""
    if call.agent_id or call.skill.name != SKILL:
        return
    title = clean(next((x for x in call.skill.arguments.splitlines() if x.strip()), ""), MAX_TITLE)
    with alone(call.session):
        now = mission(call.session)
        if now:
            if call.event is not ClaudeEvent.COMMAND or not title:
                return
            if at_work := 0 if any(isinstance(f, Skipped) and f.stage is Stage.WORK for f in now.facts) else running(now.facts, *Role):
                return answer(Answer([], warning=f"This belongs to the open mission {now.id}, because {at_work} of its agents have not reported. For a mission of its own, "
                                     "type it again when they have, or after `mission skip work \"why\"` if they were stopped."))
        try:
            answer(Answer(tell(call.session, begin(call.session, title), [])))
        except Unusable as e:
            answer(Answer([], warning=unusable(call.session, e)))


def begin(session: Session, title: str) -> list[Notice]:
    """Raises Unusable when no mission can be kept."""
    root = top(session.cwd)
    create(session, Opened(root=root, start=saved(root), title=title))
    now = mission(session)
    return [started(now, place(session))] if now else []


def join(session: Session, brief: str) -> list[Notice]:
    """Add a brief to the open mission, or open one. Raises Unusable."""
    root, now, notices = top(session.cwd), mission(session), []
    goal = GOAL_OF_BRIEF.search(brief)
    title = clean(goal[1], MAX_TITLE) if goal else ""
    if not now:
        notices = begin(session, title)
    elif now.opened.root != root and untouched(session, now):  # The work is elsewhere, so that is where it begins.
        add(session, Opened(root=root, start=saved(root), title=now.opened.title))
    add(session, Briefed(goal=goal[1][:150] if goal else "", root=root))
    return notices


def untouched(session: Session, now: Mission) -> bool:
    return not any(isinstance(f, (Started, Checked)) for f in now.facts) and (not now.opened.root or change(session, now.opened, saved(now.opened.root)) is Change.NO)


def unusable(session: Session, why: Unusable) -> str:
    """Said once per session. Work goes on without a mission."""
    said = session_file(session, StateFile.WARNED)
    if said.exists():
        return ""
    said.write_text(str(why))
    return f"omc-slim keeps no mission for this session. {clean(str(why))}"
