"""Reads and checks the arguments, and takes the lock of the climb."""
import argparse, fcntl, os, sys
from pathlib import Path

from climb.command.request import SCORING, Request, Step
from climb.command.run import run
from climb.command.usage import USAGE
from climb.ledger import ClimbName, Damaged, home
from climb.report import Progress, brief, hold
from climb.scoring import Direction
from repository import RepoFile, main_repository
from shell import Command
from slim_folder import Part, Unusable, prepare, repository_place
from state import SessionId
from versions import git

NO_UNSEEN_DATA = "none"  # the value of --confirm that says so on purpose


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=USAGE, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=[x.value for x in Step])
    p.add_argument("name", nargs="?", default="")
    p.add_argument("note", nargs="?", default="")
    p.add_argument("--eval", type=command)
    p.add_argument("--confirm", type=command)
    p.add_argument("--target", type=float)
    p.add_argument("--lock", action="append", default=[])
    p.add_argument("--min", action="store_true")
    p.add_argument("--flat", type=int, default=5)
    return p


def command(text: str) -> Command:
    """Refuses an empty text, which usually comes from an unset variable."""
    if not text.strip():
        raise argparse.ArgumentTypeError("the command is empty")
    return Command(text)


def main() -> int:
    try:
        return answer(parser())
    except Unusable as e:
        sys.exit(str(e))


def answer(p: argparse.ArgumentParser) -> int:
    a = p.parse_args()
    step, top = Step(a.cmd), git("rev-parse", "--show-toplevel")
    if not top:
        if step in (Step.BRIEF, Step.HOLD):
            return Progress.DONE
        p.error("climb needs a git repository to save versions. Run `git init` and put data and outputs in .gitignore")
    if step in (Step.BRIEF, Step.HOLD):
        os.chdir(top)
        brief() if step is Step.BRIEF else hold(SessionId(a.name))
        return Progress.DONE
    for x in a.lock:
        if not os.path.exists(x):
            p.error(f"--lock {x}: no such file")
    ask = Request(step, ClimbName(a.name), a.note, a.eval, Command("") if a.confirm == NO_UNSEEN_DATA else a.confirm, a.target,
                  [RepoFile(os.path.relpath(os.path.abspath(x), os.path.realpath(top))) for x in a.lock], Direction.LOWER if a.min else Direction.HIGHER, a.flat)
    os.chdir(top)
    check(p, ask)
    d = prepare(repository_place(Path.cwd()) or Path.cwd(), Part.CLIMBS) / ask.name
    d.mkdir(parents=True, exist_ok=True)
    # One command at a time per climb, so that parallel tries are compared with the newest best.
    with (d / "lock").open("w") as lock:
        if step in SCORING:
            fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            return run(ask, d)
        except Damaged as e:
            sys.exit(f"The ledger in {d} cannot be read: {e}. Repair the broken line first.")


def check(p: argparse.ArgumentParser, ask: Request) -> None:
    """Ends the program with a usage error when the request makes no sense."""
    if not ask.name.replace("-", "").replace("_", "").isalnum():
        p.error("NAME takes letters, digits, - and _")
    if ask.step in (Step.TRY, Step.LEARN, Step.PAUSE, Step.RELOCK) and not ask.note:
        p.error(f"{ask.step.value} needs a note: what changed, or why")
    exists = (home() / ask.name / "goal.json").exists()
    if ask.step is not Step.START:
        if not exists:
            p.error(f"no climb named {ask.name} here")
    elif exists:
        p.error(f"{ask.name} exists. Go on with `climb try`, or choose another name")
    elif not ask.eval or ask.target is None:
        p.error("start needs --eval and --target")
    elif ask.confirm is None:
        p.error("start needs --confirm with a command that scores groups you have not looked at. "
                "Pass `--confirm none` only if there are none, and tell the user")
    if ask.confirm and ask.confirm == ask.eval:
        p.error("--confirm must use data that --eval does not")
