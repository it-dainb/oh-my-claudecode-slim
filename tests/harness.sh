# Sourced by test scripts. Gives a throwaway HOME in $t, without the git settings of the user, and the function code.
set -eu; trap 'echo "${0##*/} FAILED at line $LINENO: exit code was ${c:-?}" >&2; cat "$t/err" >&2' ERR
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
export PYTHONDONTWRITEBYTECODE=1 HOME=$t OMC_SLIM_CONFIG=$t/c.json GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
code() { set +e; "$@" >"$t/out"; c=$?; set -e; }
