"""Works out the stage of a mission from the facts and the files. Nothing stores a stage."""
from dataclasses import dataclass

from mission.facts import Briefed, Checked, Ended, Fact, Fingerprint, Opened, Paused, Role, Skipped, Stage, Started, mission, read
from mission.files import changed, fingerprint, saved
from mission.handoff import handoff
from hook import AgentId
from mission.stage.result import last_check, result
from repository import GitFailed
from state import Session
from versions import Commit

RUNNING = float("inf")


@dataclass(frozen=True)
class Standing:
    stage: Stage
    goal: str = ""
    missing: str = ""             # the one fact that is still open
    later: tuple[Stage, ...] = () # what will be open after that
    notes: tuple[str, ...] = ()   # what the user must know about the result
    paused: str = ""              # the reason, empty when not paused
    key: str = ""                 # changes with every new fact


@dataclass(frozen=True)
class Step:
    """The stage that is open now."""
    stage: Stage
    missing: str = ""             # the fact that is still open, empty when nothing is


@dataclass(frozen=True)
class Evidence:
    """All that decides the stage."""
    session: Session
    facts: list[Fact]
    workers: dict[AgentId, float]     # the first report of each, later rounds of the same agent are fixes
    changed: bool                 # project files differ from the start, or nobody can tell
    files: Fingerprint
    skipped: dict[Stage, str]


def standing(session: Session) -> Standing:
    open_now = mission(read(session))
    if not open_now or not (workers := first_reports(open_now.facts, Role.WORKER)):
        return Standing(Stage.NONE)
    opened, facts = open_now.opened, open_now.facts
    now = saved(opened.root)
    e = Evidence(session, facts, workers, differs(session, opened, now),
                 fingerprint(session, opened.root, now), {f.stage: f.why for f in facts if isinstance(f, Skipped)})
    step = open_step(e)
    goals = [f.goal for f in facts if isinstance(f, Briefed)]
    goal = goals[0] + (f" (and {len(goals) - 1} more)" if len(goals) > 1 else "") if goals else ""
    last = facts[-1]
    return Standing(step.stage, goal, step.missing, later(e, step.stage), result(session, opened.root, facts, e.changed, e.files, now, e.skipped),
                    last.why if isinstance(last, Paused) else "", f"{opened.at} {len(facts)} {step.stage.value}")


def later(e: Evidence, now: Stage) -> tuple[Stage, ...]:
    """The stages after this one, so that the lead can finish them in the same turn."""
    order = (Stage.WORK, Stage.CHECK, Stage.REVIEW, Stage.CLOSE)
    if now not in order or len(e.workers) < 2:
        return ()
    return tuple(s for s in order[order.index(now) + 1:] if s not in e.skipped and (e.changed or s is Stage.CLOSE) and not (s is Stage.REVIEW and reviewed(e)))


def differs(session: Session, opened: Opened, now: Commit) -> bool:
    """True when project files changed since the start, or when nobody can tell."""
    try:
        return not (now and opened.start) or bool(changed(session, opened.root, opened.start, now))
    except GitFailed:
        return True


def first_reports(facts: list[Fact], role: Role) -> dict[AgentId, float]:
    """Each agent of this role that started, with the time of its first report, or RUNNING."""
    out = {f.agent: RUNNING for f in facts if isinstance(f, Started) and f.role is role}
    for f in reversed(facts):
        if isinstance(f, Ended) and f.role is role:
            out[f.agent] = f.at
    return out


def open_step(e: Evidence) -> Step:
    """The first stage whose fact is missing, and that fact. One worker needs a check only. Unchanged files need neither check nor review."""
    running = sum(t == RUNNING for t in e.workers.values())
    if running and Stage.WORK not in e.skipped:
        return Step(Stage.WORK, f"{running} worker(s) started and never reported.")
    check = last_check(e.facts, e.files)
    if e.changed and Stage.CHECK not in e.skipped and (not check or check.exit_code):
        if check:
            return Step(Stage.CHECK, f"`{check.command}` failed with exit {check.exit_code} on these files.")
        old = any(isinstance(f, Checked) for f in e.facts)
        return Step(Stage.CHECK, "Files changed after the last check." if old else "No check has passed on these files.")
    if len(e.workers) < 2:
        return Step(Stage.DONE)
    if e.changed and Stage.REVIEW not in e.skipped and not reviewed(e):
        return Step(Stage.REVIEW, "No reviewer has seen the finished work of all workers.")
    note, last = handoff(e.session), max(f.at for f in e.facts if isinstance(f, (Started, Ended)))
    if Stage.CLOSE not in e.skipped and (note.stat().st_mtime if note.is_file() else 0) < last:
        return Step(Stage.CLOSE, f"{note} is older than the last report.")
    return Step(Stage.DONE)


def reviewed(e: Evidence) -> bool:
    """True when a reviewer started after every worker had reported once, and has reported too."""
    finished = max((t for t in e.workers.values() if t != RUNNING), default=0)
    reports = first_reports(e.facts, Role.REVIEWER)
    return any(isinstance(f, Started) and f.role is Role.REVIEWER and f.at >= finished and reports[f.agent] != RUNNING for f in e.facts)
