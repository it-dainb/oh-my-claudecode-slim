"""Says what the user must know about a result: whether it was checked, proven or changed later."""
from mission.facts import Asked, Briefed, Checked, Ended, Fact, Fingerprint, Method, Proved, Role
from mission.files import Change, changed
from repository import GitFailed, Root
from state import Session
from versions import Commit

HOW = {
    Method.REVERTED: ", and it fails without the change.",
    Method.REMOVED: ". It fails when the new files are removed, which does not show that their behaviour is tested.",
    Method.BROKEN: ", and it fails after a deliberate break.",
}


def last_check(facts: list[Fact], files: Fingerprint, tracked: bool) -> Checked | None:
    """The newest check that saw exactly these files. Once the lead has chosen a check for the goal, the project check no longer counts.
    Files that git does not track cannot be compared, so there a check counts until a worker reports after it."""
    if tracked and not files:  # Files that could not be saved match nothing.
        return None
    checks = [f for f in reversed(facts) if isinstance(f, Checked)]
    chosen = [f for f in checks if f.asked is Asked.LEAD]
    reported = max((f.at for f in facts if isinstance(f, Ended) and f.role is Role.WORKER), default=0)
    return next((f for f in chosen or checks if f.files == files and (tracked or f.at >= reported)), None)


def result(session: Session, root: Root, facts: list[Fact], change: Change, check: Checked | None, now: Commit) -> tuple[str, ...]:
    out = []
    if check and not check.exit_code:
        proof = next((f for f in reversed(facts) if isinstance(f, Proved) and f.files == check.files and f.command == check.command), None)
        out.append(f"`{check.command[:150]}` passed" + (" on the final files" if root else "") + (HOW[proof.method] if proof and proof.fails_without_change else ". Nothing shows that it can fail (unproven)."))
        if not root:
            out.append("Without git nobody can tell whether files changed after it.")
    if check and check.exit_code:
        out.append(f"The last check failed: `{check.command[:150]}` ended with exit {check.exit_code}.")
    if not check and change is not Change.NO:
        out.append("No check has passed on these files.")
    if change is Change.NO:
        out.append("The mission changed no project file.")
    seen = [f.seen for f in facts if isinstance(f, Ended) and f.seen]
    try:
        later = changed(session, root, seen[-1], now) if seen and now else []
    except GitFailed:
        later = []
        out.append("Nobody can tell what changed after the review, because git no longer has that version.")
    if later:
        out.append(f"Changed after the review: {', '.join(later[:5])}{' and more' if len(later) > 5 else ''}.")
    other = sorted({f.root for f in facts if isinstance(f, Briefed)} - {root})
    if other:
        out.append(f"Workers were also started in {', '.join(other[:3])}. Nothing there was checked.")
    return tuple(out)
