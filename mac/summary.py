#!/usr/bin/env python3
"""Report raw medians, ranges and within-pair differences in run order."""
import csv
from pathlib import Path
from statistics import median
import sys

def describe(values):
    return f"{median(values):.3f} ({min(values):.3f} to {max(values):.3f})"

def report(rows, key, scale=1):
    pairs = {}
    for row in rows:
        pair = pairs.setdefault(int(row["round"]), {})
        assert row["side"] not in pair
        pair[row["side"]] = float(row[key]) / scale
    before = [v["base"] for v in pairs.values()]
    after = [v["patched"] for v in pairs.values()]
    delta = [100 * (b / a - 1) for a, b in zip(before, after)]
    print(f"  {key}  base {describe(before)}  patched {describe(after)}  paired % {describe(delta)}")

def summarize(directory):
    print(directory.name)
    for group, expected in [("relations", 20), ("full", 6), ("route-times", 8)]:
        with (directory / (group + ".csv")).open() as csv_in:
            rows = list(csv.DictReader(csv_in))
        assert len(rows) == 2 * expected
        for i, row in enumerate(rows):
            assert int(row["round"]) == 1 + i // 2
            assert row["side"] == ("base" if i % 4 in (0, 3) else "patched")
        print(f" {group}: {expected} pairs")
        if group == "route-times":
            report(rows, "ms_per_route")
        else:
            report(rows, "wall_s")
            report(rows, "cpu_s")
            report(rows, "peak_anon_kib", 1)
            if group == "full":
                for side in ("base", "patched"):
                    sizes = [int(row["tile_bytes"]) for row in rows if row["side"] == side]
                    print(f"  tile_bytes {side}: {min(sizes)} to {max(sizes)}")
                print("  max tmpfs use (bytes):", max(int(r["peak_work_bytes"]) for r in rows))

if __name__ == "__main__":
    for state in ("new-hampshire", "utah"):
        summarize(Path(sys.argv[1]) / state)
