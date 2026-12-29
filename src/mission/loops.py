"""Asks climb about improvement loops. Climb runs in its own process, so that a broken ledger cannot stop a hook."""
import subprocess, sys
from dataclasses import dataclass
from pathlib import Path

from state import Session

CLIMB = Path(__file__).resolve().parents[2] / "bin/climb"


@dataclass(frozen=True)
class Answer:
    text: str
    problem: str = ""   # what broke, while the text may still hold a part of the answer


def unfinished(session: Session) -> Answer:
    """One line per loop that this session must go on with. The line starts with the name of the loop."""
    return ask(session.cwd, "hold", session.id)


def brief(cwd: Path) -> Answer:
    return ask(cwd, "brief")


def ask(cwd: Path, *args: str) -> Answer:
    try:
        r = subprocess.run([sys.executable, "-I", str(CLIMB), *args], cwd=cwd, capture_output=True, text=True, timeout=5)
    except (subprocess.TimeoutExpired, OSError) as e:
        return Answer("", str(e))
    return Answer(r.stdout, (r.stderr[-300:] or f"exit {r.returncode}") if r.returncode else "")
