#!/usr/bin/env bash
# full_tests.sh <checkout> <gurka|other> <result file>
# The "release" job of .github/workflows/linux.yml, with `make check` split in two halves and without
# stopping at the first failure. "other" is every run-* target that isn't a gurka test.
set -uo pipefail
src=$1 part=$2 out=$(realpath -m "$3"); mkdir -p "$(dirname "$out")"
cd "$src"
cmake -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=On -DENABLE_PYTHON_BINDINGS=On -DENABLE_NODE_BINDINGS=On \
  -DLOGGING_LEVEL=TRACE -DENABLE_SANITIZERS=ON -DENABLE_SINGLE_FILES_WERROR=Off > /tmp/cmake.log || { tail -30 /tmp/cmake.log; exit 1; }
make -C build -j"$(nproc)" > /tmp/make.log 2>&1 || { grep -n "error" /tmp/make.log | head; tail -30 /tmp/make.log; exit 1; }
targets=$(make -C build help | grep -oE 'run-[A-Za-z0-9_]+' | sort -u)
if [ "$part" = gurka ]; then targets=run-gurka; else targets=$(echo "$targets" | grep -v '^run-gurka'); fi
echo "targets:" $targets
[ "$part" = other ] && make -C build -j"$(nproc)" utrecht_tiles > /tmp/utrecht.log 2>&1
ASAN_OPTIONS="detect_leaks=0:symbolize=1" make -C build -k -j"$(nproc)" $targets > /tmp/tests.log 2>&1
code=$?
grep -E '^\[(PASS|FAIL)\]' /tmp/tests.log | sort > "$out"
# gtest totals, and what failed
grep -hE '^\[  PASSED  \]|^\[  FAILED  \]' build/test/*.log build/test/gurka/*.log 2>/dev/null | sort | uniq -c | sort -rn | grep FAILED > "$out.failed" || true
echo "tests run: $(cat build/test/*.log build/test/gurka/*.log 2>/dev/null | grep -c '^\[       OK')" >> "$out"
tail -40 /tmp/tests.log | cut -c1-300
echo "exit $code, $(grep -c PASS "$out") programs passed, $(grep -c FAIL "$out") failed"; cat "$out.failed" | head -40
exit $code
