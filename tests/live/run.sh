#!/usr/bin/env bash
# Runs real Claude with only this plugin, in a container that sees none of this machine's Claude setup.
# Usage: run.sh                      small built-in task
#        run.sh PROJECT "PROMPT"     works on a copy of PROJECT; the original is not mounted
# Needs a token from `claude setup-token` in CLAUDE_CODE_OAUTH_TOKEN or ~/.config/omc-slim/token.
set -eu
here=$(cd "$(dirname "$0")" && pwd); bin=$(readlink -f "${CLAUDE_BIN:-$(command -v claude)}")
[ $# = 0 ] || [ $# = 2 ] || { sed -n 3,5p "$0"; exit 64; }
f=~/.config/omc-slim/token
[ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] || { [ -r "$f" ] && CLAUDE_CODE_OAUTH_TOKEN=$(cat "$f"); } || { echo "No token. Run 'claude setup-token' in your own terminal and save it to $f." >&2; exit 3; }
export CLAUDE_CODE_OAUTH_TOKEN
out=$(mktemp -d "${OUT:-${TMPDIR:-/tmp}}/omc-slim-live.XXXXXX"); mkdir -p "$out/home/.claude" "$out/work"
if [ $# = 2 ]; then
  cp -a "$1/." "$out/work/"; prompt=$2
else
  cd "$out/work"; printf 'def price(x):\n    return x * 2\n' > a.py; printf 'from a import price\nassert price(2) == 4\n' > test_b.py
  git init -q; git add .; git -c user.name=t -c user.email=t@t commit -qm start
  echo '{"/run/live/work": {"check": "python3 test_b.py"}}' > "$out/home/.claude/omc-slim.json"
  prompt='Use the omc-slim:mission skill. Ask omc-slim:reader what price() returns and who uses it. Then have one omc-slim:worker make price() return three times x and update what depends on it. Record the result in HANDOFF.md.'
fi
docker build -q -t omc-slim-e2e "$here/../e2e" >/dev/null
rc=0
hide=(); [ ! -f "$here/../../.env" ] || hide=(-v /dev/null:/plugin/.env:ro)  # The model must not see a token that lies here.
docker run --rm --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges -e CLAUDE_CODE_OAUTH_TOKEN -e CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 -e HOME=/run/live/home \
  -v "$bin:/usr/local/bin/claude:ro" -v "$here/../..:/plugin:ro" "${hide[@]}" -v "$out:/run/live" -w /run/live/work omc-slim-e2e \
  timeout "${LIMIT:-900}" claude -p "$prompt" --plugin-dir /plugin --model "${MODEL:-opus}" --max-budget-usd "${BUDGET:-2}" \
  --dangerously-skip-permissions --output-format stream-json --verbose < /dev/null > "$out/run.jsonl" || rc=$?
python3 -I "$here/report.py" "$out" || rc=1
[ $# = 2 ] || (cd "$out/work"; python3 test_b.py && python3 -c 'from a import price; assert price(2) == 6' && grep -q . HANDOFF.md && echo "ok   built-in task done") || { echo "FAIL built-in task"; rc=1; }
echo "files: $out"; exit $rc
