"""Time the same bicycle routes on two services, one request at a time.

usage: time_routes.py requests.json url_a url_b rounds out.csv [count]
Every round sends all requests to one service and then to the other, and swaps who goes first.
"""
import http.client, json, statistics, sys, time

reqs = json.load(open(sys.argv[1]))
urls, rounds, out = sys.argv[2:4], int(sys.argv[4]), sys.argv[5]
reqs = reqs[: int(sys.argv[6])] if len(sys.argv) > 6 else reqs
bodies = [json.dumps({"locations": r, "costing": "bicycle", "directions_type": "none"}) for r in reqs]
def run(url):
    c = http.client.HTTPConnection(url.split("//")[1])
    t = time.perf_counter()
    for b in bodies:
        c.request("POST", "/route", b)
        c.getresponse().read()
    return (time.perf_counter() - t) / len(bodies) * 1000
for u in urls:
    run(u)  # warm the tile caches
rows = []
for r in range(rounds):
    for u in (urls if r % 2 == 0 else urls[::-1]):
        rows.append((r + 1, "base" if u == urls[0] else "patched", run(u)))
with open(out, "w") as f:
    f.write("round,side,ms_per_route\n" + "".join(f"{r},{s},{m:.4f}\n" for r, s, m in rows))
for s in ("base", "patched"):
    v = sorted(m for _, x, m in rows if x == s)
    print(f"{s}: median {statistics.median(v):.3f} ms per route, range {v[0]:.3f} to {v[-1]:.3f}")
