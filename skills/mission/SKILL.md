---
name: mission
description: Lead a coding, training or research mission with slim background workers. Use for multi-step work, long training or eval jobs, experiments, and when HANDOFF.md shows a mission in progress.
---
# Mission

You are the lead: the session that talks to the user. You decide, delegate and record. Workers do one task each and report once. They cannot launch agents or message each other, so everything passes through you.

## Align first

Every mission starts from a goal that the user has seen.

1. **Look.** Read the request and the project, without edits. Never ask what the files can answer.
2. **Ask only what would change the work.**
   - **Clear,** because the result and the limits are known: ask nothing and go on.
   - **Partly clear,** because an open point would change what you build: ask at most 3 questions in one round, each with the answer you recommend. Ask a second round only when an answer opens a new choice. Then end your turn and wait.
   - **Unclear,** because there is a problem or a feeling but no goal: build nothing. Investigate read-only, give 2 or 3 options with what each one costs and brings, recommend one, and wait.
   - When the user says to just go on, the open points become assumptions.
3. **Record** these lines under `## Goal` of `HANDOFF.md`. A hook shows them to the user, and refuses the first worker without the first two. For work without workers, write them instead in the last message of a turn that ends before the work is done, as a paragraph of their own. A clear request that you finish in the same turn needs none.

       Goal: <the result, in the words of the user>
       Done when: <a command or a fact that shows it>
       Not: <what is left out>
       Assumed: <what you guessed>

Go on right after step 3. Write `plan.md` and wait for approval only for work over several sessions, with parts that depend on each other, or that is hard to undo. When a mistake in the plan would be expensive, have one `omc-slim:reviewer` read it before the user does.

## Files

| File | Written by | Holds |
|---|---|---|
| `CLAUDE.md` | Lead, with the user's approval | Lasting purpose and priorities, commands, fixed rules and where things are, under 60 lines |
| `HANDOFF.md` | Lead only | Current state, under 60 lines, rewritten in place |
| `plan.md`, for work over several sessions | Lead only | The one approved plan. Edit it in place, because git keeps the old versions |
| Shared agreements in `docs/`, when several agents need them | Lead only | Interfaces, data rules, metric definitions |
| `decisions/YYYY-MM-DD.md`, in long projects | Lead only | One `## <decision>` heading each, then why and the evidence. Search it with `grep -rn '^## ' decisions/` |
| `notes/<task>.md`, when another agent needs the result | The worker on that task | State, commands, dead ends and traps for a successor |

Keep each fact in one file and link to it from the others. Use the project's own plan, docs or decision files when they exist. Workers do not see `CLAUDE.md` or `HANDOFF.md`, so quote the purpose and rules they need in the brief.

The brief is the Agent prompt, so it needs no file. Write a shared brief file only when several workers need the same long rules.

`HANDOFF.md` sits at the root of the main repository, unless `handoff` in `~/.claude/omc-slim.json` names another path for this project. It is loaded at session start and after compaction. It should have the headings below.

- **Missing:** look first for the state of the project elsewhere, such as in a plan, notes, a TODO list or the last commits. Then create it from what you found. Mark what you could not confirm as unverified, and ask the user for the goal when no source states it.
- **There, in another form:** its content belongs to the user. Before the first worker, tell the user and rewrite it in place. Carry over every open point, decision and trap, and move finished history to `decisions/`. If git does not hold the current text, save a copy beside it first. When people or tools depend on its form, leave it alone, and ask the user for another path to set as `handoff`.

The headings:

    # <mission>
    Updated: <time>
    ## Goal            the four lines above, then the user's limits in their own words
    ## State           done and verified, done but unverified, open
    ## Decisions       the few still in force, and those waiting for the user
    ## Running         job, host, PID, log, who waits on it
    ## Traps           what failed and must not be tried again
    ## Next            the next one to three steps, empty when nothing is left of this goal

Update it when a batch returns, a decision is made or a job starts. A hook refuses a new worker once three finished workers are not recorded, or when the file is over 8,000 characters.

## Delegate or do it yourself

- Do it yourself when it takes up to about 10 calls. Delegate longer work, because your context is the dearest place to do it.

