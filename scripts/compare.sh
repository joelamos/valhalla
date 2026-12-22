#!/usr/bin/env bash
# compare.sh <extract> <name> <requests> <max km>: compare $W/t_base and $W/t_patched of one extract
set -euo pipefail
. "$(dirname "$0")/config.sh"
pbf=$1 name=$2 failed=0; side_env base
"$W/compare_tiles" "$W/t_base" "$W/t_patched" "$OUT/$name-changed.csv" | tee "$OUT/$name-tiles.txt"
grep -q "outside the bike network fields: 0$" "$OUT/$name-tiles.txt" || { echo "FAILED: other bytes differ"; failed=1; }
python3 "$S/explain_changes.py" "$pbf" "$OUT/$name-changed.csv" -v | tee "$OUT/$name-explained.txt" || failed=1
cut -d, -f2 "$OUT/$name-changed.csv" | tail -n +2 | sort -un | grep -v '^0$' | sed 's/^/w/' > "$W/ways.txt"
osmium getid -r -O -i "$W/ways.txt" "$pbf" -o "$W/$name-trails.osm.pbf"
python3 "$S/make_requests.py" "$W/$name-trails.osm.pbf" "$OUT/$name-requests.json" "$3" "$4"
bash "$S/service.sh" "$W/t_base" "$W/t_patched" bash -c "
  python3 $S/compare_routes.py $OUT/$name-requests.json http://127.0.0.1:8002 http://127.0.0.1:8003 $OUT/$name-moved.json &&
  python3 $S/time_routes.py $OUT/$name-requests.json http://127.0.0.1:8002 http://127.0.0.1:8003 8 $OUT/$name-route-times.csv 500" |
  tee "$OUT/$name-routes.txt"
exit $failed
