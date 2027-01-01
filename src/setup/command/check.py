"""Sets the check that each worker of this project must pass."""
import sys
from pathlib import Path

from project import CONFIG
from repository import main_repository
from setup.settings import Json, Unreadable, update
from shell import Command


def check(command: Command) -> None:
    """Workers in worktrees use the entry of the main repository, so that is where it goes."""
    root = main_repository(Path.cwd())
    if not root or not command.strip():
        sys.exit("Give a command, and run this inside the git repository of the project.")

    def change(data: Json) -> None:
        entry = data.setdefault(str(root), {})
        if not isinstance(entry, dict):
            raise Unreadable(f"The entry of {root} in {CONFIG} is no object. Nothing was changed.")
        entry["check"] = command.strip()

    backup = update(CONFIG, change)
    print(f"{root}: every worker must pass `{command.strip()}`.\nFile: {CONFIG}" + (f"\nBackup: {backup}" if backup else ""))
