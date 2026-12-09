"""
canopy_tiff.py — the canopy-height map read in plain Python (V3.81, F276).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

**Installed copies never read the canopy-height map** (the V3.69 tester's
finding). The tree scan asked ``rasterio`` for it, and rasterio is left out of
the builds on purpose: its GDAL libraries broke the PyInstaller jobs. So every
installed copy fell back to reading tree crowns off the colours of the
satellite photo, which misses trees, guesses their heights and mixes conifers
with broadleaf trees, and said it "couldn't reach" a map nothing had tried to
reach.

Meta and WRI's 1 m canopy-height tiles are simple files once looked at (read
off the Edmonton tile, 021211312, on 29 November 2026): a BigTIFF of 65,536 x
65,536 heights in whole metres, one byte each, in Web Mercator
(EPSG:3857, 1.194 m a pixel, 0.71 m on the ground at Edmonton's latitude), one
strip a row, each strip Deflate-compressed with GDAL's horizontal predictor.
Everything a yard needs is three ranged reads of a 260 MB file: the header,
the slice of the strip tables for the yard's rows, and those rows' strips, in
one run (about 750 KB for a 120 m square). ``struct`` and ``zlib`` read all of
it, so nothing is added to the build, and the copy that is tested is the copy
that ships, as ``vector_tiles.py`` does for the building tiles.

The tile a point is in is its zoom-9 quadkey, worked out from the point, so the
15 MB tile index the old path downloaded on a first scan is not needed: a tile
that is not there answers 403 or 404, which is "no map here", not "offline".

``read_canopy(bbox)`` returns ``(heights, geotransform, to_lnglat)`` in the
shape ``tree_detect_chm.detect_treetops`` takes, or the reason it could not
(``UNREACHABLE``, ``NO_MAP``, ``UNREADABLE``, ``TOO_BIG``), which the scan's
status line says. A window that crosses a tile's edge is stitched from each.

Qt-free; numpy when present (it ships), plain Python otherwise.
"""

from __future__ import annotations

import math
import struct
import urllib.error
import urllib.request
import zlib
from itertools import accumulate
from typing import Callable, Optional

from src.http_utils import _USER_AGENT  # one identity (V3.31, FN-6)
from src.log import get_logger

try:
    import numpy as np
    _HAVE_NUMPY = True
except ImportError:  # pragma: no cover
    _HAVE_NUMPY = False

log = get_logger(__name__)

#: Meta/WRI High-Resolution Canopy Height (v1, global): anonymous S3 over HTTPS.
BASE_URL = ("https://dataforgood-fb-data.s3.amazonaws.com/"
            "forests/v1/alsgedi_global_v6_float/chm/{quadkey}.tif")
#: The tiles are named by their quadkey at this zoom.
ZOOM = 9
#: When the map's imagery was taken: what it can know (its paper: Tolan et al.
#: 2024, Maxar imagery mostly 2018 to 2020). Said in the scan's review.
IMAGERY_YEARS = "2018 to 2020"

#: Why a read gave no heights. Each is said differently on the status line.
UNREACHABLE = "unreachable"     # no answer: offline, or the server is down
NO_MAP = "no_map"               # the server answered: no tile covers this
UNREADABLE = "unreadable"       # a tile came that this reader cannot decode
TOO_BIG = "too_big"             # the area is far bigger than a yard

#: More rows or columns than this is not a yard (about 850 m on the ground at
#: Edmonton), and is not downloaded.
MAX_PIXELS = 1200
#: The most a read may download, all ranges together.
MAX_BYTES = 40_000_000
#: A strip table slice or a run of strips is fetched as one range; two runs
#: closer than this are fetched as one.
_GAP_BYTES = 64_000

_R = 6378137.0                                  # Web Mercator's sphere
_MERC_MAX = math.pi * _R                        # 20,037,508.34 m
_MERCATOR_CODES = {3857, 3785, 900913, 102100, 102113}
_WGS84_CODES = {4326}

