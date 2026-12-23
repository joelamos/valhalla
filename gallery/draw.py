"""Draw the trips in maps.json: the path before, the path after and the trail.

usage: draw.py maps.json section_dir out_dir

section_dir comes from sections.py. The paths, costs, times and lengths are the saved ones in mac/results.
A map with "draw": false is an older image that stays as it is.
"""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TEXT, MUTED, TRAIL, BEFORE, AFTER = "#191919", "#666666", "#00b894", "#f47230", "#257de0"
MAJOR = {"motorway", "trunk", "primary", "secondary", "tertiary"}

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

def load(m):
    """the saved trip and its two paths"""
    with open(os.path.join(ROOT, m["trips"])) as f:
        case = json.load(f)[m["index"]]
    return case, decode(case["a"]["shape"]), decode(case["b"]["shape"])

def frame(a, b, margin=0):
    """west, east, south and north edge of the map, and the width of a degree of longitude compared to latitude"""
    xs, ys = zip(*a, *b)
    k = math.cos(math.radians(sum(ys) / len(ys)))
    pad = 0.12 * max((max(xs) - min(xs)) * k, max(ys) - min(ys))
    x0, x1, y0, y1 = min(xs) - pad / k, max(xs) + pad / k, min(ys) - pad, max(ys) + pad
    extra = max(0, (y1 - y0) / 1.2 / k - (x1 - x0)) / 2  # not taller than 1.2 times the width
    x0, x1 = x0 - extra, x1 + extra
    mx, my = (x1 - x0) * margin, (y1 - y0) * margin
    return x0 - mx, x1 + mx, y0 - my, y1 + my, k

def draw(job):
    m, sections, out = job
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import osmium
    from matplotlib.collections import LineCollection
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path

    case, a, b = load(m)
    x0, x1, y0, y1, k = frame(a, b)
    west, east, south, north, _ = frame(a, b, margin=0.3)
    pbf = os.path.join(sections, m["extract"] + ".osm.pbf")
    names, trail_ways = {}, set()
    for r in osmium.FileProcessor(pbf, osmium.osm.RELATION):
        if r.id in m["relations"]:
            names[r.id] = r.tags["name"]
            trail_ways |= {x.ref for x in r.members if x.type == "w"}
    nodes = {n.id: (n.lon, n.lat) for n in osmium.FileProcessor(pbf, osmium.osm.NODE)
             if west < n.lon < east and south < n.lat < north}
    roads, small, trail = [], [], []
    for w in osmium.FileProcessor(pbf, osmium.osm.WAY):
        line = [nodes[n.ref] for n in w.nodes if n.ref in nodes]
        if len(line) < 2:
            continue
        if w.id in trail_ways:
            trail.append(line)
        (roads if w.tags["highway"] in MAJOR else small).append(line)

    ratio = (y1 - y0) / ((x1 - x0) * k)
    fig, ax = plt.subplots(figsize=(8, min(max(8 * ratio, 4.5), 10) + 1.1), dpi=160)
    for lines, color, width, z in ((small, "#dddddd", 0.7, 1), (roads, "#c4c4c4", 1.8, 2)):
        ax.add_collection(LineCollection(lines, colors=color, linewidths=width, zorder=z, capstyle="round"))
    # one path for the whole trail, so that it has the same shade where two ways meet
    ax.add_patch(PathPatch(Path.make_compound_path(*map(Path, trail)), fc="none", ec=TRAIL, lw=9, alpha=0.45, zorder=3,
                           capstyle="round", joinstyle="round"))
    # where both use the same road, the thin line lies on the wide one
    ax.plot(*zip(*b), color=AFTER, lw=4.5, zorder=4, solid_capstyle="round")
    ax.plot(*zip(*a), color=BEFORE, lw=2, zorder=5, solid_capstyle="round")
    for (x, y), name in ((b[0], "Start"), (b[-1], "End")):
        dx, dy = m.get(name.lower(), (9, 7))  # where the label goes, in points from the marker
        ax.plot(x, y, "o", ms=9, mfc=TEXT, mec="white", mew=2, zorder=6)
        ax.annotate(name, (x, y), xytext=(dx, dy), textcoords="offset points", color=TEXT, fontsize=11, weight="bold",
                    ha="left" if dx > 0 else "right", zorder=7, bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "none", "alpha": 0.85})
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect(1 / k)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#dddddd")

    def label(name, r):
        return f"{name}: {r['length']:.2f} km, {r['time'] / 60:.0f} min, cost {r['cost']:.0f}"
    handles = [plt.Line2D([], [], color=BEFORE, lw=2, label=label("Before", case["a"])),
               plt.Line2D([], [], color=AFTER, lw=4.5, label=label("After", case["b"]))]
    handles += [plt.Line2D([], [], color=TRAIL, lw=9, alpha=0.45, label=f"{names[r]} (relation {r})")
                for r in m["relations"]]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0, 0), ncols=1, frameon=False, fontsize=10,
              labelcolor=TEXT)
    ax.set_title(m["title"], loc="left", color=TEXT, fontsize=13, weight="bold")
    bar = next(n for n in (5000, 2000, 1000, 500, 200, 100) if n < 0.35 * (x1 - x0) * k * 111320)
    bx, by, bw = x1 - 0.03 * (x1 - x0), y0 + 0.03 * (y1 - y0), bar / 111320 / k
    ax.plot([bx - bw, bx], [by, by], color=TEXT, lw=2, zorder=8)
    ax.annotate(f"{bar} m", (bx - bw / 2, by), xytext=(0, 4), textcoords="offset points", ha="center", color=TEXT,
                fontsize=9, zorder=8, bbox={"boxstyle": "round,pad=0.1", "fc": "white", "ec": "none", "alpha": 0.7})
    ax.text(0.01, 0.01, "© OpenStreetMap contributors, ODbL", transform=ax.transAxes, color=MUTED, fontsize=8, zorder=8,
            bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "none", "alpha": 0.85})
    fig.savefig(os.path.join(out, m["image"]), bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return m["image"]

if __name__ == "__main__":
    maps, sections, out = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(max(1, os.cpu_count() - 2)) as pool:
        for image in pool.map(draw, [(m, sections, out) for m in maps if m.get("draw", True)]):
            print(image, flush=True)
