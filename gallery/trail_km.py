"""How far each path in maps.json runs on ways that get a bike network from a relation with a list.

usage: trail_km.py maps.json section_dir > trail-km.csv

Lists every such relation that one of the two paths follows for more than 100 m. draw.py has to show all of them.
"""
import csv, json, math, os, sys
import osmium
from shapely import LineString, unary_union
from draw import ROOT, load

out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["image", "relation", "name", "route", "network", "km_before", "km_after"])
for m in json.load(open(sys.argv[1])):
    _, a, b = load(m)
    k = math.cos(math.radians(a[0][1]))
    def line(points):  # in km
        return LineString([(x * 111.195 * k, y * 111.195) for x, y in points])
    a, b = line(a), line(b)
    with open(os.path.join(ROOT, "mac/results", m["extract"], "changes.csv")) as f:
        changed = {int(r["way_id"]) for r in csv.DictReader(f)}
    pbf = os.path.join(sys.argv[2], m["extract"] + ".osm.pbf")
    ways = {w.id: line([(n.lon, n.lat) for n in w.nodes if n.location.valid()])
            for w in osmium.FileProcessor(pbf, osmium.osm.NODE | osmium.osm.WAY).with_locations()
            if w.is_way() and w.id in changed and sum(n.location.valid() for n in w.nodes) > 1}
    for r in osmium.FileProcessor(pbf, osmium.osm.RELATION):
        mine = [ways[x.ref] for x in r.members if x.type == "w" and x.ref in ways]
        if not mine or "network" not in r.tags:  # without a network the ways gain nothing from it
            continue
        near = unary_union(mine).buffer(0.002)
        before, after = a.intersection(near).length, b.intersection(near).length
        if max(before, after) > 0.1:
            out.writerow([m["image"], r.id, r.tags["name"], r.tags["route"], r.tags["network"],
                          f"{before:.1f}", f"{after:.1f}"])
            assert r.id in m["relations"], f"{m['image']} has to show {r.tags['name']} ({r.id})"
