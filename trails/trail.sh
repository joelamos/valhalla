#!/usr/bin/env bash
# trail.sh <utah|new-hampshire> <relation id>: /locate and 3000 routes around one trail, upstream and patched
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
. "$here/../scripts/config.sh"
pbf=$W/data/$1-261221.osm.pbf name=$1-$2
for side in base patched; do bash "$S/tiles.sh" $side "$pbf" "$W/t_$side"; done
python3 -c "
import osmium, sys
for r in osmium.FileProcessor(sys.argv[1], osmium.osm.RELATION).with_filter(osmium.filter.IdFilter([int(sys.argv[2])])):
    print(*sorted({f'w{m.ref}' for m in r.members if m.type == 'w'}), sep='\n')" "$pbf" "$2" > /tmp/ways.txt
osmium getid -r -O -i /tmp/ways.txt "$pbf" -o /tmp/trail.osm.pbf
python3 "$S/make_requests.py" /tmp/trail.osm.pbf "$OUT/$name-requests.json" 3000 8
bash "$S/service.sh" "$W/t_base" "$W/t_patched" bash -c "
  python3 $here/locate.py $pbf $2 http://127.0.0.1:8002 http://127.0.0.1:8003 &&
  python3 $S/compare_routes.py $OUT/$name-requests.json http://127.0.0.1:8002 http://127.0.0.1:8003 $OUT/$name-moved.json" |
  tee "$OUT/$name.txt"
