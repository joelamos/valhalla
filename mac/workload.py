"""Use Valhalla's run_with_server.py with one file of distinct bicycle requests."""
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import median
import shutil
import subprocess
import sys
import time

root = Path('/evidence/results')
out = Path('/results/workload')
files = ['new-hampshire/new-hampshire', 'utah/utah',
         'trails/new-hampshire-7300836', 'trails/utah-10657432']
samples = [json.loads((root / (p + '-requests.json')).read_text()) for p in files]
requests = [json.dumps(dict(locations=q, costing='bicycle'), sort_keys=True)
            for group in zip(*samples, strict=True) for q in group]
assert len(requests) == len(set(requests)) == 12000
body = Path('bicycle.txt')
body.write_text(''.join(q + '\n' for q in requests))
runner = Path('/local/run_with_server.py')
with (out / 'inputs.sha256').open('w') as f:
    for path in [runner, body]:
        print(hashlib.sha256(path.read_bytes()).hexdigest(), ' ', path.name, sep='', file=f)

def run(side, fmt):
    port = 8002 if side == 'base' else 8003
    folder = Path('responses')
    cmd = [sys.executable, str(runner), '--test-file', str(body),
           '--url', f'http://localhost:{port}/route', '--output-dir', str(folder),
           '--concurrency', '20', '--format', fmt]
    start = time.monotonic()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    elapsed = time.monotonic() - start
    if proc.returncode or proc.stderr:
        raise RuntimeError(proc.stdout[-300:] + proc.stderr[-1000:])
    assert len(list(folder.glob('*.json'))) == len(requests)
    return folder, elapsed

def raw(side):
    folder, _ = run(side, 'raw')
    rows = {}
    for i in range(1, len(requests)+1):
        response = json.loads((folder / f'{i}.json').read_text())
        if 'error_code' in response:
            rows[i] = (response['error_code'], '', '')
        else:
            trip = response['trip']
            path = trip['legs'][0]['shape']
            rows[i] = (0, trip['summary']['cost'], hashlib.sha256(path.encode()).hexdigest())
    shutil.rmtree(folder)
    return rows

base, patched = raw('base'), raw('patched')
assert all(base[i][0] == patched[i][0] for i in base)
ok = {i for i in base if not base[i][0]}
assert len(ok) > 10000
with (out / 'responses.csv').open('w') as stream:
    w = csv.writer(stream, lineterminator='\n')
    w.writerow(['id', 'error_code', 'base_cost', 'patched_cost', 'base_shape_sha256', 'patched_shape_sha256'])
    for i in base:
        w.writerow([i, base[i][0], base[i][1], patched[i][1], base[i][2], patched[i][2]])
with (out / 'routes.txt').open('w') as f:
    print(len(requests), 'distinct requests,', len(ok), 'routed by both,',
          len(requests)-len(ok), 'same error code on both', file=f)
    print(sum(base[i][2] != patched[i][2] for i in ok), 'changed paths', file=f)
    print(sum(patched[i][1] < base[i][1]-1e-3 for i in ok), 'lower costs,',
          sum(patched[i][1] > base[i][1]+1e-3 for i in ok), 'higher cost', file=f)
print((out / 'routes.txt').read_text(), flush=True)

with (out / 'times.csv').open('w') as stream:
    w = csv.writer(stream, lineterminator='\n')
    w.writerow(['round', 'side', 'requests', 'routed', 'batch_s', 'median_ms', 'p95_ms'])
    for r in range(1, 5):
        for side in (['base','patched'] if r % 2 else ['patched','base']):
            folder, elapsed = run(side, 'json')
            times = []
            for i in range(1, len(requests)+1):
                response = (folder / f'{i}.json').read_text()
                if i in ok:
                    duration = json.loads(response)['performance']['response_time']
                    times.append(1000 * duration)
                else:
                    # The stock runner writes the missing JSON key for an unroutable request.
                    assert response.strip() == "'trip'", response[:80]
            shutil.rmtree(folder)
            times.sort()
            row = [r, side, len(requests), len(times), round(elapsed, 3), round(median(times), 4),
                   round(times[math.ceil(0.95 * len(times))-1], 4)]
            w.writerow(row)
            stream.flush()
            print(*row, flush=True)
