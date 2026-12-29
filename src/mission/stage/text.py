"""Says where a mission stands and what comes next, in one short message."""
from pathlib import Path

from mission.facts import Stage
from mission.stage.derive import Standing


LATER = {
    Stage.CHECK: "the check",
    Stage.REVIEW: "one omc-slim:reviewer for the whole change",
    Stage.CLOSE: "results, decisions and next step in the handoff",
}


def text(now: Standing) -> str:
    if now.stage is Stage.NONE:
        return "No mission is open. It opens by itself when the first worker starts."
    if now.stage is Stage.DONE:
        return "Stage: done. Tell the user: " + " ".join(now.notes)
    step = Path(__file__).with_name(now.stage.value + ".md").read_text().strip()
    after = f"\nThen, before you end your turn: {', then '.join(LATER[s] for s in now.later)}." if now.later else ""
    return f"Goal: {now.goal[:100]}\nStage: {now.stage.value}. {now.missing[:160]}\nNext: {step}{after}" + (f"\nPaused: {now.paused}" if now.paused else "")
