"""Averages scores."""
import statistics
from collections.abc import Iterable

from climb.scoring.scores import Scores


def mean(values: Iterable[float]) -> float:
    return statistics.fmean(values)


def average(runs: list[Scores]) -> Scores:
    """The mean of each item over several runs."""
    return {k: mean(r[k] for r in runs) for k in runs[0]}
