#!/usr/bin/env bash
# fetch.sh <geofabrik path>: download a dated extract to $W/data unless it is there, and check its MD5
set -euo pipefail
. "$(dirname "$0")/config.sh"
f=$W/data/$(basename "$1")
[ -f "$f" ] || curl -sSfL --retry 3 -o "$f" "https://download.geofabrik.de/$1"
[ "$(md5sum < "$f" | cut -c1-32)" = "$(curl -sSfL "https://download.geofabrik.de/$1.md5" | cut -c1-32)" ]
ls -l "$f"
