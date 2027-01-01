"""Finds the handoff file of a session."""
from pathlib import Path

from project import ConfigBroken, Project, project
from repository import git
from state import Session, StateFile, session_file

MAX_HANDOFF = 8000


def handoff(session: Session) -> Path:
    """The mission file of this session. It is fixed at session start, so a later `cd` does not move it."""
    pin = session_file(session, StateFile.HANDOFF)
    if pin.exists():
        return Path(pin.read_text())
    try:
        p = project(session.cwd)
    except ConfigBroken:  # The session start and the launch gate report it. The other gates go on.
        p = Project()
    if p.settings.handoff != Path():
        return p.root / p.settings.handoff
    common = git(session.cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    main = str(Path(common).parent) if common.endswith("/.git") else git(session.cwd, "rev-parse", "--show-toplevel") or session.cwd
    return Path(main) / "HANDOFF.md"
