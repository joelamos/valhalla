#!/usr/bin/env bash
# tiles.sh <base|patched> <extract> <output dir> [valhalla_build_tiles arguments]
# Builds tiles and prints wall time, CPU time and peak memory. Optional env LUA: a custom graph.lua,
# THREADS: mjolnir.concurrency (default: all cores)
set -euo pipefail
. "$(dirname "$0")/config.sh"
side=$1 pbf=$2 out=$3; shift 3
mkdir -p "$out"; side_env "$side"
python3 "$W/valhalla_build_config" --mjolnir-tile-dir "$out" --mjolnir-tile-extract "" \
  --mjolnir-traffic-extract "" --mjolnir-admin "" --mjolnir-timezone "" --additional-data-elevation "" 2>/dev/null |
  jq --arg lua "${LUA:-}" --argjson n "${THREADS:-0}" 'if $lua != "" then .mjolnir.graph_lua_name = $lua else . end
    | if $n > 0 then .mjolnir.concurrency = $n else . end' > "$out.json"
/usr/bin/time -o "$out.time" -f "wall_s %e user_s %U sys_s %S max_rss_kb %M swaps %W" \
  "$W/$side/bin/valhalla_build_tiles" -c "$out.json" "$@" "$pbf" > "$out.log" 2>&1 || { tail -30 "$out.log"; exit 1; }
cat "$out.time"
