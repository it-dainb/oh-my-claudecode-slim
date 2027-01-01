# omc-slim reference

Settings, code layout, limits and tests. The [README](../README.md) explains what the plugin is for.

## Parts

- **Agents:** `reader` (Haiku), and `worker`, `researcher` and `reviewer` (Sonnet). Each loads only the tools it needs and starts at about 6K tokens.
- **Launch gate:** a hook refuses a worker brief without `Goal:` and `Done when:`, an omc-slim agent with a `name`, and a new worker while HANDOFF.md is too long or missing three finished workers.
- **Finish gate:** when a worker stops, a hook lists uses of the functions it changed and runs the project's check. It sends the worker back at most twice.
- **Missions:** a mission opens when you type `/omc-slim:mission TEXT`, when Claude loads that skill, or when the first worker starts. It gets an ID such as `m-20270102-1` and closes when it is done. New text opens a new mission, unless agents of the open one still run.
- **Align:** the launch gate also refuses the first worker until `## Goal` of HANDOFF.md holds `Goal:` and `Done when:`. `mission skip align "why"` is the way out. No hook can judge whether the questions were good or the goal is what you meant, so read the ALIGNED notice.
- **Mission stages:** hooks record launches, reports and checks. From these facts omc-slim works out what is missing: align, work, check, review or close. The lead is sent back once per new state, also for an open step under `## Next` of a handoff that was written during the mission. One worker needs a passed check only. `mission prove` shows that a check fails without the change.
- **Notices:** see below.
- **Code structure:** the lead, workers and the reviewer get `src/structure/principle.md` when they start: package by feature, one job per file. A file becomes a folder when a change would give it a second job. Every value with a fixed meaning has a named type, in every language. Edit that one file to change the rule for all of them.
- **Loop gate:** when a session stops in the middle of a climb, a hook sends it back until the climb is DONE, FLAT or paused with a reason. It does so once per new step, and never while background work is running.
- **Mission memory:** HANDOFF.md is loaded at session start and after compaction, up to 8,000 characters.
- **`jobwait`:** waits for a local or SSH job and wakes the lead once with done, failed, stalled or unknown.
- **`/omc-slim:mission`:** the working rules for the lead.
- **`/omc-slim:climb` and `climb`:** loops that improve a score or bring failures to zero, for software and for AI. The command locks the evaluation, saves every version, rejects gains below noise or from one group, and reports unseen scores. Unfinished climbs, failed ideas and lessons are loaded at session start and after compaction.
- **`/omc-slim:refactor [path]`:** brings a whole project or one path to the code structure principle. It needs one approval, keeps its list in `plan.md`, and can go on in a later session.
- **`/omc-slim:setup` and `slim-setup`:** show which user settings work against omc-slim or cost more than needed, and change the approved ones after a backup. They set the model of the main session and of the subagents only when the user picks one, and replace the status line only on request. They never touch permissions or tokens.

## Notices

Hooks write these, not the model. The same state is shown once.

| Status | When |
|---|---|
| STARTED | A mission opens |
| ALIGNED | The goal is recorded, or changed later. A clear request that is finished in one turn without workers does not get this notice |
| RUNNING | The turn ends while an agent or a background job runs. Names what it waits for |
| NEEDS YOU | A question or options are open, the mission or climb is paused, a climb is flat, the lead stopped again after it was sent back, or nothing was changed or checked |
| DONE | The last check passed on exactly these files, the review is in where it is required, and no next step is open. A climb: the target is reached |

NEEDS YOU and DONE also send a desktop notification (OSC 777) and a bell. Whether you see or hear them depends on your terminal.

`mission status` shows where the open mission stands and the newest log line of each job that `jobwait --log` watches. `mission status ID` shows another mission, and `mission list` shows all of the project. Type `! mission status` to run it without the model.

## Status line

`/omc-slim:setup` offers it as `hud`. It reads what Claude Code gives a status line and the records in `.slim/`, uses no model, and runs every 10 seconds.

    shop main · Opus 5.6 medium · ctx 110K/250K 44% · 5h 83% resets 58m · week 27%
    Add currencies · m-20270102-1 · RUNNING · 2 of 3 agents back · 14m
    ! 5h limit full in about 50m at this pace, 8m before the reset

| Row | Shows |
|---|---|
| Always | Folder and branch, model and effort, context against the size at which Claude Code compacts, plan limits. Without plan limits the cost of the session at list price |
| With a mission or climb of this session | Its state. WORKING means that the turn has not ended. DONE goes away with your next message |
| Warning | A limit that ends before its reset, from 50% used and at the average pace since its start. Context from 85%. A cache of 50K tokens or more that has expired, or with a lifetime of one hour expires within 10 minutes |

It counts the workers and reviewers of omc-slim only. After you interrupt a turn it shows WORKING until the next turn ends, because Claude Code runs no hook then. A status line in the settings of a project wins over this one.

The settings name the link `omc-slim-plugin` in `~/.claude`. The first session after an update points it to the new version. When the status line is empty, `/omc-slim:setup` finds a missing link and repairs it. To remove the status line, delete `statusLine` from `~/.claude/settings.json`, then the link. Do that before you uninstall the plugin.

## Setup

`/omc-slim:setup` covers the points below. This is the background.

Disable `oh-my-claudecode` in that project first, so that both sets of hooks do not run together. This also turns off its git-guardrails hook.

Set one fast check per project in `~/.claude/omc-slim.json`:

    {"/path/to/project": {"check": "pytest -q tests/fast", "handoff": ".omc/v14/HANDOFF.md"}}

