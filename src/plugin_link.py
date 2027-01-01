"""One path to the installed plugin that stays the same after an update, because the status line in the user settings names it."""
import contextlib, os, re
from pathlib import Path

from claude_home import HOME

LINK = HOME / "omc-slim-plugin"
OWN = Path(__file__).resolve().parents[1]
COMMAND = f'python3 -I "${{CLAUDE_CONFIG_DIR:-$HOME/.claude}}/{LINK.name}/bin/slim-hud"'


def target() -> Path | None:
    """Where the link points, which may be gone. None without a link."""
    return Path(os.readlink(LINK)) if LINK.is_symlink() else None


def link() -> None:
    """Point to this version. Raises OSError when something else has the name."""
    if target() is None and LINK.exists():
        raise FileExistsError(f"{LINK} exists and is no link of omc-slim. Move it first.")
    LINK.parent.mkdir(parents=True, exist_ok=True)
    new = LINK.with_name(f"{LINK.name}.{os.getpid()}")
    new.symlink_to(OWN)
    os.replace(new, LINK)


def refresh() -> None:
    """Follow an update, but never back to the older version of a session that still runs.
    Without a link the user did not choose this status line. A copy elsewhere, such as a test, leaves it alone."""
    now = target()
    if now and now.parent == OWN.parent and (not now.exists() or version(OWN) > version(now)):
        with contextlib.suppress(OSError):  # A session must start anyway.
            link()


def version(folder: Path) -> list[int]:
    """Claude Code names the folder of an installed plugin after its version."""
    return [int(n) for n in re.findall(r"\d+", folder.name)]
