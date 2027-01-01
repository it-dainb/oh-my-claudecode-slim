"""Runs one step on a climb and reports where it stands."""
import sys
from pathlib import Path

from climb.command.request import Request, Step
from climb.ledger import Goal, Lesson, Pause, Row, load
from climb.locks import digest
from climb.loop import Climb, attempt, confirm, relock, start
from climb.report import Progress, history, report
from shell import Command


def run(ask: Request, folder: Path) -> Progress:
    rows: list[Row] = []
    if ask.step is Step.START:
        goal = Goal(ask.eval or Command(""), ask.confirm or Command(""), ask.direction, ask.target or 0.0, ask.flat)
    else:
        stored = load(folder)
        goal, rows = stored.goal, stored.rows
    if ask.step in (Step.START, Step.RELOCK):
        goal.eval = ask.eval or goal.eval
        goal.confirm = goal.confirm if ask.confirm is None else ask.confirm
        goal.lock = digest(sorted({*ask.lock, *goal.lock}))
        if goal.confirm == goal.eval:
            print("--confirm must use data that --eval does not", file=sys.stderr)
            sys.exit(2)
    if ask.step in (Step.TRY, Step.CONFIRM):
        refuse_changed_locks(goal)
    c = Climb(folder, goal, rows)
    match ask.step:
        case Step.LOG:
            history(rows, c.direction)
            return Progress.DONE
        case Step.LEARN:
            c.write(Lesson(note=ask.note))
            return Progress.DONE
        case Step.PAUSE:
            c.write(Pause(note=ask.note))
            return Progress.DONE
        case Step.START:
            start(c)
        case Step.RELOCK:
            relock(c, ask.note)
        case Step.TRY:
            attempt(c, ask.note)
        case Step.CONFIRM:
            confirm(c)
        case Step.STATUS | Step.BRIEF | Step.HOLD:
            pass  # Nothing changes. The report below is the answer to STATUS.
    progress = report(c.name, goal, c.rows, ask.step is not Step.START, c.unscored())
    return progress if ask.step is Step.STATUS or progress is Progress.FLAT else Progress.DONE


def refuse_changed_locks(goal: Goal) -> None:
    changed = [k for k, v in digest(goal.lock).items() if v != goal.lock[k]]
    if changed:
        sys.exit(f"REFUSED. Locked files changed: {', '.join(changed)}. Undo that, or run `climb relock` with the reason, "
                 "which starts a new baseline. Tell the user about it.")
