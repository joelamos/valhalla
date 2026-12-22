#!/bin/bash
set -euo pipefail
ctr=valhalla-state-e6436e9
for state in new-hampshire utah; do
    for phase in check routes split time; do
        echo "=== $state $phase ($(date -u)) ==="
        docker exec "$ctr" bash /local/state.sh "$state" "$phase"
    done
done
