"""Tells which project files a mission changed, and names one exact state of them."""
import hashlib, os, sys
from enum import Enum
from pathlib import Path

from mission.facts import Fingerprint, Opened, mission, own_files
from mission.handoff import handoff
from repository import GitFailed, RepoFile, Root, git
from state import Session
from versions import Commit, save


class Change(Enum):
    """Whether project files differ from the start of the mission."""
    NO = "no"
    YES = "yes"
    UNKNOWN = "unknown"    # without git, or when a version could not be saved


def top(cwd: Path) -> Root:
    """The root folder of the repository around CWD, empty without one."""
    return Root(git(cwd, "rev-parse", "--show-toplevel"))


def mission_root(session: Session) -> Root:
    """The root to check, empty without git: that of the open mission, or of the current folder. Ends the program when the two differ."""
    root, now = top(session.cwd), mission(session)
    if now and root and not now.opened.root and Path(root).resolve().is_relative_to(own_files(session)[-1].parents[2]):
        return Root("")  # Git was added inside the folder after the mission had begun, so there is no version to compare with.
    if now and now.opened.root != root:
        sys.exit(f"This mission changes {now.opened.root or 'a folder without git'}, so a result from {root or session.cwd} does not count. Run it there. If that folder is gone, run `mission skip check \"why\"`.")
    return root


def saved(root: Root) -> Commit:
    """The files of ROOT as a commit, or an empty one when they cannot be saved, such as with too much new data or when ROOT is gone."""
    try:
        os.chdir(root)
        return save(after=True)
    except (SystemExit, OSError):
        return Commit("")


def is_note(session: Session, root: Root, f: RepoFile) -> bool:
    """True for the files in which a mission keeps its own notes. A change in them needs no new check."""
    try:
        here = handoff(session).relative_to(root)
    except ValueError:
        return False
    return Path(f) in (here, here.parent / "plan.md") or (Path(f).suffix == ".md" and Path(f).parent in (here.parent / "notes", here.parent / "decisions"))


def changed(session: Session, root: Root, old: Commit, new: Commit) -> list[RepoFile]:
    """Raises GitFailed when a version is gone, so that no answer is never read as no change."""
    names = git(root, "diff", "--name-only", "--no-renames", "-z", old, new, must=True).split("\0")
    return [RepoFile(f) for f in names if f and not is_note(session, root, RepoFile(f))]


def change(session: Session, opened: Opened, now: Commit) -> Change:
    """Compares a saved version with the files at the start of the mission."""
    if not (now and opened.start):
        return Change.UNKNOWN
    try:
        return Change.YES if changed(session, opened.root, opened.start, now) else Change.NO
    except GitFailed:
        return Change.UNKNOWN


def fingerprint(session: Session, root: Root, commit: Commit) -> Fingerprint:
    """The same text as long as no project file changes."""
    if not commit:
        return Fingerprint("")
    rows = git(root, "ls-tree", "-r", "-z", commit, must=True).split("\0")
    kept = [r for r in rows if r and not is_note(session, root, RepoFile(r.split("\t", 1)[1]))]
    return Fingerprint(hashlib.sha256("\0".join(kept).encode(errors="surrogateescape")).hexdigest()[:16])
