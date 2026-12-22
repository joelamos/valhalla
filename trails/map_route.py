"""Draw one request of a *-moved.json file: upstream's route, the patched route and the trail.

usage: map_route.py extract.osm.pbf moved.json index relation_id title out.png
"""
import json, math, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import osmium
from matplotlib.collections import LineCollection

pbf, moved, index, rel_id, title, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), *sys.argv[5:7]
case = json.load(open(moved))[index]
TEXT, MUTED, TRAIL, BEFORE, AFTER = "#191919", "#666666", "#00b894", "#f47230", "#257de0"

def decode(shape):
    """polyline with 6 digits to (lon, lat)"""
    pts, vals, cur, shift = [], [], 0, 0
    for c in shape:
        c = ord(c) - 63
        cur |= (c & 31) << shift
        shift += 5
        if c < 32:
            vals.append(~(cur >> 1) if cur & 1 else cur >> 1)
            cur = shift = 0
    lat = lon = 0
    for dlat, dlon in zip(vals[::2], vals[1::2]):
        lat, lon = lat + dlat, lon + dlon
        pts.append((lon / 1e6, lat / 1e6))
    return pts

a, b = decode(case["a"]["shape"]), decode(case["b"]["shape"])
xs, ys = zip(*a, *b)
k = math.cos(math.radians(sum(ys) / len(ys)))
pad = 0.12 * max((max(xs) - min(xs)) * k, max(ys) - min(ys))
x0, x1, y0, y1 = min(xs) - pad / k, max(xs) + pad / k, min(ys) - pad, max(ys) + pad
extra = max(0, (y1 - y0) / 1.2 / k - (x1 - x0)) / 2  # not taller than 1.2 times the width
x0, x1 = x0 - extra, x1 + extra

trail_ways = {m.ref for r in osmium.FileProcessor(pbf, osmium.osm.RELATION) if r.id == rel_id
              for m in r.members if m.type == "w"}
mx, my = (x1 - x0) * 0.3, (y1 - y0) * 0.3
nodes = {n.id: (n.location.lon, n.location.lat) for n in osmium.FileProcessor(pbf, osmium.osm.NODE)
         if x0 - mx < n.location.lon < x1 + mx and y0 - my < n.location.lat < y1 + my}
major = {"motorway", "trunk", "primary", "secondary", "tertiary"}
roads, small, trail = [], [], []
for w in osmium.FileProcessor(pbf, osmium.osm.WAY).with_filter(osmium.filter.KeyFilter("highway")):
    line = [nodes[n.ref] for n in w.nodes if n.ref in nodes]
    if len(line) < 2:
        continue
    if w.id in trail_ways:
        trail.append(line)
    (roads if w.tags["highway"] in major else small).append(line)

ratio = (y1 - y0) / ((x1 - x0) * k)
fig, ax = plt.subplots(figsize=(8, min(max(8 * ratio, 4.5), 10) + 1.1), dpi=160)
for lines, color, width, z in ((small, "#dddddd", 0.7, 1), (roads, "#c4c4c4", 1.8, 2), (trail, TRAIL, 9, 3)):
    ax.add_collection(LineCollection(lines, colors=color, linewidths=width, zorder=z, capstyle="round",
                                     alpha=0.45 if color == TRAIL else 1))
# where both use the same road, the thin line lies on the wide one
ax.plot(*zip(*b), color=AFTER, lw=4.5, zorder=4, solid_capstyle="round")
ax.plot(*zip(*a), color=BEFORE, lw=2, zorder=5, solid_capstyle="round")
for (x, y), name in ((b[0], "Start"), (b[-1], "End")):
    ax.plot(x, y, "o", ms=9, mfc=TEXT, mec="white", mew=2, zorder=6)
    ax.annotate(name, (x, y), xytext=(9, 7), textcoords="offset points", color=TEXT, fontsize=11, weight="bold",
                zorder=7, bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "none", "alpha": 0.85})
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(1 / k)
ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_color("#dddddd")
def label(name, r):
    return f"{name}: {r['length']:.2f} km, {r['time'] / 60:.0f} min, cost {r['cost']:.0f}"
ax.legend(handles=[plt.Line2D([], [], color=BEFORE, lw=2, label=label("Upstream", case["a"])),
                   plt.Line2D([], [], color=AFTER, lw=4.5, label=label("With the patch", case["b"])),
                   plt.Line2D([], [], color=TRAIL, lw=9, alpha=0.45, label=f"Relation {rel_id}")],
          loc="upper left", bbox_to_anchor=(0, 0), ncols=1, frameon=False, fontsize=10, labelcolor=TEXT)
ax.set_title(title, loc="left", color=TEXT, fontsize=13, weight="bold")
bar = next(m for m in (5000, 2000, 1000, 500, 200, 100) if m < 0.35 * (x1 - x0) * k * 111320)
bx = x1 - 0.03 * (x1 - x0); by = y0 + 0.03 * (y1 - y0)
ax.plot([bx - bar / 111320 / k, bx], [by, by], color=TEXT, lw=2, zorder=8)
ax.text(bx - bar / 111320 / k / 2, by + 0.012 * (y1 - y0), f"{bar} m", ha="center", color=TEXT, fontsize=9, zorder=8)
ax.text(0.01, 0.01, "© OpenStreetMap contributors, ODbL", transform=ax.transAxes, color=MUTED, fontsize=8, zorder=8,
        bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "none", "alpha": 0.85})
fig.savefig(out, bbox_inches="tight", facecolor="white")
print(out, case["a"]["cost"], case["b"]["cost"], len(trail), "trail ways on the map")
