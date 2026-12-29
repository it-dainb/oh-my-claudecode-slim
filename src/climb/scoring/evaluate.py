"""Runs the evaluation command and reads its scores."""
import json, math, subprocess, sys

from shell import Command
from climb.scoring.scores import Direction, ItemId, Scores


def score(command: Command, direction: Direction) -> Scores:
    """Ends the program when the command fails or prints no usable scores."""
    r = subprocess.run(command, shell=True, capture_output=True, text=True, errors="replace")
    lines = [x for x in r.stdout.splitlines() if x.strip()]
    items: Scores = {}
    try:
        items = {ItemId(k): direction * float(v) for k, v in json.loads(lines[-1]).items()}
    except Exception:
        pass  # An empty result is refused below, together with the output.
    if r.returncode or not items or not all(map(math.isfinite, items.values())):
        sys.exit(f"The evaluation failed (exit {r.returncode}) or printed no usable scores. Nothing was recorded.\n{(r.stdout + r.stderr)[-1500:]}")
    return items
