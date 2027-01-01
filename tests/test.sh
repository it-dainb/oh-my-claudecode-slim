#!/usr/bin/env bash
# Runs every free self-check except types.sh, three at a time. Each script also runs alone.
set -eu; cd "$(dirname "$0")"
printf '%s\n' mission climb slim_folder setup session worker hold launch jobwait | xargs -P 3 -I{} bash {}.sh
echo "all checks passed"
