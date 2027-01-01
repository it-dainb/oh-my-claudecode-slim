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
   - Ask about the model of the subagents as a question of its own, and start from the line `Subagents now`. `CLAUDE_CODE_SUBAGENT_MODEL` alone is only a default for agents that name no model. An agent that names one, such as the reader on Haiku, moves only when `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` is set too. Never say that the first one alone puts all agents on Sonnet.
     - `agents-own`: each agent keeps the model it names. The reader is cheap on Haiku, and agents pinned to Opus cost more.
     - `agents-sonnet`: sets both, so every agent runs on Sonnet, also the reader.
     - Or leave it as it is.
     - Recommend `agents-own`, unless the user wants no Haiku or has agents pinned to Opus.
   - Always ask about the main session as a question of its own: `lead-opus`, `lead-sonnet`, or leave it as it is. It changes the default for every project.
   - Ask about `hud`, the status line of omc-slim, as a question of its own. Say first when it replaces a status line of the user's own. Recommend it when there is none or the one of oh-my-claudecode.
   - `warm-prices` writes list prices. When the user pays other rates, they set their own in the options of cache-tax.
3. Run `slim-setup apply TOPIC...` with the approved topics only. Tell the user where the backup is.
4. For the points to look at, such as old instructions in CLAUDE.md, quote the lines and propose the edit. Change them only after a yes.
5. In a git project without a check, find a command that tests the main behaviour in under about a minute, run it, and show its result and time. If it passes and the user agrees, run `slim-setup check 'CMD'`. If none exists, say so and set nothing.
6. End with what changed and what was left, and ask the user to start a new session.
