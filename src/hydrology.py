"""
hydrology.py — Where the water actually goes: D8 flow routing + accumulation.

Design principle P5 (perception is constructed — make invisible ecology
visible) — see docs/DESIGN_PHILOSOPHY.md. Rain is invisible on a flat map;
this module turns the site's elevation grid into the two things a designer
can act on (P8 — repair): where runoff *concentrates* (swale / rain-garden
sites, erosion risk) and where it *ponds* (moisture-loving beds, or a
drainage problem). Honesty note (P9): the result is only as fine as the DEM —
Edmonton's 0.5 m LiDAR contours resolve yard-scale flow; the 30 m Copernicus
DEM elsewhere shows broad drainage patterns, not the swale by your fence.

Pure Python, Qt-free, no network. Consumes the same elevation-grid dict the
slope ramp uses (``{"grid", "rows", "cols", "bbox"}``, row 0 = north edge,
col 0 = west edge — see terrain.py) and mirrors its cell-spacing derivation
so the water raster aligns cell-for-cell with the slope raster.

Method: priority-flood depression filling (Barnes et al. 2014, the epsilon
variant so filled flats still drain), then D8 steepest-descent receivers on
the filled surface, then a single high→low accumulation pass. O(n log n) in
grid cells; the grids here are ≤ 10,000 cells (terrain._MAX_GRID_CELLS).
"""

from __future__ import annotations

import heapq
import math
from typing import Optional

from src.terrain import bbox_size_m, encode_png_rgba

# A cell counts as "ponding" when the fill pass had to raise it by more than
# this depth (metres). Below it, treat as DEM noise rather than a basin.
PONDING_MIN_DEPTH_M = 0.05

# Tiny gradient imposed across filled flats so they drain to their spill
# point instead of stalling the D8 pass (Barnes' epsilon variant).
_FILL_EPS = 1e-6

# 8-neighbour offsets (dr, dc): N, NE, E, SE, S, SW, W, NW in grid terms
# (row 0 = north, so dr=-1 means north).
_D8 = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def _cell_size_m(elev: dict) -> tuple[float, float]:
    """(dx, dy) metres per cell — the exact derivation compute_slope_grid
    uses, so all terrain rasters stay aligned."""
    width_m, height_m = bbox_size_m(elev["bbox"])
    dx = width_m / max(1, elev["cols"] - 1)
    dy = height_m / max(1, elev["rows"] - 1)
    return dx, dy


def blocked_grid(rows: int, cols: int, blocked) -> Optional[list]:
    """``blocked`` (a set of ``(r, c)``) as a row-major grid of booleans, or
    ``None`` when nothing is blocked (V3.87)."""
    if not blocked:
        return None
    out = [[False] * cols for _ in range(rows)]
    for r, c in blocked:
        if 0 <= r < rows and 0 <= c < cols:
            out[r][c] = True
    return out


def passable(wall, r: int, c: int, dr: int, dc: int) -> bool:
    """Whether water may step from ``(r, c)`` by ``(dr, dc)``: never into a
    blocked cell, and never diagonally between two blocked cells, so a wall
    drawn on a slant holds (V3.87). ``wall`` is :func:`blocked_grid`'s."""
    if wall is None:
        return True
    if wall[r + dr][c + dc]:
        return False
    return not (dr and dc and wall[r + dr][c] and wall[r][c + dc])


def fill_depressions(elev: dict, blocked=None
                     ) -> tuple[list[list[float]], list[list[float]]]:
    """Priority-flood the grid from its border inward.

    Returns ``(filled, depth)``: the depression-filled surface (with the
    epsilon gradient across flats) and the per-cell fill depth in metres
    (``filled - original``, ≥ 0). Cells the flood raised are closed basins —
    where water would pond before spilling.

    ``blocked`` (V3.87, F297): cells water cannot enter (a building, a wall),
    as a set of ``(r, c)``. The flood goes round them, so water that meets a
    wall stands against it until it can spill round the end. A pocket the
    blocked cells close off entirely keeps its own heights and is ponding
    (its depth is reported as :data:`SEALED_DEPTH_M`); a blocked cell is left
    at its own height with no depth.
    """
    filled, depth, _sealed = _fill(elev, blocked)
    return filled, depth


