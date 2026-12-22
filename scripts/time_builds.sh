#!/usr/bin/env bash
# time_builds.sh <extract> <rounds> <csv> [valhalla_build_tiles arguments]
# Builds with both sides in turn and swaps the order every round. Optional env FIRST: the side that starts.
set -euo pipefail
. "$(dirname "$0")/config.sh"
pbf=$1 rounds=$2 csv=$3; shift 3
echo "round,side,wall_s,user_s,sys_s,max_rss_kb,tile_bytes" > "$csv"
for r in $(seq "$rounds"); do
  order="base patched"; [ $((r % 2)) = $([ "${FIRST:-base}" = base ] && echo 0 || echo 1) ] && order="patched base"
  for side in $order; do
    out=$W/timing; rm -rf "$out"
    t=$(bash "$S/tiles.sh" "$side" "$pbf" "$out" "$@")
    size=$(find "$out" -name '*.gph' -printf '%s\n' | awk '{s+=$1} END {print s+0}')
    echo "$t" | awk -v r="$r" -v s="$side" -v b="$size" '{print r","s","$2","$4","$6","$8","b}' | tee -a "$csv"
  done
done
rm -rf "$W/timing"
