#!/usr/bin/env bash
# Self-check for jobwait.
. "$(dirname "$0")/hook_repo.sh"
j=$here/bin/jobwait; l=$t/l
job() { rm -f "$l.exit"; bash -c "sleep 1; $1; echo \$? > $l.exit" > "$l" 2>&1 & }
job true; code "$j" --pid $! --log "$l" --every 1; [ $c = 0 ]
job false; code "$j" --pid $! --log "$l" --every 1; [ $c = 1 ]
rm -f "$l.exit"; sleep 1 & code "$j" --pid $! --log "$l" --every 1; [ $c = 4 ]
sleep 30 & p=$!; code "$j" --pid $p --log "$t/none" --stall 00 --every 08; [ $c = 2 ]; kill $p
mkdir "$t/bin"; printf '#!/bin/sh\nexit 255\n' > "$t/bin/ssh"; chmod +x "$t/bin/ssh"; PATH=$t/bin:$PATH code "$j" --host h --pid 1 --log "$l" --every 0; [ $c = 3 ]
code "$j" --pid x --log l 2>/dev/null; [ $c = 64 ]
echo "jobwait checks passed"
