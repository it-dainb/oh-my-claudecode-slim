#!/usr/bin/env bash
# Self-check for bin/climb. No model is called.
set -eEuo pipefail
trap 'echo "${0##*/} FAILED at line $LINENO"' ERR
c=$(cd "$(dirname "$0")/.." && pwd)/bin/climb; t=$(mktemp -d); h=$(mktemp -d); trap 'rm -rf "$t" "$h"' EXIT
export HOME=$h GIT_CONFIG_GLOBAL=/dev/null
out() { x=0; o=$("$c" "$@" 2>&1) || x=$?; }
has() { grep -q -- "$1" <<< "$o" || { echo "missing '$1' in: $o"; false; }; }
cd "$t"; git init -q; git config user.email a@b.c; git config user.name a
echo '{"a/1":0.5,"a/2":0.5,"b/1":0.5,"c/1":0.5}' > dev.json; echo '{"z/1":0.4}' > held.json; echo truth > gold; echo held.json > .gitignore; git add .; git commit -qm x
mkdir sub; cd sub
out start m --eval 'cat dev.json' --confirm 'cat held.json' --target 0.9 --lock ../gold --flat 3; [ $x = 0 ]; has 'best 0.5'
out start m --eval 'cat dev.json' --target 1 --confirm none; [ $x = 2 ]; has 'm exists'
out start z --eval 'cat dev.json' --target 1; [ $x = 2 ]; has 'groups you have not looked at'
cd ..; new=$t/new.py; echo keepme > "$new"
echo '{"a/1":0.7,"a/2":0.7,"b/1":0.6,"c/1":0.5}' > dev.json; out try m general; has 'KEEP #1'; has '2 groups better'
echo '{"a/1":0.7,"a/2":0.7,"b/1":0.6,"c/1":0.9}' > dev.json; rm "$new"; out try m 'one book'; has 'NARROW #2'; has 'Without c'; has 'git diff'; out confirm m; [ $x = 1 ]; has 'REFUSED. These files differ from the best version #1: dev.json, new.py'
out learn m 'c is a scan, not a layout'; out brief; has 'climb status m'; has 'NARROW one book'; has 'c is a scan'
git restore --source=refs/climb/m/1 --worktree -- .; [ "$(cat "$new")" = keepme ]; grep -q '"c/1":0.5' dev.json; [ -z "$(git diff --cached)" ]
echo '{"a/1":0.1,"a/2":0.7,"b/1":0.6,"c/1":0.5}' > dev.json; out try m worse; has 'REJECT'
echo '{"a/1":1}' > dev.json; out try m subset; has 'INVALID'; [ $x = 3 ]; has FLAT          # scoring fewer items is not progress
echo oops > dev.json; out try m broken; [ $x = 1 ]; has 'Nothing was recorded'
echo '{"a/1":0.95,"a/2":0.95,"b/1":0.95,"c/1":0.95}' > dev.json
echo easier > gold; out try m good; [ $x = 1 ]; has 'REFUSED. Locked files changed: gold'; echo truth > gold
out try m good; has KEEP; has 'climb confirm'; out status m; [ $x = 1 ]
out confirm m; has 'in order: 0.4 for #6'; has 'partly fitted'; [ $x = 0 ]; out status m; [ $x = 1 ]
echo '{"z/1":0.92}' > held.json; out confirm m; has '0.4 for #6, 0.92 for #6'; has DONE; out status m; [ $x = 0 ]; out brief; [ -z "$o" ]   # a finished climb is not reloaded
echo easier > gold; out log m; has '#2 .* NARROW 0.725 one book'; out relock m 'gold typo'; has 'changed 1 time'; out status m; has 'gold typo'
echo '{"a/x/1":0.5,"b/x/1":0.5,"a/y/1":0.5,"b/y/1":0.5}' > dev.json; out relock m 'classes' --eval 'cat dev.json; :' ; [ $x = 0 ]
echo '{"a/x/1":0.9,"b/x/1":0.9,"a/y/1":0.4,"b/y/1":0.4}' > dev.json; out try m shift; has KEEP; has 'c is a scan'; has 'got worse: y -0.1'
out try m again; has 'NO RESULT'; out relock m 'regrouped'; out log m; has 'regrouped .right after NO RESULT'
out start m2 --eval 'cat dev.json' --target 1 --confirm none; has 'earlier climbs'; has 'c is a scan'
# No command changes the files, the branch or the index. A tracked file that is ignored is saved too.
r() { rm -rf "$t.p"; mkdir "$t.p"; cd "$t.p"; git init -q; git config user.email a@b.c; git config user.name a; echo '{"a/1":0.5,"b/1":0.5}' > dev.json; echo v1 > app.py; }
r; trap 'rm -rf "$t" "$t.p"' EXIT; echo '*.cfg' > .gitignore; echo prod > p.cfg; git add -f .; git commit -qm x; echo local >> p.cfg; echo mine > staged.py; git add staged.py; mkdir 'süb dir'; echo 1 > 'süb dir/n w.py'
state() { git status --porcelain; git rev-parse HEAD; git ls-files -s; find . \( -path ./.git -o -path ./.slim \) -prune -o -type f -print0 | sort -z | xargs -0 md5sum; }; before=$(state)
out start m --eval 'cat dev.json' --target 1 --confirm none; cd 'süb dir'; out try m same; has 'NO RESULT'; out status m; out relock m again; cd ..; [ "$(state)" = "$before" ]; git show refs/climb/m/1:p.cfg | grep -q local
# A version that cannot be saved is an error, and nothing is recorded.
r; git add .; git commit -qm x; git init -q vendor; out start m --eval 'cat dev.json' --target 1 --confirm none; [ $x = 1 ]; has 'cannot be saved'; [ ! -e .slim/climbs/m/ledger.jsonl ]
r; truncate -s 101M big; out start m --eval 'cat dev.json' --target 1 --confirm none; [ $x = 1 ]; has 'gitignore'
r; out start m --eval 'cat dev.json; [ ! -e go ] || truncate -s 101M big' --target 1 --confirm none; touch go; out try m 'long run'; has 'INVALID.*100 MB'; grep -q 'long run' .slim/climbs/m/ledger.jsonl   # the score is kept
# Locks: missing paths, folders, a caller in a subfolder, Python caches, the confirm command.
r; mkdir d; echo 1 > d/gold; cd d; out start m --eval 'cat dev.json' --target 1 --confirm none --lock nope; [ $x = 2 ]; has 'no such file'
out start m --eval 'cat dev.json' --target 1 --confirm 'cat held; true' --lock .; [ $x = 0 ]; cd ..; echo '{"z/1":1}' > held
mkdir d/__pycache__; echo c > d/__pycache__/c; out try m x; has 'NO RESULT'; echo 2 > d/gold; out confirm m; [ $x = 1 ]; has 'REFUSED. Locked files changed: d'
out relock m why --confirm 'cat dev.json'; [ $x = 2 ]; out start n --eval 'cat dev.json' --confirm 'cat dev.json' --target 1; [ $x = 2 ]
# Files that the evaluation creates do not block confirm. A saved file that changes during it makes the score invalid.
r; out start m --eval 'date +%N > out; cat dev.json' --confirm "date +%N > rep; echo '{\"z/1\":1}'" --target 0.5; [ $x = 1 ]; has 'new or changed.*out'
echo out > .gitignore; out start m --eval 'date +%N > out; cat dev.json' --confirm "date +%N > rep; echo '{\"z/1\":1}'" --target 0.5; [ $x = 0 ]; out confirm m; has 'new or changed.*rep'
echo rep >> .gitignore; out confirm m; has DONE; out confirm m; has DONE; out status m; [ $x = 0 ]; out try m same; has 'NO RESULT'
echo v9 > app.py; out status m; [ $x = 1 ]; has 'not for them: app.py'; if grep -q DONE <<< "$o"; then false; fi; out confirm m; has 'REFUSED'; [ $x = 1 ]
r; echo 1 > run.log; out start m --eval 'date +%N >> run.log; cat dev.json' --target 0.9 --confirm none; [ $x = 1 ]; has 'run.log. If the evaluation writes'
echo run.log > .gitignore; out start m --eval 'date +%N >> run.log; cat dev.json; sleep $(cat s 2>/dev/null || echo 0)' --target 0.9 --confirm none; [ $x = 0 ]
echo 1.5 > s; (sleep 0.7; echo v2 > app.py) & out try m 'edit meanwhile'; wait; has 'INVALID'; has 'does not count: app.py'
r; echo 1 > old.log; out start m --eval 'cat dev.json' --target 0.5 --confirm "echo '{\"z/1\":1}'"; echo 2 > old.log; out confirm m; has REFUSED; echo old.log > .gitignore; out confirm m; has REFUSED; out relock m "old.log is an output"; out confirm m; has DONE   # a scored file stays scored when git ignores it later
r; echo run.log > .gitignore; echo 1.5 > s; out start m --eval 'cat dev.json; sleep $(cat s 2>/dev/null || echo 0)' --target 0.9 --confirm none
# Ignored files are named at the start unless a lock covers them.
r; printf 'set.env\ndata/\n' > .gitignore; echo 1 > set.env; mkdir data; echo 1 > data/x; out start m --eval 'cat dev.json' --target 0.9 --confirm none --lock data/x; has 'does not see changes in them: data/, set.env'
r; printf 'set.env\ndata/\n' > .gitignore; echo 1 > set.env; mkdir data; echo 1 > data/x; out start m --eval 'cat dev.json' --target 0.9 --confirm none --lock data; has 'in them: set.env\.'; echo 2 > data/x; out try m x; has 'REFUSED. Locked'
r; echo '*.png' > .gitignore; mkdir -p data/0; echo 1 > data/0/a.png; echo 1 > b.png; out start m --eval 'cat dev.json' --target 0.9 --confirm none; has 'in them: b.png, data/\.'; out relock m why --lock data; [ $x = 0 ]; has 'in them: b.png\.'
# A locked path that changes during a run or after it does not count as scored, also when git ignores it.
r; echo set.env > .gitignore; echo 1 > set.env; out start m --eval '[ ! -e go ] || { rm go; echo 2 > set.env; }; cat dev.json' --target 0.5 --confirm none --lock set.env; has DONE; touch go; git add go; out try m x; has 'INVALID.*set.env'; out status m; [ $x = 1 ]; has 'not for them: .*set.env'
# Invalid runs say nothing about an idea, so they do not count as failed tries.
r; echo 1 > gen; out start m --eval 'cat dev.json; [ ! -e go ] || date +%N > gen' --target 0.9 --confirm none --flat 2; touch go; for i in 1 2 3; do out try m "idea $i"; has INVALID; done; [ $x = 0 ]; out log m; has 'idea 3'; out status m; [ $x = 1 ]; ! grep -q 'without success\|FLAT' <<< "$o"
# File names may hold any bytes, and a deleted file counts even when a rule ignores it.
r; echo '*.cfg' > .gitignore; echo 1 > m.cfg; git add -f .; git commit -qm x; out start m --eval 'cat dev.json; [ ! -e go ] || touch "$(printf "caf\351.txt")"' --target 0.5 --confirm none; has DONE; git rm -q m.cfg; out status m; [ $x = 1 ]; has 'm.cfg'; touch go; out try m bytes; has 'INVALID'
# A new file that appears while a try runs makes the score invalid, whoever wrote it.
r; printf 'run.log\ngo\n' > .gitignore; out start m --eval '[ ! -e go ] || { sleep 1.4; }; cat dev.json' --target 0.5 --confirm "echo '{\"z/1\":1}'"; touch go; (sleep 0.7; echo a > plug.py) & out try m one; wait; has 'INVALID.*plug.py'; out status m; [ $x = 1 ]; has 'not for them: plug.py'; out confirm m; has 'REFUSED'; rm plug.py; out confirm m; has DONE
r; echo run.log > .gitignore; echo 1.5 > s; out start m --eval 'cat dev.json; sleep $(cat s 2>/dev/null || echo 0)' --target 0.9 --confirm none
# A lesson can be written while a try runs. Links inside a locked folder are followed, and relock keeps old locks.
"$c" try m slow > /dev/null 2>&1 & sleep 0.7; "$c" learn m 'while running'; wait; out log m; has 'lesson while running'; has '#2 .*slow'
# DONE is never said for files that were not scored: a rejected try, a new file, a tracked file that is ignored, an edit during confirm.
r; echo '*.cfg' > .gitignore; echo 1 > m.cfg; git add -f .; git commit -qm x; out start m --eval 'cat dev.json' --target 0.5 --confirm "sleep \$(cat s.cfg 2>/dev/null || echo 0); echo '{\"z/1\":1}'"; out confirm m; has DONE
none() { if grep -q DONE <<< "$o"; then echo "DONE in: $o"; false; fi; }
cp dev.json keep.cfg; echo '{"a/1":0.1,"b/1":0.5}' > dev.json; out try m bad; has REJECT; none; cp keep.cfg dev.json; out status m; has DONE
echo 1 > rule.py; out status m; has 'rule.py'; none; out confirm m; has REFUSED; rm rule.py; echo 2 > m.cfg; out status m; has 'm.cfg'; none; echo 1 > m.cfg
echo 1.5 > s.cfg; (sleep 0.7; echo v2 > app.py) & out confirm m; wait; [ $x = 1 ]; has 'app.py. If the evaluation'; none
r; mkdir ext d; echo 1 > ext/gold; ln -s ../ext d/sub; echo 1 > e; out start m --eval 'cat dev.json' --target 1 --confirm none --lock d; out relock m more --lock e; echo 2 > ext/gold; out try m x; has 'Locked files changed: d'
# Scores that do not count.
r; echo '{"a/1":Infinity,"b/1":1}' > dev.json; out start m --eval 'cat dev.json' --target 1 --confirm none; [ $x = 1 ]; has 'no usable scores'; echo '{"a/1":NaN}' > dev.json; out start m --eval 'cat dev.json' --target 1 --confirm none; [ $x = 1 ]
echo '{"a/1":1}' > dev.json; out start m --eval 'cat dev.json; exit 3' --target 1 --confirm none; [ $x = 1 ]; has 'exit 3'
# Two tries at once, from two worktrees: the better one stays the best.
r; git add .; git commit -qm x; rm -rf "$t.w"; git worktree add -q "$t.w"; out start m --eval 'sleep $(cat s 2>/dev/null || echo 0); cat dev.json' --target 1 --confirm none
echo 1.5 > s; echo '{"a/1":0.9,"b/1":0.9}' > dev.json; "$c" try m good > /dev/null & sleep 0.7
cd "$t.w"; echo '{"a/1":0.6,"b/1":0.6}' > dev.json; out try m mediocre; wait; has REJECT; has 'best 0.9'; cd "$t.p"; rm -rf "$t.w"
# A damaged or old ledger does not hide the others.
r; for n in m n o; do out start $n --eval 'cat dev.json' --target 1 --confirm none; done; echo '{"half' >> .slim/climbs/m/ledger.jsonl; touch -d '20 days ago' .slim/climbs/o/ledger.jsonl
out brief; [ $x = 0 ]; has 'm/ledger.jsonl cannot be read'; has 'Climb n:'; if grep -q 'Climb o:' <<< "$o"; then false; fi
out status m; [ $x = 1 ]; has 'Repair the broken line'; out start k --eval 'cat dev.json' --target 1 --confirm none; [ $x = 0 ]
# Lower is better, with a noisy evaluation.
r; echo n > .gitignore; echo 0 > n; echo 10 > lvl; printf 'n=$(cat n); echo $((n+1)) > n; l=$(cat lvl); echo "{\\"a/1\\":$((l+n%%2)),\\"b/1\\":$((l+n%%2))}"\n' > e.sh
out start q --min --eval 'sh e.sh' --target 3 --confirm none; has 'best 10.4'
out try q nothing; has 'NO RESULT'
echo 5 > lvl; out try q real; has KEEP; has 'change -4.9'; has 'best 5.5'
echo 2 > lvl; out try q goal; has 'DONE on the tuning data only'; out status q; [ $x = 0 ]
cd /; mkdir -p "$t/../climb_plain_$$"; cd "$t/../climb_plain_$$"; out start q --eval x --target 1 --confirm none; [ $x = 2 ]; has 'needs a git repository'; out brief; [ $x = 0 ]; [ -z "$o" ]; cd /; rmdir "$t/../climb_plain_$$"
r; out start m --eval 'cat dev.json' --target 0.5 --confirm ''; [ $x = 2 ]; has 'command is empty'; out start m --eval 'cat dev.json' --target 0.5 --confirm none; has DONE; echo dev.json > .git/info/exclude; echo '{"a/1":0}' > dev.json; out status m; [ $x = 1 ]; has 'not for them: dev.json'   # a scored file that git no longer sees
r; mkdir d; touch "$(printf 'd/caf\351')"; out start m --eval 'cat dev.json' --target 0.5 --confirm none --lock d; has DONE; echo null >> .slim/climbs/m/ledger.jsonl; out status m; [ $x = 1 ]; has 'cannot be read'; out hold s; [ $x = 1 ]; has 'may be unfinished'; : > .slim/climbs/m/ledger.jsonl; out hold s; [ $x = 1 ]; has 'no baseline was measured'; out status m; [ $x = 1 ]; has 'no baseline'; touch -d '20 days ago' .slim/climbs/m/ledger.jsonl; out hold s; [ $x = 0 ]
echo "climb checks passed"
