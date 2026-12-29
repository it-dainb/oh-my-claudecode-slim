# omc-slim

**Your coding agent says "done". omc-slim asks for proof.**

A small Claude Code plugin that turns one session into a disciplined team: a lead that plans, workers that build, a reviewer that did not write the code, and hooks that notice when a step was skipped.

    git clone https://github.com/it-dainb/oh-my-claudecode-slim.git
    claude --plugin-dir ./oh-my-claudecode-slim

Then give it a goal:

    /omc-slim:mission Add multi-currency support to billing. Done when every total matches the ledger.

## Why you want it

| You know this moment | With omc-slim |
|---|---|
| "All tests pass", but the tests never touched the change | `mission prove` takes the change out and shows whether the check fails without it |
| A worker changes a function and breaks its callers | When a worker stops, a hook lists the uses of what it changed and runs your project's check |
| The context is compacted and the agent forgets the plan | The goal, the decisions and the next step are loaded again |
| An overnight loop reports progress that is only noise | `climb` keeps score itself and rejects gains below noise |
| The code works, but nobody wants to maintain it | Every agent gets the same rules: organized by feature, one job per file, named types for fixed values |

## What you get

**Finished means checked.** Hooks record what really happened: launches, reports, checks and reviews. When the lead tries to stop with a step missing, it is sent back once and told which one. What stays unproven or skipped is named in the summary to you.

**A fresh pair of eyes.** The reviewer starts without the history of the work and reads the whole change. Workers do one task each, and a brief without a goal and a finish line is refused.

**Loops you can leave alone.** `/omc-slim:climb` improves a score step by step, for software and for AI. It locks the evaluation, saves every version, remembers what failed, and goes on until the target is reached, progress is flat, or it is paused with a reason.

**The right model for each job.** Haiku reads. Sonnet builds, researches and reviews. You choose the lead.

**Long jobs without babysitting.** `jobwait` watches a local or remote job outside the model and wakes the session once, when the job is done, failed or stalled.

## Tested, including the bill

We gave five new Python tasks to real models, twice each, with version 0.6 and with version 0.5, which had neither the mission stages nor the typing rule.

| 10 runs per version | 0.5 | 0.6 |
|---|---|---|
| Blind AI reviewer would rather maintain it | 0 of 10 | **10 of 10** |
| Medium findings in the blind review | 48 | **20** |
| Public functions with all types | 6% | **100%** |
| Strict type errors per 100 lines | 23.5 | **1.2** |
| Failed hidden tests, of 154 | 0 | 0 |
| Model cost | **$8.10** | $9.73 |

Version 0.6 costs 20% more on average and writes about a third more code. A later change to that code was not cheaper either. You pay for code that is easier to read and maintain, not for a smaller bill. The tasks were small, and we wrote them ourselves. Large existing projects are not measured yet.

## Is it for you?

**Yes,** if you hand over work that takes more than one sitting, run long training or evaluation jobs, or have to live with the code afterwards.

**Not yet,** if you mostly make quick edits. Work without a worker skips the stages, so there is little to gain.

## Good to know

- You need Claude Code, Python 3 and git. It is tested on Linux.
- It runs next to your project and adds no service and no Python packages.
- If you use `oh-my-claudecode`, disable it in that project first, so that two sets of hooks do not run together. omc-slim is a separate plugin and does not need it.
- The checks make shortcuts visible. They cannot make a wrong test right, so read the summary.

Settings, limits, code layout and tests are in the [reference](docs/reference.md).
