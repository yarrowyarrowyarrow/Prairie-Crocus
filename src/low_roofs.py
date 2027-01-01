"""
src/low_roofs.py — the low parts of a house, read off a city's LiDAR (V5.36,
F579; ``docs/plans/V5.36-a-garage-a-porch-and-a-front-door.md``).

Design principle P9 (uncertainty is a feature: never false precision) — see
docs/DESIGN_PHILOSOPHY.md. Until V5.36 a scan kept one height for a building,
and a house of two storeys with its garage in front was one block 8 m tall from
the sidewalk to the back wall, in the 3D and in its shade. Of 411 real houses in
Edmonton 161 have a part 1.8 m or more lower than that height.

:func:`read` finds them in the heights the scan has in its hand already
(``lidar_features.measure`` calls it for each outline):

1. **The outline is laid on its own roof first**, up to :data:`LAY_M`. The map's
   are off by that much, each its own way, and a strip of lawn inside the line
   reads as a low roof. It is laid by least squares, with what is no roof left
   out: a roof is wider than the line of its walls, and a tree may stand at a
   corner. Only the reading moves, never the outline.
2. **Is there a gap in the heights?** Between two storeys and one there are few
   cells. Where the best cut still has more than :data:`GAP_SHARE` of them near
   it there is nothing to part: a steep bungalow roof has every height there is,
   and was cut half way up when this was not asked.
3. **The largest rectangles of low roof**, three at most, in the house's own
   axes. A side near one of the outline's is put on it, and one that ends at
   open ground on a line a little further off. Every other side must have a
   **step** of :data:`STEP_M` up to the house behind it, in the median along the
   side and by the highest cell past it: asked of every cell, a chimney or a
   branch lost a third of the real garages of one block.
4. **The roof's own slopes are fitted to its cells**: which of its sides on the
   outline it falls to, how high its eave is, how steep it is.

What it cannot tell is left out, and the house stays whole: an outline that is
not made of square corners, a part whose cells fit no roof within
:data:`FITS_WITHIN_M`, a strip along a row of townhouses. Nor does it say what a
low part is: a garage and a room one storey high look alike from above
(``src/house_doors.py`` decides, by rule).

What a part is, as the building keeps it (``lidar_features.ROOF_KEYS``, read by
``src/house_parts.py`` and by nobody else)::

    {"ring": [[lng, lat], ...4], "height_m": top, "eave_m": eave,
     "falls": [i, ...]}        # the sides its roof falls to: i is from corner
                               # i of the ring to the next; none is a flat roof

Qt-free, DB-free and network-free; numpy.
"""

from __future__ import annotations

import itertools
import math
from typing import Optional

from src import scene_roofs
from src.projection import metres_per_deg

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None

#: The raster a house is read on, metres; how far its outline may be laid over
#: to its own roof; from how far either side of the line it is pulled, in cells;
#: and what a cell of moving costs (of two places as good, the nearer).
CELL_M, LAY_M, _LAY_FAR, _LAY_COSTS = 0.4, 1.6, 3, 0.3
#: A smaller building has no low part (a garage is one itself), m².
LEAST_HOUSE_M2 = 60.0
#: Lower than this is no roof, metres; higher than this and no roof of the
#: survey's is a tree over the house.
ROOF_M, TREE_M = 2.0, 4.8
#: The cut between low and high is looked for from here up to this far under the
#: house's own top, metres; what share of its cells may lie near the cut, and how
#: near that is.
CUT_FROM_M, CUT_UNDER_M = 2.9, 1.5
GAP_SHARE, GAP_M = 0.05, 0.35
#: The least low part: its area (m²) and its shorter side (cells); how many are
#: looked for; and how long a one may be for its width (a strip is no part).
LEAST_M2, _LEAST_CELLS, MOST_PARTS, LONGEST = 5.0, 4, 3, 8.0
#: A side this near one of the outline's is on it, metres, where they share at
#: least half of it.
ON_OUTLINE_M = 1.0
#: How far the house stands over a low part at a side they share, metres, and
#: within how many cells of it.
STEP_M, _PAST = 1.2, 4
#: How steep a low roof may be, metres a metre (8 in 12), and how low its eave.
STEEPEST, LOWEST_EAVE_M = 0.7, 2.1
#: The most a low roof's cells may miss the slopes fitted to them by, metres
#: (rms); and what one more slope must be worth.
FITS_WITHIN_M, _A_SLOPE = 0.5, 0.015

#: A box's sides, as its ring runs: the corners are (u0, v0), (u1, v0),
#: (u1, v1), (u0, v1), so the first side is v0.
_RING_SIDES = ("v0", "u1", "v1", "u0")
_AT = {"u0": 0, "v0": 1, "u1": 2, "v1": 3}


