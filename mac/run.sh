#!/usr/bin/env bash
# Run from the evidence checkout. Pass a Valhalla checkout with initialized
# submodules, a folder with the two dated extracts, and an empty output folder.
set -euo pipefail
repo=$(cd "$1" && pwd)
data=$(cd "$2" && pwd)
mkdir -p "$3"
out=$(cd "$3" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
base=907fb2291e85db840052726b9359ee6e8b0f8c99
patched=e6436e9a89724592ededeb524ef0d7f119935a62
[ -z "$(ls -A "$out")" ] || { echo 'Use an empty results folder'; exit 1; }
[ -z "$(git -C "$repo" submodule status --recursive | grep -v '^ ' || true)" ] || { echo 'Check out the submodules first'; exit 1; }
for state in new-hampshire utah; do
    test -r "$data/$state-261221.osm.pbf"
done
ctr=valhalla-state-e6436e9
localdir=$(mktemp -d)
trap 'rm -rf "$localdir"' EXIT
cp "$here/"*.sh "$here/timing.py" "$here/guard.py" "$here/workload.py" "$localdir/"
git -C "$repo" show "$patched:run_route_scripts/run_with_server.py" > "$localdir/run_with_server.py"
for path in lua/graph.lua src/mjolnir/pbfgraphparser.cc test/gurka/test_bike_network.cc; do
    git -C "$repo" show "$patched:$path" > "$localdir/$(basename "$path")"
done
docker run -d --name "$ctr" --cpus=4 --memory=6950m --memory-swap=6950m \
    --tmpfs /work:rw,exec,size=3700m --tmpfs /tmp:rw,exec,size=400m \
    --tmpfs /usr/include:rw,exec,size=600m --tmpfs /usr/lib/gcc:rw,exec,size=450m \
    --tmpfs /var/cache/apt:rw,size=540m --tmpfs /var/lib/apt/lists:rw,size=245m \
    -v "$here/..:/evidence:ro" -v "$localdir:/local:ro" -v "$out:/results" \
    -v "$repo/third_party:/vendor:ro" -v "$data:/extracts:ro" \
    ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09 sleep infinity
trap 'docker rm -f "$ctr" >/dev/null; rm -rf "$localdir"' EXIT
docker exec "$ctr" bash /local/env.sh
docker exec "$ctr" mkdir -p /work/src
git -C "$repo" archive "$base" | docker exec -i "$ctr" tar -xf - -C /work/src
docker exec "$ctr" bash /local/build.sh
docker exec "$ctr" bash /local/verify.sh
bash "$here/sequence.sh"
if [[ ${4:-} == --germany ]]; then
    docker exec "$ctr" mkdir -p /country
    docker exec "$ctr" python3 /local/guard.py bash /local/germany-fetch.sh
    bash "$here/country-sequence.sh"
fi
docker exec "$ctr" bash /local/workload-build.sh
docker exec "$ctr" bash /local/workload-run.sh
python3 "$here/summary.py" "$out"
