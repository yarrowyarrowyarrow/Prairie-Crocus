"""
scripts/build_lidar_index.py — the tile index a region pack's LiDAR is read by
(V3.95, F306).

    python scripts/build_lidar_index.py edmonton

A city's survey comes as two zips, the first surface and the bare ground, one
GeoTIFF a grid square inside each (Edmonton's 2025 survey: 3,279 squares of
512 m, 2560 x 2560 heights of 0.2 m). ``src/city_lidar.py`` reads a yard by
fetching one file's compressed bytes and stopping past the yard's last row, so
for every tile it needs where those bytes start in each zip and how many there
are. This writes that to the pack's index file (the ``scan.lidar.index`` its
manifest names), reading only:

* each zip's central directory, at its end (a ranged read: the zips are 43 and
  27 GB and are never downloaded),
* each file's local header (its data starts after the header's name and
  extra fields, whose length only the local header gives), and
* one whole tile from each zip (about 15 MB), inflated and checked against
  everything the reader assumes: uncompressed 32-bit floats, one row a strip,
  rows contiguous from byte 8, the tile's corner where the pack's grid puts
  it. A survey laid out any other way is refused, never indexed.

About eight minutes, twelve reads at a time. Run it again only if the City
publishes the survey anew (the index keeps each zip's size, and a piece kept
from an older zip is never read: its name carries the compressed size).
Needs the network; writes nothing else.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import struct
import sys
import time
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.http_utils import _USER_AGENT  # noqa: E402

#: A tile's file: ``ff_023_048.tif`` is column 23, row 48 of the grid.
_TILE = re.compile(r"_(\d+)_(\d+)\.tiff?$", re.IGNORECASE)


def ranged(url: str, start: int, end: int) -> bytes:
    """Bytes ``start``..``end`` of ``url``, asked again on a hiccup."""
    err = None
    for attempt in range(4):
        req = urllib.request.Request(url, headers={
            "User-Agent": _USER_AGENT, "Range": f"bytes={start}-{end}"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                if resp.status != 206:
                    raise RuntimeError(f"no ranged read from {url}")
                return resp.read()
        except RuntimeError:
            raise
        except Exception as exc:  # noqa: BLE001 — resets, timeouts
            err = exc
            time.sleep(1 + attempt)
    raise RuntimeError(f"{url}: {err}")


def size_of(url: str) -> int:
    req = urllib.request.Request(url, headers={
        "User-Agent": _USER_AGENT, "Range": "bytes=0-0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return int(resp.headers["Content-Range"].rsplit("/", 1)[1])


def directory(url: str, size: int) -> list:
    """``(name, compressed size, uncompressed size, local header offset)``
    for every member, from the zip's (ZIP64) central directory."""
    tail = ranged(url, max(0, size - 70000), size - 1)
    end = tail.rfind(b"PK\x05\x06")
    _sig, _d, _ds, _n, count, cd_size, cd_off, _c = struct.unpack(
        "<IHHHHIIH", tail[end:end + 22])
    z64 = tail.rfind(b"PK\x06\x06")
    if z64 >= 0:
        (_sig, _sz, _v, _vn, _d, _ds, _n, count, cd_size,
         cd_off) = struct.unpack("<IQHHIIQQQQ", tail[z64:z64 + 56])
    cd = ranged(url, cd_off, cd_off + cd_size - 1)
    out, p = [], 0
    while cd[p:p + 4] == b"PK\x01\x02":
        (_s, _vm, _vn, _fl, method, _t, _d, _crc, csz, usz, fnl, exl, cml,
         _dn, _ia, _ea, lho) = struct.unpack("<IHHHHHHIIIHHHHHII",
                                             cd[p:p + 46])
        name = cd[p + 46:p + 46 + fnl].decode("utf-8", "replace")
        extra = cd[p + 46 + fnl:p + 46 + fnl + exl]
        q = 0
        while q + 4 <= len(extra):
            hid, hsz = struct.unpack("<HH", extra[q:q + 4])
            body, k = extra[q + 4:q + 4 + hsz], 0
            if hid == 1:                     # ZIP64: the 32-bit fields overflowed
                if usz == 0xFFFFFFFF:
                    usz = struct.unpack("<Q", body[k:k + 8])[0]
                    k += 8
                if csz == 0xFFFFFFFF:
                    csz = struct.unpack("<Q", body[k:k + 8])[0]
                    k += 8
                if lho == 0xFFFFFFFF:
                    lho = struct.unpack("<Q", body[k:k + 8])[0]
            q += 4 + hsz
        out.append((name, csz, usz, lho, method))
        p += 46 + fnl + exl + cml
    return out


def data_offset(url: str, lho: int) -> int:
    """Where a member's compressed bytes start: after its local header."""
    head = ranged(url, lho, lho + 29)
    if head[:4] != b"PK\x03\x04":
        raise RuntimeError(f"no local header at {lho}")
    fnl, exl = struct.unpack("<HH", head[26:30])
    return lho + 30 + fnl + exl


