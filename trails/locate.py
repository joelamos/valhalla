"""Ask /locate of two services for the bike network of every way of a relation.

usage: locate.py extract.osm.pbf relation_id url_a url_b
"""
import collections, json, sys, urllib.request
import osmium

pbf, rel_id, urls = sys.argv[1], int(sys.argv[2]), sys.argv[3:5]
for r in osmium.FileProcessor(pbf, osmium.osm.RELATION).with_filter(osmium.filter.IdFilter([rel_id])):
    tags = {k: r.tags.get(k) for k in ("name", "type", "route", "network")}
    ways = {m.ref for m in r.members if m.type == "w"}
print(f"relation {rel_id} {json.dumps(tags)}, {len(ways)} different member ways")
points = {}
for w in osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.IdFilter(ways)):
    if w.is_way() and len(w.nodes) > 1:
        i = (len(w.nodes) - 1) // 2
        a, b = w.nodes[i].location, w.nodes[i + 1].location
        points[w.id] = {"lat": (a.lat + b.lat) / 2, "lon": (a.lon + b.lon) / 2}

def locate(url, way):
    """the edges of this way at its middle, as (flag of the edge, networks of the edge info)"""
    body = json.dumps({"locations": [points[way]], "costing": "bicycle", "verbose": True}).encode()
    answer = json.load(urllib.request.urlopen(urllib.request.Request(url + "/locate", body), timeout=60))
    return [(e["edge"]["bike_network"], e["edge_info"]["bike_network"]) for e in answer[0]["edges"] or []
            if e["edge_info"]["way_id"] == way]

counts, example = [collections.Counter(), collections.Counter()], None
for way in sorted(points):
    found = [locate(url, way) for url in urls]
    for c, edges in zip(counts, found):
        if edges:
            c["ways found"] += 1
            c["all edges flagged"] += all(flag for flag, _ in edges)
            c["regional"] += all(nets["regional"] for _, nets in edges)
    if example is None and all(found) and found[0][0] != found[1][0]:
        example = way, found
for side, c in zip(("upstream", "patched"), counts):
    print(f"{side}: {c['ways found']} ways found for bicycles, {c['all edges flagged']} in a bike network, "
          f"{c['regional']} in a regional one")
if example:
    for side, edges in zip(("upstream", "patched"), example[1]):
        print(f'way {example[0]}, {side}: edge.bike_network {json.dumps(edges[0][0])}, '
              f'edge_info.bike_network {json.dumps(edges[0][1])}')
