---
name: climb
description: Run a loop that improves a measurable result without fooling yourself. Use for goals such as "until F1 is 0.9", "fix until all pass", hill climbing, autoresearch, hypothesis testing, experiments, tuning prompts or models, and evolution of candidates.
---
# Climb

Past loops failed in four ways: rules that fit one document, scores reported on the data they were tuned on, gains smaller than the noise, and work that went on long after the score was flat. The `climb` command keeps the ledger and decides what counts as better. You decide what to try.

## Set up once

1. **Evaluation.** One command that runs the real entry path with the real configuration and prints `{"group/item": score}`. A group is the unit new data comes in: a document, book, customer, domain or seed. Break the output on purpose once and check that the score falls. For a speed goal, the command must fail when accuracy drops below its limit.
2. **Held-out groups.** Before you look at any error, set whole groups aside, about a third. Prefer a later date or another source.
   - With many groups, keep them closed to the end.
   - With fewer than about 10, use them as a queue. Score the next group once while it is unseen. If it misses the target, open it, add it to the tuning data and go on with `climb relock NAME "opened GROUP" --eval CMD --confirm CMD`, where the new confirm command uses the next group. After the last one, pass `--confirm none`. All data gets used, and the unseen scores in order show whether the solution generalizes.
3. **Target.** Check that it is possible: label errors, disagreement between labellers and the best known result set a ceiling. Tell the user when the target is above it.
4. Start: `climb start NAME --eval CMD --confirm CMD --target X --lock EVALUATOR --lock DATA`. Use `--min` when lower is better. Make NAME from the metric and the target data, in lower case with hyphens, such as `f1-invoices`. The user sees this name in every notice.

With `/goal`, use this condition: "`climb status NAME` exits 0, or it says FLAT and the user has been told what is reachable".

## Each round

After a break or a compaction, start with `climb status NAME`. It shows the goal, what failed and what was learned. A worker that joins the loop gets the same command in its brief.

1. Read the errors as a list and sort them into classes. A class is one cause that would also hit data you have not seen. Write it as "whenever ..., it fails because ...", with no name, form or value from an item. Work on the largest class. Ask what else belongs to it, and cover that too, even if no item shows it.
2. Change one thing. Run `climb try NAME "what changed and why"`. It scores, compares and saves the version.
3. Follow the verdict. **KEEP**: go on from here. **REJECT**, **NO RESULT** or **NARROW**: take your change back. The command prints the diff. NARROW means only one group gains. Look for the general cause, and try it together with the other fixes of the same class, or drop it. Never regroup the items or relock to get a KEEP. The ledger shows it.
4. Write down why something failed or what trap you hit: `climb learn NAME "the cause, and when it applies"`. Every later try and session shows it. Do not repeat a failed idea with other words. To try it again, name what is different now.
5. Print scores as `group/class/item` when the classes are known. An average can rise while one class gets worse.

Run `climb confirm NAME` when the target is reached and at most a few times before. Each look uses the held-out set up a little.

**Never** copy an answer, a name or a phrase that only the tuning items have into code, prompts or examples. General knowledge of the field is allowed: the usual labels, units, date formats or error types that anybody in the field would list without seeing these items. Write the whole set, not only the ones you saw. Do not stack conditions or thresholds until the last items pass. An item with a wrong label stays wrong: report it to the user, who decides, and use `climb relock` if the label changes.

## Recipe for software: failures to zero

The result is repeatable, so one run is enough. A class is a cause in the code, wherever it appears. Name the items `suite/case`, as one group, because a correct fix often helps only one cause. Work on every failing case, and start with `--confirm none`.
1. Reproduce each failure as a test case that fails. Group the cases by cause.
2. Find the root cause, then grep for every other place with the same cause.
3. Fix the cause in one place. Then write one new case of the same class that you did not look at while fixing. It must pass too. Run `climb try` on the fix first. After KEEP, add the case with `climb relock NAME "new case for CAUSE"`.
4. Finish with one `omc-slim:reviewer`. Ask it to break the class, not to repeat the cases.

## Recipe for AI: hypotheses and experiments

The result is noisy and each run costs time, so screen cheaply and confirm the winner.
A class is a condition the model cannot handle, on whichever form, domain or language it appears. Its cause is usually missing data, wrong labels, the input format, the objective or the decoding. Fix it there, from statistics of the data, and never with a rule for one form, field or dataset. It is fixed when the class improves on held-out groups and no other class gets worse.
1. **Hypothesis.** Write "X fails because Y, so Z should change the score by about N". Add the cheapest test and the result that would kill it. Search papers and `climb status` first.
2. **Design.** One change against a control with the same data, seed and length. Use seeds as groups when training is random. If the baseline repeats differ by more than the gain you hope for, fix the measurement first.
3. **Run.** Smoke test the full path, then a short pilot. Start long jobs with an exit code and wait with `jobwait`. A finished job without a good exit code is a failure. Keep the next job ready, so the hardware does not stand idle. Prepare it in another worktree: a file that is new or changed while `climb` scores makes that score invalid. Put the files a run writes in `.gitignore`.
4. **Confirm.** Short pilots can rank ideas wrongly. Repeat the winner at full length with a second seed before you build on it.
5. **Record.** A negative result is a result. If two ideas that share an assumption fail, test the assumption.

**Evolution** is this recipe with several candidates per round: 4 to 6 ideas from different levels (data, input, model, loss, search), each in its own worktree. Give them to workers and run `climb try` one after another from the candidates' folders. The full oh-my-evor plugin is only for unattended GPU searches of several days.

## Finish

Keep going until `climb status NAME` says DONE or FLAT, the budget is used up, or only the user can unblock the next step. In the last two cases run `climb pause NAME "why"` first, because a hook sends you back to an unfinished climb. A held-out miss, a rejected try or a hard class is not a reason to stop. If a general preference, such as "no word lists", seems to forbid every way forward, take the most general solution you can and name the doubt in the report. The **Never** rules, the locks and the held-out set are not preferences.

FLAT means stop repeating the same kind of change. Try one idea from another level, then tell the user what looks reachable and let them choose.
In the report, give the held-out score first, then the tuned score and the gap, the number of tries, every relock, and wrong labels you found. "Reached on the tuning data" is not "reached".
