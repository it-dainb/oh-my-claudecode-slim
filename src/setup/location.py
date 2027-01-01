"""Where Claude Code keeps the files of the user."""
import os
from pathlib import Path

HOME = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
SETTINGS = HOME / "settings.json"
