#!/usr/bin/env bash
# Self-check for the mission stages. Hooks get the same input as from Claude Code. No model is called.
set -eEuo pipefail
trap 'echo "${0##*/} FAILED at line $LINENO"' ERR
here=$(cd "$(dirname "$0")/.." && pwd); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
export PYTHONDONTWRITEBYTECODE=1 HOME=$t OMC_SLIM_CONFIG=$t/c.json GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
S=s0; r=$t/repo; echo '{}' > "$t/c.json"
hook() { # EVENT [AGENT] [GOAL]
  x=0; python3 -I "$here/hooks/slim.py" "$1" > "$t/out" 2> "$t/err" <<< "{\"hook_event_name\":\"Stop\",\"cwd\":\"${D:-$r}\",\"session_id\":\"$S\",\"agent_id\":\"${2:-}\",\"source\":\"${SRC:-startup}\",\"background_tasks\":[${BG:-}],\"tool_input\":{\"subagent_type\":\"omc-slim:worker\",\"prompt\":\"Goal: ${3:-g}\\nDone when: y\"}}" || x=$?
  size "$t/out"; }
size() { python3 - "$1" <<'P'
import json,sys
s=open(sys.argv[1]).read()
try: m=json.loads(s); m=m.get("reason") or m.get("systemMessage") or ""
except Exception: m=""
assert len(m)<=600,(len(m),m)
P
}
mission() { x=0; o=$(cd "${D:-$r}"; CLAUDE_CODE_SESSION_ID=$S python3 "$here/bin/mission" "$@" 2>&1) || x=$?; }
has() { grep -q -- "$1" <<< "$o" || { echo "missing '$1' in: $o"; false; }; }
out() { o=$(cat "$t/out"); }
silent() { hook hold; [ ! -s "$t/out" ] || { cat "$t/out"; false; }; }
sent() { hook hold; out; has '"block"'; has "$1"; }     # the lead is sent back
told() { hook hold; out; has systemMessage; has "$1"; }  # it may stop, and the user sees this
finish() { hook stop "$1"; [ $x = 0 ] || hook stop "$1"; [ $x = 0 ]; }  # The gate may send a worker back once with the callers.
worker() { hook launch; [ $x = 0 ]; hook start "$1"; [ -z "${2:-}" ] || (cd "$r"; eval "$2"); finish "$1"; }
fresh() { S=s$((++n)); rm -rf "$t/repo"; mkdir "$r"; cd "$r"; git init -q; printf 'def price(x):\n    return x * 2\n' > a.py; echo 'print(1)' > other.py; printf 'from a import price\nassert price(2) == 6\n' > t.py; echo '# m' > HANDOFF.md; git add .; git commit -qm i; }
n=0
edit="sed -i 's/x \* 2/x * 3/' a.py"
# Small jobs. Work without a worker has no mission. One worker needs one check at most, and none when the project check already ran.
fresh; sed -i 's/2/3/' a.py; silent; mission status; has 'No mission'
fresh; worker w1; told 'changed no project file'; silent
fresh; echo "{\"$r\":{\"check\":\"python3 t.py\"}}" > "$t/c.json"; worker w1 "$edit"; told 'python3 t.py. passed on the final files. Nothing shows'; silent; echo '{}' > "$t/c.json"
fresh; worker w1 "$edit"; sent 'No check has passed'; silent; mission check 'python3 t.py'; [ $x = 0 ]; mission prove 'python3 t.py' a.py; [ $x = 0 ]; told 'it fails without the change'; silent
echo 1 >> a.py; silent; mission status; has 'No mission'           # later work of the lead belongs to no mission
fresh; echo __pycache__ > .gitignore; worker w1 "$edit"; (unset PYTHONDONTWRITEBYTECODE; mission prove 'python3 t.py' a.py; [ $x = 0 ])   # a cache of the first run must not reach the second
# Every stage in order, with two workers.
fresh; S2=$S; worker w1 "$edit"; hook launch; hook start w2; BG='{"id":"x"}' silent; mission status; has 'Stage: work. 1 worker'; (cd "$r"; echo 'y = 1' > n.py); finish w2
sent 'Then, before you end your turn: one omc-slim:reviewer.*then results'; mission check 'false | cat'; [ $x = 1 ]; has 'exit 1'; sent 'failed with exit 1'; mission check 'python3 t.py'; sent 'Stage: review'
hook review_start v1; hook hold; out; has 'Stage: review'; hook review_stop v1; sent 'Stage: close'; echo 2 >> HANDOFF.md
hook launch; hook start w1; echo '# fix' >> a.py; finish w1; sent 'Files changed after the last check'; mission check 'python3 t.py'; sent 'Stage: close'; sleep 0.02; echo 3 >> HANDOFF.md   # a fix round needs a check, no second review
told 'Changed after the review: a.py'; silent
# A new worker after the review needs a review, and a reviewer that never reported does not count.
fresh; worker w1 "$edit"; hook review_start v1; hook review_stop v1; worker w2 'echo 1 > n.py'; mission check true; sent 'Stage: review'; hook review_start v2; mission status; has 'Stage: review'
# Skips always work, need a reason, and reach the user. A pause holds until something new happens.
fresh; worker w1 "$edit"; worker w2; mission skip check ' '; [ $x = 2 ]; mission pause 'needs the user'; has 'Paused: needs the user'; silent; mission skip check 'the user judges the look'; mission skip review 'one line'; mission skip close 'nothing to keep'; told 'Skipped check: the user judges the look. Skipped review: one line.'
fresh; hook launch; hook start w1; sent 'never reported'; mission skip work 'it was stopped'; told 'Skipped work'   # a worker that vanished traps nobody
fresh; mission skip check x; [ $x = 1 ]; has 'No mission'
# Notes of the mission do not make a check old. Files that the check writes do not count as checked.
fresh; worker w1 "$edit"; mission check 'python3 t.py'; mkdir notes decisions; echo 1 | tee notes/a.md decisions/b.md plan.md >> HANDOFF.md; told 'passed on the final'
fresh; worker w1 "$edit"; mission check 'echo 1 > log; true'; [ $x = 1 ]; has 'NOT COUNTED.*log'; sent 'No check has passed'
fresh; echo old > log; worker w1 "$edit"; echo 'log' > .gitignore; mission check 'date +%N > log'; told 'passed'
# Weak checks: always true, tests other code, hides the error. And a check that cannot run in a clean copy.
fresh; worker w1 "$edit"; for c in true 'python3 other.py' 'python3 t.py || true'; do mission check "$c"; [ $x = 0 ]; mission prove "$c" a.py; [ $x = 1 ]; has '^UNPROVEN'; done; told 'unproven'
fresh; worker w1 "$edit"; mission prove 'python3 t.py' a.py; [ $x = 0 ]; mission check true; told 'unproven'   # a proof counts only for the command that was checked
fresh; mkdir dep; echo 1 > dep/x; echo dep > .gitignore; worker w1 "$edit"; c='cat dep/x && python3 t.py'; mission prove "$c" a.py; [ $x = 1 ]; has 'NOT PROVABLE HERE'; mission prove "$c" a.py --link dep; [ $x = 0 ]; has 'fails without the change'
# A new file, a deleted file, a subfolder, a deliberate break for a refactor, and an unchanged file.
fresh; worker w1 'mkdir -p s; echo "z = 1" > s/z.py; git rm -q other.py; echo "import os; from s.z import z; assert not os.path.exists(\"other.py\")" > u.py'; mission prove 'python3 u.py' s/z.py; [ $x = 0 ]; mission prove 'python3 u.py' other.py; [ $x = 0 ]
D=$r/s; mission prove 'cd ..; python3 u.py' z.py; [ $x = 0 ]; D=''; mission prove 'python3 u.py' t.py; [ $x = 1 ]; has 'Unchanged since'
(cd "$r"; cp u.py k; sed -i 's/not //' u.py; git diff --no-index k u.py | sed 's|a/k|a/u.py|' > "$t/p" || true; mv k u.py); mission prove 'python3 u.py' --patch "$t/p"; [ $x = 0 ]; has 'exit 1'; mission prove 'python3 u.py'; [ $x = 2 ]
echo 'no patch' > "$t/bad"; mission prove 'python3 u.py' --patch "$t/bad"; [ $x = 1 ]; has 'does not apply'
[ "$(cat "$r/s/z.py")" = 'z = 1' ]; [ -z "$(cd "$r"; git worktree list | sed 1d)" ]; [ ! -e "$r/other.py" ]       # the project is untouched
# A refactor keeps the behaviour, so taking it out proves nothing. A deliberate break does.
fresh; sed -i 's/== 6/== 4/' t.py; git commit -qam ok; worker w1 'mkdir price; git mv a.py price/double.py; echo "from price.double import price" > a.py'; mission check 'python3 t.py'; [ $x = 0 ]; mission prove 'python3 t.py' a.py price; [ $x = 1 ]; has '^UNPROVEN'
(cp price/double.py k; sed -i 's/x \* 2/x * 3/' price/double.py; git diff --no-index k price/double.py | sed 's|a/k|a/price/double.py|' > "$t/p" || true; mv k price/double.py); mission prove 'python3 t.py' --patch "$t/p"; [ $x = 0 ]; told 'fails after a deliberate break'
# Uncommitted work from before the mission is not part of the change. Commits during the mission are.
fresh; echo dirty >> other.py; worker w1; told 'changed no project file'
fresh; worker w1 "$edit; git commit -qam x"; sent 'No check has passed'
# Two sessions keep apart. A damaged log line is ignored. A worker in its own worktree proves nothing about the main files.
fresh; worker w1 "$edit"; one=$S; S=other; silent; S=$one; echo '{"half' >> "$t/.claude/state/omc-slim/facts_$S"; sent 'Stage: check'
fresh; echo "{\"$r\":{\"check\":\"true\"}}" > "$t/c.json"; hook launch; git worktree add -q "$t/wt$n"; D=$t/wt$n; hook start w1; echo 1 > "$D/new"; finish w1; D=''; (cd "$r"; sed -i 's/2/3/' a.py); sent 'No check has passed'; echo '{}' > "$t/c.json"
# After a compaction the lead gets the stage back. A subfolder and a long goal work, and no git means no mission.
fresh; hook launch x "$(printf '%0400d' 7)"; hook start w1; (cd "$r"; eval "$edit"; mkdir q); finish w1; SRC=compact hook session; out; has 'Stage: check'; D=$r/q; sent 'Stage: check'; D=''
fresh; worker w1 "$edit"; mission check 'python3 t.py'; told passed; worker w2 'echo 1 > n.py'; sent 'No check has passed'; mission check true; told '`true` passed'   # the next goal is a new mission, not a second worker
mkdir "$t/plain"; D=$t/plain; S=np; hook launch; hook start p1; finish p1; silent; mission status; has 'No mission'; mission check true; [ $x = 1 ]; has 'not in a git repository'; D=''
# Workers launched at the same moment join one mission.
fresh; for i in 1 2 3 4; do (hook launch) & done; wait; [ "$(grep -c '"Opened"' "$t/.claude/state/omc-slim/facts_$S")" = 1 ]
# Too much new data to save: the gates still work, without tying a check to exact files.
fresh; truncate -s 101M big; worker w1 "$edit"; sent 'No check has passed'; mission prove true a.py; [ $x = 1 ]; has 'less than 100 MB'; mission check true; [ $x = 1 ]; has 'cannot be saved'
# The project check of the finish gate follows the same rules: a pipe hides nothing, and an edit during the run makes it void.
cfg() { echo "{\"$r\":{\"check\":$1}}" > "$t/c.json"; }
fresh; cfg '"false | cat"'; hook launch; hook start w1; (cd "$r"; eval "$edit"); hook stop w1; [ $x = 2 ]; grep -q 'failed with exit 1' "$t/err"
fresh; cfg '"python3 t.py && sleep 1.5"'; hook launch; hook start w1; (cd "$r"; eval "$edit"); hook stop w1; [ $x = 2 ]; (sleep 0.7; echo 'x = 1' >> "$r/other.py") & hook stop w1; wait; [ $x = 0 ]; sent 'No check has passed'
fresh; hook session; cfg '["python3","t.py"]'; hook launch; [ $x = 2 ]; grep -q 'is not str' "$t/err"; hook session; [ $x = 0 ]; out; has 'config is broken'; for c in '"x","chek":"y"' null; do cfg "$c"; hook launch; [ $x = 2 ]; done; echo '{' > "$t/c.json"; hook launch; [ $x = 2 ]; echo '{}' > "$t/c.json"
# Code in a folder named notes is code.
fresh; mkdir "$r/notes"; echo 'a = 1' > "$r/notes/models.py"; git add .; git commit -qm n; worker w1 'echo "a = 2" > notes/models.py'; sent 'No check has passed'
# A proof takes names literally, says how strong it is, and links only what git ignores.
fresh; worker w1 "$edit"; mission prove 'python3 other.py' '*.py'; [ $x = 1 ]; has 'Unchanged since'; mission prove 'python3 t.py' ../x; [ $x = 1 ]; has 'outside the repository'; for l in ../x a.py none; do mission prove 'python3 t.py' a.py --link $l; [ $x = 1 ]; has 'outside\|--link takes'; done
fresh; worker w1 'echo "print(1)" > new.py'; mission prove 'python3 new.py' new.py; [ $x = 0 ]; has 'New files were removed'; mission check 'python3 new.py'; told 'does not show that their behaviour is tested'
# A loop and a mission are both held. A broken ledger is reported once, and a mission whose folder is gone still answers.
fresh; worker w1 "$edit"; mkdir -p "$r/.slim/climbs/l"; echo '{}' > "$r/.slim/climbs/l/goal.json"; echo null > "$r/.slim/climbs/l/ledger.jsonl"; sent 'climb. broke'; sent 'Stage: check'; silent; rm -rf "$r/.slim/climbs"
fresh; worker w1 "$edit"; echo '{"a/1":0.5}' > "$r/s.json"; (cd "$r"; CLAUDE_CODE_SESSION_ID=$S python3 "$here/bin/climb" start l --eval 'cat s.json' --target 1 --confirm none > /dev/null); sent 'climb l is neither'; sent 'Stage: check'; silent
fresh; git worktree add -q "$t/gone$n"; D=$t/gone$n; worker w1; echo 1 > "$D/new"; rm -rf "$D"; D=''; sent 'Stage: check'; mission check true; [ $x = 1 ]; has 'does not count'; mission skip check 'the folder is gone'; told 'Skipped check'
# When git has lost the first version, nobody can say that nothing changed.
fresh; worker w1 "$edit"; (cd "$r"; git prune --expire=now); sent 'Stage: check'
# The project check never overrides a failed check that the lead chose for the goal.
fresh; cfg '"true"'; worker w1 "echo 'x = 9' > other.py"; mission check 'python3 t.py'; [ $x = 1 ]; worker w2 'mkdir -p notes; echo 1 > notes/n.md'; mission skip review small; sent 'python3 t.py. failed'; hook launch; hook start w1; echo 'y = 2' >> "$r/other.py"; finish w1; sent 'Stage: check'; echo '{}' > "$t/c.json"
# A config that breaks during a mission does not switch the gate off, also after a resume.
fresh; worker w1 "$edit"; echo '{' > "$t/c.json"; SRC=resume hook session; [ $x = 0 ]; out; has 'config is broken'; has 'Stage: check'; sent 'Stage: check'; rm "$t/c.json"; mkdir "$t/c.json"; hook launch; [ $x = 2 ]; rmdir "$t/c.json"; echo '{}' > "$t/c.json"
# A launch that never started a worker does not tie the mission to its repository. Work in a second repository is named.
fresh; rm -rf "$t/two"; cp -r "$r" "$t/two"; D=$t/two hook launch; hook launch; hook start w1; (cd "$r"; eval "$edit"); finish w1; sent 'Stage: check'
D=$t/two hook launch; hook start w2; finish w2; mission check 'python3 t.py'; mission skip review x; mission skip close x; told "also started in $t/two"
# Odd input: a file name of any bytes, a log line that is no record, and a path through a link to the repository.
fresh; worker w1 "$edit"; worker w2; mission check 'python3 t.py'; hook review_start v; hook review_stop v; touch "$(printf "$r/caf\351")"; mission check 'python3 t.py'; echo '[1]' >> "$t/.claude/state/omc-slim/facts_$S"; mission skip close x; [ $x = 0 ]; has 'Changed after the review: caf'; told 'caf'
fresh; worker w1 "$edit"; ln -sfn "$r" "$t/ln"; mission prove 'python3 t.py' "$t/ln/a.py"; [ $x = 0 ]
# The project check cannot count for files that could not be saved. A skipped stage is not asked for later.
fresh; cfg '"python3 t.py"'; truncate -s 101M big; worker w1 "$edit"; sent 'Stage: check'; echo '{}' > "$t/c.json"
fresh; worker w1 "$edit"; worker w2; mission skip review small; has 'before you end your turn: results'
# A lead that follows the first message is sent back once for the whole mission.
fresh; worker w1 "$edit"; worker w2 'echo 1 > n.py'; sent 'Stage: check'; mission check 'python3 t.py'; mission prove 'python3 t.py' a.py; hook review_start v; hook review_stop v; echo 1 >> HANDOFF.md; told 'it fails without the change'
echo "mission checks passed"
