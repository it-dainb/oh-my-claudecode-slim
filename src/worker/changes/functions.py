"""Finds the functions that a diff touches."""
import re

from repository import RepoFile, Root, git
from versions import Commit

DEF = re.compile(r"^(\s*)(?:[\w@]+\s+)*?(?:def|function|func|fn|class)\s+(?:\([^)]*\)\s*)?(\w{3,})")


def changed_functions(root: Root, base: Commit, files: list[RepoFile]) -> list[str]:
    """Names of the existing functions or classes that enclose each changed line."""
    names: set[str] = set()
    for f in files:
        old = git(root, "show", f"{base}:{f}").splitlines()
        diff = git(root, "diff", "--no-ext-diff", "--no-textconv", "-U0", base, "--", f)
        for h in re.finditer(r"^@@ -(\d+)(?:,(\d+))? .*\n((?:[-+\\].*\n?)*)", diff, re.M):
            at, count = int(h[1]), int(h[2] or 1)
            # An insertion belongs to the block its own indentation puts it in.
            lines = [(i, old[i]) for i in range(at - 1, min(at - 1 + count, len(old)))] if count else [(at, next((x[1:] for x in h[3].splitlines() if x[1:].strip()), ""))]
            for i, text in lines:
                if not text.strip():
                    continue
                m = DEF.match(text) if count else None
                indent = len(text) - len(text.lstrip())
                # Climb to ever smaller indents, so a nested sibling function is not taken for the parent.
                for up in reversed(old[:i]):
                    if m or not indent:
                        break
                    width = len(up) - len(up.lstrip())
                    if up.strip() and width < indent:
                        indent, m = width, DEF.match(up)
                if m:
                    names.add(m[2])
    return sorted(names)
