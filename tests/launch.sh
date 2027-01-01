#!/usr/bin/env bash
# Self-check for the gate on launching agents.
. "$(dirname "$0")/hook_repo.sh"
new_repo; aim() { printf '# m\n## Goal\nGoal: g\nDone when: y\n' > "$n/HANDOFF.md"; }; aim
opens() { hook launch "$@" > "$t/o"; if grep -q '"deny"' "$t/o"; then cat "$t/o"; false; fi; }   # the launch goes on
# Lead gate: three unrecorded workers block a fourth, until the handoff changes. Repeated stops of one worker count once.
echo '{}' > "$t/c.json"; opens "$n" x s2
code hook launch "$n" x s2 omc-slim:worker "Goal: x"; [ $c = 2 ]; grep -q "no .Done when" "$t/err"
for w in a a a b; do hook stop "$n" $w s2; done; opens "$n" x s2
hook stop "$n" c s2; code hook launch "$n" x s2; [ $c = 2 ]; grep -q '3 workers finished' "$t/err"
opens "$n" x s2 Explore; opens "$n" x s3
sleep 0.05; aim; opens "$n" x s2
# A worker that is sent back is not finished yet.
echo "{\"$n\":{\"check\":\"false\"}}" > "$t/c.json"; for w in d e f; do hook start "$n" $w s2; done; echo 2 >> "$n/u"
for w in d e f; do code hook stop "$n" $w s2; [ $c = 2 ]; done; opens "$n" x s2; echo '{}' > "$t/c.json"
echo "{\"hook_event_name\":\"Stop\",\"cwd\":\"$n\",\"session_id\":\"s9\",\"tool_input\":{\"subagent_type\":\"omc-slim:reader\",\"name\":\"x\"}}" > "$t/named"
code python3 -I "$here/hooks/slim.py" launch < "$t/named" 2>/dev/null; [ $c = 2 ]
cp "$n/HANDOFF.md" "$t/h"; printf '%9500s' x > "$n/HANDOFF.md"; code hook launch "$n" x s9; [ $c = 2 ]; grep -q '9500 characters' "$t/err"; cp "$t/h" "$n/HANDOFF.md"
opens "$n" x s9
echo "launch checks passed"
