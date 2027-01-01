"""Refuses launches that cost extra."""
import sys
from typing import NoReturn

from hook import HookInput, SlimAgent
from mission.align import align, recorded
from mission.facts import Ended, Role, Skipped, Stage, Started, mission, read
from mission.handoff import MAX_HANDOFF, GoalLine, handoff
from mission.notices import tell
from mission.opening import alone, join, unusable
from notice import Answer, answer
from project import ConfigBroken, project
from slim_folder import Unusable

MAX_UNRECORDED = 3
NEEDED = (GoalLine.GOAL, GoalLine.DONE_WHEN)


def refuse(why: str) -> NoReturn:
    print(why, file=sys.stderr)
    sys.exit(2)


def launch(call: HookInput) -> None:
    """Refuse named agents, vague briefs, and new workers while the handoff is stale or too long or the goal is not agreed."""
    prompt = call.launch.prompt
    if call.launch.agent and call.launch.named:
        refuse("Launch it again without `name`. A named agent becomes a teammate that wakes you every time it goes idle.")
    if call.launch.agent is not SlimAgent.WORKER:
        return
    missing = [f"{x.value}:" for x in NEEDED if f"{x.value}:" not in prompt]
    if missing:
        refuse(f"The brief has no `{'` or `'.join(missing)}` line. A worker needs the result, its reason, and a command that proves it is done.")
    f = handoff(call.session)
    try:
        project(call.session.cwd)  # The finish gate will need it.
    except ConfigBroken as e:
        refuse(f"The check of a worker would not run, because the config is broken. Repair it or tell the user: {e}")
    saved = f.stat().st_mtime if f.is_file() else 0
    waiting = len({x.agent for x in read(call.session) if isinstance(x, Ended) and x.role is Role.WORKER and x.at > saved})
    if waiting >= MAX_UNRECORDED:
        refuse(f"{waiting} workers finished since {f} was last updated. Record their results, the decisions and the next step "
               "there, then launch again. Use the layout in the omc-slim:mission skill.")
    size = len(f.read_text(errors="replace")) if f.is_file() else 0
    if size > MAX_HANDOFF:
        refuse(f"{f} has {size} characters, and only the first {MAX_HANDOFF} are reloaded after compaction. "
               "Move finished history to decisions/ and shorten it, then launch again.")
    with alone(call.session):
        enter(call)


def enter(call: HookInput) -> None:
    """Put the worker into the mission. The first one needs a goal that the user can see."""
    try:
        notices = join(call.session, call.launch.prompt)
    except Unusable as e:
        return answer(Answer([], warning=unusable(call.session, e)))
    now, agreed, why = mission(call.session), recorded(call.session), ""
    if now and not agreed and not any(isinstance(x, Skipped) and x.stage is Stage.ALIGN or isinstance(x, Started) and x.role is Role.WORKER for x in now.facts):
        why = (f"The goal is not recorded. Write the lines `Goal:` and `Done when:` under `## Goal` of {handoff(call.session)}, with `Not:` and `Assumed:` where they apply, "
               "then launch again. Ask the user first when an open point would change the work. To leave this out, run `mission skip align \"why\"`.")
    elif now:
        notices += align(call.session, now, agreed)
    answer(Answer(tell(call.session, notices, []), refuse=why))
