"""Reads and writes the ledger files in the `.slim` folder of the project."""
import fcntl, json, os, time
from dataclasses import asdict, dataclass, replace
from enum import Enum
from pathlib import Path

from climb.ledger.rows import Base, Confirm, Goal, Lesson, Pause, Row, Scored, Try
from record import build
from repository import main_repository
from slim_folder import Part, slim_folder
from state import SessionId
from versions import git

KINDS: dict[str, type[Row]] = {"base": Base, "try": Try, "confirm": Confirm, "lesson": Lesson, "pause": Pause}
NAMES = {kind: name for name, kind in KINDS.items()}


class Damaged(Exception):
    """A ledger file that cannot be read."""


@dataclass(frozen=True)
class Ledger:
    """All that is stored about one climb."""
    goal: Goal
    rows: list[Row]


def home() -> Path:
    """The folder that holds one folder per climb of this repository. Raises Unusable when git tracks it."""
    return slim_folder(main_repository(Path.cwd()) or Path.cwd(), Part.CLIMBS)


def load(folder: Path) -> Ledger:
    """Raises Damaged when a file is missing, broken or without a baseline."""
    try:
        goal = build(Goal, json.loads((folder / "goal.json").read_text()))
        rows = [decode(x) for x in (folder / "ledger.jsonl").read_text().splitlines()]
        if not any(isinstance(r, Base) for r in rows):
            raise ValueError("no baseline was measured. Remove the folder of this climb and start it again")
        return Ledger(goal, rows)
    except (ValueError, OSError) as e:
        raise Damaged(str(e)) from e


def save_goal(folder: Path, goal: Goal) -> None:
    (folder / "goal.json").write_text(json.dumps(asdict(goal), indent=1, default=plain))


def append(folder: Path, row: Row) -> list[Row]:
    """Add a row and return all rows. A lesson can arrive while a long try runs, so the file is read again."""
    with (folder / "ledger.jsonl").open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        rows = [decode(x) for x in f]
        row = replace(row, n=len(rows), at=time.strftime("%Y-%m-%d %H:%M"), session=SessionId(os.environ.get("CLAUDE_CODE_SESSION_ID", "")))
        if isinstance(row, Scored):
            git("update-ref", f"refs/climb/{folder.name}/{row.n}", row.commit, must=True)
        f.write(json.dumps({"kind": NAMES[type(row)], **asdict(row)}, default=plain) + "\n")
    return rows + [row]


def decode(line: str) -> Row:
    """Raises ValueError when the line is no row of a ledger."""
    raw = json.loads(line)
    kind = KINDS.get(raw.pop("kind", None)) if isinstance(raw, dict) else None
    if not kind:
        raise ValueError(f"no row: {line[:80]!r}")
    return build(kind, raw)


def plain(value: object) -> object:
    if isinstance(value, Enum):
        return value.value
    raise TypeError(f"cannot write {type(value).__name__}")
