#!/bin/bash
# renderq.sh "<spec> <fmt> <hook>" ... : render a list one after another, one log each
cd "$(dirname "$0")"
for job in "$@"; do set -- $job; python3 -I -u run.py $1 render $2 $3 > ../out/render_$1_$3_$2.log 2>&1; echo "done $1 $3 $2 $(date -u +%H:%M:%S)" >> ../out/renderq.log; done
