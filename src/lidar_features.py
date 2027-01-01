"""
lidar_features.py — buildings and trees measured from a city's LiDAR (V3.95,
F306).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

Given height above the ground on a grid of 0.4 or 0.5 m
(``city_lidar.Heights``), what stands there: each building's height, the roofs
no map has an outline for, and each tree's crown, all **measured**. The
thresholds below were read off blocks of the City of Edmonton's 2019 and 2025
surveys against the City's own tree points (the V3.95 plan's *Telling a roof
from a crown*).

* **A roof is planar** in the surface's mean. A plane fitted over a 2 to 2.5 m
  square leaves under about 0.1 m on a roof and 0.5 to 2.6 m in a crown. A
  roof is a connected stretch of cells over 2 m, most of them planar, of
  12 m² or more once grown back to its edge, its holes (chimneys, vents)
  filled. (In the highest returns a dense crown is as smooth as a roof: two
  of them were read as buildings.)
* **Outlines are fitted to the roofs.** An outline from the map is moved, as
  one, up to 6 m to where the LiDAR's roofs are, when that clearly fits better:
  OpenStreetMap's were 4.5 m off in one neighbourhood.
* **A building's height is its roof's top**, the 95th percentile of the planar
  cells inside it: what the shade and the 3D's gable read ``height_m`` as.
* **Crowns** grow down the highest returns from each top (marker-controlled
  flooding of a 0.6 m Gaussian), over canopy opened by a cell (anything
  narrower than about a metre and a half, a wire, a fence, a post, is not a
  crown). Two crowns are one where the canopy between them never dips below
  85% of the lower top, unless that would make one crown wider than 0.6 times
  its height. A known trunk (a city's inventory) is a crown of its own and is
  never merged with another. A crown is what it floods within that width; one
  under 4 m² is not a tree. Its width is its area's circle. Nothing grows
  on a roof, inside a building's outline, or within 0.4 m of either.
* **Evergreen or deciduous** is the city's own canopy map's, where it has one:
  the class of most of the crown's cells the map classes, which agreed with
  the species of 88% of the City's trees (a young conifer is the usual miss).
  The map's polygons cover only part of most crowns (half, in one block), so
  even a crown it classes a sliver of takes that class: asking for more lost
  right answers and fixed none.

Qt-free; numpy.
"""

from __future__ import annotations

import heapq
import math
from typing import Optional

from src.projection import metres_per_deg

try:
    import numpy as np
    _HAVE_NUMPY = True
except ImportError:  # pragma: no cover
    _HAVE_NUMPY = False

#: Anything lower is the ground, a fence or a parked car.
MIN_HEIGHT_M = 2.0
#: A mapped bridge running this far across a roof of the LiDAR's own makes
#: it a deck (V3.96).
BRIDGE_CROSSING_M = 2.0
#: A roof: the plane fit's residual, its planar share, its least area.
ROOF_RESIDUAL_M = 0.25
ROOF_PLANAR_SHARE = 0.6
ROOF_MIN_M2 = 12.0
#: How far an outline may be moved onto the roofs, and how much better the
#: fit must be to move it.
FIT_REACH_M = 6.0
FIT_GAIN = 0.05
#: Crowns: the smoothing, the dip that parts two tops, the widest crown for a
#: height, the least crown, how far a trunk point snaps to its canopy.
SMOOTH_M = 0.6
CROWN_DIP = 0.15
CROWN_WIDTH_PER_HEIGHT = 0.6
CROWN_MIN_M2 = 4.0
SEED_SNAP_M = 1.0
#: How far past a roof nothing grows: the gutter and the wall's returns. A
#: roof grown back to its edge (:func:`roofs`) is its eaves already; a metre
#: past it cut a 16 m elm overhanging a house.
EAVE_M = 0.4


# ── Grid helpers ─────────────────────────────────────────────────────────────

