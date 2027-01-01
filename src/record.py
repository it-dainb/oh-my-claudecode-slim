"""Turns raw data, such as parsed JSON, into typed records and refuses what does not fit."""
from collections.abc import Mapping
from dataclasses import is_dataclass
from enum import Enum
from pathlib import Path
from typing import Any, NewType, TypeVar, get_args, get_origin, get_type_hints

T = TypeVar("T")


class Mismatch(ValueError):
    """The data does not have the declared type."""


def build(kind: type[T], raw: object) -> T:
    """A record of this dataclass or named tuple. Unknown, missing and wrongly typed fields are refused."""
    if not isinstance(raw, Mapping):
        raise Mismatch(f"{kind.__name__} needs named fields, not {type(raw).__name__}")
    hints = get_type_hints(kind)
    if extra := raw.keys() - hints.keys():
        raise Mismatch(f"{kind.__name__} has no field {', '.join(sorted(map(str, extra)))}")
    try:
        return kind(**{k: value(hints[k], v) for k, v in raw.items()})
    except TypeError as e:
        raise Mismatch(str(e)) from e


def value(kind: Any, raw: Any) -> Any:
    """RAW as the declared type of one field."""
    while isinstance(kind, NewType):
        kind = kind.__supertype__
    if kind is Any:
        return raw
    if get_origin(kind) is dict and isinstance(raw, dict):
        key, item = get_args(kind)
        return {value(key, k): value(item, v) for k, v in raw.items()}
    if get_origin(kind) is list and isinstance(raw, list):
        return [value(get_args(kind)[0], x) for x in raw]
    if isinstance(kind, type) and get_origin(kind) is None:
        if issubclass(kind, Enum):
            try:
                return kind(raw)
            except ValueError as e:
                raise Mismatch(str(e)) from e
        if is_dataclass(kind):
            return build(kind, raw)
        if issubclass(kind, tuple) and isinstance(raw, list):  # JSON has no named tuples.
            return build(kind, dict(zip(kind.__annotations__, raw, strict=True)))
        if kind is Path and isinstance(raw, str):
            return Path(raw)
        if kind is float and type(raw) is int:
            return float(raw)
        if type(raw) is kind:
            return raw
    raise Mismatch(f"{raw!r:.60} is not {getattr(kind, '__name__', kind)}")
