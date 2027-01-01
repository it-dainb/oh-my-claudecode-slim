#!/usr/bin/env bash
# Self-check for slim-setup. It works on settings in a temporary folder only.
set -eEuo pipefail
trap 'echo "${0##*/} FAILED at line $LINENO"' ERR
here=$(cd "$(dirname "$0")/.." && pwd); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
export PYTHONDONTWRITEBYTECODE=1 HOME=$t CLAUDE_CONFIG_DIR=$t/cc OMC_SLIM_CONFIG=$t/c.json; unset CLAUDE_CODE_SUBAGENT_MODEL CLAUDE_CODE_SUBAGENT_MODEL_FORCE; mkdir "$t/cc"; f=$t/cc/settings.json
run() { x=0; o=$(python3 "$here/bin/slim-setup" "$@" 2>&1) || x=$?; }
has() { grep -qF -- "$1" <<< "$o" || { echo "missing '$1' in: $o"; false; }; }
hasnt() { ! grep -qF -- "$1" <<< "$o"; }
is() { python3 -c "import json,sys; d=json.load(open('$f')); assert $1, d"; }
# Settings tuned for another plugin. A plain run shows the findings, hides values, and changes nothing.
cat > "$f" <<'J'
{"env": {"CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1", "CLAUDE_CODE_SUBAGENT_MODEL": "sonnet", "MY_TOKEN": "s3cret"}, "model": "opus", "theme": "dünkel",
 "enabledPlugins": {"oh-my-claudecode@omc": true, "ponytail@ponytail": true, "other@x": true}, "statusLine": {"command": "omc-hud.mjs"},
 "hooks": {"PreToolUse": [{"matcher": "Agent", "hooks": [{"type": "command", "command": "jq '{updatedInput:{effort:1}}'"}]}]}}