def tiff_tags(raw: bytes) -> dict:
    """The first image's tags, ``{tag: [values]}`` (little-endian TIFF)."""
    if raw[:4] != b"II*\x00":
        raise RuntimeError("not a little-endian TIFF")
    off = struct.unpack("<I", raw[4:8])[0]
    count = struct.unpack("<H", raw[off:off + 2])[0]
    size = {1: 1, 2: 1, 3: 2, 4: 4, 11: 4, 12: 8, 16: 8}
    fmt = {1: "B", 3: "H", 4: "I", 11: "f", 12: "d", 16: "Q"}
    tags = {}
    for i in range(count):
        e = raw[off + 2 + 12 * i:off + 14 + 12 * i]
        tag, typ, n = struct.unpack("<HHI", e[:8])
        nbytes = size.get(typ, 1) * n
        body = e[8:8 + nbytes] if nbytes <= 4 else raw[
            struct.unpack("<I", e[8:12])[0]:][:nbytes]
        if typ == 2:
            tags[tag] = body.decode("latin1").strip("\x00")
        elif typ in fmt:
            tags[tag] = list(struct.unpack(f"<{n}{fmt[typ]}", body))
    return tags


def check_layout(url: str, member: tuple, grid: dict, col: int,
                 row: int) -> dict:
    """Inflate one whole tile and check what the reader assumes of every
    tile; returns the layout the index records."""
    _name, csz, usz, lho, method = member
    if method != 8:
        raise RuntimeError(f"{_name}: stored with method {method}, not "
                           "Deflate")
    start = data_offset(url, lho)
    raw = zlib.decompressobj(-15).decompress(ranged(url, start,
                                                    start + csz - 1))
    if len(raw) != usz:
        raise RuntimeError(f"{_name}: inflated to {len(raw)} of {usz}")
    t = tiff_tags(raw)
    px = int(grid["pixels"])
    row_bytes = px * 4
    want = {256: [px], 257: [px], 258: [32], 259: [1], 277: [1], 278: [1],
            339: [3]}
    for tag, value in want.items():
        if t.get(tag) != value:
            raise RuntimeError(f"{_name}: tag {tag} is {t.get(tag)}, the "
                               f"reader needs {value}")
    if t[273] != [8 + i * row_bytes for i in range(px)]:
        raise RuntimeError(f"{_name}: rows are not contiguous from byte 8")
    if struct.unpack("<I", raw[4:8])[0] != 8 + px * row_bytes:
        raise RuntimeError(f"{_name}: the directory is not straight after "
                           "the rows (the reader checks this in every tile)")
    cell = float(grid["size_m"]) / px
    west = float(grid["west"]) + col * float(grid["size_m"])
    north = float(grid["south"]) + (row + 1) * float(grid["size_m"])
    tie = t.get(33922, [])
    scale = t.get(33550, [])
    # The tie point is the first cell's centre, half a cell in from the
    # grid square's corner (the reader puts cell centres there).
    if (len(tie) < 5 or abs(tie[3] - (west + cell / 2)) > 0.01
            or abs(tie[4] - (north - cell / 2)) > 0.01
            or abs(scale[0] - cell) > 1e-6):
        raise RuntimeError(f"{_name}: tie point {tie[3:5]} is not the grid's "
                           f"({west + cell / 2}, {north - cell / 2})")
    nodata = float(t.get(42113, "nan") or "nan")
    return {"header": 8, "row_bytes": row_bytes, "dtype": "<f4",
            "nodata": nodata}


def build(block: dict) -> dict:
    grid = block["tiles"]
    urls = {"surface": block["surface"], "ground": block["ground"]}
    sizes = {k: size_of(u) for k, u in urls.items()}
    found, layout = {}, None
    for layer, url in urls.items():
        members = {}
        for m in directory(url, sizes[layer]):
            hit = _TILE.search(m[0])
            if hit:
                members[(int(hit.group(1)), int(hit.group(2)))] = m
        keys = sorted(members)
        mid = keys[len(keys) // 2]
        got = check_layout(url, members[mid], grid, *mid)
        if layout is not None and got != layout:
            raise RuntimeError(f"the two zips are laid out differently: "
                               f"{got} and {layout}")
        layout = got
        with ThreadPoolExecutor(12) as pool:
            starts = list(pool.map(lambda k: data_offset(url, members[k][3]),
                                   keys))
        found[layer] = {k: (s, members[k][1]) for k, s in zip(keys, starts)}
        print(f"{layer}: {len(keys)} tiles; checked {mid}", file=sys.stderr)
    tiles = []
    for key in sorted(found["surface"]):
        if key not in found["ground"]:
            continue                         # a surface with no ground
        s, g = found["surface"][key], found["ground"][key]
        tiles.append([key[0], key[1], s[0], s[1], g[0], g[1]])
    return {"about": "Tiles of the pack's LiDAR: [grid column, grid row, "
                     "surface data offset, surface compressed bytes, ground "
                     "data offset, ground compressed bytes]. Written by "
                     "scripts/build_lidar_index.py.",
            "surface_size": sizes["surface"], "ground_size": sizes["ground"],
            "layout": layout, "tiles": tiles}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("pack", help="the region pack's key, e.g. edmonton")
    args = ap.parse_args(argv)
    folder = os.path.join(ROOT, "data", "regions", args.pack)
    with open(os.path.join(folder, "region.json"), encoding="utf-8") as fh:
        block = json.load(fh)["scan"]["lidar"]
    started = time.time()
    index = build(block)
    path = os.path.join(folder, block["index"])
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(index, fh, separators=(",", ":"))
        fh.write("\n")
    print(f"{len(index['tiles'])} tiles to {os.path.relpath(path, ROOT)} in "
          f"{time.time() - started:.0f} s", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
