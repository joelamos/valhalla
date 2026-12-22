#!/usr/bin/env bash
# states.sh <utah|new-hampshire>: every comparison for one state, then build times
# The compared tiles are built with one thread, so that thread timing can't cause a difference.
set -uo pipefail
. "$(dirname "$0")/config.sh"
name=$1 pbf=$W/data/$1-261221.osm.pbf failed=0
check() { "$@" || { failed=1; echo "FAILED: $*"; }; }
compare() { side_env base; "$W/compare_tiles" "$@"; }
export THREADS=1
for side in base patched; do check bash "$S/tiles.sh" $side "$pbf" "$W/t_$side"; done
check bash "$S/compare.sh" "$pbf" "$name" 3000 12
# upstream on the same data with separate relations has to give the same tiles as the patch
check bash "$S/split.sh" "$pbf" "$name"
# a custom graph.lua: the patched build with upstream's script, and upstream with the patched script
LUA=$W/base/graph.lua check bash "$S/tiles.sh" patched "$pbf" "$W/t_oldlua"
LUA=$W/patched/graph.lua check bash "$S/tiles.sh" base "$pbf" "$W/t_newlua"
{ echo "upstream against the patched binary with upstream's graph.lua"; compare "$W/t_base" "$W/t_oldlua"
  echo "the patch against the upstream binary with the patched graph.lua"; compare "$W/t_patched" "$W/t_newlua"; } | tee "$OUT/$name-custom-lua.txt"
rm -rf "$W/t_oldlua" "$W/t_newlua"
# controls: upstream against itself, with one thread and with all
check bash "$S/tiles.sh" base "$pbf" "$W/t_again"
for i in 1 2; do THREADS=0 check bash "$S/tiles.sh" base "$pbf" "$W/t_all$i"; done
{ echo "upstream twice, one thread"; compare "$W/t_base" "$W/t_again"
  echo "upstream twice, all threads"; compare "$W/t_all1" "$W/t_all2"; } | grep -v "other bytes" | tee "$OUT/$name-repeat.txt"
check test "$(grep -c "outside the bike network fields: 0$" "$OUT/$name-repeat.txt")" = 2
if [ "$name" = utah ]; then
  # the comparison has to notice a changed speed, a changed byte in a tile without edges, changed modes
  # of a restriction and a lost flag
  cp -r "$W/t_base" "$W/t_tampered"; side_env base; check "$W/compare_tiles" --tamper "$W/t_tampered"
  compare "$W/t_base" "$W/t_tampered" | tee "$OUT/$name-self-test.txt"
  check grep -q "outside the bike network fields: 3$" "$OUT/$name-self-test.txt"
  check grep -q "edges that lost a network: 1$" "$OUT/$name-self-test.txt"
fi
rm -rf "$W"/t_*
THREADS=0 check bash "$S/time_builds.sh" "$pbf" 6 "$OUT/$name-build-times.csv"
exit $failed
