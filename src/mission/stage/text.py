"""Says where a mission stands and what comes next, in one short message."""
from pathlib import Path

from mission.facts import Stage
from mission.stage.derive import Standing
from notice import clean


LATER = {
    Stage.CHECK: "the check",
    Stage.REVIEW: "one omc-slim:reviewer for the whole change",
    Stage.CLOSE: "results, decisions and next step in the handoff",
}


def text(now: Standing) -> str:
    if now.stage is Stage.NONE:
        return "No mission is open. It opens with /omc-slim:mission or the first worker. `mission list` shows earlier ones."
    paused = f"\nPaused: {clean(now.paused)}" if now.paused else ""
    if now.stage is Stage.DONE:
        return "Stage: done. Tell the user: " + " ".join(clean(x) for x in [*now.notes, *(f"Skipped {s.stage.value}: {s.why}." for s in now.skipped)]) + paused
    step = Path(__file__).with_name(now.stage.value + ".md").read_text().strip()
    after = f"\nThen, before you end your turn: {', then '.join(LATER[s] for s in now.later)}." if now.later else ""
    return f"Goal: {clean(now.goal, 100)}\nStage: {now.stage.value}. {clean(now.missing, 200)}\nNext: {step}{after}" + paused