# TIFF tags used.
_WIDTH, _HEIGHT, _BITS, _COMPRESSION = 256, 257, 258, 259
_STRIP_OFFSETS, _SAMPLES, _ROWS_PER_STRIP, _STRIP_COUNTS = 273, 277, 278, 279
_PREDICTOR, _SAMPLE_FORMAT = 317, 339
_TILE_WIDTH = 322
_PIXEL_SCALE, _TIEPOINT, _GEOKEYS, _NODATA = 33550, 33922, 34735, 42113
_TYPE_SIZE = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8,
              11: 4, 12: 8, 16: 8, 17: 8, 18: 8}
_TYPE_FMT = {1: "B", 3: "H", 4: "I", 6: "b", 8: "h", 9: "i", 11: "f",
             12: "d", 16: "Q", 17: "q", 18: "Q"}


class Unread(Exception):
    """A read that could not give heights, and why (one of the reasons)."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(detail or reason)
        self.reason = reason


# ── Where a tile is ──────────────────────────────────────────────────────────

def mercator(lng: float, lat: float) -> tuple:
    """WGS-84 to Web Mercator metres."""
    lat = max(-85.05112878, min(85.05112878, lat))
    return (math.radians(lng) * _R,
            _R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def lnglat(x: float, y: float) -> tuple:
    """Web Mercator metres to WGS-84 ``(lng, lat)``."""
    return (math.degrees(x / _R),
            math.degrees(2 * math.atan(math.exp(y / _R)) - math.pi / 2))


def quadkey(lat: float, lng: float, zoom: int = ZOOM) -> str:
    """The Bing-style quadkey of the zoom-``zoom`` tile holding a point."""
    x, y = mercator(lng, lat)
    n = 2 ** zoom
    tx = min(n - 1, max(0, int((x + _MERC_MAX) / (2 * _MERC_MAX) * n)))
    ty = min(n - 1, max(0, int((_MERC_MAX - y) / (2 * _MERC_MAX) * n)))
    out = []
    for i in range(zoom, 0, -1):
        mask = 1 << (i - 1)
        out.append(str((1 if tx & mask else 0) + (2 if ty & mask else 0)))
    return "".join(out)


def quadkeys_for(bbox: dict) -> list:
    """The tiles a ``{"south","west","north","east"}`` box touches, the one
    holding its centre first. A yard is in one, or two to four at a seam."""
    lat_c = (bbox["south"] + bbox["north"]) / 2
    lng_c = (bbox["west"] + bbox["east"]) / 2
    out = [quadkey(lat_c, lng_c)]
    for lat in (bbox["south"], bbox["north"]):
        for lng in (bbox["west"], bbox["east"]):
            q = quadkey(lat, lng)
            if q not in out:
                out.append(q)
    return out


def tile_url(qk: str) -> str:
    return BASE_URL.format(quadkey=qk)


# ── Fetching byte ranges ─────────────────────────────────────────────────────

def http_range(url: str, start: int, end: int, timeout: float = 30.0) -> bytes:
    """Bytes ``start``..``end`` (inclusive) of ``url``. Raises ``Unread``:
    ``NO_MAP`` when the server says the file is not there, ``UNREACHABLE``
    when nothing answers."""
    req = urllib.request.Request(url, headers={
        "User-Agent": _USER_AGENT, "Range": f"bytes={start}-{end}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 206:
                return resp.read()
            # A server that ignores ranges sends the whole file from its
            # start: read no further than the range's end.
            return resp.read(end + 1)[start:]
    except urllib.error.HTTPError as exc:
        exc.close()
        # S3 answers 403 for a key that does not exist in a bucket it will
        # not list, so both mean "no tile here".
        if exc.code in (403, 404):
            raise Unread(NO_MAP, f"HTTP {exc.code}") from exc
        raise Unread(UNREACHABLE, f"HTTP {exc.code}") from exc
    except Exception as exc:  # noqa: BLE001 — URLError, timeouts, resets
        raise Unread(UNREACHABLE, str(exc)) from exc


class _Ranges:
    """A range reader that counts what it downloads and stops at the cap."""

    def __init__(self, url: str, get: Callable):
        self.url = url
        self._get = get
        self.bytes = 0

    def __call__(self, start: int, end: int) -> bytes:
        if end < start:
            return b""
        self.bytes += end - start + 1
        if self.bytes > MAX_BYTES:
            raise Unread(TOO_BIG, f"over {MAX_BYTES} bytes")
        data = self._get(self.url, start, end)
        # Only the header's first read may run past a (small) file's end.
        if len(data) < end - start + 1 and start > 0:
            raise Unread(UNREADABLE, "short read")
        return data


# ── The header ───────────────────────────────────────────────────────────────

class Header:
    """What a GeoTIFF's first directory says, as far as this reader needs."""

    width = height = 0
    bits = 8
    sample_format = 1
    compression = 1
    predictor = 1
    rows_per_strip = 1
    origin = (0.0, 0.0)
    pixel = (1.0, 1.0)
    crs = 0
    nodata: Optional[float] = None
    e = "<"
    big = False
    # (offset in the file, entry type) of each strip table.
    offsets_at: tuple = (0, 16)
    counts_at: tuple = (0, 16)
    tiled = False


