"""What the user is told about a mission."""
import time
from pathlib import Path

from mission.facts import Mission, Noticed, Role, Stage, add, facts_in, own_files
from mission.handoff import Agreement
from mission.jobs import Job
from mission.reports import first_reports, running
from mission.stage import Standing
from notice import Label, Line, Notice, Status, Subject, render, unseen
from state import Session

MAX_JOBS = 5


def started(now: Mission, folder: Path) -> Notice:
    return Notice(Subject.MISSION, now.id, Status.STARTED, str(folder), now.title)


def aligned(now: Mission, agreed: Agreement) -> Notice:
    return Notice(Subject.MISSION, now.id, Status.ALIGNED, agreed.goal, now.title,
                  (Line(Label.DONE_WHEN, agreed.done_when), Line(Label.NOT, agreed.excluded), Line(Label.ASSUMED, agreed.assumed)))


def waiting(now: Mission, jobs: list[Job]) -> Notice:
    """Uses the facts only, because this is shown at every turn that ends while work runs."""
    stage = Stage.REVIEW if running(now.facts, Role.REVIEWER) and not running(now.facts, Role.WORKER) else Stage.WORK
    agents = len(first_reports(now.facts, *Role))
    back = f" · {agents - running(now.facts, *Role)} of {agents} agents back" if agents else ""
    more = f" · {len(jobs) - MAX_JOBS} more" if len(jobs) > MAX_JOBS else ""
    return Notice(Subject.MISSION, now.id, Status.RUNNING, stage.value + back, now.title,
                  (Line(Label.WAITS, " · ".join(j.description for j in jobs[:MAX_JOBS]) + more),), minutes(now))


def needs_user(now: Mission, at: Standing) -> Notice:
    return Notice(Subject.MISSION, now.id, Status.NEEDS_YOU, at.paused or at.missing, now.title, (Line(Label.NEXT, at.next),))


def done(now: Mission, at: Standing) -> Notice:
    return Notice(Subject.MISSION, now.id, Status.DONE, " ".join(at.notes), now.title,
                  tuple(Line(Label.SKIPPED, f"{s.stage.value}: {s.why}") for s in at.skipped), minutes(now))


def minutes(now: Mission) -> int:
    return round((time.time() - now.opened.at) / 60)


def tell(session: Session, notices: list[Notice], jobs: list[Job]) -> list[Notice]:
    """The notices that are new to the user. Those of a mission are kept in its file, for `mission status ID`."""
    new = unseen(session, notices)
    before = next((f for f in reversed(facts_in(own_files(session)[-1])) if isinstance(f, Noticed)), None) if jobs and own_files(session) else None
    for n in notices:  # A restarted job looks the same to the user, but has another log.
        if n.subject is Subject.MISSION and (n in new or n.status is Status.RUNNING and before and before.jobs != jobs):
            add(session, Noticed(status=n.status, text=render(n), jobs=jobs if n.status is Status.RUNNING else []))
    return new
