"""
city_lidar.py — a city's own LiDAR, read a yard at a time (V3.95, F306).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

*Scan this area* read its trees off a machine-learning canopy map (V3.81) that
blurs a block's crowns together and sees no building, and gave every building
OpenStreetMap's 5 m placeholder. A city that has flown its streets publishes
the real thing: the first surface (roofs, crowns) and the bare ground under it.
Their difference is how tall everything is.

The City of Edmonton's survey of June 2025 is the first (its pack's ``lidar``
block; the V3.95 plan has the measurements): two zips of 43 and 27 GB, one
GeoTIFF a 512 m grid square inside each, 2560 x 2560 heights of 0.2 m,
uncompressed rows from north to south, each file deflated whole. Nobody
downloads 70 GB for a yard, and nobody needs to:

* the server answers ranged reads, so a tile's compressed bytes are fetched
  alone, from the offsets in the pack's index (``lidar_index.json``, written
  and checked by ``scripts/build_lidar_index.py``);
* the rows run north to south, so a yard is read by **inflating its tile and
  stopping past the yard's southern row**, on average half of it;
* what was read is **kept** in the data folder (the owner's D2): a later scan
  in the neighbourhood inflates it again in a fraction of a second and fetches
  only what lies further south.

``read(bbox, survey)`` returns :class:`Heights` over the yard and a margin
round it, at 0.4 m (two cells a side pooled into one), or the reason it could
not (``UNREACHABLE``, ``NOT_COVERED``, ``UNREADABLE``, ``TOO_BIG``), which the
scan says. Two heights a cell: the **mean** of the surface, whose roughness
tells a roof from a crown, and the **highest** return, whose shape is a crown's
(the survey was flown in full leaf and sees through the gaps in a crown). The
grid's projection and its shift onto the map (NAD83 against the map's WGS 84,
measured against the City's own trees) are the pack's.

The bare ground itself comes back too (``Heights.ground``), and
``read(..., layers=(GROUND,))`` fetches that layer alone: the Slope page's
maps are drawn from it (V4.38, F342, ``src/city_ground.py``).

Qt-free; numpy (it ships).
"""

from __future__ import annotations

import json
import math
import os
import struct
import urllib.error
import urllib.request
import warnings
import zlib
from dataclasses import dataclass, field
from typing import Callable, Iterable, Optional

from src.http_utils import _USER_AGENT  # one identity (V3.31, FN-6)
from src.log import get_logger
from src.projection import tm_forward, tm_inverse

try:
    import numpy as np
    _HAVE_NUMPY = True
except ImportError:  # pragma: no cover
    _HAVE_NUMPY = False

log = get_logger(__name__)

#: Why a read gave no heights.
UNREACHABLE = "unreachable"     # no answer: offline, or the server is down
NOT_COVERED = "not_covered"     # the survey does not cover this place
UNREADABLE = "unreadable"       # a file came that this reader cannot read
TOO_BIG = "too_big"             # far bigger than a yard

#: The layers of a survey, as its pack names their files.
SURFACE, GROUND = "surface", "ground"
#: The survey's cells pooled, a side, into one measured cell (0.2 → 0.4 m).
POOL = 2
#: More measured cells than this a side is not a yard (480 m at 0.4 m).
MAX_CELLS = 1200
#: How far past the yard to read, so a crown at its edge is seen whole.
MARGIN_M = 10.0
#: Compressed bytes asked for at a time; a read stops between them.
_PIECE = 128 * 1024
#: A window this share empty after every tile is outside the survey.
_EMPTY_SHARE = 0.5


