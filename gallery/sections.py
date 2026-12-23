"""Cut the surroundings of the trips in maps.json out of the full extracts, once, so that draw.py has little to read.

usage: sections.py maps.json extract_dir section_dir [processes]

Writes section_dir/<extract>.osm.pbf with the streets and paths around the trips and the cycling routes with a list.
"""
import json, os, sys, zlib
from multiprocessing import Pool
os.environ.setdefault("OSMIUM_POOL_THREADS", "1")  # the pieces already run side by side
import numpy as np
import osmium
from osmium.osm import RELATION, WAY, mutable
from draw import frame, load

def varint(data, i):
    value = shift = 0
    while True:
        value |= (data[i] & 127) << shift
        shift, i = shift + 7, i + 1
        if data[i - 1] < 128:
            return value, i

def fields(data):
    """number and value of every field of a protobuf message"""
    i = 0
    while i < len(data):
        key, i = varint(data, i)
        value, i = varint(data, i)
        if key & 7 == 2:  # bytes, everything else in this format is a number
            value, i = data[i:i + value], i + value
        yield key >> 3, value

def deltas(data):
    """the numbers of a packed list in which each one is the difference from the one before"""
    raw = np.frombuffer(data, np.uint8)
    starts = np.r_[0, np.flatnonzero(raw < 128)[:-1] + 1]
    place = np.arange(len(raw)) - np.repeat(starts, np.diff(np.r_[starts, len(raw)]))
    values = np.add.reduceat((raw & 127).astype(np.uint64) << (7 * place).astype(np.uint64), starts)
    return np.cumsum((values >> np.uint64(1)).astype(np.int64) ^ -(values & np.uint64(1)).astype(np.int64))

def pieces(path, size=24_000_000):
    """the length of the header of a PBF file and the ranges of bytes that hold whole blobs"""
    ends = [0]
    with open(path, "rb") as f:
        while length := f.read(4):
            f.seek(dict(fields(f.read(int.from_bytes(length, "big"))))[3], 1)
            ends.append(f.tell())
    start, ranges = ends[1], []
    for end in ends[2:]:
        if end - start >= size or end == ends[-1]:
            ranges.append((path, ends[1], start, end))
            start = end
    return ranges

def nodes_in(job):
    """id, lon and lat of the nodes in the boxes, and the piece if it has ways or relations too

    Going through all nodes with osmium takes much longer.
    """
    piece, boxes = job
    path, _, start, end = piece
    found, more = [], False
    with open(path, "rb") as f:
        f.seek(start)
        while f.tell() < end:
            head = dict(fields(f.read(int.from_bytes(f.read(4), "big"))))
            block = list(fields(zlib.decompress(dict(fields(f.read(head[3])))[3])))
            assert not {17, 19, 20} & {key for key, _ in block}, "coordinates with another unit or origin"
            for kind, dense in (field for key, group in block if key == 2 for field in fields(group)):
                if kind != 2:
                    more = True
                    break
                dense = dict(fields(dense))
                ids, y, x = deltas(dense[1]), deltas(dense[8]) / 1e7, deltas(dense[9]) / 1e7
                inside = np.zeros(len(ids), bool)
                for x0, x1, y0, y1 in boxes:
                    inside |= (y0 < y) & (y < y1) & (x0 < x) & (x < x1)
                found += zip(ids[inside].tolist(), x[inside].tolist(), y[inside].tolist())
    return found, piece if more else None

def share(ids):
    global near
    near = osmium.IdTracker()
    for i in ids:
        near.add_node(i)

def others_in(piece):
    """the streets and paths with one of the nodes, and all cycling routes with a list"""
    path, header, start, end = piece
    with open(path, "rb") as f:
        data = f.read(header)
        f.seek(start)
        data += f.read(end - start)
    ways, relations = [], []
    for o in (osmium.FileProcessor(osmium.io.FileBuffer(data, "pbf"), WAY | RELATION)
              .with_filter(osmium.filter.KeyFilter("highway").enable_for(WAY))
              .with_filter(near.contains_filter().enable_for(WAY))
              .with_filter(osmium.filter.KeyFilter("route").enable_for(RELATION))):
        tags = dict(o.tags)
        if o.is_way():
            ways.append((o.id, [n.ref for n in o.nodes], tags))
        elif ";" in tags["route"] + tags.get("network", "") and {"bicycle", "mtb"} & set(tags["route"].split(";")):
            relations.append((o.id, [(m.type, m.ref, m.role) for m in o.members], tags))
    return ways, relations

if __name__ == "__main__":
    maps, extracts, out = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
    count = int(sys.argv[4]) if len(sys.argv) > 4 else max(1, os.cpu_count() - 2)
    os.makedirs(out, exist_ok=True)
    for name in sorted({m["extract"] for m in maps}):
        mine = [m for m in maps if m["extract"] == name]
        boxes = [frame(*load(m)[1:], margin=0.3)[:4] for m in mine]
        jobs = [(p, boxes) for p in pieces(os.path.join(extracts, f"{name}-261221.osm.pbf"))]
        with Pool(count) as pool:
            parts, rest = zip(*pool.imap(nodes_in, jobs))
        nodes = [n for part in parts for n in part]
        with Pool(count, share, ([n[0] for n in nodes],)) as pool:
            parts = list(pool.imap(others_in, filter(None, rest)))
        ways, relations = ([o for part in parts for o in part[i]] for i in (0, 1))
        with osmium.SimpleWriter(os.path.join(out, f"{name}.osm.pbf"), overwrite=True) as w:
            for i, x, y in nodes:
                w.add_node(mutable.Node(id=i, location=(x, y)))
            for i, refs, tags in ways:
                w.add_way(mutable.Way(id=i, nodes=refs, tags=tags))
            for i, members, tags in relations:
                w.add_relation(mutable.Relation(id=i, members=members, tags=tags))
        print(name, len(nodes), "nodes", len(ways), "ways", len(relations), "relations", flush=True)