def parse_header(read: Callable) -> Header:
    """Parse the first directory through ``read(start, end)``. Raises
    ``Unread(UNREADABLE)`` for anything this reader does not handle."""
    head = read(0, 4095)
    order = head[:2]
    if order == b"II":
        e = "<"
    elif order == b"MM":
        e = ">"
    else:
        raise Unread(UNREADABLE, "not a TIFF")
    magic = struct.unpack(e + "H", head[2:4])[0]
    big = magic == 43
    if magic not in (42, 43):
        raise Unread(UNREADABLE, "not a TIFF")
    ifd = (struct.unpack(e + "Q", head[8:16])[0] if big
           else struct.unpack(e + "I", head[4:8])[0])
    count_fmt, entry_size, value_size = (("Q", 20, 8) if big
                                         else ("H", 12, 4))
    block = head
    need = ifd + 8 + 400 * entry_size

    def _have(lo: int, hi: int) -> bytes:
        nonlocal block
        if hi >= len(block):
            block = read(0, max(hi, need) + 1)
        return block[lo:hi + 1]

    n = struct.unpack(e + count_fmt,
                      _have(ifd, ifd + struct.calcsize(count_fmt) - 1))[0]
    first = ifd + struct.calcsize(count_fmt)
    raw = _have(first, first + n * entry_size - 1)
    entries = {}
    for i in range(n):
        ent = raw[i * entry_size:(i + 1) * entry_size]
        if big:
            tag, typ, cnt = struct.unpack(e + "HHQ", ent[:12])
            val = ent[12:20]
        else:
            tag, typ, cnt = struct.unpack(e + "HHI", ent[:8])
            val = ent[8:12]
        entries[tag] = (typ, cnt, val)

    def _offset(val: bytes) -> int:
        return struct.unpack(e + ("Q" if big else "I"), val)[0]

    # The georeference's values sit outside their entries, usually together
    # after the strip tables: fetched in one range.
    small = []
    for tag in (_BITS, _PIXEL_SCALE, _TIEPOINT, _GEOKEYS, _NODATA):
        if tag in entries:
            typ, cnt, val = entries[tag]
            size = _TYPE_SIZE.get(typ, 1) * cnt
            if size > value_size:
                small.append((_offset(val), _offset(val) + size - 1))
    spare = {}
    if small:
        lo, hi = min(a for a, _ in small), max(b for _, b in small)
        if hi - lo < 65536:
            spare[(lo, hi)] = read(lo, hi)

    def _bytes(lo: int, hi: int) -> bytes:
        for (a, b), data in spare.items():
            if a <= lo and hi <= b:
                return data[lo - a:hi - a + 1]
        return read(lo, hi)

    def values(tag: int) -> Optional[tuple]:
        if tag not in entries:
            return None
        typ, cnt, val = entries[tag]
        size = _TYPE_SIZE.get(typ, 1) * cnt
        data = val[:size] if size <= value_size else _bytes(
            _offset(val), _offset(val) + size - 1)
        if typ == 2:
            return (data.split(b"\0", 1)[0].decode("latin-1"),)
        fmt = _TYPE_FMT.get(typ)
        if fmt is None:
            return None
        return struct.unpack(e + fmt * cnt, data)

    h = Header()
    h.e = e
    h.big = big
    h.width = int(values(_WIDTH)[0])
    h.height = int(values(_HEIGHT)[0])
    h.bits = int((values(_BITS) or (8,))[0])
    h.sample_format = int((values(_SAMPLE_FORMAT) or (1,))[0])
    h.compression = int((values(_COMPRESSION) or (1,))[0])
    h.predictor = int((values(_PREDICTOR) or (1,))[0])
    samples = int((values(_SAMPLES) or (1,))[0])
    h.rows_per_strip = int((values(_ROWS_PER_STRIP) or (h.height,))[0])
    if _TILE_WIDTH in entries:
        raise Unread(UNREADABLE, "tiled, not striped")
    if samples != 1 or h.compression not in (1, 8, 32946) \
            or h.predictor not in (1, 2) \
            or (h.bits, h.sample_format) not in (
                (8, 1), (16, 1), (16, 2), (32, 3)):
        raise Unread(UNREADABLE, "a layout this reader does not decode")
    if _STRIP_OFFSETS not in entries or _STRIP_COUNTS not in entries:
        raise Unread(UNREADABLE, "no strips")
    for tag, name in ((_STRIP_OFFSETS, "offsets_at"),
                      (_STRIP_COUNTS, "counts_at")):
        typ, cnt, val = entries[tag]
        size = _TYPE_SIZE[typ] * cnt
        # Where the table is; a one-strip table sits in the entry itself.
        at = None if size <= value_size else _offset(val)
        setattr(h, name, (at, typ, val))
    scale = values(_PIXEL_SCALE)
    tie = values(_TIEPOINT)
    if not scale or not tie or len(tie) < 6:
        raise Unread(UNREADABLE, "no georeference")
    h.pixel = (float(scale[0]), float(scale[1]))
    ox = float(tie[3]) - float(tie[0]) * h.pixel[0]
    oy = float(tie[4]) + float(tie[1]) * h.pixel[1]
    keys = values(_GEOKEYS) or ()
    geo = {keys[i]: keys[i + 3] for i in range(4, len(keys) - 3, 4)}
    h.crs = int(geo.get(3072) or geo.get(2048) or 0)
    if geo.get(1025) == 2:          # pixel is a point: its centre is the tie
        ox -= h.pixel[0] / 2
        oy += h.pixel[1] / 2
    h.origin = (ox, oy)
    if h.crs not in _MERCATOR_CODES | _WGS84_CODES:
        raise Unread(UNREADABLE, f"projection {h.crs}")
    nod = values(_NODATA)
    if nod:
        try:
            h.nodata = float(nod[0])
        except (TypeError, ValueError):
            h.nodata = None
    return h


