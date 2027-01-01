#!/usr/bin/env bash
# Checks all types of the plugin in the strictest mode. Needs uvx, which fetches mypy into its own cache.
set -eu; cd "$(dirname "$0")/.."
uvx mypy src hooks/slim.py
uvx mypy bin/climb
uvx mypy bin/mission
uvx mypy bin/slim-setup
uvx mypy bin/slim-hud
