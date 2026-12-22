#!/usr/bin/env bash
# build.sh <valhalla checkout>: build upstream and the patch into $W/base and $W/patched.
# One build tree and one set of flags, so only the changed files differ. The new test is built
# against both, it has to fail on upstream.
set -euo pipefail
. "$(dirname "$0")/config.sh"
src=$1; jobs=$(nproc)
git -C "$src" checkout -q "$BASE"
git -C "$src" submodule update --init --recursive --depth 1 -q
git -C "$src" checkout -q "$PATCHED" -- test/gurka/test_bike_network.cc
cmake -S "$src" -B "$W/build" -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=On \
  -DENABLE_PYTHON_BINDINGS=Off -DENABLE_SINGLE_FILES_WERROR=Off -DCMAKE_CXX_FLAGS=-Wno-psabi > "$W/cmake.log"
build() {
  cmake --build "$W/build" -j"$jobs" --target valhalla_build_tiles valhalla_service gurka_bike_network
  mkdir -p "$W/$1/lib" "$W/$1/bin"
  cp -a $(find "$W/build" -name 'libvalhalla.so*') "$W/$1/lib/"
  cp $(find "$W/build" -type f -perm -u+x \( -name valhalla_build_tiles -o -name valhalla_service \)) "$W/$1/bin/"
}
gurka() { (cd "$W/build" && ./test/gurka/gurka_bike_network) > "$OUT/gurka_bike_network_$1.txt" 2>&1; }
build base
if gurka base; then echo "the new test passes without the fix"; exit 1; fi
git -C "$src" checkout -q "$PATCHED" -- lua src
git -C "$src" diff --cached --stat "$BASE"
build patched
gurka patched
for s in base patched; do echo "$s: $(grep -c '^\[       OK' "$OUT/gurka_bike_network_$s.txt" || true) passed, $(grep -c '^\[  FAILED.*ms)' "$OUT/gurka_bike_network_$s.txt" || true) failed"; done | tee "$OUT/gurka_bike_network.txt"
# same compile flags as the project's own tests
flags=$(sed -n 's/^CXX_\(DEFINES\|INCLUDES\|FLAGS\) = //p' "$W/build/test/gurka/CMakeFiles/gurka_bike_network.dir/flags.make")
eval "g++ $(echo $flags) -O2 -o '$W/compare_tiles' '$S/compare_tiles.cc' -L'$W/base/lib' -lvalhalla -lprotobuf"
cp "$src/scripts/valhalla_build_config" "$W/"
git -C "$src" show "$BASE:lua/graph.lua" > "$W/base/graph.lua"; git -C "$src" show "$PATCHED:lua/graph.lua" > "$W/patched/graph.lua"
