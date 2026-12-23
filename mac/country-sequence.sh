#!/usr/bin/env bash
set -euo pipefail
ctr=valhalla-state-e6436e9
docker exec "$ctr" bash -c '
    set -eu
    cd /country
    test -s /results/germany/input.sha256
    test -s data/germany-261221.osm.pbf
    test -r /evidence/results/germany/germany-requests.json
    test -x base/bin/valhalla_build_tiles
    test -x patched/bin/valhalla_build_tiles
    test -f /country/.disk-usage'
# The compiler and header files are in this temporary container's RAM disks.
# Release the build workspace before measuring the country.
docker exec "$ctr" bash -c '
    set -eu
    for dir in /usr/include /usr/lib/gcc /var/lib/apt/lists; do
        test "$(stat -f -c %T "$dir")" = tmpfs
        find "$dir" -mindepth 1 -delete
    done
    rm -rf /work/build-archived /work/src /work/ps
    find /tmp -maxdepth 1 -type f -name "tmp.*" -size +100M -delete
    grep -E "^(shmem|anon) " /sys/fs/cgroup/memory.stat'
docker update --memory=7250m --memory-swap=7250m "$ctr"
if [ "$#" -eq 0 ]; then
    set -- ordinary fixed routes split relations full
fi
for phase in "$@"; do
    echo "=== germany $phase ($(date -u)) ==="
    docker exec "$ctr" python3 /local/guard.py bash /local/germany.sh "$phase"
    docker exec "$ctr" bash -c 'grep ^pswp /proc/vmstat; cat /sys/fs/cgroup/memory.events; df -B1 / | tail -1'
done
