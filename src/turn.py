"""Remembers how the last turn of a session ended, so that the status line can tell whether the lead works or waits."""
import contextlib, json
from dataclasses import asdict, dataclass

from hook import PromptId
from record import build
from state import Session, StateFile, session_file


@dataclass(frozen=True)
class TurnEnd:
    prompt: PromptId    # the message of the user that the turn answered
    waiting: bool       # something in the background will wake the session
    news: list[str]     # the missions and climbs whose state was told for the first time


def ended_turn(session: Session, end: TurnEnd) -> None:
    """A background report can end a second turn for the same message, which keeps the news of the first."""
    last = last_end(session)
    news = end.news + (last.news if last and last.prompt == end.prompt else [])
    with contextlib.suppress(OSError):  # Only the status line needs it, so the stop hook goes on.
        session_file(session, StateFile.TURN_END).write_text(json.dumps(asdict(end) | {"news": news}))


def last_end(session: Session) -> TurnEnd | None:
    try:
        return build(TurnEnd, json.loads(session_file(session, StateFile.TURN_END).read_text()))
    except (OSError, ValueError):
        return None
