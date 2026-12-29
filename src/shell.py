"""Runs the command line of a user or an agent."""
import subprocess
from pathlib import Path
from typing import NewType

Command = NewType("Command", str)  # empty when there is none


def run(command: Command, cwd: Path, quiet: bool = False, timeout: float | None = None) -> subprocess.CompletedProcess[str]:
    """A failure on the left of a pipe counts, so `tests | tail` cannot hide one."""
    return subprocess.run(["bash", "-o", "pipefail", "-c", command], cwd=cwd, capture_output=quiet, text=True, errors="replace", timeout=timeout)
