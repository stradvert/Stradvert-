#!/bin/bash
# waitq.sh "<line to wait for in the queue log>" <how many times it must be there> <job> [<job> ...]
# Starts the next render queue only after the running one has written its last line. One queue at a time.
cd "$(dirname "$0")"
pat="$1"; n="$2"; shift 2
while [ "$(grep -c "$pat" ../out/renderq.log)" -lt "$n" ]; do sleep 4; done
sleep 2
exec ./renderq.sh "$@"
