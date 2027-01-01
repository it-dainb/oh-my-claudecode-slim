"""Settings of Claude Code itself."""
from setup.advice.change import Change, Remove, Topic, Weight, section
from setup.settings import Json

COMPACT_AT = 250_000


def changes(data: Json) -> list[Change]:
    env, out = section(data, "env"), []
    if data.get("subagentPromptCacheTtl") == "1h":
        out.append(Change(Topic.SUBAGENT_CACHE, Weight.OPTION, ("subagentPromptCacheTtl",), Remove.KEY,
                          "A one-hour cache write costs 2 times the input price, a five-minute write 1.25 times. Most workers finish without a long wait."))
    window = data.get("autoCompactWindow")
    if not isinstance(window, int) or window > COMPACT_AT:
        out.append(Change(Topic.COMPACT, Weight.OPTION, ("autoCompactWindow",), COMPACT_AT,
                          "Every call sends the whole context again, so long sessions get expensive. Earlier compaction costs less and loses details sooner. "
                          "omc-slim loads HANDOFF.md again afterwards. A window saved for one model with /autocompact still wins."))
    if "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS" not in env:
        out.append(Change(Topic.HEADLESS, Weight.OPTION, ("env", "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS"), "0",
                          "Only for `claude -p`: it waits for background workers without a limit. By default it drops them after 10 minutes. A stuck worker would then keep it waiting."))
    return out


def notes(data: Json) -> list[str]:
    before = str(section(data, "hooks").get("PreToolUse"))
    if "updatedInput" in before and "effort" in before:
        return ["A PreToolUse hook sets the effort of every agent, so the effort in the omc-slim agent files is ignored. Other agents may rely on that hook."]
    return []
