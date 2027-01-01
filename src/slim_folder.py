"""The folder `.slim` of a project, which holds the records of missions and climbs. Git ignores all of it."""
from enum import Enum
from pathlib import Path

from repository import git, main_repository
from state import Session, StateFile, session_file

NAME = ".slim"


class Part(Enum):
    MISSIONS = "missions"
    CLIMBS = "climbs"


class Unusable(Exception):
    """Nothing can be kept in the folder. The text says why."""


def place(session: Session) -> Path:
    """The project of a session: its main repository, also from a worktree, or without git the folder where the session started."""
    pin = session_file(session, StateFile.STARTED_IN)
    return main_repository(session.cwd) or (Path(pin.read_text()) if pin.exists() else session.cwd)


def slim_folder(project: Path, part: Part) -> Path:
    """The path only, which may not exist yet. Files that git tracks came with the project and are no records of this machine."""
    if git(project, "ls-files", "--", NAME):
        raise Unusable(f"Git tracks files in {project / NAME}, so omc-slim does not use them. Run `git rm -r --cached {NAME}` in {project}.")
    return project / NAME / part.value


def prepare(project: Path, part: Part) -> Path:
    """The same path after creating it. The folder ignores itself, so the .gitignore of the user stays as it is."""
    folder = slim_folder(project, part)
    try:
        folder.mkdir(parents=True, exist_ok=True)
        ignore = project / NAME / ".gitignore"
        if not ignore.exists():
            ignore.write_text("*\n")
    except OSError as e:
        raise Unusable(f"{folder} cannot be written: {e.strerror}.") from e
    return folder
