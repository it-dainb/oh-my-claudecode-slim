# omc-slim

**Your coding agent says "done". omc-slim asks for proof.**

A small Claude Code plugin that turns one session into a disciplined team: a lead that plans, workers that build, a reviewer that did not write the code, and hooks that notice when a step was skipped.

Install it inside Claude Code:

    /plugin marketplace add it-dainb/oh-my-claudecode-slim
    /plugin install omc-slim@omc-slim

Start a new session and let it fit your settings to the plugin. It shows every change with its reason and makes only the ones you approve:

    /omc-slim:setup

Then give it a goal:

    /omc-slim:mission Add multi-currency support to billing. Done when every total matches the ledger.

## Why you want it

| You know this moment | With omc-slim |
|---|---|
| "All tests pass", but the tests never touched the change | `mission prove` takes the change out and shows whether the check fails without it |
| A worker changes a function and breaks its callers | When a worker stops, a hook lists the uses of what it changed and runs your project's check |
| The context is compacted and the agent forgets the plan | The goal, the decisions and the next step are loaded again |
| You have to ask "is it still running?" | A notice tells you when a mission starts, what it waits for, when it needs you and when it is done |
| It builds the wrong thing, quickly | Before it builds, the agent asks only what would change the work. Work that needs a team starts with a goal and a finish line you can see |
| An overnight loop reports progress that is only noise | `climb` keeps score itself and rejects gains below noise |
| The code works, but nobody wants to maintain it | Every agent gets the same rules: organized by feature, one job per file, no overcrowded folders, named types for fixed values |

## What you get

**Finished means checked.** Hooks record what really happened: launches, reports, checks and reviews. When the lead tries to stop with a step missing, it is sent back once and told which one. What stays unproven or skipped is named in the summary to you.

**A goal you have seen.** Clear requests start at once. Partly clear ones get at most three questions, each with a recommended answer. Without a goal you get options, not code. A worker cannot start before the goal is written down.

**Status without asking.** Each mission has an ID and tells you in a few lines where it stands. Your terminal rings only when it needs you or is done. `! mission status` shows the newest log line of each running job. An optional status line shows your plan limits, the context and the mission at all times, and warns you when a limit or the context runs out soon, or a large cache expires.

**A fresh pair of eyes.** The reviewer starts without the history of the work and reads the whole change. Workers do one task each, and a brief without a goal and a finish line is refused.

**Loops you can leave alone.** `/omc-slim:climb` improves a score step by step, for software and for AI. It locks the evaluation, saves every version, remembers what failed, and goes on until the target is reached, progress is flat, or it is paused with a reason.

**Old projects, brought into shape.** `/omc-slim:refactor` surveys the whole project, shows you one plan, then works through it module by module. Behaviour is held by tests before anything moves, and a module that cannot be held is left alone and reported.

**The right model for each job.** Haiku reads. Sonnet builds, researches and reviews. You choose the lead.

**Long jobs without babysitting.** `jobwait` watches a local or remote job outside the model and wakes the session once, when the job is done, failed or stalled.

## Is it for you?

**Yes,** if you hand over work that takes more than one sitting, run long training or evaluation jobs, or have to live with the code afterwards.

**Not yet,** if you mostly make quick edits. There is little to gain on those.

## Good to know

- You need Claude Code, Python 3 and git. It is tested on Linux.
- It runs next to your project and adds no service and no Python packages.
- The install covers all your projects. For one project only, run `claude plugin install omc-slim@omc-slim --scope project` in its folder instead.
- If you use `oh-my-claudecode`, disable it wherever omc-slim is active, so that two sets of hooks do not run together. omc-slim is a separate plugin and does not need it.
- Workers, checks and an independent review use more tokens than a quick answer. Use it for work where a mistake costs more.
- The checks make shortcuts visible. They cannot make a wrong test right, so read the summary.

Settings, limits, code layout and tests are in the [reference](docs/reference.md).
