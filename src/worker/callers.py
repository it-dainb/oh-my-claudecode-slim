"""Searches the unchanged files for uses by name."""
from repository import RepoFile, Root, git


def callers(root: Root, names: list[str], files: list[RepoFile]) -> list[str]:
    """One text per name with the places in unchanged files that use it."""
    out = []
    for n in names[:20]:
        hits = [h for h in git(root, "grep", "-nIwF", n).splitlines() if h.split(":", 1)[0] not in files]
        if hits:
            out.append(f"{n}: {len(hits)} use(s) in unchanged files\n" + "\n".join("  " + h[:160] for h in hits[:6]))
    return out
