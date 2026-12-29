"""Runs git for the version store."""
import os, subprocess, sys
from collections.abc import Mapping


def git(*args: str, env: Mapping[str, str] | None = None, must: bool = False) -> str:
    """The output, or an empty text when git fails. With MUST a failure ends the program."""
    r = subprocess.run(["git", *args], capture_output=True, text=True, errors="surrogateescape", env={**os.environ, **(env or {})})
    if r.returncode and must:
        sys.exit(f"git {args[0]} failed, so the version cannot be saved. Nothing was recorded.\n{r.stderr[-800:]}")
    return r.stdout.rstrip("\n") if r.returncode == 0 else ""
