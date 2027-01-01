#!/usr/bin/env bash
# Self-check for what the user sees of a mission or climb: every status, when it appears, and its exact text. No model is called.
. "$(dirname "$0")/mission_repo.sh"
day=$(date +%Y%m%d); id=m-$day-1
goal() { printf '# m\n## Goal\nGoal: %s\nDone when: %s\n%s\n## Next\n%s\n' "$1" "$2" "${3:-}" "${4:-}" > "${D:-$r}/HANDOFF.md"; }
rings() { grep -q '"terminalSequence"' "$t/out"; }; quiet() { if rings; then cat "$t/out"; false; fi; }
# STARTED: typed, loaded by the model, or by the first worker. One mission, one notice.
fresh; types 'Split setup by job\nmore text'; shows "MISSION   Split setup by job · $id
STARTED   $r"; quiet; loads; nothing; [ -f "$r/.slim/missions/$id.jsonl" ]; [ -z "$(git status --porcelain)" ]
fresh; loads; shows "MISSION   $id
STARTED   $r"; C=other:mission types x; nothing; C=omc-slim:climb loads; nothing
fresh; hook launch w 'Count rows'; out; has "MISSION   Count rows · $id.nSTARTED "; has 'nALIGNED   g.nDONE WHEN y'; hook launch w 'Second'; nothing
# A new typed goal is a new mission, but not while agents of the first still run. A subagent opens none.
fresh; types one; types two; has "two · m-$day-2"; hook launch; hook start w1; types three; nothing; fresh; say open '"hook_event_name":"PreToolUse","agent_id":"a1","tool_input":{"skill":"omc-slim:mission"}'; nothing
# Two sessions at once get two numbers.
fresh; for i in 1 2 3 4 5; do (S=p$n$i; types "$i") & done; wait; [ "$(ls "$r/.slim/missions" | wc -l)" = 5 ]; [ "$(grep -h -o '"title": "."' "$r"/.slim/missions/* | sort -u | wc -l)" = 5 ]
# ALIGNED: from the handoff or from the last message, once, and again when the goal is moved.
fresh; types t; goal 'Ship | it' 'tests pass' 'Not: docs
- **Assumed:** Linux
  only'; ends; has "ALIGNED   Ship | it.nDONE WHEN tests pass.nNOT       docs.nASSUMED   Linux only"; ends; nothing; goal 'Ship it' 'nothing fails'; ends; has 'DONE WHEN nothing fails'
