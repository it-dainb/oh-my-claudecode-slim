"""What the lead of a mission needs: its rules, its handoff, the stage it is in, and the gates on launching and stopping."""
from mission.agents import ended, started
from mission.facts import Role
from mission.command import main
from mission.launch import launch
from mission.opening import open_by_skill
from mission.session import session
from mission.stop import hold

__all__ = ["Role", "ended", "hold", "launch", "main", "open_by_skill", "session", "started"]
