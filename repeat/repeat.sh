#!/usr/bin/env bash
# repeat.sh bytes:          build New Hampshire twice with one thread, compare every byte after the header
# repeat.sh utah <threads>: build Utah eleven times (0: all threads), compare with compare_tiles, which
#                           leaves out the bits that are never set
# Only the unchanged upstream program is used. The tiles that differ from the first build are kept.
set -uo pipefail
. "$(dirname "$0")/../scripts/config.sh"
keep() { mkdir -p "$OUT/$1/$(dirname "$3")"; cp "$2/$3" "$OUT/$1/$3"; }
if [ "$1" = bytes ]; then
  for i in 1 2; do THREADS=1 bash "$S/tiles.sh" base "$W/data/new-hampshire-261221.osm.pbf" "$W/t_$i"; done
  (cd "$W/t_1" && find . -name '*.gph' | sort) | while read -r f; do
    n=$(cmp -l "$W/t_1/$f" "$W/t_2/$f" | awk '$1 > 272' | wc -l)
    [ "$n" = 0 ] || { echo "$f $n"; keep 1 "$W/t_1" "$f"; keep 2 "$W/t_2" "$f"; }
  done | tee "$OUT/differing.txt"
else
  export THREADS=$2
  bash "$S/tiles.sh" base "$W/data/utah-261221.osm.pbf" "$W/t_1"
  for i in $(seq 2 11); do
    bash "$S/tiles.sh" base "$W/data/utah-261221.osm.pbf" "$W/t_$i" > /dev/null
    echo "build $i"
    (side_env base; "$W/compare_tiles" "$W/t_1" "$W/t_$i") | sed -n 's/^other bytes differ in "\(.*\)"$/\1/p' | while read -r f; do
      echo "  $f"; keep 1 "$W/t_1" "$f"; keep "$i" "$W/t_$i" "$f"; done
    rm -rf "$W/t_$i"
  done | tee "$OUT/differing.txt"
fi