class _House:
    """One outline's cells in the house's own axes: ``z`` heights, ``roof``
    the survey's roofs, ``planar`` its flat cells, ``inside`` the outline."""

    def __init__(self, heights, ring, union, planar):
        from src.lidar_features import _dilate
        lng0, lat0 = ring[0][:2]
        self.m_lat, self.m_lng = metres_per_deg(lat0)
        self.origin = (lng0, lat0)
        got = scene_roofs.squared([((p[0] - lng0) * self.m_lng,
                                    (p[1] - lat0) * self.m_lat) for p in ring])
        self.ok = got is not None
        if not self.ok:
            return
        self.turn, self.corners = got
        us = [p[0] for p in self.corners]
        vs = [p[1] for p in self.corners]
        self.u0, self.v0 = min(us), min(vs)
        nu = max(1, int(round((max(us) - self.u0) / CELL_M)))
        nv = max(1, int(round((max(vs) - self.v0) / CELL_M)))
        self.du, self.dv = (max(us) - self.u0) / nu, (max(vs) - self.v0) / nv
        # Read a margin round it, so that it can be laid over.
        reach = int(round(LAY_M / CELL_M))
        pad = reach + 3
        u = self.u0 + (np.arange(-pad, nu + pad) + 0.5) * self.du
        v = self.v0 + (np.arange(-pad, nv + pad) + 0.5) * self.dv
        uu, vv = np.meshgrid(u, v, indexing="ij")
        c, s = math.cos(self.turn), math.sin(self.turn)
        x, y = uu * c - vv * s, uu * s + vv * c
        # Row and column are straight in metres over the breadth of a house.
        r0, c0 = heights.rowcol(lat0, lng0)
        rx, cx = heights.rowcol(lat0, lng0 + 1 / self.m_lng)
        ry, cy = heights.rowcol(lat0 + 1 / self.m_lat, lng0)
        row = np.rint(r0 + x * (rx - r0) + y * (ry - r0)).astype(int)
        col = np.rint(c0 + x * (cx - c0) + y * (cy - c0)).astype(int)
        h, w = heights.nd.shape
        on = (row >= 0) & (row < h) & (col >= 0) & (col < w)
        row, col = np.clip(row, 0, h - 1), np.clip(col, 0, w - 1)
        z = np.where(on, np.nan_to_num(heights.nd[row, col], nan=0.0), 0.0)
        inside = np.zeros(z.shape, bool)
        for (ua, va), (ub, vb) in zip(self.corners,
                                      self.corners[1:] + self.corners[:1]):
            if va != vb:
                inside ^= ((va > vv) != (vb > vv)) \
                    & (uu < (ub - ua) * (vv - va) / (vb - va) + ua)
        # A roof's flat cells and what is beside them; of what is low (an
        # entry's roof has none, and eaves), a little more; not the tree.
        flat = on & (planar | union)[row, col]
        a, b = _laid(inside, (z >= ROOF_M) & (_dilate(flat, 1) | (
            (z < TREE_M) & _dilate(flat, _LAY_FAR))), reach)
        window = (slice(pad + a, pad + a + nu), slice(pad + b, pad + b + nv))
        self.z = z[window]
        self.roof = (on & union[row, col])[window]
        self.planar = (on & planar[row, col])[window]
        core = (slice(pad, pad + nu), slice(pad, pad + nv))
        self.inside, self.uu, self.vv = inside[core], uu[core], vv[core]

    def lnglat(self, u: float, v: float) -> list:
        c, s = math.cos(self.turn), math.sin(self.turn)
        return [self.origin[0] + (u * c - v * s) / self.m_lng,
                self.origin[1] + (u * s + v * c) / self.m_lat]


def _laid(inside, roofs, reach: int) -> tuple:
    """How many cells each way the outline is moved to lie on its own roof: the
    least squares of how far a cell of roof lies outside the line, and how far
    inside it one that is no roof. (Only counted, the cells of a roof wider than
    the line, as eaves make it, pushed the line to one side by half a metre.)"""
    from src.lidar_features import _dilate
    weight = np.where(inside, float(_LAY_FAR ** 2), 0.0)
    out, back = inside, ~inside
    for k in range(_LAY_FAR):
        wider, deeper = _dilate(out, 1), _dilate(back, 1)
        weight[wider & ~out] = -(k + 0.5) ** 2
        weight[deeper & ~back] = (k + 0.5) ** 2
        out, back = wider, deeper
    weight = np.pad(weight, reach)
    row, col = (at + reach for at in np.nonzero(roofs))
    best = None
    for a in range(-reach, reach + 1):
        for b in range(-reach, reach + 1):
            fit = (float(weight[row - a, col - b].sum())
                   - _LAY_COSTS * (abs(a) + abs(b)))
            if best is None or fit > best[0]:
                best = (fit, a, b)
    return best[1], best[2]


