"""Prints the rules, the unfinished climbs and the handoff."""
import os, time

from hook import HookInput
from mission.facts import Stage
from mission.handoff import handoff
from mission.loops import brief
from mission.session.rules import RULES
from mission.stage import standing, text
from plugin_link import refresh
from project import ConfigBroken, project
from state import STATE, StateFile, session_file
from subagent_model import subagent_model

MAX_CLIMBS = 2500
MAX_OUTPUT = 9800  # Claude Code replaces longer hook output with a short preview.


def session(call: HookInput) -> None:
    # A session started with --agent already has a role, so it is not the lead.
    if call.agent_type:
        return
    refresh()
    pin = session_file(call.session, StateFile.HANDOFF)
    if not call.compacted:  # After a compaction the current directory may have moved.
        pin.unlink(missing_ok=True)
        session_file(call.session, StateFile.STARTED_IN).write_text(str(call.session.cwd))
    out = RULES
    f = handoff(call.session)
    try:
        project(call.session.cwd)
        pin.write_text(str(f))
    except ConfigBroken as e:
        out += f"\nThe omc-slim config is broken, so its settings are ignored and workers are refused. Tell the user: {e}"
    for old in STATE.iterdir():
        if time.time() - old.stat().st_mtime > 30 * 86400:
            old.unlink(missing_ok=True)
    if (agents := subagent_model(os.environ)).forced:
        out += f"\nBy the user's settings {agents}. This includes the omc-slim reader, and passing `model` has no effect."
        if not agents.default:
            out += " Tell the user once that /omc-slim:setup fixes this."
    loops = brief(call.session.cwd)
    if loops.problem:
        out += f"\n`climb brief` failed: {loops.problem}"
    if loops.text:
        out += ("\nThis project has an improvement loop in progress. To go on with it, load the omc-slim:climb skill, and do not repeat what failed.\n"
                + loops.text[:MAX_CLIMBS] + ("\n[Cut. Run `climb brief` for the rest.]" if len(loops.text) > MAX_CLIMBS else ""))
    now = standing(call.session)
    if now.stage not in (Stage.NONE, Stage.DONE):
        out += "\nThe mission of this session:\n" + text(now)
    if f.is_file():
        body = f.read_text(errors="replace")
        out += (f"\nMission state from {f}. If you talk to the user, you are the lead: load the omc-slim:mission skill "
                "before continuing this mission. If another session briefed you, follow that brief and leave this file alone. "
                "Check the state against live facts before acting.\n\n")
        # Counted as JavaScript does, where an emoji has length 2.
        room, raw = MAX_OUTPUT - len(out.encode("utf-16-le")) // 2 - 100, body.encode("utf-16-le")
        out += body if len(raw) <= 2 * room else raw[:2 * room].decode("utf-16-le", "ignore") + f"\n[Cut at {room} of {len(raw) // 2} characters. Read the rest in the file.]"
    print(out)