def _box_mean(a, r: int):
    """Mean over a (2r+1)-square, edges replicated (summed-area table)."""
    k = 2 * r + 1
    p = np.pad(a.astype(np.float64), r, mode="edge")
    c = np.pad(p.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    h, w = a.shape
    return (c[k:k + h, k:k + w] - c[:h, k:k + w] - c[k:k + h, :w]
            + c[:h, :w]) / (k * k)


def _gaussian(a, sigma_px: float):
    r = max(1, int(math.ceil(3 * sigma_px)))
    x = np.arange(-r, r + 1, dtype=np.float64)
    k = np.exp(-x * x / (2 * sigma_px * sigma_px))
    k /= k.sum()
    h, w = a.shape
    p = np.pad(a, ((0, 0), (r, r)), mode="edge")
    b = sum(k[i] * p[:, i:i + w] for i in range(2 * r + 1))
    p = np.pad(b, ((r, r), (0, 0)), mode="edge")
    return sum(k[i] * p[i:i + h, :] for i in range(2 * r + 1))


def plane_residual(z, r: int = 2):
    """The RMS left by a plane fitted over each (2r+1)-square."""
    off = np.arange(-r, r + 1, dtype=np.float64)
    k = 2 * r + 1
    p = np.pad(z.astype(np.float64), r, mode="edge")
    h, w = z.shape
    n = k * k
    mz = mzz = cx = cy = 0.0
    for i in range(k):
        for j in range(k):
            v = p[i:i + h, j:j + w]
            mz = mz + v
            mzz = mzz + v * v
            cx = cx + off[j] * v
            cy = cy + off[i] * v
    mz, mzz, cx, cy = mz / n, mzz / n, cx / n, cy / n
    var_off = float((off ** 2).mean())
    res = mzz - mz * mz - (cx * cx + cy * cy) / var_off
    return np.sqrt(np.clip(res, 0.0, None))


def label(mask):
    """4-connected components: ``(labels, count)``."""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    n = 0
    for y, x in zip(*np.nonzero(mask)):
        if lab[y, x]:
            continue
        n += 1
        lab[y, x] = n
        stack = [(y, x)]
        while stack:
            cy, cx = stack.pop()
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1),
                           (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] \
                        and not lab[ny, nx]:
                    lab[ny, nx] = n
                    stack.append((ny, nx))
    return lab, n


def fill_holes(mask):
    """``mask`` with every enclosed gap filled."""
    lab, _n = label(~mask)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0],
                                     lab[:, -1]]))
    return mask | ((lab > 0) & ~np.isin(lab, edge))


def _dilate(mask, r: int):
    return _box_mean(mask, r) > 1e-9 if r > 0 else mask


# ── Roofs and outlines ───────────────────────────────────────────────────────

#: The plane fit's half-window, in cells: a fit straddling a roof's edge is
#: never clean, so a roof's planar cells stop this far inside its edge.
_FIT_R = 2


def roofs(nd, cell: float = 0.5) -> tuple:
    """``(roof cells, [one mask a roof], planar cells)``. Each roof is grown
    back to its edge (:data:`_FIT_R`) before its area is weighed: without it a
    single garage read 10 m² and was no building, and every roof drew 1.6 m
    narrower than it is."""
    z = np.nan_to_num(nd, nan=0.0)
    raised = z >= MIN_HEIGHT_M
    planar = (plane_residual(z, _FIT_R) < ROOF_RESIDUAL_M) & raised
    cand = raised & (_box_mean(planar, _FIT_R) >= 0.5)
    lab, n = label(cand)
    union = np.zeros(z.shape, bool)
    out = []
    min_cells = ROOF_MIN_M2 / (cell * cell)
    h, w = z.shape
    for i in range(1, n + 1):
        m = lab == i
        if planar[m].mean() < ROOF_PLANAR_SHARE:
            continue
        ys, xs = np.nonzero(m)
        y0, y1 = max(0, ys.min() - _FIT_R), min(h, ys.max() + 1 + _FIT_R)
        x0, x1 = max(0, xs.min() - _FIT_R), min(w, xs.max() + 1 + _FIT_R)
        grown = fill_holes(_dilate(m[y0:y1, x0:x1], _FIT_R)
                           & raised[y0:y1, x0:x1])
        if grown.sum() < min_cells:
            continue
        whole = np.zeros_like(m)
        whole[y0:y1, x0:x1] = grown
        union |= whole
        out.append(whole)
    return union, out, planar


