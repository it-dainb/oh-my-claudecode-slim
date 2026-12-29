"""Puts the principle into the context of a lead, worker or reviewer."""
import json
from pathlib import Path

from hook import ClaudeEvent, HookInput


def show(call: HookInput) -> None:
    if call.event is ClaudeEvent.SESSION_START and call.agent_type:  # Agents get it when they start.
        return
    text = Path(__file__).with_name("principle.md").read_text()
    print(json.dumps({"hookSpecificOutput": {"hookEventName": call.event.value, "additionalContext": text}}))