class Unread(Exception):
    """A read that could not be made, and why (one of the reasons above)."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason
        self.detail = detail


@dataclass
class Survey:
    """One pack's ``lidar`` block, ready to read."""
    name: str
    flown: str
    year: int
    urls: dict              # SURFACE / GROUND → the zip's address
    tiles: dict             # (column, row) → {layer: (data offset, bytes)}
    sizes: dict             # layer → the zip's size when the index was built
    grid: dict              # tm_forward's keyword arguments
    to_map: tuple           # (east, north) metres from the grid onto the map
    west: float             # the grid's corner, metres on the grid
    south: float
    size_m: float           # a tile's side
    pixels: int             # a tile's cells a side
    layout: dict            # header, row_bytes, dtype, nodata

    @property
    def cell(self) -> float:
        return self.size_m / self.pixels

    @classmethod
    def from_pack(cls, block: dict, folder: str) -> "Survey":
        with open(os.path.join(folder, block["index"]), encoding="utf-8") as fh:
            index = json.load(fh)
        shift = block.get("to_map_m") or {}
        tiles = block["tiles"]
        return cls(
            name=block["name"], flown=block.get("flown", ""),
            year=int(block.get("year") or 0),
            urls={SURFACE: block[SURFACE], GROUND: block[GROUND]},
            tiles={(int(t[0]), int(t[1])): {SURFACE: (int(t[2]), int(t[3])),
                                            GROUND: (int(t[4]), int(t[5]))}
                   for t in index["tiles"]},
            sizes={SURFACE: int(index.get("surface_size") or 0),
                   GROUND: int(index.get("ground_size") or 0)},
            grid=dict(block["grid"]),
            to_map=(float(shift.get("east") or 0.0),
                    float(shift.get("north") or 0.0)),
            west=float(tiles["west"]), south=float(tiles["south"]),
            size_m=float(tiles["size_m"]), pixels=int(tiles["pixels"]),
            layout=dict(index["layout"]))

    # The grid ↔ the map. A thing at grid (x, y) is drawn at (x, y) + to_map.
    def grid_xy(self, lat: float, lng: float) -> tuple:
        x, y = tm_forward(lat, lng, **self.grid)
        return x - self.to_map[0], y - self.to_map[1]

    def map_latlng(self, x: float, y: float) -> tuple:
        return tm_inverse(x + self.to_map[0], y + self.to_map[1], **self.grid)


def survey_for(lat: float, lng: float) -> Optional[Survey]:
    """The survey of the pack holding a point, or ``None`` (no pack there, or
    its pack has no LiDAR, or the pack's index cannot be read)."""
    from src import region
    pack = region.at(lat, lng)
    block = (pack.scan or {}).get("lidar") if pack is not None else None
    if not block:
        return None
    try:
        return Survey.from_pack(block, pack.folder)
    except (OSError, KeyError, ValueError, TypeError, IndexError) as exc:
        log.warning("LiDAR index for %s unreadable: %s", pack.key, exc)
        return None


@dataclass
class Heights:
    """Height above the ground over a window of the survey's grid, at
    ``cell`` metres: ``nd[row, col]`` from the surface's mean, ``top`` from
    its highest return (NaN where nothing was recorded), row 0 at ``y_top``,
    column 0 at ``x0`` (cell centres). ``bbox`` is the yard the window was
    read for; the window is wider by :data:`MARGIN_M`. ``ground`` is the bare
    ground's own height (the survey's datum, metres) over the same cells;
    read with the ground layer alone, ``nd`` and ``top`` are ``None``."""
    nd: Optional["np.ndarray"]
    x0: float
    y_top: float
    cell: float
    survey: Survey
    top: Optional["np.ndarray"] = None
    bbox: dict = field(default_factory=dict)
    ground: Optional["np.ndarray"] = None

    def latlng(self, row: float, col: float) -> tuple:
        """The map's ``(lat, lng)`` of a cell's centre (fractions allowed)."""
        return self.survey.map_latlng(self.x0 + col * self.cell,
                                      self.y_top - row * self.cell)

    def rowcol(self, lat: float, lng: float) -> tuple:
        """The fractional ``(row, col)`` of a point on the map."""
        x, y = self.survey.grid_xy(lat, lng)
        return (self.y_top - y) / self.cell, (x - self.x0) / self.cell

    def in_yard(self, lat: float, lng: float) -> bool:
        """Whether a point is in the yard read for (not the margin)."""
        b = self.bbox
        if not b:
            return True
        return (b["south"] <= lat <= b["north"]
                and b["west"] <= lng <= b["east"])