def ring_mask(heights, ring_lnglat: list, shape: tuple) -> "np.ndarray":
    """The cells whose centres fall inside a ``[[lng, lat], …]`` ring."""
    pts = [heights.rowcol(lat, lng) for lng, lat in ring_lnglat]
    rows = np.array([p[0] for p in pts])
    cols = np.array([p[1] for p in pts])
    h, w = shape
    r0, r1 = max(0, int(rows.min())), min(h, int(math.ceil(rows.max())) + 1)
    c0, c1 = max(0, int(cols.min())), min(w, int(math.ceil(cols.max())) + 1)
    out = np.zeros(shape, bool)
    if r0 >= r1 or c0 >= c1:
        return out
    yy, xx = np.mgrid[r0:r1, c0:c1].astype(np.float64)
    inside = np.zeros(yy.shape, bool)
    for k in range(len(rows) - 1):
        ya, xa, yb, xb = rows[k], cols[k], rows[k + 1], cols[k + 1]
        if ya == yb:
            continue
        crosses = (ya > yy) != (yb > yy)
        inside ^= crosses & (xx < (xb - xa) * (yy - ya) / (yb - ya) + xa)
    out[r0:r1, c0:c1] = inside
    return out


def line_mask(heights, line_lnglat: list, shape: tuple) -> "np.ndarray":
    """The cells a ``[[lng, lat], …]`` line passes through (sampled every
    quarter cell along each stretch)."""
    out = np.zeros(shape, bool)
    h, w = shape
    pts = [heights.rowcol(lat, lng) for lng, lat in line_lnglat]
    for (ra, ca), (rb, cb) in zip(pts, pts[1:]):
        steps = max(1, int(math.ceil(4 * max(abs(rb - ra), abs(cb - ca)))))
        t = np.linspace(0.0, 1.0, steps + 1)
        rr = np.floor(ra + (rb - ra) * t).astype(int)
        cc = np.floor(ca + (cb - ca) * t).astype(int)
        ok = (rr >= 0) & (rr < h) & (cc >= 0) & (cc < w)
        out[rr[ok], cc[ok]] = True
    return out


