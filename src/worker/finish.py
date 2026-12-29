"""Sends a worker back when it finished with something open."""
import subprocess, sys
from pathlib import Path

from hook import HookInput
from project import project
from repository import Root, git
from shell import Command, run
from versions import Commit
from worker import watch
from worker.callers import callers
from worker.changes import changed_functions, snapshot
from worker.passed import Passed

MAX_BLOCKS = 2


def start(call: HookInput) -> None:
    root = Root(git(call.session.cwd, "rev-parse", "--show-toplevel"))
    if root:
        watch.write(call.agent_id, watch.Watch(root, Commit(git(root, "rev-parse", "-q", "--verify", "HEAD")), snapshot(root)))


def stop(call: HookInput) -> Passed | None:
    """Ends the program with exit 2 to send the worker back. Otherwise returns the project check if it ran and passed."""
    seen = watch.load(call.agent_id)
    if not seen:
        return None
    now = snapshot(seen.root)  # Taken before the check, so a later edit cannot hide behind its result.
    files = sorted(f for f in now.keys() | seen.files.keys() if now.get(f) != seen.files.get(f))
    if not files or seen.blocks >= MAX_BLOCKS:
        watch.forget(call.agent_id)
        return None
    msg = []
    if seen.blocks == 0 and seen.base:
        used = callers(seen.root, changed_functions(seen.root, seen.base, files), files)
        if used:
            msg.append("You changed code that other files use. Confirm each use still works, or fix it:\n" + "\n".join(used))
    p = project(call.session.cwd)
    if p.settings.check:
        msg += failure(p.settings.check, Path(seen.root) / p.sub)
    elif msg:
        msg.append("No check is configured for this project. Run one yourself and name it in the report.")
    if not msg:
        watch.forget(call.agent_id)
        return Passed(p.settings.check, seen.root, now) if p.settings.check else None
    seen.blocks += 1
    watch.write(call.agent_id, seen)
    msg.append("Then give the full report again. If something stays broken, say so in its first line.")
    print("\n\n".join(msg), file=sys.stderr)
    sys.exit(2)


def failure(check: Command, folder: Path) -> list[str]:
    """Runs the project check. Returns one text about its failure, or nothing."""
    try:
        r = run(check, folder, quiet=True, timeout=600)
    except subprocess.TimeoutExpired:
        return [f"The check `{check}` did not finish in 600 s."]
    if not r.returncode:
        return []
    return [f"The check `{check}` failed with exit {r.returncode}. If it already failed before your change, say so.\n{(r.stdout + r.stderr)[-2500:]}"]