fresh; types t; ends 'Plan:\n**Goal:** a\n**Done when:** b\n\nI start.'; has 'ALIGNED   a.nDONE WHEN b'; fresh; types t; ends 'Goal: a'; if grep -q ALIGNED "$t/out"; then false; fi
# The first worker needs the goal. The lead is told how, and can leave the stage out, which the user sees. Later workers are not asked.
fresh; echo '# m' > HANDOFF.md; hook launch; [ $x = 0 ]; out; has '"permissionDecision": "deny"'; has 'The goal is not recorded'; has 'nSTARTED '; goal '' y; hook launch; out; has deny; goal g y; hook launch; out; has ALIGNED; if grep -q deny "$t/out"; then false; fi
fresh; echo '# m' > HANDOFF.md; hook launch; mission skip align 'a typo fix'; [ $x = 0 ]; hook launch; nothing; hook start w1; finish w1; mission skip check 'nothing to run'; told 'SKIPPED   align: a typo fix'
# A reader that came first changes nothing, and a goal that is added after a pause leaves the pause.
fresh; echo '# m' > HANDOFF.md; say start '"agent_id":"r1","agent_type":"omc-slim:reader"'; hook launch; out; has deny
fresh; types t; mission pause 'wait for labels'; goal g y; asks 'wait for labels'; has ALIGNED
# RUNNING: once per set of facts, without an alert, with the agents and jobs by name.
fresh; types t; goal g y; hook launch; hook start w1; hook launch; hook start w2; finish w1; BG='{"id":"1","type":"subagent","description":"Review the split tests"},{"id":"2","type":"shell","description":"Train model","command":"jobwait --pid 1 --log run.log"}'
ends; has 'RUNNING   work · 1 of 2 agents back · 0 min.nWAITS     Review the split tests · Train model'; quiet; ends; nothing; printf 'epoch 1\n\nloss 0.5\rloss 0.4\n\n' > "$r/run.log"; mission status; has 'LOG       Train model: loss 0.4'; mission status $id; has 'RUNNING   work'; has 'loss 0.4'; BG=''
# NEEDS YOU: open questions, a pause, a second stop with something missing, and nothing to judge by. It rings. Open questions never send the lead back.
fresh; types t; ends 'Which one?'; shows "MISSION   t · $id
NEEDS YOU The goal is not agreed yet. The last message has the question or the options."; rings; ends 'Which one?'; nothing
fresh; types t; goal g y; ends; has 'NEEDS YOU No project file was changed'; mission pause 'wait for labels'; asks 'NEEDS YOU wait for labels'
fresh; types t; echo 1 > n.py; sent 'No check has passed'; asks 'No check has passed'; silent; mission check true; told '`true` passed on the final files'
# DONE: proof, time and skips. Then the mission is closed and the next goal gets a new number.
fresh; types t; goal g y; eval "$edit"; mission check 'python3 t.py'; mission prove 'python3 t.py' a.py; ends; has 'DONE      `python3 t.py` passed on the final files, and it fails without the change. · 0 min'; rings; ends; nothing; mission status; has 'No mission is open'; types u; has "u · m-$day-2"
# An open next step sends the lead back once. It may do it, pause, or empty the section. A handoff from before the mission does not count.
fresh; types t; goal g y '' '- run the docs'; mission check true; sent 'still has an open next step: run the docs'; asks 'NEXT      run the docs'; goal g y; told passed
fresh; goal g y '' 'old step'; sleep 0.02; types t; mission check true; told passed; fresh; types t; goal g y '' 'next goal'; mission check true; mission skip close 'another goal'; told 'SKIPPED   close: another goal'
# Without git: the same stages, said honestly. Questions are not sent back, work after a goal is.
plain() { S=p$((++n)); D=$t/plain$n; mkdir "$D"; }
plain; types t; has "STARTED   $D"; ends 'Which one?'; has 'NEEDS YOU The goal is not agreed'; goal g y; sent 'No check has passed'; mission check false; [ $x = 1 ]; sent 'failed with exit 1'; mission check true; [ $x = 0 ]; has 'Without git nobody can tell'; told 'Without git nobody can tell whether files changed after it'; [ -f "$D/.slim/missions/$id.jsonl" ]; D=''
plain; goal g y; hook launch; [ $x = 0 ]; hook start w1; finish w1; mission check true; hook start w1; finish w1; sent 'Files changed after the last check'; D=''
plain; SRC=startup hook session; p=$D; mkdir "$p/sub"; D=$p/sub types t; [ -d "$p/.slim" ]; [ ! -e "$p/sub/.slim" ]; D=''   # the folder where the session started
# A folder that cannot hold records is reported once, and work goes on.
plain; echo x > "$D/.slim"; types t; has 'keeps no mission for this session'; loads; nothing; hook launch; [ $x = 0 ]; nothing; ends; nothing; D=''
# Nothing in a title or file can change the terminal or add a line.
fresh; types 'a\u001b]0;evil\u0007b\u202e\tc'; python3 - "$t/out" <<'P'
import json,sys
m=json.load(open(sys.argv[1]))["systemMessage"]; assert all(c.isprintable() for l in m.split("\n") for c in l), repr(m); assert len(m.split("\n")) == 2
P
fresh; types "w;$(printf 'w%.0s' $(seq 90)); x"; python3 - "$t/out" <<'P'
import json,sys
assert len(json.load(open(sys.argv[1]))["systemMessage"].split("\n")[0].split(" · ")[0]) == 10 + 60
P
ends 'q?'; python3 - "$t/out" <<'P'
import json,sys
s=json.load(open(sys.argv[1]))["terminalSequence"]; assert s.startswith("\033]777;notify;NEEDS YOU: w,w") and s.count(";") == 3 and s.endswith("\a\a"), repr(s)
P
# mission list and status ID work for other sessions, also outside a session. Unknown names are refused.
fresh; types one; ends 'q?'; S=s$((++n)); types two; mission list; has "^m-$day-2 .*STARTED .*two"; has "^$id .*NEEDS YOU .*one"; S='' mission status $id; [ $x = 0 ]; has 'NEEDS YOU The goal is not agreed'; for i in m-1 ../x "$id.jsonl"; do mission status "$i"; [ $x = 1 ]; has 'has no mission'; done; S='' mission status; [ $x = 1 ]; git worktree add -q "$t/w$n"; D=$t/w$n mission list; has "^$id "
fresh; mission list; has 'no missions'
# Climbs: running, sent back once, stopped, paused, flat and done.
climb() { (cd "$r"; CLAUDE_CODE_SESSION_ID=$S python3 "$here/bin/climb" "$@" > /dev/null) || true; }
fresh; echo '{"a/1":0.5}' > s.json; climb start f1-rows --eval 'cat s.json' --target 0.9 --confirm none --flat 2; BG='{"id":"1"}' ends; shows "CLIMB     f1-rows
RUNNING   best 0.5 · target 0.9 · try 0, 0 kept"; quiet; ends; has '"block"'; ends; has 'NEEDS YOU stopped before the target'; rings; ends; nothing
climb pause f1-rows 'needs labels'; ends; has 'NEEDS YOU needs labels'; climb try f1-rows a; climb try f1-rows b; ends; has 'NEEDS YOU flat'; echo '{"a/1":1}' > s.json; climb try f1-rows c; ends; has 'DONE      best 1 on the tuning data only · target 0.9 · 3 tries'; rings; ends; nothing
fresh; echo '{"a/1":0.95}' > s.json; echo '{"b/1":0.92}' > h.json; climb start x --eval 'cat s.json' --target 0.9 --confirm 'cat h.json'; climb confirm x; ends; has 'DONE      held-out 0.92 · target 0.9 · 0 tries'
echo "notices checks passed"