def _table(h: Header, which: tuple, first: int, last: int,
           read: Callable) -> list:
    """Entries ``first``..``last`` of a strip table."""
    at, typ, val = which
    size = _TYPE_SIZE[typ]
    fmt = h.e + _TYPE_FMT[typ] * (last - first + 1)
    if at is None:
        return list(struct.unpack(h.e + _TYPE_FMT[typ] * (len(val) // size),
                                  val))[first:last + 1]
    data = read(at + first * size, at + (last + 1) * size - 1)
    return list(struct.unpack(fmt, data))


# ── Decoding a strip ─────────────────────────────────────────────────────────

def _inflate(data: bytes) -> bytes:
    try:
        return zlib.decompress(data)
    except zlib.error:
        return zlib.decompress(data, -15)


def _row_values(h: Header, raw: bytes, c0: int, c1: int) -> list:
    """Columns ``c0``..``c1 - 1`` of one row of a strip, its predictor undone,
    as numbers (``None`` for the file's no-data value)."""
    if h.bits == 8:
        if h.predictor == 2:
            if _HAVE_NUMPY:
                row = np.cumsum(np.frombuffer(raw, np.uint8, c1),
                                dtype=np.uint8)
                vals = row[c0:c1].tolist()
            else:
                vals = list(accumulate(raw[:c1],
                                       lambda a, b: (a + b) & 255))[c0:c1]
        else:
            vals = list(raw[c0:c1])
    else:
        code = {(16, 1): "H", (16, 2): "h", (32, 3): "f"}[(h.bits,
                                                           h.sample_format)]
        nbytes = h.bits // 8
        if h.predictor == 2 and code != "f":
            mask = (1 << h.bits) - 1
            nums = struct.unpack(h.e + "H" * c1, raw[:c1 * nbytes])
            nums = list(accumulate(nums, lambda a, b: (a + b) & mask))
            if code == "h":
                nums = [n - (1 << 16) if n >= 1 << 15 else n for n in nums]
            vals = nums[c0:c1]
        else:
            vals = list(struct.unpack(h.e + code * (c1 - c0),
                                      raw[c0 * nbytes:c1 * nbytes]))
    if h.nodata is not None:
        vals = [None if v == h.nodata else v for v in vals]
    return vals


def _runs(spans: list) -> list:
    """Strips as ranges to fetch: neighbours closer than ``_GAP_BYTES`` in one
    range. ``spans`` is ``[(offset, count), ...]``; each run is ``(start, end,
    [index, ...])``."""
    order = sorted(range(len(spans)), key=lambda i: spans[i][0])
    runs = []
    for i in order:
        off, cnt = spans[i]
        if cnt <= 0:
            continue
        if runs and off - runs[-1][1] - 1 <= _GAP_BYTES:
            runs[-1][1] = max(runs[-1][1], off + cnt - 1)
            runs[-1][2].append(i)
        else:
            runs.append([off, off + cnt - 1, [i]])
    return runs


# ── A window ─────────────────────────────────────────────────────────────────

def _project(h: Header, lng: float, lat: float) -> tuple:
    return mercator(lng, lat) if h.crs in _MERCATOR_CODES else (lng, lat)


def read_tile_window(read: Callable, h: Header, x0: float, y0: float,
                     cols: int, rows: int, out: list) -> int:
    """Paste this tile's part of the window whose top-left corner is world
    ``(x0, y0)`` (``cols`` x ``rows`` pixels of the tile's size) into ``out``,
    a list of rows. Returns how many pixels it filled."""
    px, py = h.pixel
    ox, oy = h.origin
    # The window's first column and row in this tile's own pixels.
    wc = int(round((x0 - ox) / px))
    wr = int(round((oy - y0) / py))
    c0, c1 = max(0, wc), min(h.width, wc + cols)
    r0, r1 = max(0, wr), min(h.height, wr + rows)
    if c0 >= c1 or r0 >= r1:
        return 0
    rps = max(1, h.rows_per_strip)
    s0, s1 = r0 // rps, (r1 - 1) // rps
    offs = _table(h, h.offsets_at, s0, s1, read)
    cnts = _table(h, h.counts_at, s0, s1, read)
    strips = {}
    for start, end, idx in _runs(list(zip(offs, cnts))):
        blob = read(start, end)
        for i in idx:
            strips[i] = blob[offs[i] - start:offs[i] - start + cnts[i]]
    row_bytes = h.width * (h.bits // 8)
    filled = 0
    for s in range(s0, s1 + 1):
        data = strips.get(s - s0)
        if data is None:
            continue
        if h.compression != 1:
            try:
                data = _inflate(data)
            except zlib.error as exc:
                raise Unread(UNREADABLE, "bad deflate") from exc
        for k in range(rps):
            r = s * rps + k
            if r < r0 or r >= r1:
                continue
            raw = data[k * row_bytes:(k + 1) * row_bytes]
            if len(raw) < c1 * (h.bits // 8):
                raise Unread(UNREADABLE, "short strip")
            vals = _row_values(h, raw, c0, c1)
            dest = out[r - wr]
            dest[c0 - wc:c1 - wc] = vals
            filled += len(vals)
    return filled


def read_canopy(bbox: dict, *, _get: Callable = http_range,
                _url: Callable = tile_url):
    """Heights over ``bbox`` from the canopy-height map.

    Returns ``(heights, geotransform, to_lnglat)``: a 2D array (numpy when
    present) in metres with NaN where no tile was read, the GDAL-style
    geotransform of its top-left pixel corner, and the function from the
    array's world coordinates to ``(lng, lat)``. Raises ``Unread`` with the
    reason when there are no heights at all."""
    headers = []
    reasons = []
    for qk in quadkeys_for(bbox):
        reader = _Ranges(_url(qk), _get)
        try:
            headers.append((reader, parse_header(reader)))
        except Unread as exc:
            reasons.append(exc.reason)
            log.info("canopy tile %s: %s", qk, exc)
    if not headers:
        # Nothing answered at all reads as offline; a server that answered
        # "not here" for every tile is a place the map does not cover.
        for reason in (UNREACHABLE, UNREADABLE, TOO_BIG):
            if reason in reasons:
                raise Unread(reason)
        raise Unread(NO_MAP)
    first = headers[0][1]
    px, py = first.pixel
    west, north = _project(first, bbox["west"], bbox["north"])
    east, south = _project(first, bbox["east"], bbox["south"])
    ox, oy = first.origin
    # Snapped to the first tile's grid, which every tile at a zoom shares
    # (a millionth of a pixel either way is round-off, not a pixel).
    x0 = ox + math.floor((west - ox) / px + 1e-6) * px
    y0 = oy - math.floor((oy - north) / py + 1e-6) * py
    cols = max(1, int(math.ceil((east - x0) / px - 1e-6)))
    rows = max(1, int(math.ceil((y0 - south) / py - 1e-6)))
    if cols > MAX_PIXELS or rows > MAX_PIXELS:
        raise Unread(TOO_BIG, f"{cols} x {rows} pixels")
    out = [[None] * cols for _ in range(rows)]
    filled = 0
    total = 0
    for reader, h in headers:
        if abs(h.pixel[0] - px) > 1e-6 * px or h.crs != first.crs:
            continue
        filled += read_tile_window(reader, h, x0, y0, cols, rows, out)
        total += reader.bytes
    log.info("canopy window %d x %d: %d pixels, %d bytes", cols, rows,
             filled, total)
    if not filled:
        raise Unread(NO_MAP, "no tile covers the window")
    gt = (x0, px, 0.0, y0, 0.0, -py)
    to_lnglat = lnglat if first.crs in _MERCATOR_CODES else (lambda x, y:
                                                              (x, y))
    if _HAVE_NUMPY:
        arr = np.array([[np.nan if v is None else v for v in r] for r in out],
                       dtype="float64")
    else:
        arr = [[float("nan") if v is None else float(v) for v in r]
               for r in out]
    return arr, gt, to_lnglat


def reason_words(reason: str) -> str:
    """Why the canopy-height map gave nothing, for the scan's status line."""
    return {
        UNREACHABLE: "couldn't reach the canopy-height map (offline, or its "
                     "server did not answer)",
        NO_MAP: "the canopy-height map has no data for this place",
        UNREADABLE: "the canopy-height map sent a file this copy cannot read",
        TOO_BIG: "the area is too big for the canopy-height map: outline "
                 "the yard, or find it on the map, and scan again",
    }.get(reason, "couldn't read the canopy-height map")
