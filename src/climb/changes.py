"""Compares the working tree with a saved version."""
import os
from collections.abc import Iterable, Sequence

from repository import RepoFile
from slim_folder import NAME
from versions import Commit, git, save

EVERYTHING = RepoFile(".")
CHANGED = ("These files are new or changed since the evaluation began, so the score does not count: {}. If the evaluation writes them, "
           "add them to .gitignore, and run `git rm --cached` on those that git tracks. If the best version was scored with them, run `climb relock` too. Lock only what it reads. Then run this again and edit nothing meanwhile")


def differ(a: Commit, b: Commit) -> list[RepoFile]:
    return [RepoFile(f) for f in git("diff", "--name-only", "--no-renames", "-z", a, b, must=True).split("\0") if f]


def moved(commit: Commit, after: bool = False) -> list[RepoFile]:
    """Files that are new, changed or no longer saved since a version. A file that was scored counts even when git ignores it now."""
    now = save(after)
    if not now:
        return [EVERYTHING]
    return [f for f in differ(commit, now) if os.path.basename(f) != ".gitignore"]


def unseen(locked: Iterable[RepoFile]) -> list[RepoFile]:
    """Ignored files and folders that no lock covers. Python caches and the records of omc-slim do not count."""
    paths: list[RepoFile] = []
    for p in sorted(git("ls-files", "-o", "-i", "--exclude-standard", "--directory", "-z").split("\0")):
        if not (paths and paths[-1].endswith("/") and p.startswith(paths[-1])):  # Git also lists files inside a listed folder.
            paths.append(RepoFile(p))
    held = [os.path.realpath(p) for p in locked]
    return [p for p in paths if p and not p.endswith("__pycache__/") and p.split("/")[0] != NAME and not any(
        os.path.realpath(p) == h or os.path.realpath(p).startswith(h + os.sep) for h in held)]


def some(files: Sequence[RepoFile], limit: int = 8) -> str:
    if EVERYTHING in files:
        return "unknown, because more than 100 MB of new files cannot be compared"
    text = ", ".join(files[:limit]) + (f" and {len(files) - limit} more" if len(files) > limit else "")
    return text.encode("utf-8", "replace").decode()  # A file name may hold any bytes.
