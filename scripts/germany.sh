#!/usr/bin/env bash
# germany.sh <first side> <second side>
set -euo pipefail
. "$(dirname "$0")/config.sh"
pbf=$W/data/germany-261221.osm.pbf
for side in "$1" "$2"; do
  echo "$side $(bash "$S/tiles.sh" "$side" "$pbf" "$W/t_$side") tile_bytes $(find "$W/t_$side" -name '*.gph' -printf '%s\n' | awk '{s+=$1} END {print s}')" | tee -a "$OUT/germany-builds.txt"
  cp "$W/t_$side.log" "$OUT/germany-$side.log"
done
bash "$S/compare.sh" "$pbf" germany 3000 40
# the only stage that runs the relation script and parser
bash "$S/time_builds.sh" "$pbf" 10 "$OUT/germany-relation-stage-times.csv" -s parserelations -e parserelations
