"""Hashes locked paths."""
import hashlib, os
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import NewType

from repository import RepoFile

Digest = NewType("Digest", str)
Locks = dict[RepoFile, Digest]


def digest(paths: Iterable[RepoFile]) -> Locks:
    """One hash per locked path. Python caches do not count."""
    out: Locks = {}
    for p in paths:
        h = hashlib.sha256()
        files = sorted(inside(p)) or [Path(p)]
        for f in files:
            h.update(os.fsencode(f) + b"\0" + (f.read_bytes() if f.is_file() else b"missing"))
        out[p] = Digest(h.hexdigest()[:16])
    return out


def inside(folder: str) -> Iterator[Path]:
    for d, _, names in os.walk(folder, followlinks=True):
        if "__pycache__" not in Path(d).parts:
            yield from (Path(d, f) for f in names)
