"""Hands notices to Claude Code, each state once per session."""
import json
from dataclasses import dataclass

from hook import ClaudeEvent
from notice.alert import alert
from notice.text import Notice, facts, render
from state import Session, StateFile, session_file


@dataclass(frozen=True)
class Answer:
    """What a hook prints. Claude Code reads one JSON object per call."""
    notices: list[Notice]
    send_back: str = ""     # the reason why the lead may not end its turn
    refuse: str = ""        # the reason why a tool call is not allowed
    warning: str = ""       # a line for the user that is no status


def unseen(session: Session, notices: list[Notice]) -> list[Notice]:
    """Those whose facts changed since they were last shown. They count as shown from now on."""
    store = session_file(session, StateFile.SHOWN)
    try:
        shown = dict(json.loads(store.read_text()))
    except (OSError, ValueError, TypeError):
        shown = {}
    new = [n for n in notices if shown.get(n.name) != facts(n)]
    if new:
        store.write_text(json.dumps(shown | {n.name: facts(n) for n in new}))
    return new


def answer(a: Answer) -> None:
    out: dict[str, object] = {"decision": "block", "reason": a.send_back} if a.send_back else {}
    if a.refuse:
        out["hookSpecificOutput"] = {"hookEventName": ClaudeEvent.BEFORE_TOOL.value, "permissionDecision": "deny", "permissionDecisionReason": a.refuse}
    if message := "\n\n".join([render(n) for n in a.notices] + ([a.warning] if a.warning else [])):
        out["systemMessage"] = message
    if sequence := alert(a.notices):
        out["terminalSequence"] = sequence
    if out:
        print(json.dumps(out))
