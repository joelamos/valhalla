#!/usr/bin/env bash
set -euo pipefail
. "$(dirname "$0")/config.sh"
pbf=$W/data/germany-261221.osm.pbf
bash "$S/tiles.sh" patched "$pbf" "$W/t_patched"
bash "$S/split.sh" "$pbf" germany
