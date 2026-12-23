# Evidence for reading semicolon lists in cycling route relations

Test results for a change that makes Valhalla read `route=bicycle;foot` + `network=rcn;rwn` on one relation like the two separate relations `bicycle`/`rcn` and `foot`/`rwn`.

The [Mac rerun for `e6436e9`](mac/) covers New Hampshire, Utah and Germany, including a 12,000-request test using Valhalla’s own runner. The results below, including the full Linux test suite, are for the earlier revision `16c480d`.

| | |
| --- | --- |
| Upstream | `907fb2291e85db840052726b9359ee6e8b0f8c99` |
| Patch | `16c480db23a2572bc199de74cdf97745c0555718` |
| Data | Geofabrik extracts of 2026-12-21: Germany, Utah and New Hampshire, unmodified |
| Machines | GitHub's `ubuntu-24.04-arm` runners (4 cores, 16 GB). The full test suite ran on `ubuntu-24.04` |

Both sides are built from one build tree with the same flags. Only the files of the patch differ.

## Routes near two trails

`/locate` for every member way, and 3,000 random bicycle routes near each trail with ends up to 8 km apart ([trails/](trails), [results/trails/](results/trails)):

| | Bonneville Shoreline Trail, Utah | Concord–Lake Sunapee Rail Trail, New Hampshire |
| --- | --- | --- |
| Relation | [10657432](https://www.openstreetmap.org/relation/10657432), `bicycle;foot`, `rcn;rwn` | [7300836](https://www.openstreetmap.org/relation/7300836), `foot;bicycle`, `rcn;rwn` |
| Member ways / of these found by `/locate` for bicycles | 561 / 546 | 21 / 21 |
| Of these in a regional bike network, upstream | 6 | 0 |
| With the patch | 546 | 21 |
| Routes found by both, of 3,000 requests | 3,000 | 2,984 |
| Routes with a lower cost | 1,831 | 461 |
| Routes with a higher cost | 0 | 0 |
| Routes that take another path | 40 | 1 |

The 6 ways are also in other relations with single values. Bicycle costing prefers bike networks only slightly (`kBicycleNetworkFactor` is 0.95), so most routes near a trail stay as they are. This is one of the 40 that change, the one where the choice is easiest to see:

![Two bicycle routes north of Salt Lake City. Upstream's follows streets, the patched one follows the trail.](results/trails/bonneville-route.png)

[More before-and-after maps](gallery/README.md) from Utah, New Hampshire and Germany.

## Three more trails checked with `/locate`

These checks ran in an Ubuntu 24.04 ARM container on a Mac with the same Linux binaries as above. [networks.sh](trails/networks.sh) takes a section around each trail from the 2026-12-21 Geofabrik extracts of Utah, New Hampshire and Schleswig-Holstein. Each section contains every member way of the relation.

| Trail | Network | Ways found for bicycles | Before | After |
| --- | --- | ---: | ---: | ---: |
| [Whiptail](https://www.openstreetmap.org/relation/9721663), Utah | Local cycling | 26 of 27 | 0 | 26 |
| [Camp Trail](https://www.openstreetmap.org/relation/13124677), New Hampshire | Mountain biking | 10 of 10 | 0 | 10 |
| [Ochsenweg, Exkurs Ochsenschleichweg](https://www.openstreetmap.org/relation/1661796), Germany | Local cycling | 82 of 82 | 29 | 82 |

For all five trails, [locate.py](trails/locate.py) queries a point near the middle of each distinct member way with bicycle costing. It counts a way in the listed network when all returned edges with that way ID carry the corresponding `edge_info.bike_network` flag.

The [per-way results](results/networks) use 1 for membership, 0 for no membership and a blank when neither service returned the way. Neither service returned the [footway crossing](https://www.openstreetmap.org/way/1528623427) on Whiptail. The full Utah tile comparison records all 27 ways gaining the local network, including that crossing.

Repeating the three checks with fixed tile and tag order gave identical per-way results. Apart from bike networks, all 37 tiles matched under the comparison below. The `*-fixed-tiles.txt` filenames in [results/networks](results/networks) use the OSM relation ID.

## All changes in an extract

[`compare_tiles.cc`](scripts/compare_tiles.cc) reads the bike network of every directed edge in both tile sets, then compares all other bytes except the checksum and the creation date. [`explain_changes.py`](scripts/explain_changes.py) works out from the OSM tags alone, without Valhalla's code, which network each changed way should have.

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

An edge counts as changed if its flag or one of its four networks changes, so more edges change than join a network. Ways in these relations that don't change [already have the network or have no edges](results/unchanged.txt): they are in another relation with single values, are closed (`access=discouraged`) or are not in the extract. 38 of the changed edges are shortcuts. They have no way id, so `explain_changes.py` only checks them for losses. The next comparison covers them too.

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
| Without randomness, upstream twice | 0 | 0 | not run |
| Without randomness, upstream and patch | 0 | 0 | not run |
| Without randomness, separate relations with upstream and the original with the patch | 0 | 0 | not run |

So the patch changes nothing but the bike network, and its tiles are those of upstream with separate relations ([Germany](results/germany/germany-fixed-equivalence.txt), [Utah](results/utah/utah-fixed-equivalence.txt)).

The order of tags matters in this comparison because the patch adds strings to `graph.lua`. With only the random numbers constant, the same six tiles of Germany still differed in [both](results/germany/germany-seed-tiles.txt) [comparisons](results/germany/germany-seed-equivalence.txt), in the turn lanes of ways and the type of nodes. [conflicts/](conflicts) finds conflicting tags in all six of them, and in only 35 level 2 tiles of the whole extract.

**A route with a higher cost.** One of the 3,000 New Hampshire routes is reported with a higher cost with the patch (455.8 instead of 453.3). It is the same path, and walking it with `/trace_route` costs less with the patch (455.8 instead of 458.3). Upstream's `/route` reported 5 less than its own path costs, which is the default maneuver penalty. See [dearer/](dearer) and [results/dearer.txt](results/dearer.txt).

## Cost

Upstream and the patch ran in turn on the same machine, and the order changed every round. The Germany builds ran in seven jobs on different machines. [results/summarize.py](results/summarize.py) computes [these numbers](results/summary.txt) and more from the raw values.

| Germany | Pairs | Upstream, median (range) | Patch, median (range) | Difference within a pair, median (range) |
| --- | --- | --- | --- | --- |
| Relation stage, the only one that runs changed code | 50 | 20.3 s (19.5–21.3) | 20.3 s (19.6–20.9) | +0.1 % (−4.9 to +3.5) |
| Relation stage, peak memory | 10 | 415 MiB (394–422) | 415 MiB (401–423) | +0.3 % (−4.4 to +6.0) |
| Full build | 19 | 1,104 s (834–1,258) | 1,149 s (808–1,272) | +1.0 % (−9.4 to +21.2) |
| Full build, without the first pair of each job | 12 | 1,093 s (834–1,197) | 1,132 s (808–1,170) | +0.9 % (−7.4 to +9.5) |
| Full build, CPU time | 12 | 1,946 s (1,558–2,163) | 2,007 s (1,568–2,148) | +1.3 % (−4.3 to +10.5) |
| Full build, peak memory | 7 | 5.68 GiB (5.04–6.63) | 6.19 GiB (5.30–6.67) | −3.3 % (−12.2 to +32.3) |

I see no difference beyond the noise. The full builds are too noisy to rule out an effect of a few percent. The relation stage isn't, and it shows none. The first build of a job reads the extract from a cold disk, and the patch had that place in four of the seven jobs.

Memory is `RssAnon`, the anonymous memory of the process, sampled every 50 ms. 11 of the 14 full builds had their peak in the validation at the end and one while adding restrictions, both long after the changed code. For the other two the stage wasn't recorded.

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

The workflows in [.github/workflows](.github/workflows) produced the full-extract results. Each one starts when its own scripts change, and some take the programs from an earlier run by its number. By hand, on Ubuntu 24.04 with Valhalla's dependencies (`scripts/install-linux-deps.sh`), `time`, `jq`, `osmium-tool` and `pip install osmium==4.4.0`:

```sh
export W=$HOME/work OUT=$PWD/results
git clone https://github.com/joelamos/valhalla src && git -C src fetch origin multi-value-routes
bash scripts/build.sh src                                  # both sides, the new test and the comparison tool
bash scripts/fetch.sh north-america/us/utah/utah-261221.osm.pbf
bash scripts/states.sh utah                                # comparisons, routes and build times
bash trails/trail.sh utah 10657432                         # one trail
bash scripts/fetch.sh europe/germany/germany-261221.osm.pbf
bash scripts/germany.sh compare                            # also: split, time base, time patched
bash seed/seed.sh compare germany                          # without randomness, also: repeat, split
```

`states.sh` and `germany.sh` report a failure if any byte outside the bike network differs. With ordinary builds that happens by chance, see above. `seed.sh` is the strict check.

For the three additional `/locate` checks, use the same binaries and Utah file as above. Run the following from the evidence checkout.

```sh
bash scripts/fetch.sh north-america/us/new-hampshire/new-hampshire-261221.osm.pbf
bash scripts/fetch.sh europe/germany/schleswig-holstein/schleswig-holstein-261221.osm.pbf
for region in utah new-hampshire schleswig-holstein; do
  THREADS=3 OUT="$PWD/results/networks" bash trails/networks.sh "$region"
done
```

To repeat the tile comparison with fixed ordering, run `bash seed/seed.sh compare 9721663` with a symlink from `$W/data/9721663-261221.osm.pbf` to `$W/9721663.osm.pbf`. Substitute the other relation IDs for the other two sections.

Geofabrik keeps dated files only for a while. Any newer extract works too, with slightly different numbers.

## License of the data

The files in [results/](results) contain data from OpenStreetMap, © OpenStreetMap contributors, available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).
