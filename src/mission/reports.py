"""Which agents of a mission have reported."""
from hook import AgentId
from mission.facts import Ended, Fact, Role, Started

RUNNING = float("inf")


def first_reports(facts: list[Fact], *roles: Role) -> dict[AgentId, float]:
    """Each agent with one of these roles, with the time of its first report, or RUNNING. Later rounds of the same agent are fixes."""
    out = {f.agent: RUNNING for f in facts if isinstance(f, Started) and f.role in roles}
    for f in reversed(facts):
        if isinstance(f, Ended) and f.role in roles:
            out[f.agent] = f.at
    return out


def running(facts: list[Fact], *roles: Role) -> int:
    return sum(t == RUNNING for t in first_reports(facts, *roles).values())
