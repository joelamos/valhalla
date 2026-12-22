#!/usr/bin/env bash
# germany.sh compare: tiles and routes of upstream and the patch, single-threaded builds
# germany.sh split:   upstream on separate relations against the patch on the original
# germany.sh time <base|patched>: build times with all threads, starting with that side
set -uo pipefail
. "$(dirname "$0")/config.sh"
pbf=$W/data/germany-261221.osm.pbf failed=0
check() { "$@" || { failed=1; echo "FAILED: $*"; }; }
case $1 in
  compare)
    for side in base patched; do THREADS=1 check bash "$S/tiles.sh" "$side" "$pbf" "$W/t_$side"; done
    check bash "$S/compare.sh" "$pbf" germany 3000 40 ;;
  split)
    export THREADS=1
    check bash "$S/tiles.sh" patched "$pbf" "$W/t_patched"
    check bash "$S/split.sh" "$pbf" germany ;;
  time)
    # the only stage that runs the relation script and parser, then whole builds
    FIRST=$2 check bash "$S/time_builds.sh" "$pbf" 10 "$OUT/germany-relation-stage-times.csv" -s parserelations -e parserelations
    FIRST=$2 check bash "$S/time_builds.sh" "$pbf" 3 "$OUT/germany-build-times.csv" ;;
esac
exit $failed
