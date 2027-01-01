"""The scores of one run."""
from enum import IntEnum
from typing import NewType

ItemId = NewType("ItemId", str)  # "group/item" or "group/class/item"
Group = NewType("Group", str)          # items that stand or fall together
ItemClass = NewType("ItemClass", str)  # empty when the id of an item names none
Scores = dict[ItemId, float]     # higher is always better


class Direction(IntEnum):
    """Turns a printed score into one where higher is better, and back."""
    HIGHER = 1
    LOWER = -1


def group_of(item: ItemId) -> Group:
    return Group(item.split("/", 1)[0])


def class_of(item: ItemId) -> ItemClass:
    parts = item.split("/")
    return ItemClass(parts[1] if len(parts) > 2 else "")
