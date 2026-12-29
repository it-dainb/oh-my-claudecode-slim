"""Scores the best version on data that the climb did not see."""
import sys

from climb.changes import CHANGED, some
from climb.ledger import Confirm, standing
from climb.loop.climb import Climb
from climb.scoring import mean
from versions import save


def confirm(c: Climb) -> None:
    if not c.goal.confirm:
        sys.exit("This climb has no held-out set, so nothing shows how it does on new data.")
    best, files = standing(c.rows).best, c.unscored()
    if files:
        sys.exit(f"REFUSED. These files differ from the best version #{best.n}: {some(files)}. Run `climb try`, or take the change back. For files that a run writes, add them to .gitignore and run `climb relock`.")
    before = save()
    held = mean(c.score_unseen().values())
    files = c.changed(before, after=True)
    if files:
        sys.exit(CHANGED.format(some(files)))
    c.write(Confirm(note=f"held-out for #{best.n}", of=best.n, held=held))