def _shifted(mask, dy: int, dx: int):
    out = np.zeros_like(mask)
    h, w = mask.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else \
        (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else \
        (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = mask[ys, xs]
    return out


def fit_outlines(outlines_mask, raised, cell: float = 0.5) -> tuple:
    """``(rows, cols)`` to move the outlines by so they sit on the raised
    cells, or ``(0, 0)`` when no move fits clearly better (``FIT_GAIN``).
    Tried every other cell out to ``FIT_REACH_M``, then each cell round the
    best."""
    total = int(outlines_mask.sum())
    if not total:
        return 0, 0
    reach = int(FIT_REACH_M / cell)

    def score(dy, dx):
        m = _shifted(outlines_mask, dy, dx) if (dy or dx) else outlines_mask
        return (m & raised).sum() / max(1, m.sum())

    base = score(0, 0)
    best = (base, 0, 0)
    for dy in range(-reach, reach + 1, 2):
        for dx in range(-reach, reach + 1, 2):
            got = score(dy, dx)
            if got > best[0]:
                best = (got, dy, dx)
    _s, by, bx = best
    for dy in range(by - 1, by + 2):
        for dx in range(bx - 1, bx + 2):
            if abs(dy) <= reach and abs(dx) <= reach:
                got = score(dy, dx)
                if got > best[0]:
                    best = (got, dy, dx)
    if best[0] - base < FIT_GAIN:
        return 0, 0
    return best[1], best[2]


def roof_height(nd, inside, planar) -> Optional[float]:
    """A building's height: the top of its roof, or ``None`` when the LiDAR
    saw no roof inside it (one put up since the survey, or a shed under a
    tree, whose heights are the tree's). ``planar``: the cells of roofs."""
    z = np.nan_to_num(nd, nan=0.0)
    flat = inside & planar & (z >= 1.0)
    if flat.sum() < 8:
        return None                          # no roof seen: under a crown
    vals = z[flat]
    top = float(np.percentile(vals, 95))
    return round(top, 1) if top >= MIN_HEIGHT_M else None


#: A roof's form (V4.17, F331): flat when it falls less than this, metres a
#: metre (V5.13, F465: it went by how far its cells span from low to high, under
#: 0.6 m, and a single garage at an ordinary 4 in 12 spans 0.5); its ridge is
#: the cells within this share of the span from the top; a gable when the ridge
#: runs at least this share of the roof's length along it (a hip's stops short
#: by its hips).
ROOF_FLAT_SLOPE = 0.12
ROOF_RIDGE_SHARE = 0.2
ROOF_GABLE_RUN = 0.75
#: Its fields, kept on the building (``osm_features``, ``scan_sources``) and
#: read by the 3D (``scene_site.roof_for``). The last is the building's low
#: parts (V5.36, ``src/low_roofs.py``; read by ``src/house_parts.py`` alone),
#: an empty list where there are none; the others then say the roof of the rest.
ROOF_KEYS = ("roof_form", "roof_ridge_deg", "roof_rise_m", "roof_parts")


def _slope(z, on, cell: float) -> float:
    """How steep the surface is over the cells ``on``, metres a metre: the
    middle one of them, each read across the two beside it."""
    rows, cols = np.gradient(z, cell)
    whole = on & (_box_mean(on, 1) > 1 - 1e-9)     # none on the roof's own edge
    return float(np.median(np.hypot(rows, cols)[whole if whole.sum() >= 8
                                                else on]))


def roof_shape(nd, inside, planar, cell: float) -> Optional[dict]:
    """A measured roof's form, ``{"roof_form": "flat" | "gable" | "hip",
    "roof_ridge_deg": bearing of the ridge (0 to 180, clockwise from grid
    north; a flat roof has none), "roof_rise_m": eave to top}``, or ``None``
    where the survey saw too little of it. Read off the surface's mean over
    the roof's planar cells (V4.17, F331): the 5th to 95th percentile is its
    rise, the long axis of its highest cells its ridge."""
    z = np.nan_to_num(nd, nan=0.0)
    on = inside & planar & (z >= 1.0)
    if on.sum() < 8:
        return None
    vals = z[on]
    low, top = (float(v) for v in np.percentile(vals, [5, 95]))
    span = top - low
    if _slope(z, on, cell) < ROOF_FLAT_SLOPE:
        return {"roof_form": "flat", "roof_rise_m": round(max(span, 0.0), 1)}
    rr, cc = np.nonzero(on & (z >= top - ROOF_RIDGE_SHARE * span))
    if len(rr) < 3:
        return None
    east, north = cc * cell, -rr * cell
    cov = np.cov(np.vstack([east - east.mean(), north - north.mean()]))
    w, v = np.linalg.eigh(cov)
    ax, ay = v[:, int(np.argmax(w))]               # east, north of the axis
    bearing = math.degrees(math.atan2(ax, ay)) % 180.0
    # How far the ridge runs against the whole roof, along the ridge.
    ar, ac = np.nonzero(inside)
    along = lambda e, n: e * ax + n * ay           # noqa: E731
    roof_run = np.ptp(along(ac * cell, -ar * cell)) + cell
    ridge_run = np.ptp(along(east, north)) + cell
    form = "gable" if ridge_run >= ROOF_GABLE_RUN * roof_run else "hip"
    return {"roof_form": form, "roof_ridge_deg": round(bearing, 0),
            "roof_rise_m": round(span, 1)}


def rectangle(mask) -> list:
    """The smallest rectangle round a mask's cells, as four ``(row, col)``
    corners: a roof's outline when no map has one (the 3D gives a
    four-corner house a gable)."""
    ys, xs = np.nonzero(mask)
    pts = np.column_stack([xs, ys]).astype(np.float64)
    # Cell corners, not centres, so a one-cell-wide roof has width.
    pts = np.concatenate([pts + d for d in
                          ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))])
    best = None
    for deg in range(0, 90, 2):
        t = math.radians(deg)
        rot = np.array([[math.cos(t), -math.sin(t)],
                        [math.sin(t), math.cos(t)]])
        r = pts @ rot
        lo, hi = r.min(0), r.max(0)
        area = float(np.prod(hi - lo))
        if best is None or area < best[0]:
            best = (area, rot, lo, hi)
    _a, rot, lo, hi = best
    corners = np.array([[lo[0], lo[1]], [hi[0], lo[1]], [hi[0], hi[1]],
                        [lo[0], hi[1]]]) @ rot.T
    return [(float(y), float(x)) for x, y in corners]


