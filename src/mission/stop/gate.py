"""Decides whether the lead may end its turn, and tells the user where the work stands."""
from hook import HookInput
from mission.align import align, written
from mission.facts import Closed, Mission, Stage, add, mission
from mission.handoff import agreement
from mission.jobs import Job, job
from mission.notices import done, needs_user, tell, waiting
from mission.stage import standing, text
from mission.stop.block import Block
from mission.stop.climbs import look
from notice import Answer, Notice, answer
from state import Session, StateFile, session_file
from turn import TurnEnd, ended_turn


def hold(call: HookInput) -> None:
    """Send the lead back once per new state of a climb, then of the mission. The same state never blocks twice, so this cannot loop."""
    now, jobs = mission(call.session), [job(w, call.session.cwd) for w in call.waiting]
    notices = align(call.session, now, written(call.session, now) or agreement(call.last_message, whole=True)) if now else []
    climbs = look(call.session, bool(jobs))
    if jobs:
        return end(call, [*notices, *climbs.notices, *([waiting(now, jobs)] if now else [])], jobs)
    if climbs.block and new(call.session, StateFile.STOPPED_CLIMB, climbs.block):
        return answer(Answer(tell(call.session, notices, []), send_back=climbs.block.reason))
    if now:
        where = standing(call.session)
        block = Block(where.key, text(where))
        if where.missing and not where.paused and not where.user_turn and new(call.session, StateFile.STOPPED_MISSION, block):
            return answer(Answer(tell(call.session, notices, []), send_back=block.reason))
        last = needs_user(now, where) if where.stage is not Stage.DONE or where.paused else done(now, where)
        end(call, [*notices, *climbs.notices, last], [])
        if where.stage is Stage.DONE and not where.paused:
            add(call.session, Closed())
        return
    end(call, climbs.notices, [])


def end(call: HookInput, notices: list[Notice], jobs: list[Job]) -> None:
    told = tell(call.session, notices, jobs)
    ended_turn(call.session, TurnEnd(call.prompt, bool(jobs), [n.name for n in told]))
    answer(Answer(told))


def new(session: Session, kind: StateFile, block: Block) -> bool:
    """False when the lead was already sent back for this state."""
    last = session_file(session, kind)
    if last.exists() and last.read_text() == block.state:
        return False
    last.write_text(block.state)
    return True
