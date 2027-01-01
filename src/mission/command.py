"""Parses the `mission` command."""
import argparse, os, sys
from enum import Enum
from pathlib import Path

from mission.evidence import check, prove
from mission.facts import MissionId, Paused, Skipped, Stage, add, mission, stored
from mission.history import current, listed, shown
from mission.stage import standing, text
from notice import clean
from repository import GitFailed
from shell import Command
from slim_folder import Unusable
from state import Session, SessionId

SKIPPABLE = (Stage.ALIGN, Stage.WORK, Stage.CHECK, Stage.REVIEW, Stage.CLOSE)


class Action(Enum):
    STATUS = "status"
    LIST = "list"
    CHECK = "check"
    PROVE = "prove"
    SKIP = "skip"
    PAUSE = "pause"


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="mission", description="Shows and proves where the mission of this session stands. Hooks record the rest.")
    s = p.add_subparsers(dest="action", required=True)
    s.add_parser(Action.STATUS.value, help="goal, stage, what is missing, next step").add_argument("id", nargs="?", default="", help="another mission, as `mission list` names it")
    s.add_parser(Action.LIST.value, help="all missions of this project, the newest first")
    s.add_parser(Action.CHECK.value, help="run the pass command and record its result for exactly these files").add_argument("command")
    v = s.add_parser(Action.PROVE.value, help="show that the pass command fails without the change")
    v.add_argument("command")
    v.add_argument("paths", nargs="*", help="changed files that hold the behaviour, not the tests")
    v.add_argument("--patch", default="", help="a deliberate break instead, for a change that keeps the behaviour")
    v.add_argument("--link", action="append", default=[], help="an ignored path that the command needs, such as installed packages")
    k = s.add_parser(Action.SKIP.value, help="leave a stage out, which the user will see")
    k.add_argument("stage", choices=[x.value for x in SKIPPABLE])
    k.add_argument("why")
    s.add_parser(Action.PAUSE.value, help="stop here until something new happens").add_argument("why")
    return p


def main() -> int:
    p = parser()
    a = p.parse_args()
    session = Session(SessionId(os.environ.get("CLAUDE_CODE_SESSION_ID", "")), Path.cwd())
    if not session.id and not reads_any_session(a):
        sys.exit("CLAUDE_CODE_SESSION_ID is not set. Run this from a Claude Code session.")
    try:
        return act(p, a, session)
    except GitFailed as e:
        sys.exit(f"Nothing was recorded. {e}")
    except Unusable as e:
        sys.exit(str(e))


def reads_any_session(a: argparse.Namespace) -> bool:
    return Action(a.action) is Action.LIST or Action(a.action) is Action.STATUS and bool(a.id)


def act(p: argparse.ArgumentParser, a: argparse.Namespace, session: Session) -> int:
    match Action(a.action):
        case Action.CHECK:
            return check(session, Command(a.command))
        case Action.PROVE:
            if bool(a.paths) == bool(a.patch):
                p.error("give changed paths or --patch FILE")
            return prove(session, Command(a.command), a.paths, a.patch, a.link)
        case Action.SKIP:
            record(p, session, Skipped(stage=Stage(a.stage), why=a.why.strip()))
        case Action.PAUSE:
            record(p, session, Paused(why=a.why.strip()))
        case Action.LIST:
            print(listed(session))
            return 0
        case Action.STATUS:
            if a.id:
                print(shown(session, MissionId(a.id)))
                return 0
    now = mission(session)
    print("\n".join([*([f"Mission: {now.id} {clean(now.title)}"] if now else []), text(standing(session)), *(current(now, stored(session)) if now else [])]))
    return 0


def record(p: argparse.ArgumentParser, session: Session, fact: Skipped | Paused) -> None:
    if not fact.why:
        p.error("give the reason")
    if not mission(session) or not add(session, fact):
        sys.exit("No mission is open.")
