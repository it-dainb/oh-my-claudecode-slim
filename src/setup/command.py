"""Parses the `slim-setup` command."""
import argparse, os, sys
from enum import Enum
from pathlib import Path

from project import CONFIG
from repository import git
from setup.advice import Change, Remove, Topic, Weight, advice, chosen, notes
from setup.settings import Json, Unreadable, load, update

HOME = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
SETTINGS = HOME / "settings.json"


class Action(Enum):
    SHOW = "show"
    APPLY = "apply"
    CHECK = "check"


def main() -> int:
    p = argparse.ArgumentParser(prog="slim-setup", description="Fits your Claude Code settings to omc-slim. Without an action it only shows.")
    s = p.add_subparsers(dest="action")
    s.add_parser(Action.SHOW.value, help="show what would change, and change nothing")
    s.add_parser(Action.APPLY.value, help="make the named changes in the user settings").add_argument("topics", nargs="+", choices=[t.value for t in Topic])
    s.add_parser(Action.CHECK.value, help="set the fast check that each worker of this project must pass").add_argument("command")
    a = p.parse_args()
    try:
        match Action(a.action or Action.SHOW.value):
            case Action.SHOW:
                show()
            case Action.APPLY:
                if {Topic.LEAD_OPUS.value, Topic.LEAD_SONNET.value} <= set(a.topics):
                    p.error("pick one model for the main session")
                apply({Topic(t) for t in a.topics})
            case Action.CHECK:
                check(a.command)
    except Unreadable as e:
        sys.exit(str(e))
    return 0


def show() -> None:
    data, memory = load(SETTINGS), HOME / "CLAUDE.md"
    now = chosen(data)
    todo = [c for c in advice(data) if not (now and c.weight is Weight.LEAD)]
    print(f"Settings: {SETTINGS}")
    for weight, title in ((Weight.CONFLICT, "Works against omc-slim:"), (Weight.LEAD, "Main session, pick one:"), (Weight.OPTION, "Your choice:")):
        if found := [c for c in todo if c.weight is weight]:
            print("\n" + title)
        for c in found:
            print(f"  {c.topic.value}: {line(c)}\n    {c.why}")
    if told := notes(data, memory.read_text(encoding="utf-8", errors="replace") if memory.is_file() else ""):
        print("\nLook at these yourself:\n" + "\n".join(f"  {n}" for n in told))
    if now:
        print(f"\nMain session: {now.value} is set. Switch with `slim-setup apply {(Topic.LEAD_SONNET if now is Topic.LEAD_OPUS else Topic.LEAD_OPUS).value}`.")
    print("\nNothing was changed." if todo else "\nThe settings fit omc-slim. Nothing to change.")


def apply(topics: set[Topic]) -> None:
    done: list[Change] = []

    def change(data: Json) -> None:
        done.extend(c for c in advice(data) if c.topic in topics)
        for c in done:
            c.apply(data)

    if not any(c.topic in topics for c in advice(load(SETTINGS))):
        print("Already set. Nothing was changed.")
        return
    backup = update(SETTINGS, change)
    print("\n".join(line(c) for c in done) + f"\nBackup: {backup or 'none, the file is new'}\nStart a new session, because a running one keeps its environment.")


def check(command: str) -> None:
    """Workers in worktrees use the entry of the main repository, so that is where it goes."""
    common = git(Path.cwd(), "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not common or not command.strip():
        sys.exit("Give a command, and run this inside the git repository of the project.")
    root = Path(common).resolve().parent

    def change(data: Json) -> None:
        entry = data.setdefault(str(root), {})
        if not isinstance(entry, dict):
            raise Unreadable(f"The entry of {root} in {CONFIG} is no object. Nothing was changed.")
        entry["check"] = command.strip()

    backup = update(CONFIG, change)
    print(f"{root}: every worker must pass `{command.strip()}`.\nFile: {CONFIG}" + (f"\nBackup: {backup}" if backup else ""))


def line(c: Change) -> str:
    return f"remove {'.'.join(c.path)}" if isinstance(c.new, Remove) else f"set {'.'.join(c.path)} = {c.new!r}"
