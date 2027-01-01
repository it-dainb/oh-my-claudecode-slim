#!/usr/bin/env bash
# Self-check for the session hook: rules, model of the subagents, handoff and size of the output.
. "$(dirname "$0")/hook_repo.sh"
hook session | grep -q "# goal"
hook session "$t" x s0 > "$t/out"; grep -q 'omc-slim:reviewer' "$t/out"              # a project without a handoff still gets the rules
# A forced model is named, and a force without a model is reported.
export CLAUDE_CODE_SUBAGENT_MODEL_FORCE=true; CLAUDE_CODE_SUBAGENT_MODEL=sonnet hook session | grep -q 'every agent runs on sonnet'
for m in '' inherit; do CLAUDE_CODE_SUBAGENT_MODEL=$m hook session | grep -q 'without a model'; done; unset CLAUDE_CODE_SUBAGENT_MODEL_FORCE
new_repo; (cd "$n"; python3 "$here/bin/climb" start up --eval 'echo "{\"a/1\":0.5}"' --target 1 --confirm none > /dev/null)
# Everything the session hook prints stays under the limit of Claude Code.
cp HANDOFF.md "$t/h0" 2>/dev/null || true; printf '%20000s' x > HANDOFF.md; (cd "$n"; for i in $(seq 30); do python3 "$here/bin/climb" learn up "$(printf 'long %0200d' $i)"; done); [ "$(hook session "$n" x s8 | wc -m)" -le 9900 ]; hook session "$n" x s8 | grep -q 'Cut at'; python3 -c 'print("\U0001F600" * 9000)' > HANDOFF.md; [ "$(hook session "$n" x s8 | python3 -c 'import sys; print(len(sys.stdin.read().encode("utf-16-le")) // 2)')" -le 9900 ]; if [ -f "$t/h0" ]; then cp "$t/h0" HANDOFF.md; else rm HANDOFF.md; fi
echo '# m' > "$n/HANDOFF.md"
# The handoff belongs to the main repository and stays put when the lead changes directory.
git worktree add -q "$t/w2"; hook session "$t/w2" x s4 | grep -q '# m'
g=$t/plain; mkdir -p "$g/sub"; echo '# plain' > "$g/HANDOFF.md"; hook session "$g" x s5 | grep -q '# plain'; hook session "$g/sub" x s5 | grep -q '# plain'
echo '# new' > "$g/new.md"; echo "{\"$g\":{\"handoff\":\"new.md\"}}" > "$t/c.json"   # a resumed session follows a changed setting
echo "{\"hook_event_name\":\"Stop\",\"cwd\":\"$g\",\"session_id\":\"s5\",\"source\":\"resume\"}" | python3 -I "$here/hooks/slim.py" session | grep -q '# new'
echo "{\"$n/sub\":{\"check\":\"true\"}}" > "$t/c.json"; mkdir -p "$n/sub"; hook session "$n/sub" x s6 | grep -q '# m'; echo '{}' > "$t/c.json"
mkdir -p "$n/sub"; hook session "$n/sub" | grep -q 'you are the lead'
[ -z "$(echo "{\"hook_event_name\":\"Stop\",\"cwd\":\"$n\",\"session_id\":\"s8\",\"agent_type\":\"omc-slim:worker\"}" | python3 -I "$here/hooks/slim.py" session)" ]
echo "session checks passed"