def _heaviest(w) -> tuple:
    """The rectangle whose cells weigh the most together: ``(weight, i0, i1,
    j0, j1)``."""
    n, m = w.shape
    down = np.vstack([np.zeros(m), np.cumsum(w, 0)])
    best = (0.0, 0, 0, 0, 0)
    for i0 in range(n):
        for i1 in range(i0 + 3, n + 1):
            run = np.concatenate([[0.0], np.cumsum(down[i1] - down[i0])])
            gain = run - np.minimum.accumulate(run)
            j = int(np.argmax(gain))
            if gain[j] > best[0]:
                best = (float(gain[j]), i0, i1, int(np.argmin(run[:j + 1])), j)
    return best


def _across(z, seen, side: str, cells: tuple) -> tuple:
    """``(past, within)``: the heights of the rows of cells past a box's side,
    :data:`_PAST` of them, and of as many within it, NaN where not ``seen``."""
    i0, i1, j0, j1 = cells
    shown = np.pad(np.where(seen, z, np.nan), _PAST, constant_values=np.nan)
    i0, i1, j0, j1 = (at + _PAST for at in (i0, i1, j0, j1))
    if side[0] == "u":
        at = i0 if side == "u0" else i1
        before, after = shown[at - _PAST:at, j0:j1], shown[at:at + _PAST, j0:j1]
    else:
        at = j0 if side == "v0" else j1
        before, after = (shown[i0:i1, at - _PAST:at].T,
                         shown[i0:i1, at:at + _PAST].T)
    return (before, after) if side[1] == "0" else (after, before)


def _step(past, within) -> Optional[float]:
    """How far what is past a side stands over the low roof within it: the
    median along the side of the highest cell past it. ``None`` where nothing
    of the house is past it (another low part is: an entry's own little roof
    beside the garage)."""
    there = ~np.isnan(past).all(0)
    if not there.any() or np.isnan(within).all():
        return None
    return float(np.median(np.nanmax(past[:, there], 0)) - np.nanmedian(within))


def _on_outline(corners: list, side: str, box: list, near: float,
                share: float = 0.5) -> Optional[float]:
    """Where the outline runs within ``near`` of a box's side and beside at
    least ``share`` of it, or ``None``."""
    level = side[0] == "u"
    at = box[_AT[side]]
    a, b = (box[1], box[3]) if level else (box[0], box[2])
    best = None
    for (ua, va), (ub, vb) in zip(corners, corners[1:] + corners[:1]):
        if level != (abs(ua - ub) < 1e-6):
            continue
        line = ua if level else va
        p, q = sorted((va, vb) if level else (ua, ub))
        if (abs(line - at) <= near
                and min(b, q) - max(a, p) >= share * (b - a)
                and (best is None or abs(line - at) < abs(best - at))):
            best = line
    return best


def _in_from(box: list, sides, u, v):
    """How far each place is in from the nearest of a box's ``sides``."""
    off = {"u0": u - box[0], "v0": v - box[1], "u1": box[2] - u,
           "v1": box[3] - v}
    return np.min([off[s] for s in sides], 0)


def _slopes(box: list, free: list, u, v, z) -> tuple:
    """``(sides it falls to, eave, pitch, rms)`` of the roof that fits the
    cells best; a flat one falls to none."""
    rows = [((), float(z.mean()), 0.0, float(z.std()))]
    for k in range(1, len(free) + 1):
        for sides in itertools.combinations(free, k):
            x = _in_from(box, sides, u, v)
            spread = float(((x - x.mean()) ** 2).mean())
            if spread < 1e-6:
                continue
            pitch = float(((x - x.mean()) * (z - z.mean())).mean()) / spread
            pitch = min(STEEPEST, max(0.0, pitch))
            eave = float(z.mean() - pitch * x.mean())
            rows.append((sides, eave, pitch, float(np.sqrt(np.mean(
                (z - eave - pitch * x) ** 2)))))
    return min(rows, key=lambda r: r[3] + _A_SLOPE * len(r[0]))


def _cut(z, roof) -> Optional[float]:
    """The height that parts the low roof from the high, or ``None`` where the
    heights have no gap there."""
    cells = z[roof]
    low, high = CUT_FROM_M, float(np.percentile(cells, 95)) - CUT_UNDER_M
    if high < low + 0.1:
        return None                                  # one storey, all of it
    tries = np.arange(low, high + 1e-9, 0.1)
    near = np.array([np.count_nonzero(np.abs(cells - t) <= GAP_M)
                     for t in tries], float)
    # Of two as empty, the one nearer the middle.
    k = int(np.argmin(near + 0.0005 * len(cells)
                      * np.abs(tries - (low + high) / 2)))
    return float(tries[k]) if near[k] <= GAP_SHARE * len(cells) else None