# ── Crowns ───────────────────────────────────────────────────────────────────

_NEIGHBOURS = ((-1, 0), (1, 0), (0, -1), (0, 1),
               (-1, -1), (-1, 1), (1, -1), (1, 1))


def _opened(mask, r: int):
    """``mask`` without what is narrower than ``2r + 1`` cells."""
    return _dilate(_box_mean(mask, r) > 1 - 1e-9, r)


def crowns(nd, blocked, seeds=(), *, min_height_m: float = MIN_HEIGHT_M,
           cell: float = 0.5) -> list:
    """Each tree's crown: ``{"row", "col", "height_m", "crown_m2",
    "radius_m", "seed", "cells"}`` (``seed`` is what was passed with a seed,
    else ``None``; ``cells`` the crown's ``(rows, cols)``). ``seeds`` are
    ``(row, col, anything)``: known trunks. ``nd``: the highest returns."""
    z = np.where(np.isnan(nd), 0.0, nd)
    sm = _gaussian(np.where(blocked, 0.0, z), SMOOTH_M / cell)
    canopy = _opened((z >= min_height_m) & ~blocked, 1)
    h, w = z.shape
    lab = np.zeros((h, w), np.int32)
    tops, is_seed, heap = [], [False], []
    taken = []
    snap = max(1, int(round(SEED_SNAP_M / cell)))
    for r, c, what in seeds:
        r, c = int(round(r)), int(round(c))
        r0, r1 = max(0, r - snap), min(h, r + snap + 1)
        c0, c1 = max(0, c - snap), min(w, c + snap + 1)
        if r0 >= r1 or c0 >= c1:
            continue
        win = np.where(canopy[r0:r1, c0:c1], sm[r0:r1, c0:c1], -1.0)
        if win.max() < min_height_m:
            continue
        dr, dc = np.unravel_index(int(np.argmax(win)), win.shape)
        r, c = r0 + int(dr), c0 + int(dc)
        if lab[r, c]:
            continue
        tops.append((r, c, what))
        is_seed.append(True)
        lab[r, c] = len(tops)
        heapq.heappush(heap, (-sm[r, c], r, c))
        taken.append((r, c))
    peak = canopy & (sm >= min_height_m)
    p = np.pad(sm, 1, mode="edge")
    for dr, dc in _NEIGHBOURS:
        peak &= sm >= p[1 + dr:1 + dr + h, 1 + dc:1 + dc + w]
    ys, xs = np.nonzero(peak)
    near = 2 * snap + 1
    for i in np.argsort(-sm[ys, xs], kind="stable"):
        y, x = int(ys[i]), int(xs[i])
        if lab[y, x] or any(abs(y - a) <= near and abs(x - b) <= near
                            for a, b in taken):
            continue
        tops.append((y, x, None))
        is_seed.append(False)
        lab[y, x] = len(tops)
        heapq.heappush(heap, (-sm[y, x], y, x))
    saddle: dict = {}
    while heap:
        _neg, y, x = heapq.heappop(heap)
        here = lab[y, x]
        for dr, dc in _NEIGHBOURS:
            ny, nx = y + dr, x + dc
            if not (0 <= ny < h and 0 <= nx < w) or not canopy[ny, nx]:
                continue
            there = lab[ny, nx]
            if not there:
                lab[ny, nx] = here
                heapq.heappush(heap, (-sm[ny, nx], ny, nx))
            elif there != here:
                key = (min(here, there), max(here, there))
                saddle[key] = max(saddle.get(key, 0.0),
                                  float(min(sm[y, x], sm[ny, nx])))
    n = len(tops)
    parent = list(range(n + 1))
    area = np.bincount(lab.ravel(), minlength=n + 1).astype(float) * cell * cell
    top_h = [0.0] + [float(sm[y, x]) for y, x, _w in tops]
    seed = list(is_seed)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for (a, b), s in sorted(saddle.items(), key=lambda kv: -kv[1]):
        ra, rb = find(a), find(b)
        if ra == rb or (seed[ra] and seed[rb]):
            continue
        if s < min(top_h[ra], top_h[rb]) * (1 - CROWN_DIP):
            continue
        widest = CROWN_WIDTH_PER_HEIGHT * max(top_h[ra], top_h[rb])
        if area[ra] + area[rb] > math.pi * widest * widest:
            continue
        keep = ra if (seed[ra] or (not seed[rb] and top_h[ra] >= top_h[rb])) \
            else rb
        gone = rb if keep == ra else ra
        parent[gone] = keep
        area[keep] += area[gone]
    roots = np.array([find(i) for i in range(n + 1)])
    lab = roots[lab]
    out = []
    for root in np.unique(lab):
        if root == 0:
            continue
        y, x, what = tops[root - 1]
        cy, cx = np.nonzero(lab == root)
        d = np.hypot(cy - y, cx - x)
        rcap = max(1.0, CROWN_WIDTH_PER_HEIGHT * float(z[cy, cx].max())) / cell
        keep = d <= rcap
        a = float(keep.sum()) * cell * cell
        if a < CROWN_MIN_M2:
            continue
        out.append({"row": y, "col": x,
                    "height_m": round(float(z[cy[keep], cx[keep]].max()), 1),
                    "crown_m2": round(a, 1),
                    "radius_m": round(math.sqrt(a / math.pi), 1),
                    "seed": what, "cells": (cy[keep], cx[keep])})
    return out


