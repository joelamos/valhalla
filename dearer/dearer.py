"""For every request that costs more on service b than on a, show both paths edge by edge.

usage: dearer.py requests.json url_a url_b
"""
import concurrent.futures as cf, json, sys, urllib.error, urllib.request

reqs, urls = json.load(open(sys.argv[1])), sys.argv[2:4]
def post(url, action, body):
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request(url + action, json.dumps(body).encode()), timeout=60))
    except urllib.error.HTTPError as e:
        return json.load(e)
def route(url, locs, **more):
    t = post(url, "/route", {"locations": locs, "costing": "bicycle", "directions_type": "none", **more}).get("trip")
    return t and {"shape": t["legs"][0]["shape"], **{k: t["summary"][k] for k in ("cost", "time", "length")}}
def edges(url, shape):
    r = post(url, "/trace_attributes", {"encoded_polyline": shape, "costing": "bicycle", "shape_match": "edge_walk",
             "filters": {"action": "include", "attributes": ["edge.id", "edge.way_id", "edge.length", "edge.use", "edge.bicycle_network",
             "node.elapsed_cost", "node.elapsed_time", "node.transition_time"]}})
    return [(e["id"], e["way_id"], e["length"], e.get("use"), e.get("bicycle_network"), e.get("end_node", {}).get("elapsed_cost"),
             e.get("end_node", {}).get("transition_time")) for e in r["edges"]] if "edges" in r else r
def walk(url, shape):
    r = post(url, "/trace_route", {"encoded_polyline": shape, "costing": "bicycle", "shape_match": "edge_walk", "directions_type": "none"})
    return r["trip"]["summary"]["cost"] if "trip" in r else r
with cf.ThreadPoolExecutor(4) as ex:
    pairs = list(ex.map(lambda r: [route(u, r) for u in urls], reqs))
for locs, (a, b) in zip(reqs, pairs):
    if not a or not b or b["cost"] <= a["cost"] + 1e-3:
        continue
    print("request", json.dumps(locs), "same shape" if a["shape"] == b["shape"] else "different shape")
    for name, url, r in zip("ab", urls, (a, b)):
        print(name, {k: r[k] for k in ("cost", "time", "length")}, "again:", route(url, locs)["cost"],
              "reversed:", (route(url, locs[::-1]) or {}).get("cost"))
        for other, s in (("a", a), ("b", b)):
            print(f"   path of {other} walked on {name}: cost", walk(url, s["shape"]))
        for e in edges(url, r["shape"]):
            print("     ", e)