# ── Fetching ─────────────────────────────────────────────────────────────────

def http_stream(url: str, start: int, end: int,
                timeout: float = 30.0) -> Iterable[bytes]:
    """Bytes ``start``..``end`` of ``url`` in pieces; stopping the iteration
    closes the connection. A server that ignores the range is refused, never
    read: the whole zip is gigabytes."""
    req = urllib.request.Request(url, headers={
        "User-Agent": _USER_AGENT, "Range": f"bytes={start}-{end}"})
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as exc:
        exc.close()
        raise Unread(UNREACHABLE if exc.code >= 500 else UNREADABLE,
                     f"HTTP {exc.code}") from exc
    except Exception as exc:  # noqa: BLE001 — URLError, timeouts, resets
        raise Unread(UNREACHABLE, str(exc)) from exc
    try:
        if resp.status != 206:
            raise Unread(UNREADABLE, f"no ranged read (HTTP {resp.status})")
        while True:
            try:
                piece = resp.read(_PIECE)
            except Exception as exc:  # noqa: BLE001
                raise Unread(UNREACHABLE, str(exc)) from exc
            if not piece:
                return
            yield piece
    finally:
        resp.close()


def _cache_path(cache_dir: str, layer: str, tile: str, csz: int) -> str:
    # The compressed size in the name: an index rebuilt from a changed zip
    # never reads a piece kept from the old one.
    return os.path.join(cache_dir, f"{layer}_{tile}_{csz}.z")


def _compressed(url: str, tile: str, layer: str, data: int, csz: int, *,
                cache_dir: Optional[str], stream: Callable) -> Iterable[bytes]:
    """A tile's compressed bytes in order: what is kept first, then the rest
    from the server, each piece kept as it comes."""
    path = _cache_path(cache_dir, layer, tile, csz) if cache_dir else None
    have = 0
    if path and os.path.exists(path):
        with open(path, "rb") as fh:
            while True:
                piece = fh.read(1 << 20)
                if not piece:
                    break
                have += len(piece)
                yield piece
    if have >= csz:
        return
    out = open(path, "ab") if path else None
    pieces = stream(url, data + have, data + csz - 1)
    try:
        for piece in pieces:
            if out is not None:
                out.write(piece)
            yield piece
    finally:
        close = getattr(pieces, "close", None)
        if close is not None:
            close()                          # hang up: the rest is not needed
        if out is not None:
            out.close()


def _rows(pieces: Iterable[bytes], first: int, last: int, survey: Survey
          ) -> bytes:
    """Rows ``first``..``last`` of a tile's image, inflating its compressed
    bytes from the start and stopping past the last."""
    lay = survey.layout
    header, row_bytes = int(lay["header"]), int(lay["row_bytes"])
    start, stop = header + first * row_bytes, header + (last + 1) * row_bytes
    inflate = zlib.decompressobj(-15)
    head, kept, pos = b"", bytearray(), 0
    for piece in pieces:
        try:
            raw = inflate.decompress(piece)
        except zlib.error as exc:
            raise Unread(UNREADABLE, f"inflate: {exc}") from exc
        if pos < 8:
            head += raw[:8 - pos]
        lo, hi = max(start, pos), min(stop, pos + len(raw))
        if hi > lo:
            kept += raw[lo - pos:hi - pos]
        pos += len(raw)
        if pos >= stop:
            break
    # Every tile's TIFF names where its directory is in its first 8 bytes:
    # straight after the rows, as the index's checked tile had it. A tile
    # laid out otherwise is not read as if it were.
    if (len(head) < 8 or head[:4] != b"II*\x00"
            or struct.unpack("<I", head[4:8])[0]
            != header + survey.pixels * row_bytes):
        raise Unread(UNREADABLE, "a tile not laid out as the index says")
    if len(kept) < stop - start:
        raise Unread(UNREADABLE, "a tile ended early")
    return bytes(kept)


