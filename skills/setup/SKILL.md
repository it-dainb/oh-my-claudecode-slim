---
name: setup
description: Fit the user's Claude Code settings to omc-slim and set the check of this project.
disable-model-invocation: true
---
# Setup

`slim-setup` reads and edits the user's `settings.json`. Never edit that file by hand here, and never print it, because it can hold tokens.

1. Run `slim-setup`. It changes nothing.
2. Explain each finding in one plain sentence, with its cost or side effect. Then ask the user with AskUserQuestion which ones to apply, conflicts first. Recommend the conflicts. Present the options as a choice.
   - `other-plugin` turns that plugin off everywhere. When the user still needs it in some projects, leave it, and offer to set `"enabledPlugins": {"<name>": false}` in `.claude/settings.local.json` of the projects that use omc-slim.
   - Always ask about the main session as a question of its own: `lead-opus`, `lead-sonnet`, or leave it as it is. It changes the default for every project.
   - `warm-prices` writes list prices. When the user pays other rates, they set their own in the options of cache-tax.
3. Run `slim-setup apply TOPIC...` with the approved topics only. Tell the user where the backup is.
4. For the points to look at, such as old instructions in CLAUDE.md, quote the lines and propose the edit. Change them only after a yes.
5. In a git project without a check, find a command that tests the main behaviour in under about a minute, run it, and show its result and time. If it passes and the user agrees, run `slim-setup check 'CMD'`. If none exists, say so and set nothing.
6. End with what changed and what was left, and ask the user to start a new session.
