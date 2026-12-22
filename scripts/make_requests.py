"""Make bicycle route requests around the trails whose bike network changes.

usage: make_requests.py trails.osm.pbf out.json count max_km

trails.osm.pbf holds the changed ways and their nodes. Each request starts and ends within 2.5 km of a
point on a changed way, 0.5 to max_km apart. The random seed is fixed.
"""
import json, math, random, sys
import osmium

pbf, out, count, max_m = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]) * 1000
points = [(n.lon, n.lat) for o in osmium.FileProcessor(pbf).with_locations() if o.is_way()
          for n in o.nodes if n.location.valid()]
random.seed(4114)
def near(p, r=2500):
    r, a = r * math.sqrt(random.random()), random.random() * 2 * math.pi
    return {"lat": round(p[1] + r * math.sin(a) / 111320, 6),
            "lon": round(p[0] + r * math.cos(a) / (111320 * math.cos(math.radians(p[1]))), 6)}
def dist(a, b):
    return 111320 * math.hypot(a["lat"] - b["lat"], (a["lon"] - b["lon"]) * math.cos(math.radians(a["lat"])))
reqs = []
while len(reqs) < count:
    # the second point is up to max_km from the first, then the nearest of a few trail points
    a = near(random.choice(points))
    goal = near((a["lon"], a["lat"]), max_m)
    b = near(min(random.sample(points, min(400, len(points))), key=lambda p: dist({"lon": p[0], "lat": p[1]}, goal)))
    if 500 < dist(a, b) < max_m:
        reqs.append([a, b])
json.dump(reqs, open(out, "w"))
print(len(points), "points on changed ways,", len(reqs), "requests")
