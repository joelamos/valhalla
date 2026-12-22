#!/bin/bash
set -euo pipefail
cd /work
export W=/work OUT=/results/tests
mkdir -p "$OUT"
cp /local/test_bike_network.cc src/test/gurka/
cp -a /vendor/. src/third_party/
cp src/lua/graph.lua /work/original.lua
cp src/src/mjolnir/pbfgraphparser.cc /work/original.cc
cmake -S /work/src -B /work/build -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=On -DENABLE_PYTHON_BINDINGS=Off -DENABLE_SINGLE_FILES_WERROR=Off -DENABLE_CCACHE=Off -DCMAKE_CXX_FLAGS=-Wno-psabi -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
bash /local/compile.sh
