#!/bin/bash
set -euo pipefail
cd /work
export W=/work OUT=/results/tests
build() {
    cmake --build build -j3 --target valhalla_build_tiles valhalla_service gurka_bike_network
    mkdir -p "$1/bin" "$1/lib"
    cp -a $(find build -name "libvalhalla.so*") "$1/lib/"
    cp $(find build -type f -perm -u+x \( -name valhalla_build_tiles -o -name valhalla_service \)) "$1/bin/"
    cp src/lua/graph.lua "$1/"
}
gurka() { (cd build && ./test/gurka/gurka_bike_network) > "$OUT/gurka_bike_network_$1.txt" 2>&1; }
if ! [ -f base/lib/libvalhalla.so ]; then
    cmp src/lua/graph.lua original.lua; cmp src/src/mjolnir/pbfgraphparser.cc original.cc
    build base
fi
if ! [ -s "$OUT/gurka_bike_network_base.txt" ]; then
    if gurka base; then echo 'unexpected successful baseline test'; exit 1; fi
fi
grep -Eq '^\[  FAILED  \] 10 tests' "$OUT/gurka_bike_network_base.txt" || { tail -30 "$OUT/gurka_bike_network_base.txt"; exit 1; }
cp /local/graph.lua src/lua/
cp /local/pbfgraphparser.cc src/src/mjolnir/
build patched
gurka patched
for s in base patched; do echo "$s: $(grep -c '^\[       OK' "$OUT/gurka_bike_network_$s.txt" || true) passed, $(grep -c '^\[  FAILED.*ms)' "$OUT/gurka_bike_network_$s.txt" || true) failed"; done | tee "$OUT/gurka_bike_network.txt"
python3 - <<'PY'
import subprocess,shlex,json
cmd = next(x for x in json.load(open('build/compile_commands.json')) if x["file"].endswith('/test_bike_network.cc'))
args=shlex.split(cmd['command'])
subprocess.run(args[:args.index('-o')]+['-O2','-o','/work/compare_tiles','/evidence/scripts/compare_tiles.cc','-L/work/base/lib','-lvalhalla','-lprotobuf'],cwd=cmd['directory'],check=True)
PY
cp src/scripts/valhalla_build_config .
g++ -O2 -shared -fPIC -o /work/fixed_seed.so /evidence/seed/fixed_seed.cc -ldl
cmake --build build -j3 --target lua graphparser gurka_parse_osm
for test in lua graphparser gurka/gurka_parse_osm; do
    (cd build && ./test/$test) > "$OUT/$(basename "$test").txt" 2>&1 || { tail -20 "$OUT/$(basename "$test").txt"; exit 1; }
    grep -F '[  PASSED  ]' "$OUT/$(basename "$test").txt" | tail -1
done
df -h /work
