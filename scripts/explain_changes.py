"""Check every changed way against the relations in the extract.

usage: explain_changes.py extract.osm.pbf changed.csv

The expected bike network is worked out here from the tags alone, without Valhalla's code.
"""
import collections, csv, sys
import osmium
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from split_relations import listed, tokens

BIT = {"ncn": 1, "rcn": 2, "lcn": 4, "mtb": 8}
def single(route, network):
    """what upstream gives a relation with single values"""
    if not network:
        return 0
    return 8 if route == "mtb" else BIT.get(network, 0) if route == "bicycle" else 0

before, extra = collections.Counter(), collections.defaultdict(int)
old = collections.defaultdict(int)
relations, tag_pairs, by_other_type = [], collections.Counter(), set()
for o in osmium.FileProcessor(sys.argv[1], osmium.osm.RELATION):
    t = {x.k: x.v for x in o.tags}
    if t.get("type") != "route" or not {"bicycle", "mtb"} & set(tokens(t.get("route"))):
        continue
    if listed(t):
        mask = 0
        for m in tokens(t["route"]):
            for n in tokens(t.get("network")) or [t.get("network")]:
                mask |= single(m, n)
        tag_pairs[(t["route"], t.get("network"))] += 1
        if mask:
            relations.append((o.id, t.get("name"), t["route"], t["network"], mask, len(o.members)))
        for m in o.members:
            extra[m.ref] |= mask
            if m.type != "w":
                by_other_type.add(m.ref)
            if ";" not in t["route"]:
                old[m.ref] |= single(t["route"], t.get("network"))  # mtb with any network
    else:
        mask = single(t["route"], t.get("network"))
        for m in o.members:
            old[m.ref] |= mask
rows = list(csv.DictReader(open(sys.argv[2])))
# Shortcuts have way id 0. They copy the flag of the first edge they replace, and both directions share
# the mask of the direction that was built first, so they can only be checked for losses here.
shortcuts = [r for r in rows if r["way_id"] == "0"]
rows = [r for r in rows if r["way_id"] != "0"]
ways, bad = set(), []
for r in rows:
    w, a, b = int(r["way_id"]), int(r["mask_a"]), int(r["mask_b"])
    ways.add(w)
    # a way can also have a network from its own tags, that part is in mask_a
    if b != a | extra[w] or old[w] & ~a or (b and r["flag_b"] != "1"):
        bad.append(r)
gain = {w for w, m in extra.items() if m}
print("route and network values of the relations with a list:")
for (r, n), c in tag_pairs.most_common():
    print(f"  {c:5} route={r} network={n}")
print(f"relations with a list that give a bike network: {len(relations)} of {sum(tag_pairs.values())}")
print(f"changed shortcut edges: {len(shortcuts)}, "
      f"{sum(bool(int(r['mask_a']) & ~int(r['mask_b'])) or r['flag_a'] > r['flag_b'] for r in shortcuts)} of them lost a network")
print(f"changed ways: {len(ways)}, not in such a relation: {len([w for w in ways if w not in gain])}")
print(f"changed edges with another result than the tags call for: {len(bad)}")
rest = {w for w in gain - ways if w not in by_other_type}
print(f"member ways without a change: {len(rest)}, {sum(1 for w in rest if extra[w] & ~old[w] == 0)} of them already "
      "had these networks from single-value relations")
print(f"changed ways that share an id with a node or relation member: {len(ways & by_other_type)}")
if "-v" in sys.argv:
    for r in relations:
        print("  ", r)
sys.exit(bool(bad))
