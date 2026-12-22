"""Compare the new state results to the files published for the earlier patch."""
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
