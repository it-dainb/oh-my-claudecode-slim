"""Entry point of the omc-slim hooks. Each event is handled by a module in src."""
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True  # The plugin folder stays as it was installed.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from console import accept_any_name
from hook import Event, HookInput, parse
from mission import Role, ended, hold, launch, open_by_skill, session, started
from structure import show
from worker import start, stop


def handle(event: Event, call: HookInput) -> None:
    match event:
        case Event.SESSION:
            session(call)
        case Event.STRUCTURE:
            show(call)
        case Event.OPEN:
            open_by_skill(call)
        case Event.LAUNCH:
            launch(call)
        case Event.HOLD:
            hold(call)
        case Event.WORKER_START:
            started(call.session, call.agent_id, Role.WORKER)
            start(call)
        case Event.WORKER_STOP:  # `stop` ends the program when it sends the worker back.
            ended(call.session, call.agent_id, Role.WORKER, stop(call))
        case Event.REVIEWER_START:
            started(call.session, call.agent_id, Role.REVIEWER)
        case Event.REVIEWER_STOP:
            ended(call.session, call.agent_id, Role.REVIEWER)


if __name__ == "__main__":
    accept_any_name()
    asked, raw = Event(sys.argv[1]), json.load(sys.stdin)
    try:
        handle(asked, parse(raw))
    except Exception as e:
        print(f"omc-slim {asked.value} hook broke: {e!r}. No check ran. Put this in your report.", file=sys.stderr)
        # Exit 2 makes the worker see this once. Without a clear stop_hook_active it could loop.
        sys.exit(2 if asked is Event.WORKER_STOP and raw.get("stop_hook_active") is False else 1)
