#!/usr/bin/env bash
# networks.sh <utah|new-hampshire|germany>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
. "$here/../scripts/config.sh"
pbf=$W/data/$1-261221.osm.pbf
case $1 in
  utah) trails=(10657432:regional 9721663:local) ;;
  new-hampshire) trails=(7300836:regional 13124677:mountain) ;;
  germany)
    trails=(1661796:local)
    osmium extract -O -b 9.4,53.8,10.0,54.35 "$pbf" -o "$W/aukrug.osm.pbf"
    pbf=$W/aukrug.osm.pbf ;;
  *) exit 2 ;;
esac
for side in base patched; do
  bash "$S/tiles.sh" "$side" "$pbf" "$W/${1}_$side"
done
mkdir -p "$OUT"
for trail in "${trails[@]}"; do
  id=${trail%:*}
  bash "$S/service.sh" "$W/${1}_base" "$W/${1}_patched" \
    python3 "$here/locate.py" "$pbf" "$id" http://127.0.0.1:8002 http://127.0.0.1:8003 \
    "${trail#*:}" "$OUT/$1-$id.csv" | tee "$OUT/$1-$id.txt"
done
