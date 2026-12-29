"""The scores of one run."""
from enum import IntEnum
from typing import NewType

ItemId = NewType("ItemId", str)  # "group/item" or "group/class/item"
Scores = dict[ItemId, float]     # higher is always better


class Direction(IntEnum):
    """Turns a printed score into one where higher is better, and back."""
    HIGHER = 1
    LOWER = -1


def group_of(item: ItemId) -> str:
    return item.split("/", 1)[0]


def class_of(item: ItemId) -> str:
    """The class of the item, empty when its id names none."""
    parts = item.split("/")
    return parts[1] if len(parts) > 2 else ""