Cache lifetimes need no settings on a Claude subscription. The lead uses one hour and subagents use 5 minutes by default. An agent file can choose one hour with `cacheTtl: 1h` under `experimental:`, and a global `subagentPromptCacheTtl` would override that choice. On usage credits or an API key the lead defaults to 5 minutes, so set `"promptCacheTtl": "1h"` there.

Two variables set the model of the subagents, and setup offers them as one choice:

| Choice | `CLAUDE_CODE_SUBAGENT_MODEL` | `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` | Reader (names Haiku) | Agents that name Opus | Agents that name no model |
|---|---|---|---|---|---|
| `agents-own` | `sonnet` | not set | Haiku | Opus | Sonnet |
| `agents-sonnet` | `sonnet` | `1` | Sonnet | Sonnet | Sonnet |

The force variable without a model puts every agent on the model of the main session. It needs Claude Code 2.1.257 or later. Setup changes the user settings only, and tells you when your shell or a project sets other values. A hook that sets `effort` on Agent launches also overrides the agent files.

With ponytail installed, set `PONYTAIL_SUBAGENT_MATCHER` to `^(?!omc-slim:)`. The worker already carries the ponytail rules it needs.

With cache-tax installed, give it the prices of the 5.6 models. Version 2.6.3 lacks them, and without a price its spending limit for a break does not work. Keep `autoWarm` on and `pingFloor` at 2. Set `headless` to `send` only for scripts that resume old sessions, because the default asks before a costly cold start and a script cannot answer.

## Layout

    src/climb/        improvement loops: command, loop, scoring, ledger, locks, changes, report
    src/mission/      the lead: session, opening, align, launch, handoff, facts, stage, evidence, stop, notices, history
    src/hud/          the status line: reading, always, work, warnings, layout
    src/notice/       what the user reads: text, alert, and showing each state once
    src/slim_folder.py  the folder .slim of a project
    src/versions/     saves the files as a git commit without touching the branch
    src/worker/       one worker: changes, callers, finish
    src/structure/    the code structure principle
    src/setup/        fits the settings of the user: advice, settings, command (arguments, show, apply, check)
    src/claude_home.py  where Claude Code keeps the files of the user
    src/plugin_link.py  the link that the status line starts from
    src/turn.py       how the last turn of a session ended
    src/hook.py       turns the input of a hook into types
    src/record.py     turns raw data into typed records and refuses what does not fit
    src/project.py    settings of a project
    src/repository.py git for the hooks
    src/shell.py      runs a check command
    src/console.py    prints file names of any bytes
    src/state.py      small files the hooks keep per session
    src/subagent_model.py  which model the two variables of Claude Code give the subagents

`agents/`, `skills/`, `hooks/` and `bin/` are fixed by Claude Code. They hold texts and entry points. `bin/jobwait` is a complete shell script.

## Limits

- The gate needs a git repository and does not see gitignored files.
- It finds uses by name, so common names give extra results and dynamic calls are missed. JavaScript arrow functions and changed decorators are not traced.
- Two workers in one tree are blamed for each other's edits. Give each worker its own worktree.
- Uncommitted edits already in a file count as the worker's when it lists changed functions.

- The mission facts belong to one session on one machine. A new session continues from HANDOFF.md and opens its own mission. Without git nobody can tell whether files changed after a check, so DONE says that, and `mission prove` does not work. Edits inside a git submodule are not seen.
- `mission prove` cannot show that a command fails for the right reason. The lead and the reviewer read that.
- `mission check` runs the command as the agent, so the usual permission prompts apply.

- `climb` makes shortcuts visible but cannot prevent them. An agent can still relock, or read held-out data. The ledger lists every relock and the files changed with it.
- `climb` needs a git repository. It saves untracked files that are not ignored, so keep secrets and data in `.gitignore`. It names the ignored files at the start, because it sees changes in them only with `--lock`. It does not see changes inside submodules or in files marked `assume-unchanged`.
- Missions and climbs are stored in `.slim/` of the main repository, or of the folder where the session started. Git ignores it, so a clone or another host does not have it. `git clean -fdx` deletes it. Hooks never delete a mission file.
- When `.slim/` cannot be written or git tracks it, you are told once and the session goes on without a mission.
- Climbs made before 0.10.0 are in `.git/climb`. Move them with `mkdir -p .slim && mv .git/climb .slim/climbs`. A mission that is open during the update is not carried over.
- Two missions of one project share one HANDOFF.md, and a hook cannot see who wrote it. While another mission was active after yours opened, its goal and next step are not taken from there when a turn ends. A worker launch still uses it.
- A goal left in HANDOFF.md from earlier work also passes the launch gate. The ALIGNED notice shows it, so object when it is old.

## Headless use

`claude -p` stops background agents 10 minutes after the last turn of the lead, and their results are lost. Set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` so it waits for them.

## Tests

- `bash tests/test.sh` checks the hooks, `jobwait`, `climb` and the mission stages in under a minute. Each script in `tests` also runs alone.
- `bash tests/types.sh` runs mypy in strict mode. It needs `uvx`.
- `bash tests/e2e/run.sh` runs the installed Claude Code against a scripted API in a container with no network and no credentials. It needs Docker and costs nothing.
- `bash tests/live/run.sh` gives a small task to real Claude in a container that has only this plugin. It costs model usage, and `BUDGET` caps it at $2 by default. `run.sh PROJECT "PROMPT"` does the same on a copy of a project.

The live test needs its own token. Run `claude setup-token` in your own terminal and save the token to `~/.config/omc-slim/token`. Claude can read that token and use the network inside the container, so do not copy in a project whose data must stay on this machine.
