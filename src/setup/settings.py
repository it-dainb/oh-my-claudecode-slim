"""Finds the settings of the user. Reads and writes one JSON file of the user, with a backup and without a half-written state."""
import json, os, shutil, tempfile, time
from collections.abc import Callable
from pathlib import Path
from typing import Any, NewType

from record import Mismatch, value

Json = NewType("Json", dict[str, Any])  # the whole file, with keys that omc-slim does not know
HOME = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
SETTINGS = HOME / "settings.json"


class Unreadable(Exception):
    """The file is no JSON object, so nothing may be written to it."""


def load(file: Path) -> Json:
    """The content, empty when the file is missing."""
    try:
        return Json(value(dict[str, Any], json.loads(file.read_text(encoding="utf-8")))) if file.exists() else Json({})
    except (ValueError, Mismatch, OSError) as e:
        raise Unreadable(f"{file}: {e}. Nothing was changed.") from e


def update(file: Path, change: Callable[[Json], None]) -> Path | None:
    """Apply CHANGE to the current content. Returns the backup, or None when there was no file."""
    file = file.resolve()  # A link, such as into a dotfiles repository, stays a link.
    data, backup = load(file), None
    change(data)
    file.parent.mkdir(parents=True, exist_ok=True)
    if file.exists():
        backup = file.with_name(f"{file.name}.before-omc-slim-{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}")
        shutil.copy2(file, backup)
    handle, new = tempfile.mkstemp(dir=file.parent, prefix=file.name)
    with os.fdopen(handle, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    if backup:
        shutil.copymode(backup, new)
    os.replace(new, file)
    return backup
