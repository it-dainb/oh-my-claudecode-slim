#!/usr/bin/env bash
# Self-check for the status line: limits, warnings, mission and climb rows, odd input, and the link that follows an update.
. "$(dirname "$0")/mission_repo.sh"
unset CLAUDE_CONFIG_DIR; mkdir -p "$t/.claude"; P=p1
hud() { # JSON fields, written as Python, with the time as t
  o=$(cd /; python3 -c "import json,time; t=time.time(); print(json.dumps({'session_id':'$S','cwd':'${D:-$r}','prompt_id':'$P',$1}))" | COLUMNS=${W:-200} python3 "$here/bin/slim-hud"); raw=$o; o=$(sed 's/\x1b\[[0-9;]*m//g' <<< "$o"); }
is() { [ "$o" = "$1" ] || { printf 'got:\n%s\nexpected:\n%s\n' "$o" "$1"; false; }; }
hasnt() { ! grep -q -- "$1" <<< "$o"; }
ctx() { echo "'context_window':{'total_input_tokens':$1,'used_percentage':$2,'context_window_size':1000000}"; }
lim() { echo "'rate_limits':{'five_hour':{'used_percentage':$1,'resets_at':t+$2},'seven_day':{'used_percentage':$3,'resets_at':t+$4}}"; }
fresh; b=$(git branch --show-current)
# The first row. The base of the context is named only when it explains the share.
echo '{"autoCompactWindow": 250000}' > "$t/.claude/settings.json"
hud "'model':{'display_name':'Opus 5.6'},'effort':{'level':'medium'},$(ctx 109697 44),$(lim 30 7200 27 500000),'cost':{'total_cost_usd':21.5}"; is "repo $b · Opus 5.6 medium · ctx 110K/250K 44% · 5h 30% resets 2h 0m · week 27%"
hud "$(ctx 180005 45)"; is "repo $b · ctx 180K 45%"; hud "$(ctx 450000 45)"; is "repo $b · ctx 450K/1M 45%"
hud "'cost':{'total_cost_usd':21.5}"; is "repo $b · \$21.50"; hud "'cost':{'total_cost_usd':0}"; is "repo $b"
mkdir -p "$r/src/deep"; D=$r/src/deep hud ""; is "repo $b"; mkdir "$t/plain"; D=$t/plain hud ""; is plain; git -C "$r" worktree add -q "$t/side" -b other; D=$t/side hud ""; is 'side other'
# Warnings: only when a limit ends before its reset, the context is nearly full, or a large cache is about to go.
hud "$(lim 83 3480 27 500000)"; has '5h 83% resets 58m'; has '^! 5h limit full in about 5[01]m at this pace, [78]m before the reset'
hud "$(lim 50 9000 50 302400)"; hasnt '!'; hud "$(lim 49 17000 20 600000)"; hasnt '!'; hud "$(lim 100 3000 95 90000)"; has '! 5h limit reached, resets in 50m'; has 'week 95% resets 25h 0m'; has '! week limit full'
hud "$(ctx 212500 85)"; has '! context 85% full'; hud "$(lim 100 -5 20 600000)"; hasnt '!'; hud "$(ctx 210000 84)"; hasnt '!'
cache() { echo "'prompt_cache':{'expires_at':t+$1,'ttl':'${3:-1h}','recache_tokens_if_cold':$2}"; }
hud "$(cache 480 215000)"; has '! cache expires in 8m, then 215K load again'; hud "$(cache -5 215000)"; has '! cache expired'; hud "$(cache 200 215000 5m)"; hasnt '!'; hud "$(cache -5 215000 5m)"; has expired; hud "$(cache 620 215000)"; hasnt '!'; hud "$(cache -5 40000)"; hasnt '!'
# Missing, empty and odd fields never break it, and no text can reach the terminal as a code.
hud "'context_window':{'used_percentage':None,'total_input_tokens':0},'rate_limits':None,'prompt_cache':{'expires_at':None},'model':'x','cost':[]"; is "repo $b"
hud "'rate_limits':{'five_hour':{'used_percentage':'9'},'seven_day':{'used_percentage':12.4,'resets_at':t+9}}"; is "repo $b · week 12%"
hud "'model':{'display_name':'a\x1b]0;x\x07b'}"; ! grep -q $'\x1b]' <<< "$raw"
o=$(echo '[' | python3 "$here/bin/slim-hud"); has 'status line broke'; o=$(echo '{}' | python3 "$here/bin/slim-hud"); has 'named no session'
echo '{broken' > "$t/.claude/settings.json"; hud "$(ctx 109697 44)"; is "repo $b · ctx 110K 44%"
# A narrow terminal gets more rows and loses nothing.
W=44 hud "'model':{'display_name':'Opus 5.6'},$(ctx 109697 44),$(lim 30 7200 27 500000)"; [ "$(wc -l <<< "$o")" -ge 2 ]; has 'week 27%'; [ "$(wc -L <<< "$o")" -le 40 ]
# The mission: working, waiting for agents, needs the user, answered, done, gone.
turn() { say hold "\"hook_event_name\":\"Stop\",\"prompt_id\":\"$P\",\"last_assistant_message\":\"\",\"background_tasks\":[${BG:-}]"; }
one() { [ "$(wc -l <<< "$o")" = 1 ] || { echo "$o"; false; }; }
second() { o=$(sed -n 2p <<< "$o"); }
hud ""; [ "$(wc -l <<< "$o")" = 1 ]; types 'Build it'; hud ""; second; has '^Build it · m-[0-9]*-[0-9]* · WORKING · 0m$'
turn; hud ""; second; has 'NEEDS YOU'; grep -q $'\x1b\[33mNEEDS YOU' <<< "$raw"; P=''; hud ""; second; has 'NEEDS YOU'; P=p2; hud ""; second; has WORKING
hook launch; hook start w1; hook start w2; BG='{"type":"subagent","description":"a"}' turn; hud ""; second; has 'RUNNING · 0 of 2 agents back'
finish w1; hud ""; second; has '1 of 2 agents back'; finish w2; (cd "$r"; eval "$edit"); P=p3; hud ""; second; has 'WORKING · 2 of 2'
turn; has '"block"'; hud ""; second; has WORKING                             # a lead that was sent back still works
mission skip review x; mission check 'python3 t.py'; printf '# m\n## Goal\nGoal: g\nDone when: y\n' > HANDOFF.md; turn; has 'nDONE '; hud ""; second; has 'DONE · 2 of 2'; P=p4; hud ""; one; turn; hud ""; one; P=''; hud ""; one; P=p5
S=other; hud ""; [ "$(wc -l <<< "$o")" = 1 ]
# A climb of this session, without a mission.
fresh; P=q1; echo 0.5 > score; git add .; git commit -qm s; (cd "$r"; CLAUDE_CODE_SESSION_ID=$S python3 "$here/bin/climb" start up --eval 'echo "{\"a/1\":$(cat score)}"' --target 1 --confirm none > /dev/null)
hud ""; second; has '^climb up · RUNNING · best 0.5 · target 1'; BG='{"type":"shell","description":"a"}' turn; hud ""; second; has RUNNING
P=q2; (cd "$r"; CLAUDE_CODE_SESSION_ID=$S python3 "$here/bin/climb" pause up 'needs data' > /dev/null); turn; hud ""; second; has 'climb up · NEEDS YOU · needs data'
# Stopped before the target, then done, which goes away with the next message and stays away.
P=q3; echo 0.7 > score; (cd "$r"; CLAUDE_CODE_SESSION_ID=$S python3 "$here/bin/climb" try up better > /dev/null); turn; has '"block"'; turn; hud ""; second; has 'NEEDS YOU · stopped before the target'
echo 1 > score; (cd "$r"; CLAUDE_CODE_SESSION_ID=$S python3 "$here/bin/climb" try up best > /dev/null || true); turn; hud ""; second; has 'climb up · DONE'; BG='' turn; hud ""; second; has DONE; P=q4; hud ""; one; turn; hud ""; one
echo x >> "$r/.slim/climbs/up/ledger.jsonl"; hud ""; [ "$(wc -l <<< "$o")" = 1 ]
# A tracked .slim, a folder that is gone, and a title with terminal codes.
git add -f .slim; hud ""; one; has '^repo'; git rm -rq --cached .slim
P=q5; types 'a\u001b]0;x\u0007b'; hud ""; second; has '^a'; ! grep -q $'\x1b]' <<< "$raw"
mkdir "$t/gone"; o=$(cd "$t/gone"; rmdir "$t/gone"; echo "{'session_id':'z','cwd':'$t/gone','cost':{'total_cost_usd':2}}" | tr "'" '"' | python3 "$here/bin/slim-hud" | sed 's/\x1b\[[0-9;]*m//g'); is 'gone · $2.00'
# The stop hook goes on when its state cannot be written.
S=odd; mkdir "$t/.claude/state/omc-slim/turn_end_odd"; D=$t/plain turn; [ $x = 0 ] || { cat "$t/err"; false; }
# The link follows an update, and only one that the user has. A copy elsewhere leaves it alone.
c=$t/.claude; L=$c/omc-slim-plugin; v() { mkdir -p "$c/cache/$1"; cp -r "$here/src" "$here/hooks" "$here/bin" "$c/cache/$1/"; }; v 1; v 2
begin() { echo "{\"hook_event_name\":\"SessionStart\",\"source\":\"startup\",\"cwd\":\"$r\",\"session_id\":\"l\"}" | python3 -I "$1/hooks/slim.py" session | grep -q omc-slim:reviewer; }
begin "$c/cache/2"; [ ! -e "$L" ]; ln -s "$c/cache/1" "$L"; begin "$c/cache/2"; [ "$(readlink "$L")" = "$c/cache/2" ]; begin "$here"; mkdir "$t/copies"; cp -r "$c/cache/2" "$t/copies/9"; begin "$t/copies/9"; [ "$(readlink "$L")" = "$c/cache/2" ]; begin "$c/cache/1"; [ "$(readlink "$L")" = "$c/cache/2" ]   # an older session still runs
rm -r "$c/cache/2"; begin "$c/cache/1"; [ "$(readlink "$L")" = "$c/cache/1" ]; rm "$L"; ln -s "$L" "$L"; begin "$c/cache/1"; rm "$L"; mkdir "$L"; begin "$c/cache/1"; [ ! -L "$L" ]
echo "hud checks passed"
