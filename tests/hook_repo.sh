# Sourced by the hook tests. Gives a throwaway HOME, the repository $r, and the functions hook, code and new_repo.
set -eu; trap 'echo "FAILED at line $LINENO: exit code was ${c:-?}" >&2; cat "$t/err" >&2' ERR
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
export PYTHONDONTWRITEBYTECODE=1 HOME=$t OMC_SLIM_CONFIG=$t/c.json GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
r=$t/repo; mkdir "$r"; cd "$r"; git init -q
printf 'def price(x):\n    return x * 2\n' > a.py; printf 'from a import price\nassert price(2) == 4\n' > b.py; echo "# goal" > HANDOFF.md
git add a.py b.py HANDOFF.md; git commit -qm i
hook() { echo "{\"hook_event_name\":\"Stop\",\"stop_hook_active\":false,\"cwd\":\"${2:-$r}\",\"agent_id\":\"${3:-w1}\",\"session_id\":\"${4:-s1}\",\"tool_input\":{\"subagent_type\":\"${5:-omc-slim:worker}\",\"prompt\":\"${6-Goal: x Done when: y}\"}}" | python3 -I "$here/hooks/slim.py" "$1" 2>"$t/err"; }
code() { set +e; "$@" >"$t/out"; c=$?; set -e; }
# A second repository $n with odd git settings and one commit.
new_repo() { n=$t/new; mkdir "$n"; cd "$n"; git init -q; git config color.ui always; git config diff.external /bin/true; echo 1 > u; git add .; git commit -qm i; echo '{}' > "$t/c.json"; }
