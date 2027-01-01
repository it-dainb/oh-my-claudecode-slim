# Sourced by the hook tests. Adds to harness.sh the repository $r and the functions hook and new_repo.
. "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
r=$t/repo; mkdir "$r"; cd "$r"; git init -q
printf 'def price(x):\n    return x * 2\n' > a.py; printf 'from a import price\nassert price(2) == 4\n' > b.py; echo "# goal" > HANDOFF.md
git add a.py b.py HANDOFF.md; git commit -qm i
hook() { echo "{\"hook_event_name\":\"Stop\",\"stop_hook_active\":false,\"cwd\":\"${2:-$r}\",\"agent_id\":\"${3:-w1}\",\"session_id\":\"${4:-s1}\",\"tool_input\":{\"subagent_type\":\"${5:-omc-slim:worker}\",\"prompt\":\"${6-Goal: x Done when: y}\"}}" | python3 -I "$here/hooks/slim.py" "$1" 2>"$t/err"; }
# Makes a second repository $n with odd git settings and one commit, enters it, and empties the config.
new_repo() { n=$t/new; mkdir "$n"; cd "$n"; git init -q; git config color.ui always; git config diff.external /bin/true; echo 1 > u; git add .; git commit -qm i; echo '{}' > "$t/c.json"; }
