"""Shows what would change in the user settings, and changes nothing."""
import os

from setup.advice import PAIRS, Weight, advice, chosen, notes, subagents
from claude_home import HOME, SETTINGS
from setup.settings import load


def show() -> None:
    data, memory = load(SETTINGS), HOME / "CLAUDE.md"
    # For each pair that is settled: the choice that is set, and the one to switch to.
    settled = {now: pair.one if now is pair.other else pair.other for pair in PAIRS if (now := chosen(data, pair))}
    todo = [c for c in advice(data) if c.topic not in settled.values()]
    print(f"Settings: {SETTINGS}\nSubagents now: {subagents.now(data)}.")
    for weight, title in ((Weight.CONFLICT, "Works against omc-slim:"), (Weight.AGENTS, "Model of the subagents, pick one:"), (Weight.LEAD, "Main session, pick one:"), (Weight.SCREEN, "Status line:"), (Weight.OPTION, "Your choice:")):
        if found := [c for c in todo if c.weight is weight]:
            print("\n" + title)
        for c in found:
            print(f"  {c.topic.value}: {c}\n    {c.why}")
    if told := notes(data, memory.read_text(encoding="utf-8", errors="replace") if memory.is_file() else "", os.environ):
        print("\nLook at these yourself:\n" + "\n".join(f"  {n}" for n in told))
    if settled:
        print()
    for now, other in settled.items():
        print(f"{now.value} is set. Switch with `slim-setup apply {other.value}`.")
    print("\nNothing was changed." if todo else "\nThe settings fit omc-slim. Nothing to change.")
