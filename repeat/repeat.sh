#!/usr/bin/env bash
# repeat.sh: build the same extract several times with the unchanged upstream program and keep the tiles
# that differ from the first build
# 1. New Hampshire, one thread: every byte after the header
# 2. Utah, all threads: what compare_tiles still finds without the bits that are never set
set -uo pipefail
. "$(dirname "$0")/../scripts/config.sh"
keep() { mkdir -p "$OUT/$1/$(dirname "$3")"; cp "$2/$3" "$OUT/$1/$3"; }
for i in 1 2; do THREADS=1 bash "$S/tiles.sh" base "$W/data/new-hampshire-261221.osm.pbf" "$W/t_$i"; done
(cd "$W/t_1" && find . -name '*.gph' | sort) | while read -r f; do
  n=$(cmp -l "$W/t_1/$f" "$W/t_2/$f" | awk '$1 > 272' | wc -l)
  [ "$n" = 0 ] || { echo "$f $n"; keep nh1 "$W/t_1" "$f"; keep nh2 "$W/t_2" "$f"; }
done | tee "$OUT/differing.txt"
rm -rf "$W"/t_*
bash "$S/tiles.sh" base "$W/data/utah-261221.osm.pbf" "$W/t_1"
for i in $(seq 2 11); do
  bash "$S/tiles.sh" base "$W/data/utah-261221.osm.pbf" "$W/t_$i"
  (side_env base; "$W/compare_tiles" "$W/t_1" "$W/t_$i") | sed -n 's/^other bytes differ in "\(.*\)"$/\1/p' | while read -r f; do
    echo "build $i: $f"; keep utah1 "$W/t_1" "$f"; keep "utah$i" "$W/t_$i" "$f"; done
  rm -rf "$W/t_$i"
done | tee "$OUT/differing-utah.txt"
