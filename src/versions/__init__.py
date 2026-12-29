"""Saves the working tree as a git commit. Nothing here changes a file, the branch or the index of the user."""
from versions.git import git
from versions.save import Commit, save

__all__ = ["Commit", "git", "save"]