# ── The whole yard ───────────────────────────────────────────────────────────

def _move_ring(ring: list, dy_m: float, dx_m: float) -> list:
    out = []
    for lng, lat in ring:
        m_lat, m_lng = metres_per_deg(lat)
        out.append([lng + dx_m / m_lng, lat + dy_m / m_lat])
    return out


def _foliage(cells, classes) -> Optional[str]:
    """Evergreen or deciduous by most of a crown's classed cells, or
    ``None`` where the canopy map classed none of them."""
    if classes is None:
        return None
    got = classes[cells]
    ever, dec = int((got == 2).sum()), int((got == 1).sum())
    if not ever and not dec:
        return None
    return "evergreen" if ever >= dec else "deciduous"


def classes_grid(heights, canopy: list, shape: tuple):
    """The canopy map's classes on the heights' grid: 0 unclassed, 1
    deciduous, 2 evergreen. ``canopy``: ``(ring [[lng, lat], …], foliage)``."""
    if not canopy:
        return None
    out = np.zeros(shape, np.int8)
    for ring, foliage in canopy:
        code = {"deciduous": 1, "evergreen": 2}.get(foliage)
        if code and len(ring) >= 4:
            out[ring_mask(heights, ring, shape)] = code
    return out


def _roof_of(heights, ring, top: float, inside, union, planar) -> dict:
    """A measured building's :data:`ROOF_KEYS`; ``top``, its height. Low parts
    only where it can be cut along them: the smallest rectangle round a garage
    the map leaves out takes in some of the house beside it, whose roof is then
    no part of this one's."""
    from src import house_parts, low_roofs
    parts, rest = low_roofs.read(heights, ring, union, planar)
    if parts and len(house_parts.bodies(
            {"height_m": top, house_parts.KEY: parts}, ring)) == 1:
        parts = []
    whole = rest if parts else roof_shape(heights.nd, inside, planar & union,
                                          heights.cell)
    return dict(whole or {}, roof_parts=parts)


