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


def git_folder(cwd: Path) -> Path | None:
    """The git folder that all worktrees of a repository share. None outside git."""
    common = git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(common).resolve() if common else None


def main_repository(cwd: Path) -> Path | None:
    """The folder of the repository that CWD belongs to, also from a worktree. None outside git."""
    common = git_folder(cwd)
    if not common:
        return None
    # The git folder of a submodule lies inside the outer repository and names the folder of the submodule.
    own = "" if common.name == ".git" else git(cwd, f"--git-dir={common}", "config", "core.worktree")
    return (common / own).resolve() if own else common.parent
