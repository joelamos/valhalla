#!/bin/bash
set -euo pipefail
state=$1 trail=$2 second=$3 kind=$4
base=http://127.0.0.1:8002
patched=http://127.0.0.1:8003
pbf=$W/data/$state-261221.osm.pbf
for pair in "$trail regional" "$second $kind"; do
    read -r rel net <<< "$pair"
    python3 /evidence/trails/locate.py "$pbf" "$rel" "$base" "$patched" "$net" "$OUT/$rel.csv" | tee "$OUT/$rel.txt"
done
for sample in "$state/$state" "trails/$state-$trail"; do
    name=$(basename "$sample")
    python3 /evidence/scripts/compare_routes.py "/evidence/results/$sample-requests.json" "$base" "$patched" "$OUT/$name-moved.json" | tee "$OUT/$name-routes.txt"
    grep -q '3000 requests, .* 0 routed by only one' "$OUT/$name-routes.txt"
done
python3 /evidence/scripts/time_routes.py "/evidence/results/$state/$state-requests.json" "$base" "$patched" 8 "$OUT/route-times.csv" 500
