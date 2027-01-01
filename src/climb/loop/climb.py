"""The state that every step shares."""
from dataclasses import dataclass
from pathlib import Path

from climb.changes import moved
from climb.ledger import ClimbName, Goal, Row, Scored, append, standing
from climb.locks import digest
from climb.scoring import Scores, score
from repository import RepoFile
from versions import Commit, save


@dataclass(frozen=True)
class Measured:
    """A saved version and its scores, one per run."""
    commit: Commit
    runs: list[Scores]


class Climb:
    def __init__(self, folder: Path, goal: Goal, rows: list[Row]) -> None:
        self.folder, self.goal, self.rows = folder, goal, rows
        self.name, self.direction = ClimbName(folder.name), goal.direction

    def write(self, row: Row) -> Row:
        self.rows = append(self.folder, row)
        return self.rows[-1]

    def score(self) -> Scores:
        return score(self.goal.eval, self.direction)

    def score_unseen(self) -> Scores:
        return score(self.goal.confirm, self.direction)

    def measure(self, runs: int) -> Measured:
        """Save the version first, then score it, so that a later edit is never credited with this score."""
        return Measured(save(), [self.score() for _ in range(runs)])

    def last(self) -> Scored:
        """The newest scored step, kept or not."""
        return [r for r in self.rows if isinstance(r, Scored)][-1]

    def changed(self, since: Commit, after: bool = False) -> list[RepoFile]:
        """What differs from the scored state: files since a saved version, and locked paths, which git may ignore."""
        # shortcut: hashes all locked data each time, store file sizes and times when that gets slow.
        locks = self.goal.lock
        return sorted({*moved(since, after), *(p for p, h in digest(locks).items() if h != locks[p])})

    def unscored(self) -> list[RepoFile]:
        """Files on disk that the best version was not scored with."""
        return self.changed(standing(self.rows).best.commit)
