"""Opens a mission with the first brief, and adds later briefs to it."""
import fcntl, re

from mission.facts import Briefed, Opened, Started, add, mission, read
from mission.files import saved, top
from state import Session, StateFile, session_file


def join(session: Session, brief: str) -> None:
    root = top(session.cwd)
    if not root:  # Without git nothing can tell which files a check has seen.
        return
    with session_file(session, StateFile.OPENING).open("a") as lock:  # Workers launched in one message arrive together.
        fcntl.flock(lock, fcntl.LOCK_EX)
        now = mission(read(session))
        unused = now and now.opened.root != root and not any(isinstance(f, Started) for f in now.facts)  # Its worker never started.
        if not now or unused:
            add(session, Opened(root=root, start=saved(root)))
        goal = re.search(r"Goal:\s*(.+)", brief)
        add(session, Briefed(goal=goal[1][:150] if goal else "", root=root))
