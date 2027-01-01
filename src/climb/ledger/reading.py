"""Answers questions about the rows of a ledger."""
from dataclasses import dataclass

from climb.ledger.rows import Base, Lesson, Pause, Row, Scored, Try


@dataclass(frozen=True)
class Standing:
    """What the next try is compared with."""
    base: Base        # the newest baseline
    best: Scored      # the best version since then


def standing(rows: list[Row]) -> Standing:
    start, base = max(((i, r) for i, r in enumerate(rows) if isinstance(r, Base)), key=lambda x: x[0])
    kept = [r for r in rows[start:] if isinstance(r, Try) and r.kept]
    return Standing(base, kept[-1] if kept else base)


def failures(rows: list[Row], size: int) -> list[str]:
    """One line per idea that was scored and not kept."""
    return [f"  - {r.judgement.verdict.value} {r.note[:size]}" for r in rows if isinstance(r, Try) and not r.kept and not r.void]


def paused(rows: list[Row]) -> str:
    """The reason of a pause that no later step has ended, or an empty text."""
    last = [r for r in rows if not isinstance(r, Lesson)][-1]
    return last.note if isinstance(last, Pause) else ""


def lessons(rows: list[Row], size: int = 400) -> list[str]:
    return [f"  - {r.note[:size]}" for r in rows if isinstance(r, Lesson)]
