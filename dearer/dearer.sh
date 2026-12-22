#!/usr/bin/env bash
# dearer.sh: look at the New Hampshire routes that cost more with the patch
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
. "$here/../scripts/config.sh"
for side in base patched; do bash "$S/tiles.sh" $side "$W/data/new-hampshire-261221.osm.pbf" "$W/t_$side"; done
bash "$S/service.sh" "$W/t_base" "$W/t_patched" python3 "$here/dearer.py" "$here/../results/new-hampshire/new-hampshire-requests.json" \
  http://127.0.0.1:8002 http://127.0.0.1:8003 | tee "$OUT/dearer.txt"
