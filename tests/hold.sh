#!/usr/bin/env bash
# Self-check for an unfinished climb: the session hook reloads it, and the stop hook sends the lead back.
. "$(dirname "$0")/hook_repo.sh"
new_repo
# An unfinished climb is reloaded after a compaction.
echo '{}' > "$t/c.json"; (cd "$n"; python3 "$here/bin/climb" start up --eval 'echo "{\"a/1\":0.5}"' --target 1 --confirm none > /dev/null; python3 "$here/bin/climb" learn up 'trap one')
echo "{\"hook_event_name\":\"Stop\",\"cwd\":\"$n\",\"session_id\":\"s7\",\"source\":\"compact\"}" | python3 -I "$here/hooks/slim.py" session > "$t/out"; grep -q 'trap one' "$t/out"; grep -q 'target 1' "$t/out"
# A stop in the middle of a climb is sent back once per new step, unless it is another session, paused, waiting or finished.
stopped() { echo "{\"hook_event_name\":\"Stop\",\"cwd\":\"$n\",\"session_id\":\"${1:-c1}\",\"background_tasks\":[${2:-}]}" | python3 -I "$here/hooks/slim.py" hold > "$t/out"; }
free() { grep -q "$1" "$t/out"; if grep -q '"block"' "$t/out"; then false; fi; }   # it may stop, and the user reads this
climb() { (cd "$n"; CLAUDE_CODE_SESSION_ID=c1 python3 "$here/bin/climb" "$@" > /dev/null); }
climb start lp --eval 'echo "{\"a/1\":0.5}"' --target 1 --confirm none --flat 3; stopped c2; [ ! -s "$t/out" ]; stopped c1 '{"id":"x"}'; grep -q RUNNING "$t/out"
stopped; grep -q '"block"' "$t/out"; stopped; free 'stopped before'; climb try lp one; stopped; grep -q 'climb lp is neither' "$t/out"
climb try lp two; climb pause lp 'needs labels'; stopped; free 'needs labels'; (cd "$n"; python3 "$here/bin/climb" brief) | grep -q 'waiting: needs labels'
code climb try lp three; stopped; free 'NEEDS YOU flat'
(cd "$n"; echo '{"half' >> .slim/climbs/up/ledger.jsonl); climb start lq --eval 'echo "{\"a/1\":0.5}"' --target 1 --confirm none; stopped; grep -q 'climb lq is neither.*broke' "$t/out"   # a damaged ledger does not switch the gate off
echo "hold checks passed"
