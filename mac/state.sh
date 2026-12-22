#!/bin/bash
# Run inside a fresh benchmark container with the executables in /work.
set -euo pipefail
cd /work
state=$1
case $state in
  new-hampshire) trail=7300836; second=13124677; kind=mountain ;;
  utah) trail=10657432; second=9721663; kind=local ;;
  *) exit 2 ;;
esac
export W=/work OUT=/results/$state THREADS=1 PATH=/work/python/bin:$PATH
scripts=/evidence/scripts
mkdir -p data "$OUT"
pbf=data/$state-261221.osm.pbf
cp "/extracts/$state-261221.osm.pbf" "$pbf"
sha256sum "$pbf" > "$OUT/input.sha256"
source "$scripts/config.sh"
case $2 in
check)
    for side in base patched; do
        rm -rf "t_$side"
        bash "$scripts/tiles.sh" "$side" "$pbf" "/work/t_$side"
        cp "t_$side.log" "$OUT/compare-$side.log"
    done
    side_env base
    ./compare_tiles t_base t_patched "$OUT/changes.csv" | tee "$OUT/tiles.txt"
    python3 "$scripts/explain_changes.py" "$pbf" "$OUT/changes.csv" -v | tee "$OUT/relations.txt"
    grep -q "edges that lost a network: 0$" "$OUT/tiles.txt"
    if [[ $state == utah ]] || ! grep -q 'outside the bike network fields: 0$' "$OUT/tiles.txt"; then
        rm -rf t_base t_patched
        LD_PRELOAD=/work/fixed_seed.so bash "$scripts/tiles.sh" base "$pbf" /work/t_base
        LD_PRELOAD=/work/fixed_seed.so bash "$scripts/tiles.sh" patched "$pbf" /work/t_patched
        for f in t_base.log t_patched.log; do
            for s in 'getrandom' 'tag order' 'tile order'; do grep -q "fixed seed: $s" "$f"; done
        done
        ./compare_tiles t_base t_patched "$OUT/fixed-changes.csv" | tee "$OUT/fixed-tiles.txt"
        grep -q 'outside the bike network fields: 0$' "$OUT/fixed-tiles.txt"
        python3 "$scripts/explain_changes.py" "$pbf" "$OUT/fixed-changes.csv" -v | tee "$OUT/fixed-relations.txt"
    fi
    ;;
routes)
    bash "$scripts/service.sh" /work/t_base /work/t_patched bash /local/routes.sh "$state" "$trail" "$second" "$kind"
    ;;
split)
    rm -rf t_base t_split
    if [ -f "$OUT/fixed-tiles.txt" ]; then
        LD_PRELOAD=/work/fixed_seed.so bash "$scripts/split.sh" "$pbf" "$state"
    else
        bash "$scripts/split.sh" "$pbf" "$state"
    fi
    rm -rf t_patched
    ;;
time)
    python3 /local/timing.py "$state"
    rm -f "$pbf"
    ;;
*) exit 2 ;;
esac
df -h /work
