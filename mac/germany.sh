#!/usr/bin/env bash
# Run in the same temporary container as the two state benchmarks.
set -euo pipefail
export W=/country OUT=/results/germany PATH=/work/python/bin:$PATH THREADS=1
scripts=/evidence/scripts
source "$scripts/config.sh"
cd "$W"
pbf=data/germany-261221.osm.pbf
test -s "$pbf"

compare() {
    local prefix=$1 side
    for side in base patched; do
        rm -rf "t_$side"
        if [[ $prefix == fixed- ]]; then
            LD_PRELOAD="$W/fixed_seed.so" bash "$scripts/tiles.sh" "$side" "$pbf" "$W/t_$side"
            for message in 'tile order' 'tag order' 'getrandom'; do
                grep -q "fixed seed: $message" "t_$side.log"
            done
        else
            bash "$scripts/tiles.sh" "$side" "$pbf" "$W/t_$side"
        fi
        cp "t_$side.log" "$OUT/${prefix}compare-$side.log"
    done
    side_env base
    ./compare_tiles t_base t_patched "$OUT/${prefix}changes.csv" | tee "$OUT/${prefix}tiles.txt"
    grep -q 'edges that lost a network: 0$' "$OUT/${prefix}tiles.txt"
    python3 "$scripts/explain_changes.py" "$pbf" "$OUT/${prefix}changes.csv" -v | tee "$OUT/${prefix}relations.txt"
    if [[ $prefix == fixed- ]]; then
        grep -q 'outside the bike network fields: 0$' "$OUT/fixed-tiles.txt"
    fi
}

case $1 in
    ordinary)
        compare ''
        rm -rf t_base t_patched
        ;;
    fixed)
        compare fixed-
        ;;
    routes)
        osmium getid -r -O "$pbf" r1661796 -o ochsenweg.osm.pbf
        bash "$scripts/service.sh" "$W/t_base" "$W/t_patched" bash /local/germany.sh query
        ;;
    query)
        base=http://127.0.0.1:8002
        patched=http://127.0.0.1:8003
        requests=/evidence/results/germany/germany-requests.json
        python3 /evidence/trails/locate.py ochsenweg.osm.pbf 1661796 "$base" "$patched" local "$OUT/1661796.csv" | tee "$OUT/1661796.txt"
        python3 "$scripts/compare_routes.py" "$requests" "$base" "$patched" "$OUT/germany-moved.json" | tee "$OUT/germany-routes.txt"
        grep -q '3000 requests, .* 0 routed by only one' "$OUT/germany-routes.txt"
        python3 "$scripts/time_routes.py" "$requests" "$base" "$patched" 8 "$OUT/route-times.csv" 500
        ;;
    split)
        rm -rf t_base t_split
        rm -f t_split.log
        LD_PRELOAD="$W/fixed_seed.so" bash "$scripts/split.sh" "$pbf" germany &
        split_pid=$!
        # ParseNodes is the last stage to read the temporary split extract.
        while kill -0 "$split_pid" 2>/dev/null; do
            if grep -qs '::ParseNodes took ' t_split.log; then
                rm -f split.osm.pbf
                break
            fi
            sleep 5
        done
        wait "$split_pid"
        cp t_split.log "$OUT/split.log"
        rm -rf t_patched
        ;;
    relations|full)
        python3 /local/timing.py germany "$1"
        ;;
    *) exit 2 ;;
esac
