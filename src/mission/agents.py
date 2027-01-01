"""Records when workers and reviewers start and end."""
from hook import AgentId
from mission.facts import Asked, Checked, Ended, Role, Started, add, mission, read
from mission.files import fingerprint, saved
from repository import Root
from state import Session
from versions import Commit
from worker import Passed


def started(session: Session, agent: AgentId, role: Role) -> None:
    add(session, Started(agent=agent, role=role))


def ended(session: Session, agent: AgentId, role: Role, passed: Passed | None = None) -> None:
    """PASSED is the project check that the finish gate just ran without an error, if any."""
    open_now = mission(read(session))
    root = open_now.opened.root if open_now else Root("")
    now = saved(root) if root and (role is Role.REVIEWER or passed) else Commit("")
    add(session, Ended(agent=agent, role=role, seen=now if role is Role.REVIEWER else Commit("")))
    # A check in another worktree says nothing about these files. Asked after saving, so the saved files are the checked ones.
    if passed and now and passed.root == root and passed.still_true():
        add(session, Checked(command=passed.command, exit_code=0, asked=Asked.PROJECT, files=fingerprint(session, root, now)))
