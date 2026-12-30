---
name: refactor
description: Bring a whole existing project, or one path in it, to the code structure principle without changing what it does. Use when the user asks to clean up, restructure, type or refactor existing code.
argument-hint: "[path]"
---
# Refactor

Bring the code under the given path to the code structure principle that was loaded at session start. Without a path, take the whole project. What the code does stays the same. You are the lead, so the rules of the `omc-slim:mission` skill apply. Load it first.

The user approves one plan. Then go on module by module until the plan is empty, in this session or a later one.

## 1. Survey, without edits

1. If `plan.md` already holds an unfinished refactor, go on with it at step 3.
2. Stop and ask when the project has uncommitted work of the user. Run the project check. When it fails or is missing, say so in the plan, because a refactor needs a check that passes.
3. List the modules. Leave out generated and copied code, applied migrations, and throwaway scripts.
4. Find where each module breaks the principle: several jobs in one file, folders with too many files at one level, catch-all names, cycles, use of another module's internals, loose text or maps where a type belongs, missing descriptions. In a large project give each `omc-slim:reviewer` one part of the tree and ask for findings with file:line. Count with tools where they exist. Count the files of every folder, and name the packages you would form or why a wide folder should stay.
5. List what must survive, for each module: everything that other code, users or stored data can reach. That includes names reached through text, such as configs, entry points, dynamic imports, commands, job files, documents and saved objects that hold a module path.

## 2. One plan, one approval

Write `plan.md`, or a section of its own when that file already holds another plan. Give it one line per module: its findings, target files, what must survive, how its behaviour is checked, and its state (open, done, or left with a reason). Put it in this order:

- Owners of shared types before the modules that use them.
- Then modules that change often in the git history, because they pay back first.
- A module that already follows the principle is done. Do not touch it.

Ask the user to approve the plan once, together with these points:

- The target folder tree.
- A new branch with one commit per module, so that each step can be undone. Without a yes, commit nothing and stop after each module.
- Code that looks unused. Delete only what the user names.
- Tools that are missing, such as a type checker.

## 3. Each module

Do the first module alone. Then tell the user what it took and how many are left, and go on. Run modules at the same time only when neither uses the other, each worker in its own worktree.

1. **Hold the behaviour.** Before any edit, find the tests that run the real entry path of this module. Where they are missing, a worker writes tests of what the code does today, also where that looks wrong. They must pass on the old code. For training and data code, compare outputs for a fixed input and seed. If the behaviour cannot be held, mark the module as left and go on.
2. **Move.** A worker moves the code unchanged into its new files. Old public names and paths keep working. Run the check.
3. **Type and name.** The same worker adds types, names and descriptions. Turn values into types where they enter, and write stored and sent data exactly as before. Run the check.
4. **Compare.** The tests from step 1 pass without an edit. An import path inside a test may change only when the plan says so. Everything on the list of what must survive is still there. The findings of this module are gone, and no other module got new ones.
5. **Prove the check.** The usual proof cannot work, because the old code passes as well. Write a small patch file that breaks one behaviour in the new code, with paths from the root of the repository, and run `mission prove 'CMD' --patch FILE`. It is applied only in a separate copy, so leave the real files as they are. If the check does not notice, go back to step 1.
6. **Review.** Launch one `omc-slim:reviewer` with the old and new version of this module, the list of what must survive, and this question: which input now gives another result?
7. **Record.** Commit if approved, and update the line in `plan.md` and the state in HANDOFF.md.

Add this to the brief of the worker: "This task covers every job in these files. Change no behaviour. Report bugs, do not fix them." Without the first sentence it moves out only one job, as the principle asks.

If a module fails the check twice, restore its files from before the module, mark it as left with the reason, and go on with the next one.

## 4. Finish

When no line is open, run the full project check, and launch one last reviewer for what crosses modules: cycles, lost names, duplicated types and leftovers of moved files.

Report the modules done and left with reasons, the findings before and after, bugs that were found and not fixed, behaviour that no test holds, and code that looks unused. Do not promise lower cost or fewer bugs, because a refactor alone does not show that.
