# Evidence for reading semicolon lists in cycling route relations

Test results for the branch [`multi-value-routes`](https://github.com/joelamos/valhalla/tree/multi-value-routes) of this fork. It makes Valhalla read `route=bicycle;foot` + `network=rcn;rwn` on one relation like the two separate relations `bicycle`/`rcn` and `foot`/`rwn`.

| | |
| --- | --- |
| Upstream | `907fb2291e85db840052726b9359ee6e8b0f8c99` |
| Patch | `16c480db23a2572bc199de74cdf97745c0555718` |
| Data | Geofabrik extracts of 2026-12-21: Germany, Utah and New Hampshire, unmodified |
| Machines | GitHub's `ubuntu-24.04-arm` runners (4 cores, 16 GB). The full test suite ran on `ubuntu-24.04` |

Both sides are built from one build tree with the same flags. Only the files of the patch differ.

## Two real trails

`/locate` for every member way, and 3,000 random bicycle routes of up to 8 km near each trail ([trails/](trails), [results/trails/](results/trails)):

| | Bonneville Shoreline Trail, Utah | Concord–Lake Sunapee Rail Trail, New Hampshire |
| --- | --- | --- |
| Relation | [10657432](https://www.openstreetmap.org/relation/10657432), `bicycle;foot`, `rcn;rwn` | [7300836](https://www.openstreetmap.org/relation/7300836), `foot;bicycle`, `rcn;rwn` |
| Ways found for bicycles | 546 | 21 |
| Of these in a regional bike network, upstream | 6 | 0 |
| With the patch | 546 | 21 |
| Routes with a lower cost | 1,831 | 461 |
| Routes with a higher cost | 0 | 0 |
| Routes that take another path | 40 | 1 |

The 6 ways are also in other relations with single values. Bicycle costing prefers bike networks only slightly (`kBicycleNetworkFactor` is 0.95), so most routes near a trail stay as they are. This is one of the 40 that change, the one where the choice is easiest to see:

![Two bicycle routes north of Salt Lake City. Upstream's follows streets, the patched one follows the trail.](results/trails/bonneville-route.png)

## All changes in an extract

[`compare_tiles.cc`](scripts/compare_tiles.cc) reads the bike network of every directed edge in both tile sets, then compares all other bytes. [`explain_changes.py`](scripts/explain_changes.py) works out from the OSM tags alone, without Valhalla's code, which network each changed way should have.

| | Germany | Utah | New Hampshire |
| --- | --- | --- | --- |
| Directed edges | 61,655,428 | 3,506,766 | 1,521,832 |
| Relations with a list / of these with a bike network | 12 / 7 | 59 / 14 | 29 / 26 |
| Edges in a bike network, upstream | 4,577,340 | 32,996 | 8,533 |
| With the patch | 4,578,718 | 36,763 | 8,959 |
| Edges with a changed bike network | 1,626 | 3,894 | 426 |
| Edges that lost a network | 0 | 0 | 0 |
| Changed ways | 377 | 628 | 134 |
| Changed ways outside relations with lists | 0 | 0 | 0 |
| Edges with another network than the tags call for | 0 | 0 | 0 |
| Size of the tiles, both sides | 5,281,864,880 bytes | 306,141,960 bytes | 136,622,224 bytes |

An edge counts as changed if its flag or one of its four networks changes, so more edges change than join a network. Ways in these relations that don't change [already have the network or have no edges](results/unchanged.txt): they are in another relation with single values, are closed (`access=discouraged`) or are not in the extract. 38 of the changed edges are shortcuts. They have no way id, so they are only checked for losses.

**Equivalence.** [`split_relations.py`](scripts/split_relations.py) replaces every relation with a list by the separate relations it stands for. Upstream's tiles from that file and the patched tiles from the original have the same bike network on every edge.

**Custom `graph.lua`.** The patched program with upstream's `graph.lua` gives upstream's tiles. (Upstream's program with the patched `graph.lua` gives the patched tiles for these two states, but it loses the cycling network of a relation that lists both `bicycle` and `mtb`.)

**Differences between two builds of upstream.** Upstream's tiles are not reproducible byte by byte, for three reasons that were there before this patch. [repeat/](repeat) shows them with repeated builds of the unchanged program ([results](results/repeat)).

1. `ComplexRestriction`'s constructor doesn't initialize the spare bits and the date and time fields, and a restriction without a date (`has_dt` is 0) never sets them. The tile gets whatever was in memory, and nothing reads it. `compare_tiles` ignores exactly those bits. Everything else has to match, and [a self-test](results/utah/utah-self-test.txt) checks that it notices a changed speed, a changed turn restriction, a changed byte in a tile without edges and a lost flag.
2. `GraphEnhancer` processes the tiles in a random order (`std::random_device`). `SetStopYieldSignInfo` reads a temporary mark on the end node of an edge. If that node is in another tile that is already finished, the mark is gone and the edge gets no stop sign, which also changes stop impacts.
3. When two tags set the same field, the last one read wins, and the tags are read in the order of a Lua table. LuaJIT seeds that order with a random number, and it also depends on the strings in `graph.lua`. Germany has [12 ways and 40 nodes](results/germany/germany-tag-conflicts.txt) with such tags, for example `turn:lanes` and `turn:lanes:forward` with different values, or a gate that is also `amenity=parking`.

The numbers above come from ordinary builds with one thread, so a few tiles differ by chance. [seed/](seed) repeats the comparisons with a preloaded library that makes the random numbers constant and lets Valhalla read the tags in alphabetical order. The programs are the same.

| Tiles with a difference outside the bike network | Germany | Utah | New Hampshire |
| --- | --- | --- | --- |
| Tiles compared | 1,151 | 496 | 79 |
| Ordinary builds, upstream and patch | 34 | 0 | 0 |
| Ordinary builds, separate relations with upstream and the original with the patch | 35 | 0 | 0 |
| Without randomness, upstream twice | builds still running | 0 | not run |
| Without randomness, upstream and patch | builds still running | 0 | not run |
| Without randomness, separate relations with upstream and the original with the patch | builds still running | 0 | not run |

The order of tags matters here because the patch adds strings to `graph.lua`. With only the random numbers constant, the same six tiles of Germany still differed in [both](results/germany/germany-seed-tiles.txt) [comparisons](results/germany/germany-seed-equivalence.txt), in the turn lanes of ways and the type of nodes. [conflicts/](conflicts) finds conflicting tags in all six of them, and in only 35 level 2 tiles of the whole extract.

**A route with a higher cost.** One of the 3,000 New Hampshire routes is reported with a higher cost with the patch (455.8 instead of 453.3). It is the same path, and walking it with `/trace_route` costs less with the patch (455.8 instead of 458.3). Upstream's `/route` reported 5 less than its own path costs, which is the default maneuver penalty. See [dearer/](dearer) and [results/dearer.txt](results/dearer.txt).

## Cost

Upstream and the patch ran in turn on the same machine, and the order changed every round. The Germany builds ran in seven jobs on different machines. [results/summarize.py](results/summarize.py) computes [these numbers](results/summary.txt) and more from the raw values.

| Germany | Pairs | Upstream, median (range) | Patch, median (range) | Mean difference |
| --- | --- | --- | --- | --- |
| Relation stage, the only one that runs changed code | 50 | 20.3 s (19.5–21.3) | 20.3 s (19.6–20.9) | 0.0 % |
| Relation stage, peak heap | 10 | 425 MB (403–432) | 425 MB (411–433) | 0.0 % |
| Full build | 19 | 1,104 s (834–1,258) | 1,149 s (808–1,272) | +2.5 %, p = 0.18 |
| Full build, without the first pair of each job | 12 | 1,093 s (834–1,197) | 1,132 s (808–1,170) | +0.5 %, p = 0.70 |
| Full build, CPU time | 12 | 1,946 s (1,558–2,163) | 2,007 s (1,568–2,148) | +1.5 %, p = 0.21 |
| Full build, peak heap | 7 | 5.96 GB (5.28–6.95) | 6.49 GB (5.56–6.99) | +6.0 %, p = 0.41 |

There is no measurable difference. Single pairs of full builds differ by −9 % to +21 %, so these runs can't rule out an effect of a few percent. The relation stage can, and it shows none. The first build of a job reads the extract from a cold disk, and the patch had that place in four of the seven jobs. The heap peaks in the validation, long after the changed code.

Bicycle routes, one request at a time, 500 requests in each of 8 rounds:

| | Upstream, median (range) | Patch, median (range) |
| --- | --- | --- |
| Germany | 7.82 ms (7.72–8.04) | 7.82 ms (7.71–7.97) |
| Utah | 9.73 ms (9.67–9.94) | 9.76 ms (9.72–9.99) |
| New Hampshire | 1.62 ms (1.60–1.63) | 1.61 ms (1.59–1.63) |

Of 3,000 random bicycle routes near all changed trails, 189 in Germany, 46 in Utah and 110 in New Hampshire take another path.

## Tests

| | Upstream | Patch |
| --- | --- | --- |
| `run-gurka` | 136 programs, 2,321 tests, 0 failures | 137 programs, 2,339 tests, 0 failures |
| All other tests, with the Python, Node.js and script tests | 0 failures | 0 failures |
| The new test on its own | 8 cases pass, 10 fail | 18 cases pass |

The full suite uses the settings of the project's Linux CI, with sanitizers. The 8 cases that pass without the fix are the ordinary single values and the lists that give no bike network.

## Not tested

- A planet build. Germany is the largest extract.
- Other platforms than Linux here. The project's own CI covers those on the pull request.

## Reproduce

The workflows in [.github/workflows](.github/workflows) run everything after a push to this branch. By hand, on Ubuntu 24.04 with Valhalla's dependencies (`scripts/install-linux-deps.sh`), `time`, `jq`, `osmium-tool` and `pip install osmium==4.4.0`:

```sh
export W=$HOME/work OUT=$PWD/results
git clone https://github.com/joelamos/valhalla src && git -C src fetch origin multi-value-routes
bash scripts/build.sh src                                  # both sides, the new test and the comparison tool
bash scripts/fetch.sh north-america/us/utah/utah-261221.osm.pbf
bash scripts/states.sh utah                                # comparisons, routes and build times
bash trails/trail.sh utah 10657432                         # one trail
bash scripts/fetch.sh europe/germany/germany-261221.osm.pbf
bash scripts/germany.sh compare                            # also: split, time base, time patched
```

Geofabrik keeps dated files only for a while. Any newer extract works too, with slightly different numbers.

## License of the data

The files in [results/](results) contain data from OpenStreetMap, © OpenStreetMap contributors, available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).
