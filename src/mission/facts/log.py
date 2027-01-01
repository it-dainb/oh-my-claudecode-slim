"""Writes and reads mission files. Each holds one mission, one fact per line. The model never writes a stage here."""
import fcntl, json, re, time
from dataclasses import asdict, dataclass
from pathlib import Path

from mission.facts.kinds import Aligned, Briefed, Checked, Closed, Ended, Fact, MissionId, Noticed, Opened, Paused, Proved, Skipped, Stage, Started
from record import build
from slim_folder import Part, Unusable, place, prepare, slim_folder
from state import Session, StateFile, session_file

KINDS: dict[str, type[Fact]] = {k.__name__: k for k in (Opened, Aligned, Briefed, Started, Ended, Checked, Proved, Skipped, Paused, Noticed, Closed)}


@dataclass(frozen=True, order=True)
class Number:
    """Sorts missions by age."""
    day: int
    count: int


@dataclass(frozen=True)
class Mission:
    id: MissionId
    opened: Opened
    facts: list[Fact]   # what happened since it was opened, without what the user was shown
    closed: bool        # the lead ended its turn with nothing missing

    @property
    def title(self) -> str:
        """What the user typed, or else the goal of the first brief."""
        return self.opened.title or next((f.goal for f in self.facts if isinstance(f, Briefed) and f.goal), "")

    @property
    def goal(self) -> str:
        """What was agreed last, or else the title."""
        return next((f.goal for f in reversed(self.facts) if isinstance(f, Aligned)), self.title)

    @property
    def settled(self) -> bool:
        """True when a goal was recorded, or the lead left that stage out."""
        return any(isinstance(f, Aligned) or isinstance(f, Skipped) and f.stage is Stage.ALIGN for f in self.facts)


def create(session: Session, opened: Opened) -> None:
    """Start a mission file with the next free number of the day. Raises Unusable when the folder cannot be written."""
    folder, day, n = prepare(place(session), Part.MISSIONS), time.strftime("%Y%m%d"), 1
    while True:
        file = folder / f"m-{day}-{n}.jsonl"
        try:
            file.open("x").close()  # Two sessions never get the same number.
            break
        except FileExistsError:
            n += 1
        except OSError as e:
            raise Unusable(f"{folder} cannot be written: {e.strerror}.") from e
    with session_file(session, StateFile.MISSIONS).open("a") as own:
        own.write(f"{file.resolve()}\n")
    add(session, opened)


def own_files(session: Session) -> list[Path]:
    """The missions that this session opened, the newest last."""
    store = session_file(session, StateFile.MISSIONS)
    return [Path(x) for x in store.read_text().splitlines()] if store.exists() else []


def add(session: Session, fact: Fact) -> bool:
    """Add to the newest mission of the session. False when there is none or its file cannot be written."""
    files = own_files(session)
    if not files or not files[-1].parent.is_dir():
        return False
    try:
        with files[-1].open("a") as log:
            fcntl.flock(log, fcntl.LOCK_EX)
            log.write(json.dumps({"kind": type(fact).__name__, **asdict(fact)}, default=lambda e: e.value) + "\n")
    except OSError:
        return False
    return True


def facts_in(file: Path) -> list[Fact]:
    """All facts in order. A damaged line is left out, so one bad write cannot switch the gates off."""
    out = []
    for line in file.read_text(errors="replace").splitlines() if file.is_file() else []:
        try:
            row = json.loads(line)
            out.append(build(KINDS[row.pop("kind")], row))
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return out


def read(session: Session) -> list[Fact]:
    """What happened in all missions of the session."""
    return [x for file in own_files(session) for x in facts_in(file)]


def load(file: Path) -> Mission | None:
    """The mission in a file, from the last time it was opened."""
    facts = facts_in(file)
    at = max((i for i, f in enumerate(facts) if isinstance(f, Opened)), default=None)
    if at is None:
        return None
    opened = facts[at]
    assert isinstance(opened, Opened)
    later = facts[at + 1:]
    return Mission(MissionId(file.stem), opened, [f for f in later if not isinstance(f, Noticed)], any(isinstance(f, Closed) for f in later))


def mission(session: Session) -> Mission | None:
    """The open mission of the session."""
    files = own_files(session)
    now = load(files[-1]) if files else None
    return now if now and not now.closed else None


def stored(session: Session) -> list[Path]:
    """Every mission file of the project, the oldest first."""
    numbers = {f: n for f in slim_folder(place(session), Part.MISSIONS).glob("m-*.jsonl") if (n := number(f))}
    return sorted(numbers, key=lambda f: numbers[f])


def shared(session: Session, since: float) -> bool:
    """True when another mission of the project was active after this time. Nobody can tell which of the two wrote a handoff then."""
    own = own_files(session)
    return any(f not in own and f.stat().st_mtime > since for f in own[-1].parent.glob("m-*.jsonl")) if own else False


def number(file: Path) -> Number | None:
    """None when this is no mission file."""
    found = re.fullmatch(r"m-(\d{8})-(\d+)", file.stem)
    return Number(int(found[1]), int(found[2])) if found else None
