"""Reads the next step that a handoff leaves open."""
from mission.handoff.sections import Section, section


def next_step(text: str) -> str:
    """The first line under `## Next`, empty when nothing is left to do."""
    return next((line.strip(" \t-*") for line in section(text, Section.NEXT) if line.strip(" \t-*")), "")
