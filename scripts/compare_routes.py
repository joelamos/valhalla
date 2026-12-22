"""Send the same bicycle routes to two services and compare the answers.

usage: compare_routes.py requests.json url_a url_b out.json [json costing options]
"""
import concurrent.futures as cf, json, sys, urllib.error, urllib.request

reqs, a, b, out = json.load(open(sys.argv[1])), *sys.argv[2:5]
options = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
def ask(url, locs):
    body = json.dumps({"locations": locs, "costing": "bicycle", "costing_options": {"bicycle": options},
                       "directions_type": "none"}).encode()
    try:
        t = json.load(urllib.request.urlopen(urllib.request.Request(url + "/route", body), timeout=60))["trip"]
        return {"shape": t["legs"][0]["shape"], **{k: t["summary"][k] for k in ("cost", "time", "length")}}
    except urllib.error.HTTPError as e:
        return {"error": json.load(e).get("error_code")}
def both(locs):
    return ask(a, locs), ask(b, locs)
with cf.ThreadPoolExecutor(4) as ex:
    res = list(ex.map(both, reqs))
ok = [(r, x, y) for r, (x, y) in zip(reqs, res) if "error" not in x and "error" not in y]
moved = [t for t in ok if t[1]["shape"] != t[2]["shape"]]
cheaper = [t for t in ok if t[2]["cost"] < t[1]["cost"] - 1e-3]
dearer = [t for t in ok if t[2]["cost"] > t[1]["cost"] + 1e-3]
print(f"{len(reqs)} requests, {len(ok)} routed by both, "
      f"{sum(('error' in x) != ('error' in y) for x, y in res)} routed by only one")
print(f"cost: {len(cheaper)} lower, {len(ok) - len(cheaper) - len(dearer)} same, {len(dearer)} higher")
print(f"different path: {len(moved)}")
if cheaper:
    cut = sorted(100 * (1 - y["cost"] / x["cost"]) for _, x, y in cheaper)
    print(f"cost reduction where lower: median {cut[len(cut)//2]:.2f} %, max {cut[-1]:.2f} %")
json.dump([{"locations": r, "a": x, "b": y} for r, x, y in moved], open(out, "w"))
for r, x, y in dearer:
    print("higher cost:", json.dumps({"locations": r, "a": x, "b": y}))
