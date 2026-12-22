"""Replace every cycling or mtb route relation that has a list by the separate relations it stands for.

usage: split_relations.py in.osm.pbf new.osm.pbf ids.txt

new.osm.pbf gets the separate relations, ids.txt the ids of the relations they replace. One relation
per mode and per network of that mode. A mode without a network of its own keeps the first listed one,
and a value without any network, like ";", stays as it is.
"""
import sys
import osmium

CYCLING, WALKING = {"ncn", "rcn", "lcn", "mtb"}, {"iwn", "nwn", "rwn", "lwn"}
OWN = {"bicycle": CYCLING, "mtb": CYCLING, "foot": WALKING, "hiking": WALKING, "walking": WALKING}

def tokens(value):
    return list(dict.fromkeys(t.strip() for t in (value or "").split(";") if t.strip()))

def listed(tags):
    return (tags.get("type") == "route" and ";" in tags.get("route", "") + tags.get("network", "")
            and bool({"bicycle", "mtb"} & set(tokens(tags.get("route")))))

if __name__ == "__main__":
    src, new, ids = sys.argv[1:]
    found, last = [], 0
    for o in osmium.FileProcessor(src, osmium.osm.RELATION):
        last = o.id
        tags = {t.k: t.v for t in o.tags}
        if listed(tags):
            found.append((o.id, tags, [(m.type, m.ref, m.role) for m in o.members]))
    n = 0
    with osmium.SimpleWriter(new, overwrite=True) as out:
        for _, tags, members in found:
            nets = tokens(tags.get("network")) or [tags.get("network")]
            for mode in tokens(tags["route"]):
                for net in [x for x in nets if x in OWN.get(mode, ())] or nets[:1]:
                    t = {k: v for k, v in tags.items() if k != "network"} | {"route": mode}
                    if net:
                        t["network"] = net
                    n += 1
                    out.add_relation(osmium.osm.mutable.Relation(id=last + n, version=1, members=members, tags=t))
    open(ids, "w").write("".join(f"r{i}\n" for i, _, _ in found))
    print(f"{len(found)} relations replaced by {n}, new ids from {last + 1}")
