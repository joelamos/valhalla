#!/usr/bin/env bash
# split.sh <extract> <name>: replace relations with lists by separate ones, build that with upstream and
# compare it with the patched tiles of the original in $W/t_patched
set -euo pipefail
. "$(dirname "$0")/config.sh"
pbf=$1 name=$2
python3 "$S/split_relations.py" "$pbf" "$W/new.osm.pbf" "$W/ids.txt" | tee "$OUT/$name-equivalence.txt"
osmium removeid -O -i "$W/ids.txt" "$pbf" -o "$W/rest.osm.pbf"
osmium merge -O "$W/rest.osm.pbf" "$W/new.osm.pbf" -o "$W/split.osm.pbf"; rm "$W/rest.osm.pbf"
bash "$S/tiles.sh" base "$W/split.osm.pbf" "$W/t_split"; side_env base
"$W/compare_tiles" "$W/t_split" "$W/t_patched" | tee -a "$OUT/$name-equivalence.txt"
rm -rf "$W/split.osm.pbf" "$W/t_split"
grep -q "outside the bike network fields: 0$" "$OUT/$name-equivalence.txt" && grep -q "edges with a changed bike network: 0$" "$OUT/$name-equivalence.txt"
