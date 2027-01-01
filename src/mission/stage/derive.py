"""Works out the stage of a mission from the facts and the files. Nothing stores a stage."""
from dataclasses import dataclass
from pathlib import Path

from hook import AgentId
from mission.facts import Aligned, Briefed, Checked, Ended, Fact, Fingerprint, Mission, Paused, Role, Skipped, Stage, Started, mission, shared
from mission.files import Change, change, fingerprint, saved
from mission.handoff import handoff, next_step
from mission.reports import RUNNING, first_reports
from mission.stage.result import last_check, result
from state import Session


@dataclass(frozen=True)
class Standing:
    stage: Stage
    goal: str = ""
    missing: str = ""             # the one fact that is still open
    user_turn: bool = False       # what is missing may be an answer of the user, so the lead is not sent back
    later: tuple[Stage, ...] = () # what will be open after that
    notes: tuple[str, ...] = ()   # what the user must know about the result
    skipped: tuple[Skipped, ...] = ()
    paused: str = ""              # the reason, empty when not paused
    next: str = ""                # the next step in the handoff
    key: str = ""                 # changes with every new fact


@dataclass(frozen=True)
class Step:
    """The stage that is open now."""
    stage: Stage
    missing: str = ""             # the fact that is still open, empty when nothing is
    user_turn: bool = False


@dataclass(frozen=True)
class Evidence:
    """All that decides the stage."""
    facts: list[Fact]
    workers: dict[AgentId, float] # the first report of each
    change: Change
    check: Checked | None         # the newest one that saw exactly these files
    skipped: dict[Stage, Skipped]
    settled: bool                 # a goal was recorded
    note: Path                    # the handoff
    written: float                # when, or 0 without one
    next: str                     # its next step, empty when it was not written during the mission

    @property
    def touched(self) -> bool:
        """Work that nobody can rule out counts as a change, but questions before a goal do not."""
        return self.change is Change.YES or self.change is Change.UNKNOWN and (bool(self.workers) or self.settled)


def standing(session: Session) -> Standing:
    now = mission(session)
    return stand(session, now) if now else Standing(Stage.NONE)


def stand(session: Session, now: Mission) -> Standing:
    opened, facts = now.opened, now.facts
    files = saved(opened.root)
    seen = fingerprint(session, opened.root, files)
    note = handoff(session)
    written = note.stat().st_mtime if note.is_file() else 0
    e = Evidence(facts, first_reports(facts, Role.WORKER), change(session, opened, files), last_check(facts, seen, bool(opened.root)),
                 {f.stage: f for f in facts if isinstance(f, Skipped)}, now.settled, note, written,
                 next_step(note.read_text(errors="replace")) if written > opened.at and not shared(session, opened.at) else "")
    step = open_step(e)
    goals = [f.goal for f in facts if isinstance(f, Briefed)]
    goal = goals[0] + (f" (and {len(goals) - 1} more)" if len(goals) > 1 else "") if goals else now.goal
    last = next((f for f in reversed(facts) if not isinstance(f, Aligned)), opened)  # A hook may add the goal after a pause.
    return Standing(step.stage, goal, step.missing, step.user_turn, later(e, step.stage), result(session, opened.root, facts, e.change, e.check, files),
                    tuple(e.skipped.values()), last.why if isinstance(last, Paused) else "", e.next, f"{opened.at} {sum(not isinstance(f, Aligned) for f in facts)} {step.stage.value}")


def later(e: Evidence, now: Stage) -> tuple[Stage, ...]:
    """The stages after this one, so that the lead can finish them in the same turn."""
    order = (Stage.WORK, Stage.CHECK, Stage.REVIEW, Stage.CLOSE)
    if now not in order or len(e.workers) < 2:
        return ()
    return tuple(s for s in order[order.index(now) + 1:] if s not in e.skipped and (e.touched or s is Stage.CLOSE) and not (s is Stage.REVIEW and reviewed(e)))


def open_step(e: Evidence) -> Step:
    """The first stage whose fact is missing, and that fact. Only two or more workers need a review. Unchanged files need neither check nor review."""
    running = sum(t == RUNNING for t in e.workers.values())
    if running and Stage.WORK not in e.skipped:
        return Step(Stage.WORK, f"{running} worker(s) started and never reported.")
    if Stage.CHECK not in e.skipped and e.check and e.check.exit_code:
        return Step(Stage.CHECK, f"`{e.check.command}` failed with exit {e.check.exit_code} on these files.")
    if Stage.CHECK not in e.skipped and e.touched and not e.check:
        old = any(isinstance(f, Checked) for f in e.facts)
        return Step(Stage.CHECK, "Files changed after the last check." if old else "No check has passed on these files.")
    if len(e.workers) > 1:
        if e.touched and Stage.REVIEW not in e.skipped and not reviewed(e):
            return Step(Stage.REVIEW, "No reviewer has seen the finished work of all workers.")
        if Stage.CLOSE not in e.skipped and e.written < max(f.at for f in e.facts if isinstance(f, (Started, Ended))):
            return Step(Stage.CLOSE, f"{e.note.name} is older than the last report.")
    if not e.check and Stage.CHECK not in e.skipped:
        if not e.settled and not e.workers:
            return Step(Stage.ALIGN, "The goal is not agreed yet. The last message has the question or the options.", user_turn=True)
        return Step(Stage.CHECK, "No project file was changed and no check was recorded, so only you can judge the last message.", user_turn=True)
    if Stage.CLOSE not in e.skipped and e.next:
        return Step(Stage.CLOSE, f"{e.note.name} still has an open next step: {e.next}")
    return Step(Stage.DONE)


def reviewed(e: Evidence) -> bool:
    """True when a reviewer started after every worker had reported once, and has reported too."""
    finished = max((t for t in e.workers.values() if t != RUNNING), default=0)
    reports = first_reports(e.facts, Role.REVIEWER)
    return any(isinstance(f, Started) and f.role is Role.REVIEWER and f.at >= finished and reports[f.agent] != RUNNING for f in e.facts)
