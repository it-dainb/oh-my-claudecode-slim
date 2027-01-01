"""Parses the `slim-setup` command."""
import argparse, sys
from enum import Enum

from setup.advice import PAIRS, Topic
from setup.command.apply import apply
from setup.command.check import check
from setup.command.show import show
from setup.settings import Unreadable
from shell import Command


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
                for pair in PAIRS:
                    if {pair.one.value, pair.other.value} <= set(a.topics):
                        p.error(f"pick one of {pair.one.value} and {pair.other.value}")
                apply({Topic(t) for t in a.topics})
            case Action.CHECK:
                check(Command(a.command))
    except Unreadable as e:
        sys.exit(str(e))
    return 0
