"""Saves the working tree as a commit."""
import os, shutil, sys, tempfile
from typing import NewType

from versions.git import git

Commit = NewType("Commit", str)  # the id of a saved version, empty when nothing could be saved
MAX_NEW = 100e6  # bytes of untracked files that one version may save


def save(after: bool = False) -> Commit:
    """Commit the working tree through a copy of the index. The branch, the index and the files stay as they are."""
    new = sum(os.lstat(f).st_size for f in git("ls-files", "-o", "--exclude-standard", "-z").split("\0") if f and os.path.lexists(f))
    if new > MAX_NEW and after:  # Too late to stop: a long evaluation must not lose its score.
        return Commit("")
    if new > MAX_NEW:
        sys.exit(f"Untracked files hold {new / 1e6:.0f} MB. Add data and outputs to .gitignore first, because every version saves them.")
    with tempfile.TemporaryDirectory() as t:
        index = git("rev-parse", "--path-format=absolute", "--git-path", "index")
        if os.path.exists(index):
            shutil.copy2(index, f"{t}/index")  # Git compares file times with the time of the index.
        env = {"GIT_INDEX_FILE": f"{t}/index", "GIT_AUTHOR_NAME": "climb", "GIT_AUTHOR_EMAIL": "climb@localhost",
               "GIT_COMMITTER_NAME": "climb", "GIT_COMMITTER_EMAIL": "climb@localhost"}
        git("add", "-A", env=env, must=True)
        return Commit(git("commit-tree", git("write-tree", env=env, must=True), "-m", "climb", env=env, must=True))
