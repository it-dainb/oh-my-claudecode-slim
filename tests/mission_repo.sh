# Sourced by the mission tests. Gives a fresh repository $r and session $S per case, and functions that say what the lead or the user is told.
set -eEuo pipefail
trap 'echo "${0##*/} FAILED at line $LINENO"' ERR
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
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
out() { o=$(python3 -c 'import json,sys; s=open(sys.argv[1]).read()
try: print(json.dumps(json.loads(s), ensure_ascii=False))
except ValueError: print(s)' "$t/out"); }
silent() { hook hold; [ ! -s "$t/out" ] || { cat "$t/out"; false; }; }
sent() { hook hold; out; has '"block"'; has "$1"; }     # the lead is sent back
told() { hook hold; out; has 'nDONE  '; has "$1"; }  # the mission is done, and the user sees this
asks() { hook hold; out; has 'nNEEDS YOU '; has "$1"; if grep -q '"block"' <<< "$o"; then false; fi; }  # the lead may stop, and the user has to act
log() { tail -n 1 "$t/.claude/state/omc-slim/missions_$S"; }
finish() { hook stop "$1"; [ $x = 0 ] || hook stop "$1"; [ $x = 0 ]; }  # The gate may send a worker back once with the callers.
worker() { hook launch; [ $x = 0 ]; hook start "$1"; [ -z "${2:-}" ] || (cd "$r"; eval "$2"); finish "$1"; }
fresh() { S=s$((++n)); rm -rf "$t/repo"; mkdir "$r"; cd "$r"; git init -q; printf 'def price(x):\n    return x * 2\n' > a.py; echo 'print(1)' > other.py; printf 'from a import price\nassert price(2) == 6\n' > t.py; printf '# m\n## Goal\nGoal: g\nDone when: y\n## State\n' > HANDOFF.md; git add .; git commit -qm i; }
n=0
edit="sed -i 's/x \* 2/x * 3/' a.py"
cfg() { echo "{\"$r\":{\"check\":$1}}" > "$t/c.json"; }
say() { # EVENT JSON: a hook call with other fields
  x=0; python3 -I "$here/hooks/slim.py" "$1" > "$t/out" 2> "$t/err" <<< "{\"cwd\":\"${D:-$r}\",\"session_id\":\"$S\",$2}" || x=$?; size "$t/out"; out; }
types() { say open "\"hook_event_name\":\"UserPromptExpansion\",\"command_name\":\"${C:-omc-slim:mission}\",\"command_args\":\"$1\""; }
loads() { say open "\"hook_event_name\":\"PreToolUse\",\"tool_name\":\"Skill\",\"tool_input\":{\"skill\":\"${C:-omc-slim:mission}\",\"args\":\"${1:-}\"}"; }
ends() { say hold "\"hook_event_name\":\"Stop\",\"last_assistant_message\":\"${1:-}\",\"background_tasks\":[${BG:-}]"; }   # the turn ends with this message
nothing() { [ ! -s "$t/out" ] || { cat "$t/out"; false; }; }
shows() { python3 -c 'import json,sys; m=json.load(open(sys.argv[1]))["systemMessage"]; w=sys.argv[2]; assert m == w, f"\n{m}\n--- expected\n{w}"' "$t/out" "$1"; }   # exactly this notice
