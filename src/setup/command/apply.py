"""Makes the changes that the user approved."""
import os

from setup.advice import Change, Topic, advice, subagents
from setup.location import SETTINGS
from setup.settings import Json, load, update


def apply(topics: set[Topic]) -> None:
    done: list[Change] = []

    def change(data: Json) -> None:
        done.extend(c for c in advice(data) if c.topic in topics)
        for c in done:
            c.apply(data)

    data = load(SETTINGS)
    if not any(c.topic in topics for c in advice(data)):
        print("\n".join(["Already set. Nothing was changed."] + subagents.notes(data, os.environ)))
        return
    backup = update(SETTINGS, change)
    print("\n".join(str(c) for c in done) + f"\nBackup: {backup or 'none, the file is new'}\nStart a new session, because a running one keeps its environment.")