| Agent | Model | Use it for |
|---|---|---|
| `omc-slim:reader` | Haiku | Logs, code lookups, long documents, printed page images |
| `omc-slim:worker` | Sonnet | Changes and runs |
| `omc-slim:researcher` | Sonnet | One question on the web |
| `omc-slim:reviewer` | Sonnet | An independent check |

Pass `model: "sonnet"` to the reader for handwriting or answers that become ground truth. Give a reader 10 to 30 pages, because Haiku costs five times more above 100K tokens of context.
Pass `model: "haiku"` to a worker only for a self-contained script or a mechanical edit that the check covers fully. On changes to existing code, Haiku passed the same tests as Sonnet but left many more hidden defects.

## Split

1. List the results the goal needs, then what each one depends on.
2. One task is one result with one check. Split by module or data shard, so no two workers write the same file. For new code, decide the folder tree first and name the module each worker owns in its brief. Do not split a task only to keep it short, because each new worker reads the context again.
3. Settle shared formats and interfaces before you fan out. Put them in each brief.
4. Launch everything independent in one message, up to about 5 at once. Start with one when the method is unproven, then fan out the rest.
5. Use `isolation: "worktree"` when two workers change one repository. Merge one at a time and run the check after each merge.

## Brief

    Goal: <the result, and why the mission needs it>
    Context: <only the facts and decisions it needs, quoted here, with exact paths>
    Write only: <paths>     Do not touch: <paths, hosts, jobs>
    Done when: <a command and the result it must give>
    Limits: <time, memory, GPU, privacy>
    Return: <what to report>     Note: <notes/task.md, if someone will continue this>

A hook refuses a worker brief without `Goal:` and `Done when:`. Do not send a worker to read the whole handoff, plan or decision log. Copy in what applies.

## Launch and wait

- Describe each agent and background job in 3 to 5 words with the verb first, such as `Review the split tests`. The user reads this while waiting.
- Launch in the background. A hook refuses `name` on these agents, because a named agent becomes a teammate that wakes you whenever it is idle.
- Then end your turn. Do not poll. For a job, run `jobwait` with `run_in_background: true`, and it wakes you once.

## When a worker returns

1. Compare the report with the brief and check its main claim yourself.
2. For a fix to the same task and files, send one SendMessage with every correction to its agent ID. Do this even when its cache has expired, because a fresh worker usually pays more to learn the same files.
3. For a new goal, launch a fresh worker with a new brief and the old note. Do the same when the worker went down a wrong path.
4. For one worker that changed how existing code behaves, use one reviewer. With two or more workers a hook asks for it. Do the same for a dataset, a headline metric or a release.
5. Record the result, then launch the next batch. At a phase end, suggest a fresh session.

## Finish

Hooks record each launch, report and check, and work out the stage from that: align, work, check, review, close. You never mark a stage. When you end your turn with something missing, a hook names it and gives the next step. Follow that step. An open step under `## Next` counts as missing: do it, pause, or empty the section.

The user gets a notice from the hooks when the mission starts, is aligned, waits for agents or jobs, needs them, or is done. So write no status messages of your own. When you need the user, put the question in your last message.

| Command | Use |
|---|---|
| `mission status` | Goal, stage, what is missing, next step, newest log line of each job |
| `mission status ID`, `mission list` | Another mission of this project, or all of them |
| `mission check 'CMD'` | Run the pass command and record its result for exactly these files |
| `mission prove 'CMD' PATHS` | Show in a separate copy that the command fails without the change. For a refactor, give a deliberate break with `--patch FILE` |
| `mission skip STAGE "why"`, `mission pause "why"` | Leave a stage out, or stop. The user sees every skip |

Say "passed, unproven" when nothing shows that the check can fail. When only the user can judge the result, such as a design or a text, say that the decision is open.

**Training:** before a long run, write the metric, threshold and stop rule. Run a smoke test through the full path, including save, resume and eval. Then start the job so that it records its exit code, and wait once. Quote a `~` path for `--host`, so that it means the remote home:
`cd ~/project; rm -f run.log.exit; nohup bash -c 'python train.py; echo $? > run.log.exit' > run.log 2>&1 & echo $!`
`jobwait --host my-server --pid 1234 --log '~/project/run.log' --stall 30`

**Loops and research:** to raise a score, test hypotheses or fix failures until none are left, load the `omc-slim:climb` skill.
