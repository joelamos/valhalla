# Reproducing the state benchmarks

Both runs use the full Geofabrik data files from December 21, 2026. The benchmark compares Valhalla [907fb2291](https://github.com/joelamos/valhalla/commit/907fb2291e85db840052726b9359ee6e8b0f8c99) with [e6436e9a8](https://github.com/joelamos/valhalla/commit/e6436e9a89724592ededeb524ef0d7f119935a62).

## Setup

The measured machine was an Apple M3 Mac with 16 GB RAM. Docker Desktop ran Ubuntu 24.04 on ARM64, with a four-CPU quota and a 6,950 MiB container memory limit. The working files, including the input, temporary graph files and finished tiles, were in a 3,700 MiB tmpfs. Swap was disabled for the container. Timings on different hardware or disks will vary.

Fetch the two dated extracts, or supply copies of them. The SHA-256 digests are in each state's results folder. Use this evidence branch and a clean checkout of the source branch with its submodules initialized. The two checkouts are separate.

```sh
git clone --branch multi-value-routes-readable --recurse-submodules https://github.com/joelamos/valhalla.git valhalla-src
git -C valhalla-src checkout e6436e9a89724592ededeb524ef0d7f119935a62
git -C valhalla-src submodule update --init --recursive
mkdir -p work/data
for state in new-hampshire utah; do
  name="$state-261221.osm.pbf"
  curl -fL "https://download.geofabrik.de/north-america/us/$state/$name" -o "work/data/$name"
  (cd work && shasum -a 256 -c "../mac/results/$state/input.sha256") || exit 1
done
bash mac/run.sh valhalla-src work/data "$PWD/repeated-results"
```

Run these commands from the evidence checkout. The wrapper starts a temporary Linux container. It builds the base from an archive, adds the new Gurka test, then replaces the two changed parser files and rebuilds the same targets. Both binaries use the same build tree, GCC 13.3, CMake 3.28.3, Ninja, Release settings and LuaJIT. The other files in the PR are the changelog and taginfo. [compile.sh](compile.sh) also runs the related tests. The [library check](verify.sh) moves the build tree out of the linker search path and verifies that each program loads its own library before measuring anything. The [state script](state.sh) finishes one extract before moving to the next. It leaves the admin, time zone and elevation data sources empty for both builds, as in the original comparison.

## What the numbers mean

- **Correctness.** Build once per side with one tile-building thread. Read every directed edge with [compare_tiles](../scripts/compare_tiles.cc) and check the tags of the changed ways with [explain_changes.py](../scripts/explain_changes.py). The [comparison rules](../README.md#all-changes-in-an-extract) ignore checksums, creation dates and specific unused bits. A second comparison uses [separate relations](../scripts/split_relations.py) with the unmodified parser. For Utah, repeat the comparison with [deterministic tile and tag order](../seed/fixed_seed.cc). The same control runs for New Hampshire if its ordinary builds disagree outside the network fields.
- **Route choice.** Both services use the baseline routing executable. Only the tiles differ. Replay 3,000 requests per state near affected trails and a separate set of 3,000 near one featured trail in each state. The request files live under [results](../results) at the root of this branch. The route comparison records both costs and the encoded paths of trips that changed. The [trail checks](../trails/locate.py) query each member way with bicycle costing and count membership in the named network.
- **Route timing.** Warm both services, then send the first 500 state requests consecutively to each. Alternate which service goes first over eight rounds. The time per request includes local HTTP and any unroutable requests. See [time_routes.py](../scripts/time_routes.py).
- **Build timing.** [timing.py](timing.py) alternates the order of the base and patched programs in each pair. There are 20 pairs for the relation stage alone and six pairs for the whole build, with four tile-building threads. These runs use ordinary tile and tag ordering. For a full build the output directory starts empty. For the relation stage the script restores the same OSMData files from the base way parser before every run. The measured process reads and saves this data as well as parsing the relations. The timer covers the process, excluding configuration, cleanup between runs and counting tile bytes.
- **Memory.** Sample the process's anonymous resident memory (Linux RssAnon) about every 50 ms. This excludes file-backed mappings. Each sample also checks total workspace usage, which includes files unrelated to the current build. It is separate from process memory. The [summary script](summary.py) reports medians, ranges and within-pair differences, calculated as 100 × (patched / base − 1).

In the first New Hampshire relation-only run, the log reported a missing `osmdata_counts.bin`. We discarded that series and repeated it after the Utah runs with the way metadata restored. The published timer prepares those files for both states. Full builds always run the way parser themselves.

The results include the first log from each side of each timed build series. We stripped terminal color codes, trailing whitespace and GoogleTest’s raw parameter byte dumps from the logs. The test names and failed assertions remain in the output.

Results contain data from © OpenStreetMap contributors under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).
