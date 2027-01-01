"""Shows whether the pass command can fail: it must pass on the finished work and fail without the change."""
import os, subprocess, sys, tempfile
from pathlib import Path

from mission.facts import Method, Proved, add, mission
from mission.files import fingerprint, mission_root, saved
from repository import RepoFile, Root, git
from shell import Command, run
from state import Session
from versions import Commit

ADVICE = "Report the result as passed, unproven."


def prove(session: Session, cmd: Command, paths: list[str], patch: str, links: list[str]) -> int:
    """Work in separate clones, so the project stays untouched. PATHS go back to their state before the mission, or PATCH breaks them."""
    root, here = mission_root(session), Path.cwd()
    if not root:
        sys.exit(f"This folder is not in a git repository, so there is no version without the change. {ADVICE}")
    now = saved(root)
    if not now:
        sys.exit("The files cannot be saved. New files may hold less than 100 MB.")
    current = mission(session)
    start = (current.opened.start if current else Commit("")) or Commit(git(root, "rev-parse", "HEAD", must=True))
    names = [inside(root, here, p) for p in paths]
    same = [p for p in names if not git(root, "diff", "--name-only", start, now, "--", p, must=True)]
    if same:
        sys.exit(f"Unchanged since the mission began: {', '.join(same)}. Name changed files, or give a deliberate break with --patch FILE.")
    linked = [inside(root, here, x) for x in links]
    if wrong := [x for x in linked if not Path(root, x).exists() or git(root, "ls-tree", now, "--", x)]:
        sys.exit(f"--link takes an existing path that git ignores, not {', '.join(wrong)}. Files that git saves are in the copy already.")
    with tempfile.TemporaryDirectory(prefix="omc-slim-") as t:
        folder = os.path.relpath(here, root)
        first = run(cmd, clone(root, now, Path(t, "finished"), linked) / folder, quiet=True)
        if first.returncode:
            print(f"NOT PROVABLE HERE. The command already fails in a clean copy of the finished work. Name ignored folders that it needs, such as installed packages, with --link PATH. "
                  f"Files behind a link are the real ones. {ADVICE}\n{(first.stdout + first.stderr)[-800:]}")
            return 1
        copy = clone(root, now, Path(t, "without"), linked)  # A new copy, because the first run may leave caches of the finished code.
        how = undo(copy, start, now, names) if names else damage(copy, here / patch)
        os.makedirs(copy / folder, exist_ok=True)  # Git removes a folder with its last file.
        second = run(cmd, copy / folder, quiet=True)
    add(session, Proved(command=cmd, fails_without_change=bool(second.returncode), method=how, files=fingerprint(session, root, now)))
    if not second.returncode:
        print(f"UNPROVEN. The command also passes without the change, so it does not test it, hides the failure, or uses absolute paths. Fix the check. {ADVICE}")
        return 1
    print(f"The command fails without the change, with exit {second.returncode}. Read why. A missing import or file only shows that the code is gone."
          + (" New files were removed here. To show that their behaviour is tested, break it with --patch FILE." if how is Method.REMOVED else "") + f"\n{(second.stdout + second.stderr)[-800:]}")
    return 0


def inside(root: Root, here: Path, path: str) -> RepoFile:
    """PATH below the root. A link stays the link itself."""
    folder, name = os.path.split(os.path.normpath(os.path.join(os.path.realpath(here), path)))
    name = os.path.relpath(os.path.join(os.path.realpath(folder), name), os.path.realpath(root))
    if name.split(os.sep)[0] == os.pardir:
        sys.exit(f"{path} is outside the repository.")
    return RepoFile(name)


def clone(root: Root, commit: Commit, copy: Path, links: list[RepoFile]) -> Path:
    git(root, "clone", "-q", "--shared", "--no-checkout", root, str(copy), must=True)
    git(copy, "checkout", "-q", "--detach", commit, must=True)
    for x in links:
        Path(copy, x).parent.mkdir(parents=True, exist_ok=True)
        os.symlink(Path(root, x), Path(copy, x))
    return copy


def undo(copy: Path, start: Commit, now: Commit, names: list[RepoFile]) -> Method:
    """Put the files back to their state before the mission."""
    added = git(copy, "diff", "--name-only", "--no-renames", "--diff-filter=A", start, now, "--", *names, must=True)
    for p in names:
        git(copy, "rm", "-rqf", "--ignore-unmatch", "--", p, must=True)
        if p == "." or git(copy, "ls-tree", start, "--", p):
            git(copy, "checkout", "-q", start, "--", p, must=True)
    return Method.REMOVED if added else Method.REVERTED


def damage(copy: Path, patch: Path) -> Method:
    done = subprocess.run(["git", "-C", str(copy), "apply", str(patch)], capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"The patch does not apply to the finished work.\n{done.stderr[-500:]}")
    return Method.BROKEN