def _parts(house: _House) -> list:
    """The low parts in the house's own axes: ``(box, falls, eave, top)``."""
    z, inside = house.z, house.inside
    tree = inside & (z >= TREE_M) & ~house.roof
    roof = inside & (z >= ROOF_M) & ~tree
    if (roof & house.roof).sum() * CELL_M ** 2 < 0.5 * LEAST_HOUSE_M2:
        return []
    cut = _cut(z, roof)
    if cut is None:
        return []
    low = roof & (z < cut)
    high = roof & (z >= cut) & house.roof
    weight = np.where(low, 1.0, np.where(high, -2.0, np.where(tree, 0.0, -1.5)))
    weight[~inside] = -4.0
    taken = np.zeros(z.shape, bool)
    out = []
    for _try in range(2 * MOST_PARTS):
        heavy, i0, i1, j0, j1 = _heaviest(weight)
        if heavy * CELL_M ** 2 < 0.7 * LEAST_M2 or len(out) >= MOST_PARTS:
            break
        weight[i0:i1, j0:j1] = -4.0                  # not looked at again
        if min(i1 - i0, j1 - j0) < _LEAST_CELLS:
            continue
        box = [house.u0 + i0 * house.du, house.v0 + j0 * house.dv,
               house.u0 + i1 * house.du, house.v0 + j1 * house.dv]
        seen = inside & (house.roof | (z < cut)) & ~taken
        free, against = {}, []
        for side in _RING_SIDES:
            past, within = _across(z, seen, side, (i0, i1, j0, j1))
            line = _on_outline(house.corners, side, box, ON_OUTLINE_M)
            if line is None and (past < ROOF_M).sum() > 0.5 * past.size:
                # It ends at open ground: the map's line is beyond it, if near.
                line = _on_outline(house.corners, side, box, LAY_M, 0.8)
            if line is not None:
                free[side] = line
                continue
            step = _step(past, within)
            if step is not None:
                against.append(step)
        if not free or not against or min(against) < STEP_M:
            continue
        for side, line in free.items():
            box[_AT[side]] = line
        wide, deep = box[2] - box[0], box[3] - box[1]
        cells = np.zeros(z.shape, bool)
        cells[i0 + 1:i1 - 1, j0 + 1:j1 - 1] = True
        cells &= low
        if (cells.sum() < 6 or min(wide, deep) < 3 * CELL_M
                or wide * deep < LEAST_M2
                or max(wide, deep) > LONGEST * min(wide, deep)):
            continue
        falls, eave, pitch, rms = _slopes(box, list(free), house.uu[cells],
                                          house.vv[cells], z[cells])
        if rms > FITS_WITHIN_M:
            continue
        taken[i0:i1, j0:j1] = True
        out.append((box, falls, eave, eave + pitch * scene_roofs.reach_in(
            wide, deep, falls)))
    return out


def _rest(house: _House, parts: list) -> Optional[dict]:
    """The roof of the house without its low parts, as
    ``lidar_features.roof_shape`` says one: its own slopes, its own ridge."""
    from src.lidar_features import roof_shape
    rest = house.inside.copy()
    for box, *_ in parts:
        rest &= ~((house.uu > box[0] - CELL_M) & (house.uu < box[2] + CELL_M)
                  & (house.vv > box[1] - CELL_M) & (house.vv < box[3] + CELL_M))
    # As a map lies: east along a row, rows going down to the south.
    upright = [a.T[::-1] for a in (house.z, rest, house.planar & house.roof)]
    got = roof_shape(*upright, CELL_M)
    if got and "roof_ridge_deg" in got:
        got["roof_ridge_deg"] = round(
            (got["roof_ridge_deg"] - math.degrees(house.turn)) % 180.0, 0)
    return got


def read(heights, ring: list, union, planar) -> tuple:
    """``(parts, the roof of the rest)`` of the building outlined by ``ring``
    (``[[lng, lat], …]``), as the module's docstring says them. ``union`` and
    ``planar`` are ``lidar_features.roofs``'. No parts, and ``None``, where
    there are none to read."""
    if np is None or len(ring or []) < 4:
        return [], None
    house = _House(heights, ring, union, planar)
    if not house.ok or house.inside.sum() * CELL_M ** 2 < LEAST_HOUSE_M2:
        return [], None
    parts = _parts(house)
    if not parts:
        return [], None
    out = []
    for box, falls, eave, top in parts:
        eave = max(eave, LOWEST_EAVE_M)
        top = max(top, eave)
        corners = ((box[0], box[1]), (box[2], box[1]), (box[2], box[3]),
                   (box[0], box[3]))
        out.append({
            "ring": [[round(q, 7) for q in house.lnglat(*p)] for p in corners],
            "height_m": round(top, 1), "eave_m": round(eave, 1),
            "falls": [i for i, s in enumerate(_RING_SIDES) if s in falls]})
    return out, _rest(house, parts)
