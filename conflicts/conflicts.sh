#!/usr/bin/env bash
# conflicts.sh <extract>: the ways and nodes whose result depends on the order in which their tags are read
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
. "$here/../scripts/config.sh"
osmium tags-filter -O "$W/data/$1-261221.osm.pbf" -o /tmp/candidates.osm.pbf w/turn:lanes:forward n/stop n/give_way \
  n/barrier n/bollard n/amenity=parking n/highway=elevator,toll_gantry n/entrance=yes \
  n/toll_booth n/border_control n/toll_gantry n/building_entrance n/elevator
python3 "$here/conflicts.py" /tmp/candidates.osm.pbf "$here/../results/$1/$1-seed-tiles.txt" | tee "$OUT/$1-tag-conflicts.txt"
