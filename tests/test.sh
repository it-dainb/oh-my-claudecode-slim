#!/usr/bin/env bash
# Self-check for the hooks and jobwait. Uses a throwaway HOME and repository.
set -eu; trap 'echo "FAILED at line $LINENO: exit code was ${c:-?}" >&2; cat "$t/err" >&2' ERR
here=$(cd "$(dirname "$0")/.." && pwd); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
export PYTHONDONTWRITEBYTECODE=1 HOME=$t OMC_SLIM_CONFIG=$t/c.json GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
r=$t/repo; mkdir "$r"; cd "$r"; git init -q
printf 'def price(x):\n    return x * 2\n' > a.py; printf 'from a import price\nassert price(2) == 4\n' > b.py; echo "# goal" > HANDOFF.md
git add a.py b.py HANDOFF.md; git commit -qm i
hook() { echo "{\"hook_event_name\":\"Stop\",\"stop_hook_active\":false,\"cwd\":\"${2:-$r}\",\"agent_id\":\"${3:-w1}\",\"session_id\":\"${4:-s1}\",\"tool_input\":{\"subagent_type\":\"${5:-omc-slim:worker}\",\"prompt\":\"${6-Goal: x Done when: y}\"}}" | python3 -I "$here/hooks/slim.py" "$1" 2>"$t/err"; }
code() { set +e; "$@" >"$t/out"; c=$?; set -e; }
hook session | grep -q "# goal"
hook session "$t" x s0 > "$t/out"; grep -q 'omc-slim:reviewer' "$t/out"              # a project without a handoff still gets the rules
# A forced model is named, and a force without a model is reported.
export CLAUDE_CODE_SUBAGENT_MODEL_FORCE=true; CLAUDE_CODE_SUBAGENT_MODEL=sonnet hook session | grep -q 'every agent runs on sonnet'
for m in '' inherit; do CLAUDE_CODE_SUBAGENT_MODEL=$m hook session | grep -q 'without a model'; done; unset CLAUDE_CODE_SUBAGENT_MODEL_FORCE
echo "# dirty before start" >> b.py
hook start; code hook stop; [ $c = 0 ]                                            # someone else's dirty file is not blamed
echo "{\"$r\":{\"check\":\"python3 b.py\"}}" > "$t/c.json"
hook start; sed -i 's/x \* 2/x * 3/' a.py
code hook stop; [ $c = 2 ]; grep -q 'b.py:2' "$t/err"; grep -q 'failed with exit 1' "$t/err"  # caller listed, check fails
code hook stop; [ $c = 2 ]; code hook stop; [ $c = 0 ]                             # stops blocking after two tries
git commit -qam x3; hook start; sed -i 's/x \* 3/x * 2/' a.py; code hook stop; [ $c = 2 ]; if grep -q 'failed' "$t/err"; then false; fi
code hook stop; [ $c = 0 ]                                                        # passes once confirmed and green
hook start; sed -i 's/x \* 2/x * 5/' a.py; git commit -qam w; code hook stop; [ $c = 2 ]      # committed work is still checked
git worktree add -q "$t/wt"; hook start "$t/wt"; echo 'y = 1' > "$t/wt/n.py"; code hook stop "$t/wt"; [ $c = 2 ]  # worktree uses main config
# Untracked files, methods, new functions, odd git config, a repo with no commits, a broken config.
n=$t/new; mkdir "$n"; cd "$n"; git init -q; echo "{\"$n\":{\"check\":\"false\"}}" > "$t/c.json"; echo 1 > u; hook start "$n"; echo 22 > u; code hook stop "$n"; [ $c = 2 ]
echo '{}' > "$t/c.json"; git config color.ui always; git config diff.external /bin/true
printf 'class Shop:\n    def total(self):\n        return 1\n\n\ndef lone():\n    return 1\n' > s.py; echo 'Shop().total(); lone()' > z.py; git add .; git commit -qm i
hook start "$n"; sed -i '3s/1/2/' s.py; code hook stop "$n"; [ $c = 2 ]; grep -q '^total: 1 use' "$t/err"; code hook stop "$n"
git commit -qam v2
printf 'def tail():\n    return 1\n\n\n\n' > e.py; git add .; git commit -qm e; hook start "$n"; printf 'def tail():\n    return 1\n' > e.py; code hook stop "$n"; [ $c = 0 ]   # trailing blank lines removed
hook start "$n"; printf '\n\ndef added():\n    return 3\n' >> s.py; code hook stop "$n"; [ $c = 0 ]
printf 'def outer(x):\n    def helper():\n        return 1\n    if x:\n        return 2\n' > o.py; echo 'outer(1)' > y.py; git add .; git commit -qm o
hook start "$n"; sed -i '5s/2/3/' o.py; code hook stop "$n"; [ $c = 2 ]; grep -q '^outer: 1 use' "$t/err"; code hook stop "$n"
echo z.tmp > .gitignore; git add .; git commit -qm g; hook start "$n"; sleep 0.05; echo 1 > z.tmp; code hook stop "$n"; [ $c = 0 ]   # ignored file only
mkdir d; echo 1 > d/f; git add .; git commit -qm d; rm -r d; echo 1 > d; hook start "$n"; [ -s "$t/.claude/state/omc-slim/w1.json" ]; code hook stop "$n"
echo '{bad' > "$t/c.json"; hook start "$n"; echo 1 >> s.py; code hook stop "$n"; [ $c = 2 ]; grep -q 'hook broke' "$t/err"
# An unfinished climb is reloaded after a compaction.
echo '{}' > "$t/c.json"; (cd "$n"; python3 "$here/bin/climb" start up --eval 'echo "{\"a/1\":0.5}"' --target 1 --confirm none > /dev/null; python3 "$here/bin/climb" learn up 'trap one')
echo "{\"hook_event_name\":\"Stop\",\"cwd\":\"$n\",\"session_id\":\"s7\",\"source\":\"compact\"}" | python3 -I "$here/hooks/slim.py" session > "$t/out"; grep -q 'trap one' "$t/out"; grep -q 'target 1' "$t/out"
# A stop in the middle of a climb is sent back once per new step, unless it is another session, paused, waiting or finished.
stopped() { echo "{\"hook_event_name\":\"Stop\",\"cwd\":\"$n\",\"session_id\":\"${1:-c1}\",\"background_tasks\":[${2:-}]}" | python3 -I "$here/hooks/slim.py" hold > "$t/out"; }
climb() { (cd "$n"; CLAUDE_CODE_SESSION_ID=c1 python3 "$here/bin/climb" "$@" > /dev/null); }
climb start lp --eval 'echo "{\"a/1\":0.5}"' --target 1 --confirm none --flat 3; stopped c2; [ ! -s "$t/out" ]; stopped c1 '{"id":"x"}'; [ ! -s "$t/out" ]
stopped; grep -q '"block"' "$t/out"; stopped; [ ! -s "$t/out" ]; climb try lp one; stopped; grep -q 'climb lp is neither' "$t/out"
climb try lp two; climb pause lp 'needs labels'; stopped; [ ! -s "$t/out" ]; (cd "$n"; python3 "$here/bin/climb" brief) | grep -q 'waiting: needs labels'
code climb try lp three; stopped; [ ! -s "$t/out" ]   # flat
# Everything the session hook prints stays under the limit of Claude Code.
cp HANDOFF.md "$t/h0" 2>/dev/null || true; printf '%20000s' x > HANDOFF.md; (cd "$n"; for i in $(seq 30); do python3 "$here/bin/climb" learn up "$(printf 'long %0200d' $i)"; done); [ "$(hook session "$n" x s8 | wc -m)" -le 9900 ]; hook session "$n" x s8 | grep -q 'Cut at'; python3 -c 'print("\U0001F600" * 9000)' > HANDOFF.md; [ "$(hook session "$n" x s8 | python3 -c 'import sys; print(len(sys.stdin.read().encode("utf-16-le")) // 2)')" -le 9900 ]; if [ -f "$t/h0" ]; then cp "$t/h0" HANDOFF.md; else rm HANDOFF.md; fi
(cd "$n"; echo '{"half' >> .git/climb/up/ledger.jsonl); climb start lq --eval 'echo "{\"a/1\":0.5}"' --target 1 --confirm none; stopped; grep -q 'climb lq is neither.*broke' "$t/out"   # a damaged ledger does not switch the gate off
# Lead gate: three unrecorded workers block a fourth, until the handoff changes. Repeated stops of one worker count once.
echo '{}' > "$t/c.json"; code hook launch "$n" x s2; [ $c = 0 ]
code hook launch "$n" x s2 omc-slim:worker "Goal: x"; [ $c = 2 ]; grep -q "no .Done when" "$t/err"
for w in a a a b; do hook stop "$n" $w s2; done; code hook launch "$n" x s2; [ $c = 0 ]
hook stop "$n" c s2; code hook launch "$n" x s2; [ $c = 2 ]; grep -q '3 workers finished' "$t/err"
code hook launch "$n" x s2 Explore; [ $c = 0 ]; code hook launch "$n" x s3; [ $c = 0 ]
sleep 0.05; echo '# m' > "$n/HANDOFF.md"; code hook launch "$n" x s2; [ $c = 0 ]
# A worker that is sent back is not finished yet.
echo "{\"$n\":{\"check\":\"false\"}}" > "$t/c.json"; for w in d e f; do hook start "$n" $w s2; done; echo 2 >> "$n/u"
for w in d e f; do code hook stop "$n" $w s2; [ $c = 2 ]; done; code hook launch "$n" x s2; [ $c = 0 ]; echo '{}' > "$t/c.json"
# The handoff belongs to the main repository and stays put when the lead changes directory.
git worktree add -q "$t/w2"; hook session "$t/w2" x s4 | grep -q '# m'
g=$t/plain; mkdir -p "$g/sub"; echo '# plain' > "$g/HANDOFF.md"; hook session "$g" x s5 | grep -q '# plain'; hook session "$g/sub" x s5 | grep -q '# plain'
echo '# new' > "$g/new.md"; echo "{\"$g\":{\"handoff\":\"new.md\"}}" > "$t/c.json"   # a resumed session follows a changed setting
echo "{\"hook_event_name\":\"Stop\",\"cwd\":\"$g\",\"session_id\":\"s5\",\"source\":\"resume\"}" | python3 -I "$here/hooks/slim.py" session | grep -q '# new'
echo "{\"$n/sub\":{\"check\":\"true\"}}" > "$t/c.json"; mkdir -p "$n/sub"; hook session "$n/sub" x s6 | grep -q '# m'; echo '{}' > "$t/c.json"
mkdir -p "$n/sub"; hook session "$n/sub" | grep -q 'you are the lead'
[ -z "$(echo "{\"hook_event_name\":\"Stop\",\"cwd\":\"$n\",\"session_id\":\"s8\",\"agent_type\":\"omc-slim:worker\"}" | python3 -I "$here/hooks/slim.py" session)" ]
echo "{\"hook_event_name\":\"Stop\",\"cwd\":\"$n\",\"session_id\":\"s9\",\"tool_input\":{\"subagent_type\":\"omc-slim:reader\",\"name\":\"x\"}}" > "$t/named"
code python3 -I "$here/hooks/slim.py" launch < "$t/named" 2>/dev/null; [ $c = 2 ]
cp "$n/HANDOFF.md" "$t/h"; printf '%9500s' x > "$n/HANDOFF.md"; code hook launch "$n" x s9; [ $c = 2 ]; grep -q '9500 characters' "$t/err"; cp "$t/h" "$n/HANDOFF.md"
code hook launch "$n" x s9; [ $c = 0 ]
j=$here/bin/jobwait; l=$t/l
job() { rm -f "$l.exit"; bash -c "sleep 1; $1; echo \$? > $l.exit" > "$l" 2>&1 & }
job true; code "$j" --pid $! --log "$l" --every 1; [ $c = 0 ]
job false; code "$j" --pid $! --log "$l" --every 1; [ $c = 1 ]
rm -f "$l.exit"; sleep 1 & code "$j" --pid $! --log "$l" --every 1; [ $c = 4 ]
sleep 30 & p=$!; code "$j" --pid $p --log "$t/none" --stall 00 --every 08; [ $c = 2 ]; kill $p
mkdir "$t/bin"; printf '#!/bin/sh\nexit 255\n' > "$t/bin/ssh"; chmod +x "$t/bin/ssh"; PATH=$t/bin:$PATH code "$j" --host h --pid 1 --log "$l" --every 0; [ $c = 3 ]
code "$j" --pid x --log l 2>/dev/null; [ $c = 64 ]
ps=; for s in setup climb mission; do bash "$here/tests/$s.sh" & ps="$ps $!"; done
for p in $ps; do code wait "$p"; [ $c = 0 ]; done; echo "all checks passed"
