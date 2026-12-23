# Cycling route benchmarks on an Apple M3 Mac

The [current patch](https://github.com/joelamos/valhalla/commit/e6436e9a89724592ededeb524ef0d7f119935a62) produced the same bike network changes as the [earlier revision](https://github.com/joelamos/valhalla/commit/16c480db23a2572bc199de74cdf97745c0555718) on the full New Hampshire, Utah and Germany extracts. The changed-edge lists and the saved paths and costs of trips that changed matched [byte for byte](results/matches.txt). [Reproduction instructions and measurement methods](METHOD.md)

## Tests

The [unmodified parser](results/tests/gurka_bike_network_base.txt) missed the network in 10 of the new Gurka cases. The [patched parser](results/tests/gurka_bike_network_patched.txt) passed all 18. It also passed 9 [Lua tests](results/tests/lua.txt), 8 [graph parser tests](results/tests/graphparser.txt) and 4 [OSM parsing tests](results/tests/gurka_parse_osm.txt). We checked which [library](results/tests/libraries.txt) each executable loaded.

## Tiles

| Full extract | New Hampshire | Utah |
| --- | ---: | ---: |
| [Directed edges](../scripts/compare_tiles.cc) | [1,521,832](results/new-hampshire/tiles.txt) | [3,506,766](results/utah/tiles.txt) |
| Edges in a bike network before | 8,533 | 32,996 |
| Edges in a bike network after | 8,959 | 36,763 |
| Edges with a changed flag or network | [426](results/new-hampshire/changes.csv) | [3,894](results/utah/changes.csv) |
| Edges that lost a network | 0 | 0 |
| Distinct ways affected | [134](results/new-hampshire/relations.txt) | [628](results/utah/relations.txt) |
| Size in bytes on both sides | 136,622,224 | 306,141,960 |

Every changed way belonged to a relation with a list. Some edges gained a second network. Utah also had 26 changed shortcuts, which have no way ID. We checked every edge, including shortcuts, by splitting the lists into separate relations and rebuilding with the unmodified parser. The result matched the patch on all edges in [New Hampshire](results/new-hampshire/new-hampshire-equivalence.txt) and [Utah](results/utah/utah-equivalence.txt).

The ordinary builds matched outside the bike network fields under the [tile comparison rules](../README.md#all-changes-in-an-extract). Repeating Utah with the same [tile and tag order](results/utah/fixed-tiles.txt) gave the same changes. We used that second pair for Utah’s route and separate-relation checks.

### Germany

The [ordinary comparison](results/germany/tiles.txt) found differences outside the network fields in 29 of 1,151 tiles. When we [held the tile and tag order constant](results/germany/fixed-tiles.txt), all 29 differences disappeared. Both runs found the same [1,626 changed edges](results/germany/changes.csv) out of 61,655,428. No edge lost a network. Network membership rose from 4,577,340 to 4,578,718 edges. Both sets of tiles took 5,281,864,880 bytes.

All [377 changed ways](results/germany/fixed-relations.txt) belonged to relations with lists. Replacing [12 mixed relations with 25 separate ones](results/germany/germany-equivalence.txt) gave the same networks on every edge with the unmodified parser.

## Bicycle routes

Both services ran the same routing executable. We changed only the tiles. Each row covers 3,000 requests, using the [earlier request files](../results). Every request that returned a route on one service also returned one on the other.

| Area | Routed by both | Different path | Lower cost | Higher cost |
| --- | ---: | ---: | ---: | ---: |
| [New Hampshire](results/new-hampshire/new-hampshire-routes.txt) | 2,997 | 110 | 1,933 | 1 |
| [Concord–Lake Sunapee Rail Trail](results/new-hampshire/new-hampshire-7300836-routes.txt) | 2,984 | 1 | 461 | 0 |
| [Utah](results/utah/utah-routes.txt) | 3,000 | 46 | 1,913 | 0 |
| [Bonneville Shoreline Trail](results/utah/utah-10657432-routes.txt) | 3,000 | 40 | 1,831 | 0 |
| [Germany](results/germany/germany-routes.txt) | 3,000 | 189 | 1,997 | 0 |

The one higher cost in New Hampshire was on an unchanged path. The [earlier check of the same trip](../results/dearer.txt) found a five-point difference between the base service’s route cost and its cost for retracing that path. The [Bonneville map](../results/trails/bonneville-route.png) shows one of the 40 changed paths.

| Trail | Network | Ways found for bicycles | In network before | In network after |
| --- | --- | ---: | ---: | ---: |
| [Concord–Lake Sunapee](results/new-hampshire/7300836.txt) | Regional | [21 of 21](results/new-hampshire/7300836.csv) | 0 | 21 |
| [Camp Trail](results/new-hampshire/13124677.txt) | Mountain biking | [10 of 10](results/new-hampshire/13124677.csv) | 0 | 10 |
| [Bonneville Shoreline](results/utah/10657432.txt) | Regional | [546 of 561](results/utah/10657432.csv) | 6 | 546 |
| [Whiptail](results/utah/9721663.txt) | Local | [26 of 27](results/utah/9721663.csv) | 0 | 26 |
| [Ochsenweg, Exkurs Ochsenschleichweg](results/germany/1661796.txt) | Local | [82 of 82](results/germany/1661796.csv) | 29 | 82 |

## Large request test

We put 12,000 distinct bicycle requests in one file and ran it through [Valhalla’s test runner](https://github.com/joelamos/valhalla/blob/e6436e9a89724592ededeb524ef0d7f119935a62/run_route_scripts/run_with_server.py) with 20 concurrent clients. The [combined state tiles](results/workload/tiles.txt) covered 5,028,598 edges. Both versions routed [11,981 requests](results/workload/routes.txt) and returned error 442 for the other 19. The [response records](results/workload/responses.csv) show 6,138 lower costs and one higher cost. All 197 changed paths and their costs [matched the separate checks](results/matches.txt).

We timed [four alternating rounds per version](results/workload/times.csv) with turn-by-turn directions. Each version was faster in two rounds. The small difference between medians is within the variation across rounds.

| Metric | Before, median (range) | After, median (range) |
| --- | ---: | ---: |
| Full batch (s) | 15.04 (14.19–15.82) | 14.92 (13.91–16.10) |
| Median HTTP response (ms) | 21.61 (20.77–22.26) | 21.16 (20.37–22.75) |
| 95th percentile HTTP response (ms) | 50.87 (46.09–57.31) | 49.61 (46.20–53.31) |

[How we ran the workload](METHOD.md#one-file-of-12000-requests) explains the difference between these concurrent timings and the single-request measurements below.

## Performance

For the two states, median time for the relation stage was the same to the nearest millisecond in New Hampshire and 1 ms higher in Utah. Full builds varied more. New Hampshire’s median build took 0.70 s longer with the patch and Utah’s took 0.12 s longer. Median request times were higher in both states. In Utah, the patched tiles were faster in five of eight pairs. In New Hampshire, they were slower in seven of eight.

We alternated which version ran first in each pair. The middle columns show the median and range for each version. The last column shows the median and range of the percentage differences within pairs. A positive number means the patched version took more time or used more memory. The median of the differences can have a different sign from the difference between the two medians.

| State | Measurement | Before | After | Paired change |
| --- | --- | ---: | ---: | ---: |
| New Hampshire | [Relation stage (s)](results/new-hampshire/relations.csv) | 0.172 (0.139–0.186) | 0.172 (0.138–0.194) | -0.3% (-25.1% to +30.0%) |
| New Hampshire | [Relation peak memory (MiB)](results/new-hampshire/relations.csv) | 23.0 (15.7–27.0) | 22.9 (16.5–26.1) | +1.6% (-25.9% to +45.3%) |
| New Hampshire | [Full build (s)](results/new-hampshire/full.csv) | 9.79 (9.14–11.85) | 10.49 (9.75–10.91) | +6.6% (-7.9% to +16.4%) |
| New Hampshire | [Full build peak memory (MiB)](results/new-hampshire/full.csv) | 641.0 (603.3–665.8) | 672.2 (631.4–701.4) | +7.3% (-2.3% to +11.9%) |
| New Hampshire | [Bicycle request (ms)](results/new-hampshire/route-times.csv) | 0.806 (0.790–0.868) | 0.821 (0.795–0.893) | +1.2% (-0.6% to +3.3%) |
| Utah | [Relation stage (s)](results/utah/relations.csv) | 0.395 (0.362–0.402) | 0.396 (0.380–0.419) | +0.6% (-3.8% to +5.8%) |
| Utah | [Relation peak memory (MiB)](results/utah/relations.csv) | 30.6 (28.4–34.3) | 31.4 (28.6–34.5) | +2.2% (-13.8% to +15.7%) |
| Utah | [Full build (s)](results/utah/full.csv) | 21.64 (21.28–22.07) | 21.76 (21.22–22.39) | +0.4% (-2.4% to +3.4%) |
| Utah | [Full build peak memory (MiB)](results/utah/full.csv) | 1437.3 (1329.5–1491.5) | 1419.2 (1362.9–1527.1) | +0.9% (-5.6% to +7.5%) |
| Utah | [Bicycle request (ms)](results/utah/route-times.csv) | 4.861 (4.781–5.476) | 5.042 (4.657–5.349) | -1.6% (-5.5% to +8.1%) |
| Germany | [Relation stage (s)](results/germany/relations.csv) | 13.808 (12.699–36.222) | 14.393 (13.042–27.067) | +2.5% (-25.3% to +16.3%) |
| Germany | [Relation peak memory (MiB)](results/germany/relations.csv) | 507.7 (495.0–552.3) | 506.6 (498.9–558.1) | -0.6% (-7.0% to +10.0%) |
| Germany | [Bicycle request (ms)](results/germany/route-times.csv) | 3.943 (3.793–4.315) | 3.941 (3.835–4.259) | -0.4% (-2.6% to +4.4%) |

Each state had 20 pairs of runs for the relation stage, six for the full build and eight for routing. Each routing round timed 500 requests per service. Peak memory is sampled anonymous resident memory. The [summary](results/summary.txt) also shows CPU time and tile size. [Recompute the measurements](summary.py) with `python3 mac/summary.py mac/results` from the evidence checkout.

Germany also had 20 pairs for the relation stage and eight for routing. Its relation measurements varied widely. The [one complete four-thread build pair](results/germany/full.csv) took 2,801 s before and 1,378 s after, with peak anonymous memory of 6.49 and 5.44 GiB. One pair cannot establish a speedup. We stopped the next build to focus on Valhalla’s large request test and excluded that incomplete run.
