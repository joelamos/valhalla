# commits that are compared, and where things go. Sourced by the other scripts.
BASE=907fb2291e85db840052726b9359ee6e8b0f8c99
PATCHED=${PATCHED:-16c480db23a2572bc199de74cdf97745c0555718}
W=${W:-$HOME/work}         # base/, patched/ and data/
OUT=${OUT:-$PWD/results}   # small text results
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
mkdir -p "$W/data" "$OUT"
side_env() { export LD_LIBRARY_PATH=$W/$1/lib:/usr/local/lib; }
