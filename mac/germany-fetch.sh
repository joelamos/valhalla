#!/usr/bin/env bash
set -euo pipefail
export W=/country OUT=/results/germany
mkdir -p "$W/data" "$OUT"
cd "$W"
for f in base patched compare_tiles fixed_seed.so valhalla_build_config; do
    ln -sfn "/work/$f" "$f"
done
file=germany-261221.osm.pbf
url=https://download.geofabrik.de/europe/germany/$file
md5=17591bb773aa03d1c04af577ba5b3d37
if [ ! -e "data/$file" ]; then
    if [ -s "/extracts/$file" ]; then
        cp "/extracts/$file" "data/$file.part"
    else
        curl -fsSL --retry 4 -C - --speed-time 180 --speed-limit 2048 -o "data/$file.part" "$url"
    fi
    mv "data/$file.part" "data/$file"
fi
echo "$md5  data/$file" | md5sum -c -
sha256sum "data/$file" | tee "$OUT/input.sha256"
