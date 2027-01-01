"""Where one climb stands, as data for the stop hook and the notices."""
from dataclasses import dataclass

from climb.ledger import ClimbName, Confirm, Ledger, Lesson, Pause, Row, Try, paused, standing
from climb.report.status import Progress, quietly
from climb.scoring import mean
from notice import Label, Line, Notice, Status, Subject


@dataclass(frozen=True)
class ClimbState:
    name: ClimbName
    progress: Progress
    steps: int          # grows with every try, so a hook can tell a new state
    tries: int
    kept: int
    best: str           # the scores are formatted, because they are only shown
    target: str
    held: str           # the newest held-out score of the best version, empty without one
    paused: str         # the reason, empty when not paused


def steps(rows: list[Row]) -> list[Row]:
    return [r for r in rows if not isinstance(r, (Lesson, Pause))]


def state(name: ClimbName, stored: Ledger) -> ClimbState:
    goal, rows = stored.goal, stored.rows
    best, tries = standing(rows).best, [r for r in rows if isinstance(r, Try)]
    held = [r.held for r in rows if isinstance(r, Confirm) and r.of == best.n]
    return ClimbState(name, quietly(name, goal, rows), len(steps(rows)), len(tries), sum(r.kept for r in tries), f"{goal.direction * mean(best.items.values()):.4g}",
                      f"{goal.target:g}", f"{goal.direction * held[-1]:.4g}" if held else "", paused(rows))


def notice(at: ClimbState, waiting: bool) -> Notice:
    """WAITING means that something in the background will wake the session."""
    score = f"best {at.best} · target {at.target} · try {at.tries}, {at.kept} kept"
    if at.progress is Progress.DONE:
        reached = f"held-out {at.held}" if at.held else f"best {at.best} on the tuning data only"
        return Notice(Subject.CLIMB, at.name, Status.DONE, f"{reached} · target {at.target} · {at.tries} tries")
    if at.paused:
        return Notice(Subject.CLIMB, at.name, Status.NEEDS_YOU, at.paused, lines=(Line(Label.NEXT, score),))
    if at.progress is Progress.FLAT:
        return Notice(Subject.CLIMB, at.name, Status.NEEDS_YOU, f"flat · {score}", lines=(Line(Label.NEXT, "choose another level of idea, another target, or stop"),))
    if waiting:
        return Notice(Subject.CLIMB, at.name, Status.RUNNING, score)
    return Notice(Subject.CLIMB, at.name, Status.NEEDS_YOU, f"stopped before the target · {score}")
