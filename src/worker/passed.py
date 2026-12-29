"""The result of a project check that a worker passed."""
from dataclasses import dataclass

from repository import RepoFile, Root
from shell import Command
from worker.changes import Stamp, snapshot


@dataclass(frozen=True)
class Passed:
    command: Command
    root: Root
    files: dict[RepoFile, Stamp]    # as they were before the check ran

    def still_true(self) -> bool:
        """False once any file is new, changed or gone, by whoever."""
        return snapshot(self.root) == self.files
