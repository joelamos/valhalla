"""Summarize the build times and the peak memory in this folder.

A pair is one build with each side, one after the other on the same machine.
"""
import csv, glob, os, statistics as st
here = os.path.dirname(os.path.abspath(__file__))

def show(name, unit, pairs, digits=0):
    a, b = zip(*pairs)
    d = [100 * (y / x - 1) for x, y in pairs]
    f = f"{{:.{digits}f}}"
    print(f"{name}: {len(pairs)} pairs. upstream median {f.format(st.median(a))} ({f.format(min(a))} to {f.format(max(a))}) {unit}, "
          f"patch median {f.format(st.median(b))} ({f.format(min(b))} to {f.format(max(b))}) {unit}. "
          f"patch slower or larger in {sum(x > 0 for x in d)}, difference within a pair: median {st.median(d):+.1f} % ({min(d):+.1f} to {max(d):+.1f} %)")

def read(pattern, column, what=None, scale=1, skip_first=False):
    pairs = []
    for f in sorted(glob.glob(os.path.join(here, pattern))):
        rounds = {}
        for r in csv.DictReader(open(f)):
            if what in (None, r.get("what")):
                rounds.setdefault(r["round"], {})[r["side"]] = float(r[column]) / scale
        # the first build of a job reads the extract from a cold disk
        pairs += [(r["base"], r["patched"]) for r in rounds.values()][skip_first:]
    return pairs

g, m = "build-times/germany-build-times-*.csv", "memory/germany-memory-*.csv"
show("Germany, full build, wall time", "s", read(g, "wall_s") + read(m, "wall_s", "full-build"))
def cpu(**more):
    return [(x + s, y + t) for (x, y), (s, t) in zip(read(g, "user_s", **more), read(g, "sys_s", **more))]
show("Germany, full build, wall time, without the first pair of each job", "s",
     read(g, "wall_s", skip_first=True) + read(m, "wall_s", "full-build", skip_first=True))
show("Germany, full build, CPU time", "s", cpu())
show("Germany, full build, CPU time, without the first pair of each job", "s", cpu(skip_first=True))
show("Germany, relation stage, wall time", "s", read("build-times/germany-relation-stage-times-*.csv", "wall_s") + read(m, "wall_s", "relation-stage"), 1)
show("Germany, relation stage, peak anonymous memory", "MiB", read(m, "peak_heap_kb", "relation-stage", 1024))
show("Germany, full build, peak anonymous memory", "GiB", read(m, "peak_heap_kb", "full-build", 1024 ** 2), 2)
show("Utah, full build, peak anonymous memory", "GiB", read("memory/utah-memory.csv", "peak_heap_kb", "full-build", 1024 ** 2), 2)
for s in ("utah", "new-hampshire"):
    show(f"{s}, full build, wall time", "s", read(f"{s}/{s}-build-times.csv", "wall_s"), 1)
