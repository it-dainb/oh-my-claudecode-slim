"""The agents and jobs that a mission waits for."""
import os, shlex, subprocess
from dataclasses import dataclass
from pathlib import Path

from hook import Waiting
from notice import clean


@dataclass(frozen=True)
class Job:
    description: str
    log: str = ""       # empty when unknown
    host: str = ""      # where the log is, empty for this machine
    folder: str = ""    # where a relative path of the log begins


def job(task: Waiting, folder: Path) -> Job:
    """The log is known only for a job that `jobwait` watches, because its command names the file."""
    description = clean(task.description, 80) or task.kind
    try:
        words = shlex.split(task.command)
    except ValueError:
        return Job(description)
    at = next((i for i, w in enumerate(words) if os.path.basename(w) == "jobwait"), None)
    if at is None:
        return Job(description)
    rest = words[at + 1:]
    given = dict(zip(rest[::2], rest[1::2]))
    return Job(description, given.get("--log", ""), given.get("--host", ""), str(folder))


def last_line(j: Job) -> str:
    """The newest line of the log that holds text. Empty when it cannot be read within seconds."""
    if not j.log or j.host.startswith("-"):
        return ""
    path = "~/" + shlex.quote(j.log[2:]) if j.log.startswith("~/") else shlex.quote(j.log)
    read = f"tail -c 4000 -- {path}"
    cmd = ["ssh", "-n", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "ClearAllForwardings=yes", j.host, read] if j.host else ["bash", "-c", read]
    try:
        r = subprocess.run(cmd, cwd=j.folder or None, capture_output=True, text=True, errors="replace", timeout=10)
    except (subprocess.TimeoutExpired, OSError):
        return ""
    # Text mode also ends a line at a carriage return, so a progress bar gives its last state.
    return next((clean(x, 200) for x in reversed(r.stdout.split("\n")) if x.strip()), "")
