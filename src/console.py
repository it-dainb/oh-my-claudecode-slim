"""Prepares the output of the hooks and commands."""
import io, sys


def accept_any_name() -> None:
    """A file name may hold any bytes. Print them escaped instead of failing."""
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="backslashreplace")
