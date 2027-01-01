"""Reads what the user and the lead agreed on."""
import re
from dataclasses import dataclass
from enum import Enum

from mission.handoff.sections import Section, section


class GoalLine(Enum):
    GOAL = "Goal"
    DONE_WHEN = "Done when"
    NOT = "Not"
    ASSUMED = "Assumed"


LABEL = re.compile(rf"[\s>*_-]*({'|'.join(x.value for x in GoalLine)})[*_]*:[*_]*\s*(.*)")

GOAL_OF_BRIEF = re.compile(rf"{GoalLine.GOAL.value}:\s*(.+)")


@dataclass(frozen=True)
class Agreement:
    goal: str
    done_when: str
    excluded: str       # what stays out on purpose
    assumed: str        # what the lead guessed


def agreement(text: str, whole: bool = False) -> Agreement | None:
    """The labelled lines under `## Goal`, or with WHOLE anywhere in the text. None without a goal and a pass condition."""
    found: dict[GoalLine, str] = {}
    now: GoalLine | None = None
    for line in text.splitlines() if whole else section(text, Section.GOAL):
        if label := LABEL.match(line):
            now = GoalLine(label[1])
            found[now] = label[2].strip()
        elif not line[:1].isspace() or not line.strip():
            now = None
        elif now:   # an indented line goes on with the one above
            found[now] = f"{found[now]} {line.strip()}".strip()
    if not (found.get(GoalLine.GOAL) and found.get(GoalLine.DONE_WHEN)):
        return None
    return Agreement(found[GoalLine.GOAL], found[GoalLine.DONE_WHEN], found.get(GoalLine.NOT, ""), found.get(GoalLine.ASSUMED, ""))
