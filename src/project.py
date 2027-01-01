"""Finds the entry of a project in the config of the user."""
import json, os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from record import build, value
from repository import git_folder, main_repository
from shell import Command

# The check command comes from the user's own config, never from a file inside the repository.
CONFIG = Path(os.environ.get("OMC_SLIM_CONFIG", Path.home() / ".claude" / "omc-slim.json"))


class ConfigBroken(Exception):
    """The config of the user cannot be read. The text says why."""


@dataclass(frozen=True)
class Settings:
    """What the user can set for one project."""
    check: Command = Command("")   # a worker must pass it
    handoff: Path = Path()         # another name for HANDOFF.md, below the root


@dataclass(frozen=True)
class Project:
    root: Path = Path()
    sub: Path = Path()             # the configured folder below the main repository
    settings: Settings = Settings()


def project(cwd: Path) -> Project:
    """The project around CWD, empty when it has no entry. Worktrees use the entry of their main repository.
    A submodule without an entry uses that of the repository around it, which its git folder lies in."""
    if not CONFIG.exists():
        return Project()
    try:
        config = value(dict[str, Any], json.loads(CONFIG.read_text()))
    except (ValueError, OSError) as e:
        raise ConfigBroken(f"{CONFIG}: {e}") from e
    main = main_repository(cwd)
    for path in (q for h in (cwd.resolve(), main, git_folder(cwd)) if h for q in (h, *h.parents)):
        if str(path) in config:
            sub = path.relative_to(main) if main and path.is_relative_to(main) else Path()
            try:
                return Project(path, sub, build(Settings, config[str(path)]))
            except ValueError as e:
                raise ConfigBroken(f"{CONFIG}, entry {path}: {e}") from e
    return Project()
