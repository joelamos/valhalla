#!/usr/bin/env python3
"""Alternate baseline and current builds, measuring time, memory and output size."""
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

work, out = Path(os.environ['W']), Path(os.environ['OUT'])
src = work / 'data' / (sys.argv[1] + '-261221.osm.pbf')
tiles = work / 'timed'
config = work / 'timed.json'
log = work / 'timed.log'
cmd = ['python3', str(work/'valhalla_build_config'), '--mjolnir-tile-dir', str(tiles),
       '--mjolnir-tile-extract', '', '--mjolnir-traffic-extract', '', '--mjolnir-admin', '',
       '--mjolnir-timezone', '', '--additional-data-elevation', '']
cfg = json.loads(subprocess.check_output(cmd,stderr=subprocess.DEVNULL))
cfg['mjolnir']['concurrency'] = 4
config.write_text(json.dumps(cfg))
build_pairs = 1 if sys.argv[1] == 'germany' else 6
for stage, count, args in [('relations',20,['-s','parserelations','-e','parserelations']),
                           ('full',build_pairs,[])]:
    if len(sys.argv) > 2 and stage != sys.argv[2]:
        continue
    snapshot = work / 'metadata'
    if stage == 'relations':
        if tiles.exists():
            shutil.rmtree(tiles)
        tiles.mkdir()
        env = dict(os.environ, LD_LIBRARY_PATH=str(work/'base/lib')+':/usr/local/lib')
        with (out/'parseways.log').open('w') as stream:
            subprocess.run([str(work/'base/bin/valhalla_build_tiles'), '-c', str(config),
                            '-e', 'parseways', str(src)], env=env, check=True,
                           stdout=stream, stderr=subprocess.STDOUT)
        assert (tiles/'osmdata_counts.bin').stat().st_size > 0
        snapshot.mkdir(exist_ok=True)
        for file in tiles.glob('osmdata_*.bin'):
            shutil.copyfile(file, snapshot/file.name)
    with (out/(stage + '.csv')).open('w',newline='') as dst:
        writer = csv.writer(dst,lineterminator='\n')
        writer.writerow(['round','side','wall_s','cpu_s','peak_anon_kib','tile_bytes','peak_work_bytes'])
        for r in range(1,count+1):
            for side in (['base','patched'] if r%2 else ['patched','base']):
                if tiles.exists():
                    shutil.rmtree(tiles)
                tiles.mkdir()
                if stage == "relations":
                    for file in snapshot.glob("osmdata_*.bin"):
                        shutil.copyfile(file, tiles/file.name)
                env = dict(os.environ, LD_LIBRARY_PATH=str(work/side/'lib')+':/usr/local/lib')
                call = [str(work/side/'bin/valhalla_build_tiles'),'-c',str(config),*args,str(src)]
                peak = used = 0
                with log.open('w') as stream:
                    cpu = os.times()
                    start = time.monotonic()
                    p = subprocess.Popen(call,env=env,stdout=stream,stderr=subprocess.STDOUT)
                    status = Path('/proc')/str(p.pid)/'status'
                    while True:
                        try:
                            for line in status.read_text().splitlines():
                                if line.startswith('RssAnon:'):
                                    peak = max(peak,int(line.split()[1]))
                            used = max(used, shutil.disk_usage(work).used)
                        except (FileNotFoundError,ProcessLookupError):
                            pass
                        try:
                            p.wait(timeout=0.050)
                            break
                        except subprocess.TimeoutExpired:
                            continue
                    elapsed = time.monotonic()-start
                    end = os.times()
                if p.returncode or not peak or "Failed to open input file" in log.read_text(errors='replace'):
                    sys.exit(log.read_text(errors='replace')[-2000:])
                seconds = end.children_user - cpu.children_user + end.children_system - cpu.children_system
                size = sum(f.stat().st_size for f in tiles.rglob('*.gph'))
                if stage=='full' and not size:
                    sys.exit('No tiles built')
                if r==1:
                    (out/(stage+'-'+side+'.log')).write_bytes(log.read_bytes())
                row = [r,side,round(elapsed,4),round(seconds,3),peak,size,used]
                writer.writerow(row)
                dst.flush()
                print(stage,*row,flush=True)
        shutil.rmtree(tiles)
    if stage == 'relations':
        shutil.rmtree(snapshot)
