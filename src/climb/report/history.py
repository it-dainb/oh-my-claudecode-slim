"""Prints every row of a ledger."""
from climb.ledger import NAMES, Base, Cause, Confirm, Row, Scored, Try
from climb.scoring import Direction, Verdict, mean


def history(rows: list[Row], direction: Direction) -> None:
    for r in rows:
        s = ""
        if isinstance(r, Confirm):
            s = f"{direction * r.held:.4g} "
        elif isinstance(r, Scored):
            verdict = r.judgement.verdict if isinstance(r, Try) else Verdict.KEEP
            s = f"{verdict.value} {direction * mean(r.items.values()):.4g} "
        print(f"#{r.n} {r.at} {NAMES[type(r)]} {s}{'relock: ' if isinstance(r, Base) and r.cause is Cause.RELOCK else ''}{r.note}")
