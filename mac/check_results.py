"""Compare the new results to the files published for the earlier patch."""
import csv
import hashlib
import json
from pathlib import Path
import sys


earlier = Path(__file__).resolve().parents[1] / "results"
current = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "results"


def check(new, old):
    if new.read_bytes() != old.read_bytes():
        raise SystemExit(f"Different results in {new} and {old}")
    print("Match", new.relative_to(current), old.relative_to(earlier))


for state, trail, second in [("utah", 10657432, 9721663), ("new-hampshire", 7300836, 13124677)]:
    folder = current / state
    check(folder / "changes.csv", earlier / state / f"{state}-changed.csv")
    if (folder / "fixed-changes.csv").exists():
        check(folder / "fixed-changes.csv", earlier / state / f"{state}-changed.csv")
    for group, name in [(state, state), ("trails", f"{state}-{trail}")]:
        check(folder / f"{name}-moved.json", earlier / group / f"{name}-moved.json")
    check(folder / f"{second}.csv", earlier / "networks" / f"{state}-{second}.csv")

country = current / "germany"
if country.is_dir():
    for name in ("changes.csv", "fixed-changes.csv"):
        check(country / name, earlier / "germany/germany-changed.csv")
    check(country / "germany-moved.json", earlier / "germany/germany-moved.json")
    check(country / "1661796.csv", earlier / "networks/schleswig-holstein-1661796.csv")

workload = current / "workload"
if workload.is_dir():
    names = ["new-hampshire/new-hampshire", "utah/utah",
             "trails/new-hampshire-7300836", "trails/utah-10657432"]
    changed = {}
    for name in names:
        for trip in json.loads((earlier / (name + "-moved.json")).read_text()):
            changed[json.dumps(trip["locations"], sort_keys=True)] = trip
    samples = [json.loads((earlier / (name + "-requests.json")).read_text()) for name in names]
    requests = [q for group in zip(*samples) for q in group]
    with (workload / "responses.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(requests) == 12000
    count = len(changed)
    for i, (request, row) in enumerate(zip(requests, rows), 1):
        assert int(row["id"]) == i
        key = json.dumps(request, sort_keys=True)
        if row["base_shape_sha256"] == row["patched_shape_sha256"]:
            assert key not in changed
            continue
        trip = changed.pop(key)
        for side, field in [("base", "a"), ("patched", "b")]:
            assert float(row[side + "_cost"]) == trip[field]["cost"]
            shape = trip[field]["shape"].encode()
            assert row[side + "_shape_sha256"] == hashlib.sha256(shape).hexdigest()
    assert not changed
    print("Match", count, "changed paths and costs in the 12,000-request workload")
