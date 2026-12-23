"""Keep the disk-backed country run within its temporary storage allowance."""
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

# The container, its image and logs also take space. Stop before reaching 40 GB.
root = Path("/country")
origin = root / ".disk-usage"
if not origin.exists():
    assert not (root / "data/germany-261221.osm.pbf").exists()
    origin.write_text(str(shutil.disk_usage(root).used))
start = int(origin.read_text())
peak = 0
child = subprocess.Popen(sys.argv[1:], start_new_session=True)
while child.poll() is None:
    used = shutil.disk_usage(root).used
    delta = used - start
    peak = max(peak, delta)
    # The Mac's other workloads can change its free space independently.
    # Count Docker storage directly and also leave at least 10 GB free on the Mac.
    if (delta > 37_500_000_000 or used > 38_900_000_000
            or shutil.disk_usage("/results").free < 10_000_000_000):
        os.killpg(child.pid, signal.SIGTERM)
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGKILL)
        sys.exit("Temporary storage limit reached")
    time.sleep(0.25)
print("Peak additional filesystem use in bytes", peak, flush=True)
sys.exit(child.returncode)
