#!/bin/bash
set -euo pipefail
cd /work
# CMake embeds the build path in both executables. It takes precedence over LD_LIBRARY_PATH.
if [ -d build ]; then mv build build-archived; fi
{
    for variant in base patched; do
        export LD_LIBRARY_PATH="/work/$variant/lib:/usr/local/lib"
        for program in valhalla_build_tiles valhalla_service; do
            library=$(ldd "$variant/bin/$program" | awk '/libvalhalla.so/ {print $3}')
            echo "$variant $program $library"
            test "$library" = "/work/$variant/lib/libvalhalla.so.3"
        done
        sha256sum "$variant/lib/libvalhalla.so.3" "$variant/graph.lua"
    done
    if cmp -s base/lib/libvalhalla.so.3 patched/lib/libvalhalla.so.3; then exit 1; fi
    if cmp -s base/graph.lua patched/graph.lua; then exit 1; fi
} | tee /results/tests/libraries.txt
