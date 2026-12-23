"""Compare the /locate results for the trails in maps.json with the comparison of all tiles.

usage: check_locate.py maps.json extract_dir > locate.csv

For every trail: how many different member ways /locate found, how many of these are in the network before and after,
and how many changed ways the tile comparison (mac/results/<extract>/changes.csv) has in the same relation.
A way that only one of the two calls changed is an error, unless /locate did not find the way at all.
"""
import csv, json, os, sys
import osmium
from draw import ROOT

NETWORKS = {"ncn": ("national", 1), "rcn": ("regional", 2), "lcn": ("local", 4)}
MAC = {10657432, 7300836, 1661796}  # these ran on the full extracts, with the binaries of e6436e9

def result(extract, relation):
    path = f"mac/results/{extract}/{relation}.csv" if relation in MAC else f"results/networks/{extract}-{relation}.csv"
    with open(os.path.join(ROOT, path)) as f:
        return path, {int(r["way_id"]): (r["upstream"], r["patched"]) for r in csv.DictReader(f)}

if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["relation", "name", "network", "ways", "found", "before", "after", "changed_ways", "changed_not_found",
                  "results"])
    trails = {}
    for m in json.load(open(sys.argv[1])):
        for r in m["relations"]:
            trails.setdefault(m["extract"], set()).add(r)
    for extract, ids in sorted(trails.items()):
        gained = {}
        with open(os.path.join(ROOT, "mac/results", extract, "changes.csv")) as f:
            for r in csv.DictReader(f):
                way = int(r["way_id"])
                gained[way] = gained.get(way, 0) | int(r["mask_b"]) & ~int(r["mask_a"])
        pbf = os.path.join(sys.argv[2], f"{extract}-261221.osm.pbf")
        for r in osmium.FileProcessor(pbf, osmium.osm.RELATION).with_filter(osmium.filter.IdFilter(ids)):
            members = {m.ref for m in r.members if m.type == "w"}
            if "mtb" in r.tags["route"].split(";"):
                network, bit = "mountain", 8
            else:
                network, bit = next(NETWORKS[n] for n in r.tags["network"].split(";") if n in NETWORKS)
            path, ways = result(extract, r.id)
            assert set(ways) == members, f"{r.id}: the results are for other ways"
            changed = {w for w in members if gained.get(w, 0) & bit}
            found = {w for w, (a, b) in ways.items() if b != ""}
            located = {w for w in found if ways[w] == ("0", "1")}
            assert located == changed & found, f"{r.id}: {sorted(located ^ (changed & found))}"
            out.writerow([r.id, r.tags["name"], network, len(ways), len(found), sum(a == "1" for a, _ in ways.values()),
                          sum(b == "1" for _, b in ways.values()), len(changed), len(changed - found), path])
