"""Lists the files of a tree with their size and time."""
import os
from typing import NamedTuple

from repository import RepoFile, Root, git


class Stamp(NamedTuple):
    size: int
    changed: int  # in nanoseconds


def snapshot(root: Root) -> dict[RepoFile, Stamp]:
    """Map each tracked or untracked file to its size and mtime. Gitignored files are not seen."""
    out = {}
    for f in git(root, "ls-files", "-z", "-c", "-o", "--exclude-standard").split("\0")[:-1]:
        try:
            st = os.lstat(os.path.join(root, f))
            out[RepoFile(f)] = Stamp(st.st_size, st.st_mtime_ns)
        except OSError:
            pass
    return out
