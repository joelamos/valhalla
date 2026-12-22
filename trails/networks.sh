#!/usr/bin/env bash
# networks.sh <utah|new-hampshire|schleswig-holstein>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
. "$here/../scripts/config.sh"
case $1 in
  utah) id=9721663; network=local; bbox=-113.80,37.05,-113.50,37.35 ;;
  new-hampshire) id=13124677; network=mountain; bbox=-71.50,43.00,-71.20,43.25 ;;
  schleswig-holstein) id=1661796; network=local; bbox=9.4,53.8,10.0,54.35 ;;
  *) exit 2 ;;
esac
pbf=$W/$id.osm.pbf
osmium extract -O -b "$bbox" "$W/data/$1-261221.osm.pbf" -o "$pbf"
for side in base patched; do
  bash "$S/tiles.sh" "$side" "$pbf" "$W/${id}_$side"
done
bash "$S/service.sh" "$W/${id}_base" "$W/${id}_patched" \
  python3 "$here/locate.py" "$pbf" "$id" http://127.0.0.1:8002 http://127.0.0.1:8003 \
  "$network" "$OUT/$1-$id.csv" | tee "$OUT/$1-$id.txt"
