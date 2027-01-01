"""Runs git with settings that no user config can change."""
import subprocess
from pathlib import Path
from typing import NewType

Root = NewType("Root", str)          # the top folder of a working tree, empty without git
RepoFile = NewType("RepoFile", str)  # a path relative to the root


class GitFailed(Exception):
    """Git gave no answer, which must not be read as an empty one."""


def git(cwd: str | Path, *args: str, must: bool = False) -> str:
    """The output. Paths are taken literally, never as patterns. When git fails, the text is empty, or MUST raises GitFailed."""
    cmd = ["git", "--literal-pathspecs", "-C", str(cwd), "-c", "color.ui=false", "-c", "core.fsmonitor=false", "-c", "core.quotePath=false", *args]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="surrogateescape")
    if r.returncode and must:
        raise GitFailed(f"git {args[0]} failed: {r.stderr[-300:]}")
    return r.stdout.rstrip("\n") if r.returncode == 0 else ""


def main_repository(cwd: Path) -> Path | None:
    """The folder of the repository that CWD belongs to, also from a worktree. None outside git."""
    common = git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(common).resolve().parent if common else None
