#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get -qq update
apt-get install -y --no-install-recommends ca-certificates cmake ninja-build g++ gcc git jq curl file make pkgconf unzip rsync time locales libboost-dev libcurl4-openssl-dev libczmq-dev libgdal-dev libgeos++-dev libgeos-dev libluajit-5.1-dev luajit liblz4-dev libprotobuf-dev protobuf-compiler libspatialite-dev libsqlite3-dev libsqlite3-mod-spatialite spatialite-bin libzmq3-dev zlib1g-dev osmium-tool python3-all-dev python3-shapely python3-requests python3-pyosmium python3-venv
git clone --depth 1 --branch=0.14.1 --recurse-submodules https://github.com/kevinkreiser/prime_server /work/ps
cmake -S /work/ps -B /work/ps/build -DCMAKE_BUILD_TYPE=Release -DENABLE_WERROR=OFF
cmake --build /work/ps/build -j3
cmake --install /work/ps/build
ldconfig
python3 -m venv --system-site-packages /work/python
/work/python/bin/python -m pip install --no-cache-dir osmium==4.4.0
df -h /work
