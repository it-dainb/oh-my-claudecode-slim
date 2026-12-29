"""Scores a version and decides whether it is better."""
from climb.scoring.average import average, mean
from climb.scoring.evaluate import score
from climb.scoring.scores import Direction, Scores
from climb.scoring.verdict import Judgement, Verdict, judge, worse

__all__ = ["Direction", "Judgement", "Scores", "Verdict", "average", "judge", "mean", "score", "worse"]
