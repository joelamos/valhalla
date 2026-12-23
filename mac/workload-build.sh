#!/usr/bin/env bash
set -euo pipefail
cd /work
export W=/work OUT=/results/workload PATH=/work/python/bin:$PATH THREADS=1
source /evidence/scripts/config.sh
osmium merge -O /extracts/new-hampshire-261221.osm.pbf /extracts/utah-261221.osm.pbf -o states.osm.pbf
for side in base patched; do
    rm -rf "t_$side"
    LD_PRELOAD=/work/fixed_seed.so bash /evidence/scripts/tiles.sh "$side" states.osm.pbf "/work/t_$side"
    cp "t_$side.log" "$OUT/compare-$side.log"
    for item in 'tile order' 'tag order' 'getrandom'; do
        grep -q "fixed seed: $item" "t_$side.log"
    done
done
side_env base
./compare_tiles t_base t_patched "$OUT/changes.csv" | tee "$OUT/tiles.txt"
grep -q 'outside the bike network fields: 0$' "$OUT/tiles.txt"
grep -q 'edges that lost a network: 0$' "$OUT/tiles.txt"
python3 /evidence/scripts/explain_changes.py states.osm.pbf "$OUT/changes.csv" -v > "$OUT/relations.txt"
df -h /work
