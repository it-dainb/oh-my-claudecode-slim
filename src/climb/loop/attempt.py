"""One try: score a change and keep or reject it."""
from climb.changes import CHANGED, some
from climb.ledger import Try, standing
from climb.loop.climb import Climb
from climb.scoring import Judgement, Verdict, average, judge, worse


def attempt(c: Climb, note: str) -> None:
    now, measured = standing(c.rows), c.measure(1)
    base, best, commit, runs = now.base, now.best, measured.commit, measured.runs
    found = judge(best.items, runs[0], base.noise, c.direction)
    if found.verdict is Verdict.KEEP and base.noise:  # A lucky run must not become the new best.
        again = c.score()
        if again.keys() == runs[0].keys():
            runs.append(again)
        found = judge(best.items, average(runs), base.noise, c.direction)
    files = c.changed(commit, after=True)
    if files:
        found = Judgement(Verdict.INVALID, CHANGED.format(some(files)))
    items = average(runs)
    row = c.write(Try(judgement=found, note=note, items=items, commit=commit, void=bool(files)))
    print(f"{found.verdict.value} #{row.n}: {found.why}.")
    lost = worse(best.items, items, base.noise, c.direction) if found.verdict is not Verdict.INVALID else ""
    if lost:
        print(f"Classes that got worse: {lost}. Fix that or name it in the report.")
    if found.verdict is Verdict.NARROW:
        print("If it solves a whole class, try it together with the other fixes of that class. Do not regroup the items to make it pass.")
    if found.verdict is not Verdict.KEEP and not files:
        print(f"Take your change back. `git diff {best.commit[:12]} {commit[:12]}` shows it. If you know why it failed, keep that with `climb learn {c.name} \"cause\"`.")
