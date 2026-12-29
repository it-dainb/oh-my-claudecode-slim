"""Runs the pass command and records which files it saw."""
import sys
from pathlib import Path

from mission.facts import Asked, Checked, add
from mission.files import changed, fingerprint, mission_root, saved
from shell import Command, run
from state import Session


def check(session: Session, cmd: Command) -> int:
    """Returns the exit code of the command, or 1 when the result does not count."""
    root = mission_root(session)
    before = saved(root)
    if not before:
        sys.exit("The files cannot be saved, so no result can be tied to them. Look at `git add -A --dry-run`, and add data and outputs to .gitignore. "
                 "New files may hold up to 100 MB. If that is not possible, run `mission skip check \"why\"` and tell the user.")
    code = run(cmd, Path.cwd()).returncode
    after = saved(root)
    moved = changed(session, root, before, after) if after else ["too much new data"]
    if moved:
        print(f"NOT COUNTED. These files changed while the check ran: {', '.join(moved[:8])}. Add the files it writes to .gitignore, and edit nothing meanwhile.")
        return 1
    add(session, Checked(command=cmd, exit_code=code, asked=Asked.LEAD, files=fingerprint(session, root, before)))
    print(f"The check failed with exit {code}. Recorded." if code else
          "The check passed. Recorded for exactly these files. Nothing shows yet that it can fail: `mission prove 'CMD' PATHS` with the changed files that hold the behaviour.")
    return code