J
echo 'Use oh-my-claudecode agents' > "$t/cc/CLAUDE.md"; chmod 640 "$f"; cp "$f" "$t/old"
run; [ $x = 0 ]; for w in agents-own 'agents-sonnet is set' 'every agent runs on sonnet' other-plugin ponytail compact headless 'hud: set statusLine' 'It replaces the one of oh-my' 'sets the effort' 'Your CLAUDE.md' 'status line' 'Nothing was changed'; do has "$w"; done
hasnt s3cret; hasnt agents-sonnet:; cmp "$f" "$t/old"; [ "$(ls "$t/cc" | wc -l)" = 2 ]
# Only the approved changes are made. Everything else, the file mode and a backup stay.
run apply agents-own ponytail; [ $x = 0 ]; has 'remove env.CLAUDE_CODE_SUBAGENT_MODEL_FORCE'; hasnt s3cret
is '"CLAUDE_CODE_SUBAGENT_MODEL_FORCE" not in d["env"] and d["env"]["MY_TOKEN"]=="s3cret" and d["env"]["PONYTAIL_SUBAGENT_MATCHER"]=="^(?!omc-slim:)" and d["theme"]=="dünkel" and d["enabledPlugins"]["oh-my-claudecode@omc"] and "autoCompactWindow" not in d and d["hooks"]'
[ "$(stat -c %a "$f")" = 640 ]; cmp "$t"/cc/settings.json.before-omc-slim-* "$t/old"; grep -q dünkel "$f"
run apply agents-own; has 'Already set'; [ "$(ls "$t/cc" | wc -l)" = 3 ]
run apply other-plugin compact headless lead-opus hud; is 'd["enabledPlugins"]=={"oh-my-claudecode@omc":False,"ponytail@ponytail":True,"other@x":True} and d["autoCompactWindow"]==250000'; run; has 'Nothing to change'
# The status line: the link works, a hidden own one is named as such, and a changed interval stays.
[ "$(readlink "$t/cc/omc-slim-plugin")" = "$here" ]; is 'set(d["statusLine"])=={"type","command","refreshInterval"}'
sl() { python3 -c "import json; print(json.load(open('$f'))['statusLine']['command'])" > "$t/sl"; }; sl; echo '{"session_id":"x","cwd":"'"$t"'"}' | bash "$t/sl" | grep -qF "$(basename "$t")"
sed -i 's/"refreshInterval": 10/"refreshInterval": 30/' "$f"; run; hasnt hud:
rm "$t/cc/omc-slim-plugin"; run; has 'repairs the link'; run apply hud; [ -e "$t/cc/omc-slim-plugin/bin/slim-hud" ]; is 'd["statusLine"]["refreshInterval"]==30'   # a missing link is repaired
echo '{"statusLine": {"type": "command", "command": "mine --key s3cret", "padding": 2}}' > "$f"; run; has 'STATUS LINE OF YOUR OWN'; hasnt s3cret; run apply hud; hasnt s3cret; is '"padding" not in d["statusLine"]'
rm "$t/cc/omc-slim-plugin"; mkdir "$t/cc/omc-slim-plugin"; echo '{}' > "$f"; run apply hud; [ $x = 1 ]; has 'Nothing was changed'; is 'd=={}'; rmdir "$t/cc/omc-slim-plugin"; echo mine > "$t/cc/omc-slim-plugin"; run apply hud; [ $x = 1 ]; [ "$(cat "$t/cc/omc-slim-plugin")" = mine ]; rm "$t/cc/omc-slim-plugin"; ! ls "$t/cc" | grep -q omc-slim-plugin
# A smaller window of the user stays. Broken or odd files are refused untouched. A link stays a link.
echo '{"autoCompactWindow": 200000}' > "$f"; run; hasnt compact:; has agents-own:
for bad in '{"env": ' '[]' '{"env": [1]}'; do echo "$bad" > "$f"; cp "$f" "$t/old"; run apply agents-own; [ $x = 1 ]; has 'Nothing was changed'; hasnt Traceback; cmp "$f" "$t/old"; done
echo '{}' > "$t/dot"; ln -sf "$t/dot" "$f"; run apply agents-own; [ -L "$f" ]; grep -q sonnet "$t/dot"
rm "$f"; run apply agents-own; has 'the file is new'; is 'd=={"env":{"CLAUDE_CODE_SUBAGENT_MODEL":"sonnet"}}'; run apply nonsense; [ $x = 2 ]
# The model of the subagents: the default alone never moves an agent that names one, so both variables belong to one choice.
e() { echo "{\"env\": {$1}}" > "$f"; run; }; M='"CLAUDE_CODE_SUBAGENT_MODEL"' F='"CLAUDE_CODE_SUBAGENT_MODEL_FORCE"'
e "$M: \"sonnet\""; has 'the model it names, the others on sonnet'; has 'agents-own is set'; hasnt agents-sonnet:; run apply agents-sonnet; is "d=={'env':{$M:'sonnet',$F:'1'}}"; run; has 'agents-sonnet is set'
e "$F: \"1\""; has 'set without a model'; has agents-own:; has agents-sonnet:; run apply agents-own; is "d=={'env':{$M:'sonnet'}}"
e "$M: \"opus\", $F: \"1\""; has 'every agent runs on opus'; run apply agents-sonnet; is "d=={'env':{$M:'sonnet',$F:'1'}}"
e "$M: \"haiku\""; has 'others on haiku'; has 'agents-own is set'; e "$M: \"inherit\""; has 'others on the model of the main session'; has agents-own:
for v in 1 TRUE yes ' on'; do e "$M: \"sonnet\", $F: \"$v\""; has 'agents-sonnet is set'; done; for v in 0 2 off; do e "$M: \"sonnet\", $F: \"$v\""; has 'agents-own is set'; done
# A value from elsewhere, such as the shell profile, is reported. The same value in both places is not.
e "$M: \"sonnet\""; hasnt 'In this session'; export CLAUDE_CODE_SUBAGENT_MODEL=sonnet; run; hasnt 'In this session'; export CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1
run; has 'In this session every agent runs on sonnet'; run apply agents-own; has 'Already set'; has 'In this session'; unset CLAUDE_CODE_SUBAGENT_MODEL CLAUDE_CODE_SUBAGENT_MODEL_FORCE
cp "$f" "$t/old"; run apply agents-own agents-sonnet; [ $x = 2 ]; has 'pick one'; cmp "$f" "$t/old"
# The main session: one of two measured choices, never both. The one that is set is only named, and other models keep their effort.
echo '{"model": "opus[1m]", "modelSettings": {"x": {"effortLevel": "low"}}}' > "$f"; run; has lead-sonnet:; run apply lead-opus lead-sonnet; [ $x = 2 ]; has 'pick one'
run apply lead-opus; is 'd=={"model":"opus[1m]","modelSettings":{"x":{"effortLevel":"low"},"claude-opus-5-6":{"effortLevel":"medium"}}}'; run; has 'lead-opus is set'; hasnt lead-sonnet:
run apply lead-sonnet; is 'd["model"]=="sonnet" and d["modelSettings"]["claude-sonnet-5-6"]=={"effortLevel":"high"}'; run; has 'lead-sonnet is set'
# cache-tax: missing prices are added to those of the user, unreadable ones stay, and a limit that is off is offered again.
c() { echo "{\"enabledPlugins\": {\"cache-tax@m\": true}, \"pluginConfigs\": {\"cache-tax@m\": {\"options\": $1}}}" > "$f"; }
P='json.loads(d["pluginConfigs"]["cache-tax@m"]["options"]["prices"])'
c '{"autoWarm": "on", "pingFloor": 0}'; run; has warm-prices; hasnt 'is not on'; run apply warm-prices warm-limit; is "$P=={'opus-5-6':[0.2,8,20],'sonnet-5-6':[0.1,4,10]} and d['pluginConfigs']['cache-tax@m']['options']['autoWarm']=='on' and d['pluginConfigs']['cache-tax@m']['options']['pingFloor']==2"; run; hasnt warm-
c '{"prices": "{\"claude-opus-5.6\": [1, 2, 3], \"x\": [1, 1, 1]}"}'; run apply warm-prices; is "$P=={'claude-opus-5.6':[1,2,3],'x':[1,1,1],'sonnet-5-6':[0.1,4,10]}"
c '{"prices": "{broken"}'; run; hasnt warm-prices; echo '{"enabledPlugins": {"cache-tax@m": true}}' > "$f"; run apply warm-prices; is "'opus-5-6' in $P"; echo '{}' > "$f"; run; has 'cache-tax is not on'; hasnt warm-
# The check goes to the main repository, also from a worktree, and keeps other entries.
f=$t/c.json; git init -q "$t/p"; git -C "$t/p" -c user.name=t -c user.email=t@t commit -q --allow-empty -m i; git -C "$t/p" worktree add -q "$t/w"
echo '{"/x": {"check": "a"}}' > "$f"; cd "$t/w"; run check 'pytest -q'; [ $x = 0 ]; is "d=={'/x':{'check':'a'},'$t/p':{'check':'pytest -q'}}"
# A submodule has an entry of its own, also from one of its worktrees.
git -C "$t/p" -c protocol.file.allow=always submodule --quiet add "$t/p" one; git -C "$t/p" -c protocol.file.allow=always submodule --quiet add "$t/p" two; git -C "$t/p/two" worktree add -q "$t/w2"
echo '{}' > "$f"; cd "$t/p/one"; run check ' a '; cd "$t/w2"; run check b; is "d=={'$t/p/one':{'check':'a'},'$t/p/two':{'check':'b'}}"
echo '{}' > "$f"; printf '[safe]\nbareRepository = explicit\n' > "$t/.gitconfig"; cd "$t/p/one"; run check a; mkdir "$t/else"; git -C "$t/p" config core.worktree "$t/else"; cd "$t/w"; run check c; is "d=={'$t/p/one':{'check':'a'},'$t/p':{'check':'c'}}"
cd "$t"; run check true; [ $x = 1 ]; has 'git repository'
echo "setup checks passed"
