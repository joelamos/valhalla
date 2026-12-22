#!/usr/bin/env bash
# repeat.sh: build New Hampshire twice with the unchanged upstream program and one thread, and keep the
# tiles that differ
set -uo pipefail
. "$(dirname "$0")/../scripts/config.sh"
export THREADS=1
for i in 1 2; do bash "$S/tiles.sh" base "$W/data/new-hampshire-261221.osm.pbf" "$W/t_$i"; done
cd "$W/t_1" && find . -name '*.gph' | sort | while read -r f; do
  # bytes that differ apart from the header, which has a checksum
  n=$(cmp -l "$f" "$W/t_2/$f" | awk '$1 > 272' | wc -l)
  [ "$n" = 0 ] || { echo "$f $n"; mkdir -p "$OUT/1/$(dirname "$f")" "$OUT/2/$(dirname "$f")"; cp "$f" "$OUT/1/$f"; cp "$W/t_2/$f" "$OUT/2/$f"; }
done | tee "$OUT/differing.txt"