def read_tile(survey: Survey, key: tuple, layer: str, rows: tuple,
              cols: tuple, *, cache_dir: Optional[str],
              stream: Callable) -> "np.ndarray":
    """A tile's heights over rows ``rows[0]..rows[1]`` and columns
    ``cols[0]..cols[1]`` (inclusive, row 0 the tile's north), NaN where the
    survey has none."""
    data, csz = survey.tiles[key][layer]
    name = f"{key[0]:03d}_{key[1]:03d}"
    pieces = _compressed(survey.urls[layer], name, layer, data, csz,
                         cache_dir=cache_dir, stream=stream)
    try:
        raw = _rows(pieces, rows[0], rows[1], survey)
    finally:
        pieces.close()
    px = survey.pixels
    a = np.frombuffer(raw, dtype=survey.layout.get("dtype", "<f4")).reshape(
        rows[1] - rows[0] + 1, px)[:, cols[0]:cols[1] + 1].astype(np.float32)
    nodata = float(survey.layout.get("nodata", float("nan")))
    if not math.isnan(nodata):
        a[a <= nodata + 1.0] = np.nan
    return a


def window_for(survey: Survey, bbox: dict, margin_m: float = 0.0) -> tuple:
    """The bbox (and a margin) on the survey's whole grid, as cell indices
    ``(j0, j1, g0, g1)``: columns from the west, rows from the south, each
    run starting on an even cell and ending on an odd one so that cells pool
    in whole pairs."""
    xs, ys = [], []
    for lat in (bbox["south"], bbox["north"]):
        for lng in (bbox["west"], bbox["east"]):
            x, y = survey.grid_xy(lat, lng)
            xs.append(x)
            ys.append(y)
    cell = survey.cell
    jx = lambda x: (x - survey.west) / cell - 0.5        # noqa: E731
    gy = lambda y: (y - survey.south) / cell - 0.5       # noqa: E731
    j0 = math.floor(jx(min(xs) - margin_m))
    j1 = math.ceil(jx(max(xs) + margin_m))
    g0 = math.floor(gy(min(ys) - margin_m))
    g1 = math.ceil(gy(max(ys) + margin_m))
    j0 -= j0 % POOL
    g0 -= g0 % POOL
    j1 += POOL - 1 - j1 % POOL
    g1 += POOL - 1 - g1 % POOL
    return j0, j1, g0, g1


def _pool(a, how):
    h, w = a.shape[0] // POOL, a.shape[1] // POOL
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)   # all-NaN pairs
        return how(a[:h * POOL, :w * POOL].reshape(h, POOL, w, POOL),
                   axis=(1, 3)).astype(np.float32)


