#!/usr/bin/env bash
# Runs the real Claude Code binary with this plugin against a scripted API, in a container with no network and no credentials.
set -eu
here=$(cd "$(dirname "$0")" && pwd); bin=$(readlink -f "${CLAUDE_BIN:-$(command -v claude)}")
docker build -q -t omc-slim-e2e "$here" >/dev/null
docker run --rm --network none -v "$bin:/usr/local/bin/claude:ro" -v "$here/../..:/plugin:ro" omc-slim-e2e bash -c 'bash /plugin/tests/test.sh 2>/dev/null && python3 /plugin/tests/e2e/scenario.py'
