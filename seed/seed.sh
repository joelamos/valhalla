#!/usr/bin/env bash
# seed.sh <repeat|compare|split|conflicts> <extract>: strict comparisons without the randomness of the build
# repeat:    upstream twice, a control that nothing else is random
# compare:   upstream and the patch
# split:     upstream on separate relations and the patch on the original
# conflicts: the ways and nodes whose result depends on the order of their tags
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
. "$here/../scripts/config.sh"
g++ -O2 -shared -fPIC -o /tmp/fixed_seed.so "$here/fixed_seed.cc" -ldl
pbf=$W/data/$2-261221.osm.pbf; export THREADS=1
build() { # side output
  LD_PRELOAD=/tmp/fixed_seed.so bash "$S/tiles.sh" "$1" "$pbf" "$W/$2"
  grep "fixed seed" "$W/$2.log" | sort | uniq -c
  grep -q "fixed seed: tile order" "$W/$2.log" && grep -q "fixed seed: getrandom" "$W/$2.log" && grep -q "fixed seed: tag order" "$W/$2.log"; }
strict() { # result, two tile sets; names the fields if anything differs
  grep -q "outside the bike network fields: 0$" "$1" && return
  sed -n 's/^other bytes differ in "\(.*\)"$/\1/p' "$1" | python3 "$here/fields.py" "$2" "$3" | tee "${1%.txt}-fields.txt"; return 1; }
case $1 in
  repeat)
    build base t_1; build base t_2; side_env base
    "$W/compare_tiles" "$W/t_1" "$W/t_2" | tee "$OUT/$2-fixed-repeat.txt"; strict "$OUT/$2-fixed-repeat.txt" "$W/t_1" "$W/t_2" ;;
  compare)
    build base t_base; build patched t_patched; side_env base
    "$W/compare_tiles" "$W/t_base" "$W/t_patched" "$OUT/$2-fixed-changed.csv" | tee "$OUT/$2-fixed-tiles.txt"
    python3 "$S/explain_changes.py" "$pbf" "$OUT/$2-fixed-changed.csv" -v | tee "$OUT/$2-fixed-explained.txt"
    strict "$OUT/$2-fixed-tiles.txt" "$W/t_base" "$W/t_patched" ;;
  split)
    build patched t_patched
    LD_PRELOAD=/tmp/fixed_seed.so bash "$S/split.sh" "$pbf" "$2-fixed" ;;
  conflicts)
    osmium tags-filter -O "$pbf" n/bollard=removable n/stop=minor n/give_way=minor w/turn:lanes:forward -o /tmp/candidates.osm.pbf
    python3 "$here/conflicts.py" /tmp/candidates.osm.pbf "$here/../results/$2/$2-seed-tiles.txt" | tee "$OUT/$2-tag-conflicts.txt" ;;
esac