def read(bbox: dict, survey: Survey, *, cache_dir: Optional[str] = None,
         stream: Callable = None, margin_m: float = MARGIN_M,
         layers: tuple = (SURFACE, GROUND)) -> Heights:
    """Height above the ground over ``bbox`` and ``margin_m`` round it.
    ``layers=(GROUND,)`` reads the bare ground alone (half the fetching).
    Raises :class:`Unread`."""
    if not _HAVE_NUMPY:
        raise Unread(UNREADABLE, "numpy is missing")
    layers = tuple(layers)
    if GROUND not in layers:
        raise ValueError("every read measures from the ground")
    stream = stream or http_stream
    j0, j1, g0, g1 = window_for(survey, bbox, margin_m)
    cols, rows = j1 - j0 + 1, g1 - g0 + 1
    if rows // POOL > MAX_CELLS or cols // POOL > MAX_CELLS:
        raise Unread(TOO_BIG, f"{rows // POOL} x {cols // POOL} cells")
    px = survey.pixels
    jobs = []
    for c in range(j0 // px, j1 // px + 1):
        for r in range(g0 // px, g1 // px + 1):
            if (c, r) not in survey.tiles:
                continue
            ja, jb = max(j0, c * px) - c * px, min(j1, c * px + px - 1) - c * px
            ga, gb = max(g0, r * px), min(g1, r * px + px - 1)
            # Rows in a tile count from its north edge.
            ia, ib = px - 1 - (gb - r * px), px - 1 - (ga - r * px)
            out_r = g1 - gb                 # the window's row of the tile's ia
            out_c = c * px + ja - j0
            for layer in layers:
                jobs.append((layer, (c, r), (ia, ib), (ja, jb), out_r, out_c))
    if not jobs:
        raise Unread(NOT_COVERED, "no tile")
    if cache_dir:
        os.makedirs(cache_dir, exist_ok=True)

    def one(job):
        layer, key, rr, cc, _r, _c = job
        return read_tile(survey, key, layer, rr, cc, cache_dir=cache_dir,
                         stream=stream)

    # Every tile and both layers at once: they are separate files.
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(min(8, len(jobs))) as pool:
        blocks = list(pool.map(one, jobs))
    grids = {layer: np.full((rows, cols), np.nan, np.float32)
             for layer in layers}
    for (layer, _k, _rr, _cc, out_r, out_c), a in zip(jobs, blocks):
        grids[layer][out_r:out_r + a.shape[0], out_c:out_c + a.shape[1]] = a
    ground = _pool(grids[GROUND], np.nanmean)
    nd = top = None
    if SURFACE in grids:
        nd = _pool(grids[SURFACE], np.nanmean) - ground
        top = _pool(grids[SURFACE], np.nanmax) - ground
    if np.isnan(ground if nd is None else nd).mean() > _EMPTY_SHARE:
        raise Unread(NOT_COVERED, "mostly outside the survey")
    cell = survey.cell
    return Heights(nd=nd, top=top,
                   x0=survey.west + (j0 + POOL / 2) * cell,
                   y_top=survey.south + (g1 + 1 - POOL / 2) * cell,
                   cell=cell * POOL, survey=survey, bbox=dict(bbox),
                   ground=ground)


def read_why(bbox: dict, survey: Survey, **kw) -> tuple:
    """``(Heights, "")`` or ``(None, reason)``; never raises."""
    try:
        return read(bbox, survey, **kw), ""
    except Unread as exc:
        log.info("LiDAR not read: %s (%s)", exc.reason, exc.detail)
        if exc.reason == UNREADABLE and kw.get("cache_dir"):
            forget(kw["cache_dir"])          # a bad kept piece: start again
        return None, exc.reason
    except Exception:  # noqa: BLE001 — a reader bug must not end the scan
        log.exception("LiDAR read failed")
        return None, UNREADABLE


def forget(cache_dir: str) -> None:
    """Delete what is kept (a piece that would not inflate)."""
    try:
        for name in os.listdir(cache_dir):
            if name.endswith(".z"):
                os.remove(os.path.join(cache_dir, name))
    except OSError:
        pass


def cache_dir() -> str:
    """Where tiles are kept: the data folder's ``lidar`` (D2)."""
    from src.user_paths import user_data_dir
    return os.path.join(user_data_dir(), "lidar")


def reason_words(reason: str, survey: Optional[Survey] = None) -> str:
    """Why the LiDAR gave nothing, for the status line."""
    whose = survey.name if survey is not None else "the LiDAR"
    return {
        UNREACHABLE: f"couldn't reach {whose} (offline, or its server did "
                     "not answer)",
        NOT_COVERED: f"{whose} does not cover this place",
        UNREADABLE: f"{whose} sent a file this copy cannot read",
        TOO_BIG: "the area is too big to read: outline the yard and scan "
                 "again",
    }.get(reason, f"couldn't read {whose}")
