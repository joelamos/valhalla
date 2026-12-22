"""Run a command and print its wall time and its peak heap memory.

usage: measure.py label command...
The heap is RssAnon from /proc, sampled every 50 ms. Peak RSS says little here: valhalla_build_tiles maps
its work files into memory in every thread and Linux counts a page once per mapping, so RSS can be more
than the machine has.
"""
import subprocess, sys, time
start = time.time()
p = subprocess.Popen(sys.argv[2:], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
peak = 0
while p.poll() is None:
    try:
        for line in open(f"/proc/{p.pid}/status"):
            if line.startswith("RssAnon:"):
                peak = max(peak, int(line.split()[1]))
    except (FileNotFoundError, ProcessLookupError):
        pass
    time.sleep(0.05)
print(f"{sys.argv[1]},{time.time() - start:.1f},{peak}", flush=True)
sys.exit(p.returncode)
