"""List the ways in relations with lists whose bike network did not change, with the reason if the tags
give one.

usage: unchanged.py extract.osm.pbf changed.csv
"""
import collections, csv, sys
import osmium
sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/scripts")
from split_relations import listed, tokens

BIT = {"ncn": 1, "rcn": 2, "lcn": 4, "mtb": 8}
def single(route, network):
    return 0 if not network else 8 if route == "mtb" else BIT.get(network, 0) if route == "bicycle" else 0

changed = {int(r["way_id"]) for r in csv.DictReader(open(sys.argv[2]))}
gain, old = collections.Counter(), collections.Counter()
for o in osmium.FileProcessor(sys.argv[1], osmium.osm.RELATION):
    t = {x.k: x.v for x in o.tags}
    if t.get("type") != "route" or not {"bicycle", "mtb"} & set(tokens(t.get("route"))):
        continue
    for m in (m for m in o.members if m.type == "w"):
        for r in tokens(t["route"]) if listed(t) else [t["route"]]:
            for n in tokens(t.get("network")) if listed(t) else [t.get("network")]:
                (gain if listed(t) else old)[m.ref] |= single(r, n)
left = {w for w, mask in gain.items() if mask} - changed
reasons = collections.Counter()
for w in osmium.FileProcessor(sys.argv[1], osmium.osm.WAY).with_filter(osmium.filter.IdFilter(left)):
    if not w.is_way():
        continue
    t = {x.k: x.v for x in w.tags}
    own = sum(b for k, b in (("ncn", 1), ("rcn", 2), ("lcn", 4)) if t.get(k) == "yes" or k + "_ref" in t)
    if not gain[w.id] & ~old[w.id]:
        reason = "already in this network by a relation with single values"
    elif not gain[w.id] & ~(old[w.id] | own):
        reason = "already in this network by its own lcn, rcn or ncn tags"
    elif "highway" not in t:
        reason = "no highway"
    elif t.get("access") in ("no", "private", "discouraged"):
        reason = f"access={t['access']}"
    else:
        reason = "other"
        print(w.id, "needs", gain[w.id], "has", old[w.id] | own, t)
    reasons[reason] += 1
reasons["not in the extract"] = len(left) - sum(reasons.values())
print(len(left), "member ways without a change")
for r, n in reasons.most_common():
    print(f"  {n:4} {r}")
