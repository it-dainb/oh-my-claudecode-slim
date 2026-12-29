"""Refuses launches that cost extra."""
import sys
from typing import NoReturn

from hook import HookInput, SlimAgent
from mission.facts import Ended, Role, read
from mission.handoff import MAX_HANDOFF, handoff
from mission.launch.opening import join
from project import ConfigBroken, project

MAX_UNRECORDED = 3


def refuse(why: str) -> NoReturn:
    print(why, file=sys.stderr)
    sys.exit(2)


def launch(call: HookInput) -> None:
    """Refuse named agents, vague briefs, and new workers while the handoff is stale or too long."""
    prompt = call.launch.prompt
    if call.launch.agent and call.launch.named:
        refuse("Launch it again without `name`. A named agent becomes a teammate that wakes you every time it goes idle.")
    if call.launch.agent is not SlimAgent.WORKER:
        return
    missing = [h for h in ("Goal:", "Done when:") if h not in prompt]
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
    join(call.session, prompt)
