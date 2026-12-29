"""Decides whether the lead may end its turn."""
import json

from hook import HookInput
from mission.facts import Closed, Stage, add
from mission.stage import standing, text
from mission.stop.block import Block
from mission.stop.climbs import open_climbs
from state import Session, StateFile, session_file


def hold(call: HookInput) -> None:
    """Send the lead back once per new state of a climb, then of the mission. The same state never blocks twice, so this cannot loop."""
    if call.waiting:
        return
    for find, seen in ((open_climbs, StateFile.STOPPED_CLIMB), (open_mission, StateFile.STOPPED_MISSION)):
        block, last = find(call.session), session_file(call.session, seen)
        if block and not (last.exists() and last.read_text() == block.state):
            last.write_text(block.state)
            print(json.dumps({"decision": "block", "reason": block.reason}))
            return


def open_mission(session: Session) -> Block | None:
    """What is missing in the mission. A finished one is closed here and summed up for the user."""
    now = standing(session)
    if now.stage is Stage.DONE:  # The user reads this directly, so it does not depend on what the model reports.
        add(session, Closed())
        print(json.dumps({"systemMessage": f"omc-slim: {' '.join(now.notes)}"}))
    return Block(now.key, text(now)) if now.missing and not now.paused else None