def _lies_as_mapped(item: dict, outlines: list, moved: tuple,
                    gain: int) -> bool:
    """Whether an outline of the design's lies where the map has it now, and so
    makes the map's shift with the new ones, or where an earlier scan laid it
    (V5.36: one whose roof nobody had seen was moved again at every scan, and
    the map's copy of it put down once more). One the map has no copy of goes
    by its roof: ``gain``, how many more raised cells the shift would give it."""
    m_lat, m_lng = metres_per_deg(item["lat"])

    def off(east, north):
        return min((math.hypot((o["lng"] - item["lng"]) * m_lng + east,
                               (o["lat"] - item["lat"]) * m_lat + north)
                    for o in outlines if "seen" not in o), default=math.inf)
    as_mapped, as_laid = off(0.0, 0.0), off(*moved)
    return as_mapped < as_laid if min(as_mapped, as_laid) <= 2.0 else gain > 0


def measure(heights, outlines: list, seeds: list = (), *, canopy: list = (),
            bridges: list = (),
            min_height_m: float = MIN_HEIGHT_M) -> dict:
    """Buildings and trees over ``heights``.

    ``outlines``: building items from the map (``osm_features``' shape, each
    with a ``footprint`` ``[[lng, lat], …]``), measured and returned moved
    onto the roofs: one shift for the whole of them. One that is in the design
    already (it has a ``"seen"``) is measured with them and does not say what
    the shift is; it makes it only where it lies as the map has it
    (:func:`_lies_as_mapped`).
    ``seeds``: known trunks ``(lat, lng, anything)``.
    ``canopy``: a canopy map's ``(ring, "evergreen" | "deciduous")``.
    ``bridges``: the map's bridges, as lines ``[[lng, lat], …]``: a deck
    stands as high over a ravine as a roof over a lawn, so a roof of the
    LiDAR's own that a bridge crosses is no building (V3.96: the Mill Creek
    bridge was read as one 94 m long and 21 m tall).
    Returns ``{"buildings": items, "trees": crowns as items, "moved_m":
    (east, north)}``, only what stands in the yard the heights were read for
    (not their margin); a tree item carries ``"seed"`` when a trunk named it,
    and ``"foliage"`` when the canopy map classed it."""
    nd = heights.nd
    top_nd = heights.top if getattr(heights, "top", None) is not None else nd
    shape = nd.shape
    cell = heights.cell
    in_yard = getattr(heights, "in_yard", None) or (lambda lat, lng: True)
    union, roof_masks, planar = roofs(nd, cell)
    z = np.nan_to_num(nd, nan=0.0)
    masks = [ring_mask(heights, it["footprint"], shape) for it in outlines]
    every = np.zeros(shape, bool)
    for it, m in zip(outlines, masks):
        if "seen" not in it:
            every |= m
    raised = ((z >= MIN_HEIGHT_M) & _box_mean(planar, 1).astype(bool)) | union
    dy, dx = fit_outlines(every, raised, cell)
    moved = (dx * cell, -dy * cell)               # east, north in metres
    buildings, covered = [], np.zeros(shape, bool)
    for item, m in zip(outlines, masks):
        there = _shifted(m, dy, dx) if (dy or dx) else m
        moves = bool(dy or dx) and ("seen" not in item or _lies_as_mapped(
            item, outlines, moved, int((there & raised).sum())
            - int((m & raised).sum())))
        m = there if moves else m
        covered |= m
        got = dict(item)
        if moves:
            got["footprint"] = _move_ring(item["footprint"], moved[1],
                                          moved[0])
            m_lat, m_lng = metres_per_deg(item["lat"])
            got["lat"] = item["lat"] + moved[1] / m_lat
            got["lng"] = item["lng"] + moved[0] / m_lng
        # Only roofs' cells: a crown's smooth top is never one (a shed under
        # a tree read 12 m from its crown).
        top = roof_height(nd, m, planar & union)
        if top is not None:
            got["height_m"] = top
            got["height_measured"] = True
            got.update(_roof_of(heights, got["footprint"], top, m, union,
                                planar))
        buildings.append(got)
    # The map's bridges, moved as its outlines were.
    decks = np.zeros(shape, bool)
    for line in bridges:
        if len(line) >= 2:
            decks |= line_mask(heights, line, shape)
    if decks.any() and (dy or dx):
        decks = _shifted(decks, dy, dx)
    on_deck = int(math.ceil(BRIDGE_CROSSING_M / cell))
    # The LiDAR's own roofs, largest first: a roof on a roof (a penthouse, a
    # dormer read apart) falls inside the outline already drawn.
    for roof in sorted(roof_masks, key=lambda m: -int(m.sum())):
        if (roof & covered).sum() > 0.3 * roof.sum():
            continue                         # a mapped building's roof
        if (roof & decks).sum() >= on_deck:
            covered |= roof                  # a bridge's deck
            continue
        top = roof_height(nd, roof, planar)
        if top is None:
            continue
        corners = rectangle(roof)
        ring = [[lng, lat] for lat, lng in
                (heights.latlng(r, c) for r, c in corners)]
        ring.append(ring[0])
        cy, cx = np.nonzero(roof)
        lat, lng = heights.latlng(float(cy.mean()), float(cx.mean()))
        covered |= roof | ring_mask(heights, ring, shape)
        if not in_yard(lat, lng):
            continue
        area = float(roof.sum()) * cell * cell
        buildings.append({
            "kind": "building", "lat": lat, "lng": lng, "height_m": top,
            "radius_m": round(math.sqrt(area / math.pi), 1),
            "footprint": ring, "label": "Building",
            "source": "lidar", "height_measured": True,
            **_roof_of(heights, ring, top, roof, union, planar)})
    # Walls, eaves, parapets and what stands on a roof are no tree.
    blocked = _dilate(covered | union, int(round(EAVE_M / cell)))
    seed_rc = []
    for lat, lng, what in seeds:
        r, c = heights.rowcol(lat, lng)
        seed_rc.append((r, c, what))
    classes = classes_grid(heights, list(canopy), shape)
    trees = []
    for crown in crowns(top_nd, blocked, seed_rc, min_height_m=min_height_m,
                        cell=cell):
        lat, lng = heights.latlng(crown["row"], crown["col"])
        if not in_yard(lat, lng):
            continue
        r = crown["radius_m"]
        trees.append({
            "kind": "tree", "lat": lat, "lng": lng,
            "height_m": crown["height_m"], "radius_m": r,
            "label": "Tree", "source": "lidar",
            "foliage": _foliage(crown["cells"], classes),
            "detect_confidence": "measured (LiDAR)",
            "dedupe_m": max(2.0, 0.8 * r), "seed": crown["seed"]})
    return {"buildings": buildings, "trees": trees, "moved_m": moved}
