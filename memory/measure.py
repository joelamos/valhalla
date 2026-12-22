"""Run a command and print its wall time and its peak heap memory.

usage: measure.py label command...
The heap is RssAnon from /proc, sampled every 50 ms. Peak RSS says little here: valhalla_build_tiles maps
its work files into memory in every thread and Linux counts a page once per mapping, so RSS can be more
than the machine has. The last log line before the peak tells in which part of the build it was.
"""
import os, subprocess, sys, tempfile, time
log = tempfile.NamedTemporaryFile("w+", suffix=".log")
start = time.time()
p = subprocess.Popen(sys.argv[2:], stdout=log, stderr=log)
peak, at, size = 0, 0, 0
while p.poll() is None:
    try:
        for line in open(f"/proc/{p.pid}/status"):
            if line.startswith("RssAnon:"):
                now = int(line.split()[1])
                if now > peak:
                    peak, at, size = now, time.time() - start, os.path.getsize(log.name)
    except (FileNotFoundError, ProcessLookupError):
        pass
    time.sleep(0.05)
last = open(log.name, errors="replace").read(size).strip().splitlines()[-1:] or [""]
print(f"{sys.argv[1]},{time.time() - start:.1f},{peak},{at:.0f},{last[0].replace(',', ';')[:120]}", flush=True)
sys.exit(p.returncode)
