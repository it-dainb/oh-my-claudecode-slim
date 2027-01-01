#!/usr/bin/env bash
# Self-check for the folder .slim: where it is, that git never sees it, and what happens when it cannot be used.
. "$(dirname "$0")/hook_repo.sh"
climb() { (cd "$1"; shift; python3 "$here/bin/climb" "$@"); }
lacks() { if grep -q -- "$1" "$t/out"; then echo "found '$1'" >&2; false; fi; }   # not `code grep`, which empties the file first
begin() { climb "$1" start "$2" --eval 'echo "{\"a/1\":0.5}"' --target 1 --confirm none; }
begin "$r" one > "$t/out"; [ -f "$r/.slim/climbs/one/goal.json" ]; [ -z "$(git -C "$r" status --porcelain)" ]; lacks '\.slim'; [ ! -e "$r/.gitignore" ]
echo 1 > "$r/new"; code climb "$r" try one idea; lacks INVALID; code climb "$r" log one; grep -q idea "$t/out"; lacks INVALID   # the ledger is no changed file
# A worktree shares the climbs of the main repository. A submodule has its own.
git worktree add -q "$t/wt"; code climb "$t/wt" status one; [ $c = 1 ]; grep -q '^one: best' "$t/out"; [ ! -e "$t/wt/.slim" ]
git init -q "$t/outer"; cd "$t/outer"; git -c protocol.file.allow=always submodule --quiet add "$r" sub; git commit -qm s; begin "$t/outer/sub" two > /dev/null; [ -d "$t/outer/sub/.slim/climbs/two" ]; [ -z "$(git status --porcelain)" ]
# A folder that came with the repository is refused, and the session hook says why.
mkdir "$t/bad"; cd "$t/bad"; git init -q; mkdir -p .slim/climbs/x; echo '{}' > .slim/climbs/x/goal.json; echo planted > .slim/climbs/x/ledger.jsonl; git add -f .slim; git commit -qm x
code climb "$t/bad" status x 2> "$t/err"; [ $c = 1 ]; grep -q 'Git tracks files' "$t/err"; code hook session "$t/bad" x s2; grep -q 'Git tracks files' "$t/out"; lacks planted
# A folder that cannot be written.
mkdir "$t/full"; cd "$t/full"; git init -q; echo 1 > a; git add .; git commit -qm x; echo file > .slim; code begin "$t/full" x 2> "$t/err"; [ $c = 1 ]; grep -q 'cannot be written' "$t/err"
echo "slim_folder checks passed"
