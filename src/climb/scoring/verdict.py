"""Compares the scores of two versions."""
from dataclasses import dataclass
from enum import Enum

from climb.scoring.average import mean
from climb.scoring.scores import Direction, Group, ItemClass, Scores, class_of, group_of


class Verdict(Enum):
    KEEP = "KEEP"
    NARROW = "NARROW"          # only one group gains
    NO_RESULT = "NO RESULT"    # within the noise
    REJECT = "REJECT"
    INVALID = "INVALID"        # the scores cannot be compared


@dataclass(frozen=True)
class Judgement:
    verdict: Verdict
    why: str


def judge(best: Scores, new: Scores, noise: float, direction: Direction) -> Judgement:
    """KEEP needs a gain above noise that is still there without the group that gained most."""
    if best.keys() != new.keys():
        return Judgement(Verdict.INVALID, f"it scored {len(new)} items and the best version {len(best)}, not the same ones")
    diff: dict[Group, list[float]] = {}
    for k in best:
        diff.setdefault(group_of(k), []).append(new[k] - best[k])
    gain = mean(x for v in diff.values() for x in v)
    text = f"change {direction * gain:+.4g}, noise {noise:.4g}"
    if gain <= noise:
        return Judgement(Verdict.REJECT if gain < -noise else Verdict.NO_RESULT, text)
    better, fell = (sum(s * sum(v) > 0 for v in diff.values()) for s in (1, -1))
    text += f", {better} groups better and {fell} worse of {len(diff)}"
    if len(diff) > 1:
        top = max(diff, key=lambda g: sum(diff[g]))
        rest = mean(x for g in diff if g != top for x in diff[g])
        if rest <= noise:
            return Judgement(Verdict.NARROW, f"{text}. Without {top} the change is {direction * rest:+.4g}, so it fits one group and not the class")
    return Judgement(Verdict.KEEP, text)


def worse(best: Scores, new: Scores, noise: float, direction: Direction) -> str:
    """Classes that lost more than the noise. An average can hide them."""
    c: dict[ItemClass, list[float]] = {}
    for k in best:
        if name := class_of(k):
            c.setdefault(name, []).append(new[k] - best[k])
    return ", ".join(f"{k} {direction * mean(v):+.3g}" for k, v in sorted(c.items()) if mean(v) < -noise)