def _fill(elev: dict, blocked=None) -> tuple:
    """:func:`fill_depressions`, and the set of cells in the pockets the
    blocked cells close off on every side (V3.87)."""
    grid = elev["grid"]
    rows, cols = elev["rows"], elev["cols"]
    wall = blocked_grid(rows, cols, blocked)
    filled = [[0.0] * cols for _ in range(rows)]
    visited = [[False] * cols for _ in range(rows)]
    heap: list = []

    for r in range(rows):
        for c in range(cols):
            if r in (0, rows - 1) or c in (0, cols - 1):
                if wall is not None and wall[r][c]:
                    continue
                visited[r][c] = True
                filled[r][c] = float(grid[r][c])
                heapq.heappush(heap, (filled[r][c], r, c))

    while heap:
        z, r, c = heapq.heappop(heap)
        for dr, dc in _D8:
            nr, nc = r + dr, c + dc
            if nr < 0 or nr >= rows or nc < 0 or nc >= cols:
                continue
            if visited[nr][nc] or not passable(wall, r, c, dr, dc):
                continue
            visited[nr][nc] = True
            filled[nr][nc] = max(float(grid[nr][nc]), z + _FILL_EPS)
            heapq.heappush(heap, (filled[nr][nc], nr, nc))

    depth = [[max(0.0, filled[r][c] - float(grid[r][c])) for c in range(cols)]
             for r in range(rows)]
    sealed = set()
    if wall is not None:
        for r in range(rows):
            for c in range(cols):
                if not visited[r][c]:
                    filled[r][c] = float(grid[r][c])
                    depth[r][c] = 0.0 if wall[r][c] else SEALED_DEPTH_M
                    if not wall[r][c]:
                        sealed.add((r, c))
    return filled, depth, sealed


