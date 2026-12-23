#!/usr/bin/env bash
# networks.sh <extract> [relation id]
# Trails in the same area share one section and its tiles, named after one of the relations.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
. "$here/../scripts/config.sh"
id=${2:-}
case $1-$id in
  utah-) id=9721663 ;;
  new-hampshire-) id=13124677 ;;
  schleswig-holstein-) id=1661796 ;;
esac
section=$id
case $1-$id in
  utah-9721663) network=local; bbox=-113.80,37.05,-113.50,37.35 ;;
  utah-11277112) network=mountain; bbox=-111.96,41.34,-111.86,41.42 ;;
  new-hampshire-13124677 | new-hampshire-11687988 | new-hampshire-11687989 | new-hampshire-13124907)
    network=mountain; bbox=-71.50,43.00,-71.20,43.25; section=13124677 ;; # Bear Brook State Park
  new-hampshire-17155052) network=local; bbox=-71.05,42.90,-70.90,43.05 ;;
  schleswig-holstein-1661796) network=local; bbox=9.4,53.8,10.0,54.35 ;;
  germany-4217868 | germany-8859310)
    network=local; bbox=12.05,47.75,12.55,48.00; section=4217868 ;; # west of the Chiemsee
  germany-14361206) network=local; bbox=12.95,52.45,13.25,52.60 ;;
  *) exit 2 ;;
esac
section=$W/$section
if [ ! -e "$section.osm.pbf" ]; then
  osmium extract -b "$bbox" "$W/data/$1-261221.osm.pbf" -o "$section.part.osm.pbf"
  mv "$section.part.osm.pbf" "$section.osm.pbf"
fi
for side in base patched; do
  [ -e "${section}_$side.time" ] || bash "$S/tiles.sh" "$side" "$section.osm.pbf" "${section}_$side"
done
bash "$S/service.sh" "${section}_base" "${section}_patched" \
  python3 "$here/locate.py" "$section.osm.pbf" "$id" http://127.0.0.1:8002 http://127.0.0.1:8003 \
  "$network" "$OUT/$1-$id.csv" | tee "$OUT/$1-$id.txt"
