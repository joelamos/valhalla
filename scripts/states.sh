#!/usr/bin/env bash
# states.sh: everything for Utah and New Hampshire
set -euo pipefail
. "$(dirname "$0")/config.sh"
for name in utah new-hampshire; do
  pbf=$W/data/$name-261221.osm.pbf
  rm -rf "$W"/t_*
  for side in base patched; do bash "$S/tiles.sh" $side "$pbf" "$W/t_$side"; done
  bash "$S/compare.sh" "$pbf" $name 3000 12
  # upstream on the same data with separate relations has to give the same tiles as the patch
  bash "$S/split.sh" "$pbf" $name
  # a second upstream build shows whether the builds are reproducible at all
  bash "$S/tiles.sh" base "$pbf" "$W/t_again"; side_env base
  "$W/compare_tiles" "$W/t_base" "$W/t_again" > "$OUT/$name-repeat.txt"; head -3 "$OUT/$name-repeat.txt"
  if [ $name = utah ]; then
    # the comparison has to notice a changed speed, a changed byte in a tile without edges and a lost flag
    cp -r "$W/t_base" "$W/t_tampered"; "$W/compare_tiles" --tamper "$W/t_tampered"
    "$W/compare_tiles" "$W/t_base" "$W/t_tampered" | tee "$OUT/$name-self-test.txt"; rm -rf "$W/t_tampered"
    grep -q "outside the bike network fields: 2$" "$OUT/$name-self-test.txt"; grep -q "edges that lost a network: 1$" "$OUT/$name-self-test.txt"
  fi
  # a custom graph.lua: the patched build with upstream's script has to match upstream, and the other way around
  LUA=$W/base/graph.lua bash "$S/tiles.sh" patched "$pbf" "$W/t_oldlua"
  LUA=$W/patched/graph.lua bash "$S/tiles.sh" base "$pbf" "$W/t_newlua"
  { echo "upstream vs patched binary with upstream's graph.lua"; "$W/compare_tiles" "$W/t_base" "$W/t_oldlua"
    echo "patched vs upstream binary with the patched graph.lua"; "$W/compare_tiles" "$W/t_patched" "$W/t_newlua"; } | tee "$OUT/$name-custom-lua.txt"
  rm -rf "$W"/t_*
done
for name in new-hampshire utah; do bash "$S/time_builds.sh" "$W/data/$name-261221.osm.pbf" 6 "$OUT/$name-build-times.csv"; done