def d8_receivers(filled: list[list[float]], rows: int, cols: int,
                 dx: float, dy: float, blocked=None
                 ) -> list[list[Optional[tuple]]]:
    """Steepest-descent neighbour per cell on the filled surface.

    ``None`` where no neighbour is lower — after the epsilon fill that only
    happens on border cells, which drain off-grid, on a blocked cell, and at
    the bottom of a pocket the blocked cells close off. Never into a blocked
    cell, or diagonally between two (V3.87)."""
    diag = math.hypot(dx, dy)
    dist = {(-1, 0): dy, (1, 0): dy, (0, 1): dx, (0, -1): dx,
            (-1, 1): diag, (1, 1): diag, (1, -1): diag, (-1, -1): diag}
    wall = blocked_grid(rows, cols, blocked)
    out: list[list[Optional[tuple]]] = [[None] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if wall is not None and wall[r][c]:
                continue
            best = 0.0
            best_rc = None
            z = filled[r][c]
            for dr, dc in _D8:
                nr, nc = r + dr, c + dc
                if nr < 0 or nr >= rows or nc < 0 or nc >= cols:
                    continue
                if not passable(wall, r, c, dr, dc):
                    continue
                drop = (z - filled[nr][nc]) / dist[(dr, dc)]
                if drop > best:
                    best = drop
                    best_rc = (nr, nc)
            out[r][c] = best_rc
    return out


def flow_accumulation(elev: dict, blocked=None, extra=None) -> dict:
    """The public entry point: route the grid's rain downhill.

    ``blocked`` (V3.87, F297): cells water cannot enter, a set of ``(r, c)``
    (a building's outline, a wall: :func:`cells_in_ring`,
    :func:`cells_along`); they gather nothing, and the water goes round them.
    ``extra``: ``{(r, c): m²}`` of more ground's water arriving at a cell (a
    roof's, at the foot of its downspout). Without either, the answer is the
    one this function has always given.

    Returns::

        {"accum":     [[m² of upstream area draining through each cell]],
         "receivers": [[(r, c) | None]],
         "ponding":   [[bool]]  (fill depth > PONDING_MIN_DEPTH_M),
         "depth":     [[m the fill raised each cell]] (V3.87),
         "sealed":    {(r, c)} in pockets closed off on every side (V3.87),
         "cell_area_m2": float,
         "n_ponding": int}
    """
    rows, cols = elev["rows"], elev["cols"]
    dx, dy = _cell_size_m(elev)
    cell_area = dx * dy

    filled, depth, sealed = _fill(elev, blocked)
    receivers = d8_receivers(filled, rows, cols, dx, dy, blocked)

    wall = blocked_grid(rows, cols, blocked)
    accum = [[0.0 if wall is not None and wall[r][c] else cell_area
              for c in range(cols)] for r in range(rows)]
    for (r, c), m2 in (extra or {}).items():
        if 0 <= r < rows and 0 <= c < cols and accum[r][c] > 0:
            accum[r][c] += float(m2)
    order = sorted(((filled[r][c], r, c)
                    for r in range(rows) for c in range(cols)),
                   reverse=True)
    for _z, r, c in order:
        rec = receivers[r][c]
        if rec is not None:
            accum[rec[0]][rec[1]] += accum[r][c]

    ponding = [[depth[r][c] > PONDING_MIN_DEPTH_M for c in range(cols)]
               for r in range(rows)]
    return {
        "accum": accum,
        "receivers": receivers,
        "ponding": ponding,
        "depth": depth,
        "sealed": sealed,
        "cell_area_m2": cell_area,
        "n_ponding": sum(1 for row in ponding for v in row if v),
    }


# ── Round what stands on the ground (V3.87, F297) ────────────────────────────
# The heights are bare earth: the City's contours are drawn with the houses
# taken out, so a path read off them alone runs through a house, a garage and
# the neighbour's house as if they were not there (the owner, V3.87). These
# read the heights onto a finer grid and mark the cells a building, a wall or
# anything solid stands on, which flow_accumulation then routes round.

#: The routing grid's step, metres: fine enough that the gap between two
#: houses (1.2 m side yards, so about 2.4 m, and less where a footprint was
#: drawn a little large) stays open, and a half-metre object is in it. The
#: heights between their own cells (3 m from the City's contours) are read
#: straight across, which adds no detail to the ground, only to what stands
#: on it.
ROUTE_STEP_M = 0.5
#: A routing grid holds at most this many cells; a larger box is routed at a
#: step doubled until it fits.
ROUTE_MAX_CELLS = 80_000
#: The depth a pocket closed off on every side is said to stand at: it has
#: no way out, so it is ponding whatever its heights.
SEALED_DEPTH_M = 1.0


def routing_grid(elev: dict, step_m: float = ROUTE_STEP_M,
                 max_cells: int = ROUTE_MAX_CELLS) -> dict:
    """``elev`` read at ``step_m`` over the same box: each cell's height
    between the four of ``elev``'s around it (bilinear). Returned as it is
    when it is already as fine. The result carries ``step_m``."""
    width_m, height_m = bbox_size_m(elev["bbox"])
    src_dx, src_dy = _cell_size_m(elev)
    step = float(step_m)
    while (int(round(width_m / step)) + 1) * (int(round(height_m / step))
                                              + 1) > max_cells:
        step *= 2.0
    if step >= min(src_dx, src_dy) - 1e-9:
        return dict(elev, step_m=min(src_dx, src_dy))
    cols = max(2, int(round(width_m / step)) + 1)
    rows = max(2, int(round(height_m / step)) + 1)
    src = elev["grid"]
    sr, sc = elev["rows"], elev["cols"]

    def axis(n_new, n_old):
        out = []
        for i in range(n_new):
            f = i * (n_old - 1) / max(1, n_new - 1)
            i0 = min(int(f), n_old - 1)
            i1 = min(i0 + 1, n_old - 1)
            out.append((i0, i1, f - i0))
        return out

    ra, ca = axis(rows, sr), axis(cols, sc)
    grid = []
    for r0, r1, ty in ra:
        top, bot = src[r0], src[r1]
        row = []
        for c0, c1, tx in ca:
            a = top[c0] + (top[c1] - top[c0]) * tx
            b = bot[c0] + (bot[c1] - bot[c0]) * tx
            row.append(float(a + (b - a) * ty))
        grid.append(row)
    return dict(elev, grid=grid, rows=rows, cols=cols, step_m=step)


def cell_at(elev: dict, lat: float, lng: float) -> Optional[tuple]:
    """The ``(r, c)`` nearest ``(lat, lng)``, ``None`` outside the box."""
    b = elev["bbox"]
    rows, cols = elev["rows"], elev["cols"]
    if not (b["south"] <= lat <= b["north"] and b["west"] <= lng <= b["east"]):
        return None
    r = round((b["north"] - lat) / (b["north"] - b["south"]) * (rows - 1))
    c = round((lng - b["west"]) / (b["east"] - b["west"]) * (cols - 1))
    return int(r), int(c)


def cell_latlng(elev: dict, r: int, c: int) -> tuple:
    """``(lat, lng)`` of a cell's middle (row 0 the north edge)."""
    b = elev["bbox"]
    t = r / max(1, elev["rows"] - 1)
    u = c / max(1, elev["cols"] - 1)
    return (b["north"] - t * (b["north"] - b["south"]),
            b["west"] + u * (b["east"] - b["west"]))


def cells_in_ring(elev: dict, ring: list, edge_m: float = 0.0) -> set:
    """The cells whose middles are inside ``ring`` (``[lng, lat]``), read
    row by row, and with ``edge_m`` those within that distance of its edge
    (a cell whose middle is on a wall is the wall's)."""
    near = (cells_along(elev, ring, edge_m, joined=False)
            if edge_m > 0 and ring and len(ring) >= 2 else set())
    return _cells_in_ring(elev, ring) | near


def _cells_in_ring(elev: dict, ring: list) -> set:
    b = elev["bbox"]
    rows, cols = elev["rows"], elev["cols"]
    if not ring or len(ring) < 3:
        return set()
    lat_span = (b["north"] - b["south"]) or 1e-12
    lng_span = (b["east"] - b["west"]) or 1e-12
    pts = [(float(p[0]), float(p[1])) for p in ring]
    if pts[0] != pts[-1]:
        pts.append(pts[0])
    lo = min(p[1] for p in pts)
    hi = max(p[1] for p in pts)
    r_first = max(0, math.ceil((b["north"] - hi) / lat_span * (rows - 1)))
    r_last = min(rows - 1, math.floor((b["north"] - lo) / lat_span
                                      * (rows - 1)))
    out = set()
    for r in range(r_first, r_last + 1):
        lat = b["north"] - r / max(1, rows - 1) * lat_span
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if (y0 > lat) != (y1 > lat):
                xs.append(x0 + (lat - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for x_in, x_out in zip(xs[0::2], xs[1::2]):
            c0 = max(0, math.ceil((x_in - b["west"]) / lng_span * (cols - 1)))
            c1 = min(cols - 1, math.floor((x_out - b["west"]) / lng_span
                                          * (cols - 1)))
            out.update((r, c) for c in range(c0, c1 + 1))
    return out


def cells_along(elev: dict, line: list, half_width_m: float, *,
                joined: bool = True) -> set:
    """The cells whose middles are within ``half_width_m`` of a ``[lng, lat]``
    line, and, ``joined``, never fewer than a band one cell either side, so
    the cells it crosses are joined edge to edge (a wall holds, a swale is
    not stepped over)."""
    b = elev["bbox"]
    rows, cols = elev["rows"], elev["cols"]
    dx, dy = _cell_size_m(elev)
    reach = (max(float(half_width_m), 0.75 * max(dx, dy)) if joined
             else float(half_width_m))
    width_m, height_m = bbox_size_m(b)
    lng_span = (b["east"] - b["west"]) or 1e-12
    lat_span = (b["north"] - b["south"]) or 1e-12

    def xy(p):                     # metres east and south of the NW corner
        return ((float(p[0]) - b["west"]) / lng_span * width_m,
                (b["north"] - float(p[1])) / lat_span * height_m)

    pts = [xy(p) for p in line or []]
    out = set()
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        c_lo = max(0, math.floor((min(x0, x1) - reach) / dx))
        c_hi = min(cols - 1, math.ceil((max(x0, x1) + reach) / dx))
        r_lo = max(0, math.floor((min(y0, y1) - reach) / dy))
        r_hi = min(rows - 1, math.ceil((max(y0, y1) + reach) / dy))
        ex, ey = x1 - x0, y1 - y0
        d2 = ex * ex + ey * ey
        for r in range(r_lo, r_hi + 1):
            cy = r * dy
            for c in range(c_lo, c_hi + 1):
                cx = c * dx
                t = 0.0 if d2 <= 1e-12 else max(0.0, min(1.0, (
                    (cx - x0) * ex + (cy - y0) * ey) / d2))
                if math.hypot(cx - x0 - t * ex, cy - y0 - t * ey) <= reach:
                    out.add((r, c))
    return out


# ── Rendering: translucent blue accumulation raster ─────────────────────────
# Log-scaled: accumulation spans orders of magnitude, and the interesting
# structure (channels vs sheets) lives in the ratios. Cells with fewer than
# _MIN_UPSTREAM_CELLS upstream stay transparent so ridges don't tint.

_MIN_UPSTREAM_CELLS = 3.0

# (t upper bound in [0,1], RGBA) — light wash → channel blue; first match wins.
_WATER_RAMP = [
    (0.35, (100, 181, 246, 60)),
    (0.70, (33, 150, 243, 105)),
    (1.01, (13, 71, 161, 150)),
]
_PONDING_RGBA = (0, 137, 123, 160)     # teal — closed basin / ponding


def water_ramp_rgba(accum: list[list[float]], ponding: list[list[bool]],
                    cell_area_m2: float) -> tuple[bytes, int, int]:
    """Row-major RGBA bytes for the accumulation raster (mirrors
    terrain.slope_ramp_rgba's contract; feed to terrain.encode_png_rgba)."""
    h = len(accum)
    w = len(accum[0]) if h else 0
    floor = _MIN_UPSTREAM_CELLS * cell_area_m2
    max_a = max((v for row in accum for v in row), default=0.0)
    log_span = math.log(max_a / floor) if max_a > floor else 1.0
    out = bytearray(w * h * 4)
    for y, row in enumerate(accum):
        for x, a in enumerate(row):
            if ponding[y][x]:
                rgba = _PONDING_RGBA
            elif a <= floor or log_span <= 0:
                rgba = (0, 0, 0, 0)
            else:
                t = min(1.0, math.log(a / floor) / log_span)
                for upper, cand in _WATER_RAMP:
                    if t < upper:
                        rgba = cand
                        break
                else:
                    rgba = _WATER_RAMP[-1][1]
            i = (y * w + x) * 4
            out[i], out[i + 1], out[i + 2], out[i + 3] = rgba
    return bytes(out), w, h


def water_png(elev: dict, flow: dict) -> bytes:
    """Accumulation raster as PNG bytes, ready for the map image overlay."""
    rgba, w, h = water_ramp_rgba(flow["accum"], flow["ponding"],
                                 flow["cell_area_m2"])
    return encode_png_rgba(rgba, w, h)


# ── Rendering: sparse downhill arrows ────────────────────────────────────────

def flow_arrows(elev: dict, flow: dict, cap: int = 120) -> list[dict]:
    """A sparse lattice of downhill arrows for the map: at most ``cap``
    entries ``{"lat", "lng", "bearing", "strength"}`` (bearing = compass
    degrees the water moves toward; strength 0–1, log-scaled accumulation).
    Cells with little upstream area are skipped so ridges stay clean."""
    rows, cols = elev["rows"], elev["cols"]
    bbox = elev["bbox"]
    dx, dy = _cell_size_m(elev)
    accum, receivers = flow["accum"], flow["receivers"]
    cell_area = flow["cell_area_m2"]
    floor = _MIN_UPSTREAM_CELLS * cell_area
    max_a = max((v for row in accum for v in row), default=0.0)
    log_span = math.log(max_a / floor) if max_a > floor else 1.0

    stride = max(1, int(math.ceil(math.sqrt((rows * cols) / max(1, cap)))))
    lat_span = bbox["north"] - bbox["south"]
    lng_span = bbox["east"] - bbox["west"]

    out: list[dict] = []
    for r in range(stride // 2, rows, stride):
        for c in range(stride // 2, cols, stride):
            a = accum[r][c]
            rec = receivers[r][c]
            if rec is None or a <= floor or log_span <= 0:
                continue
            east_m = (rec[1] - c) * dx
            north_m = (r - rec[0]) * dy          # +row = south, so invert
            bearing = math.degrees(math.atan2(east_m, north_m)) % 360.0
            t = min(1.0, math.log(a / floor) / log_span)
            out.append({
                "lat": bbox["north"] - (r / max(1, rows - 1)) * lat_span,
                "lng": bbox["west"] + (c / max(1, cols - 1)) * lng_span,
                "bearing": round(bearing, 1),
                "strength": round(t, 3),
            })
            if len(out) >= cap:
                return out
    return out
