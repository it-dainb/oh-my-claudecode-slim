#!/usr/bin/env bash
# Self-check for the hooks around one worker.
. "$(dirname "$0")/hook_repo.sh"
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
# A worker in a worktree of a submodule gets the check of the submodule, not that of the repository around it.
git -c protocol.file.allow=always submodule --quiet add "$r" sub; git -C sub worktree add -q "$t/ws"; echo "{\"$r\":{\"check\":\"true\"},\"$r/sub\":{\"check\":\"echo own; false\"}}" > "$t/c.json"
hook start "$t/ws"; echo 'z = 1' > "$t/ws/m.py"; code hook stop "$t/ws"; [ $c = 2 ]; grep -q '^own' "$t/err"
# Without an entry of its own, a submodule follows the repository around it, also in a worktree of that repository.
git commit -qm sub; git worktree add -q "$t/wr"; git -C "$t/wr" -c protocol.file.allow=always submodule --quiet update --init; echo "{\"$r\":{\"check\":\"echo outer; false\"}}" > "$t/c.json"
hook start "$t/wr/sub"; echo 'z = 1' > "$t/wr/sub/m.py"; code hook stop "$t/wr/sub"; [ $c = 2 ]; grep -q '^outer' "$t/err"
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
echo "worker checks passed"
