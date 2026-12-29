"""A reason to send the lead back."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Block:
    state: str     # the lead is sent back once per state
    reason: str
