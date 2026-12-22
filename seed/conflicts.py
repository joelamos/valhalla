"""List ways and nodes for which upstream's result depends on the order in which their tags are read.

usage: conflicts.py candidates.osm.pbf <result of compare_tiles>

Two tags set the same field in pbfgraphparser.cc and the one that is read last wins:
- turn:lanes and turn:lanes:forward (the turn lanes in the direction of the way)
- gate and bollard, which graph.lua both sets for a gate with bollard=removable (the type of the node)
- stop and give_way (whether only the minor road has to stop)
For every tile named in the result, print the ones inside it.
"""
import collections, re, sys
import osmium
GATES = {"gate", "yes", "lift_gate", "swing_gate", "sliding_beam"}  # graph.lua, nodes_proc
SIZE = {0: 4, 1: 1, 2: 0.25}
def tile(level, lon, lat):
    s = SIZE[level]
    return level, int((lat + 90) // s) * int(360 / s) + int((lon + 180) // s)

conflicts = []  # kind, id, tags, points
for o in osmium.FileProcessor(sys.argv[1]).with_locations():
    if not (o.is_node() or o.is_way()):
        continue
    t = {x.k: x.v for x in o.tags}
    if o.is_way():
        a, b = t.get("turn:lanes"), t.get("turn:lanes:forward")
        if t.get("highway") and a and b and a != b:
            conflicts.append(("turn lanes", f"way {o.id}", f"highway={t['highway']} turn:lanes={a} turn:lanes:forward={b}",
                              [(n.lon, n.lat) for n in (o.nodes[0], o.nodes[-1]) if n.location.valid()]))
    else:
        here = [(o.location.lon, o.location.lat)]
        if t.get("barrier") in GATES and t.get("bollard") == "removable":
            conflicts.append(("node type", f"node {o.id}", f"barrier={t['barrier']} bollard=removable", here))
        if t.get("highway") in ("stop", "give_way") and "stop" in t and "give_way" in t and (t["stop"] == "minor") != (t["give_way"] == "minor"):
            conflicts.append(("minor", f"node {o.id}", f"highway={t['highway']} stop={t['stop']} give_way={t['give_way']}", here))

for kind, n in collections.Counter(c[0] for c in conflicts).items():
    print(f"{kind}: {n} conflicts in the extract")
print("level 2 tiles with a conflict:", len({tile(2, *p) for c in conflicts for p in c[3]}))
missing = 0
for name in re.findall(r'differ in "(.*)\.gph"', open(sys.argv[2]).read()):
    level, *rest = name.split("/")
    want = int(level), int("".join(rest))
    found = [c for c in conflicts if any(tile(want[0], *p) == want for p in c[3])]
    missing += not found
    print(f"\n{name}: {len(found)}")
    for kind, who, tags, _ in found:
        print(f"  {kind}: {who} {tags}")
print("\ntiles without a conflict:", missing)
