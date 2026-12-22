#!/usr/bin/env bash
# service.sh <tiles a> <tiles b> <command...>: run valhalla_service on both tile sets (ports 8002 and
# 8003) while the command runs. Both use the upstream binary, so only the tiles differ.
set -euo pipefail
. "$(dirname "$0")/config.sh"
side_env base
a=$1 b=$2; shift 2
port=8002
for t in "$a" "$b"; do
  jq --arg p "$port" '.httpd.service.listen="tcp://127.0.0.1:"+$p | .httpd.service.loopback="ipc:///tmp/loopback"+$p
    | .httpd.service.drain_seconds=0
    | .httpd.service.interrupt="ipc:///tmp/interrupt"+$p | .loki.service.proxy="ipc:///tmp/loki"+$p
    | .thor.service.proxy="ipc:///tmp/thor"+$p | .odin.service.proxy="ipc:///tmp/odin"+$p' "$t.json" > "/tmp/$port.json"
  "$W/base/bin/valhalla_service" "/tmp/$port.json" 2 > "/tmp/$port.log" 2>&1 &
  port=$((port + 1))
done
trap 'kill $(jobs -p) 2>/dev/null || true; wait' EXIT
for port in 8002 8003; do
  for _ in $(seq 120); do curl -sf "http://127.0.0.1:$port/status" > /dev/null && break; sleep 0.5; done
  curl -sf "http://127.0.0.1:$port/status" > /dev/null || { cat "/tmp/$port.log"; exit 1; }
done
"$@"
