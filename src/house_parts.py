"""
src/house_parts.py — a building in its parts: the house, and what of it is one
storey high (V5.36, F579;
``docs/plans/V5.36-a-garage-a-porch-and-a-front-door.md``).

Design principle P2 (the best designs disappear into their context) — see
docs/DESIGN_PHILOSOPHY.md. A building is one outline on the map, one row in the
lists and one thing to move, and stays so. What a scan saw of it that is lower
than the rest (``src/low_roofs.py``) is kept on it as :data:`KEY`, and **this is
the one module that reads that**. It cuts the outline into bodies, each with a
height of its own, for whoever goes by how high a building stands *here*:

* the shade, on the map and in a plan (``shade.casters_from_project``), through
  :func:`bodies`;
* the 3D (``src/scene_parts.py``), through :func:`apart`.

Whoever asks where a building is, and not how high, reads the outline as before.

**A file's word is not taken for it** (V4.32: a design is somebody else's JSON).
:func:`clean` gives only what is numbers in reach of one another; and a part is
drawn only where it is still one: inside the outline, on its edge, and at least
:data:`LOWER_M` lower than the building is said to be, so that a height typed by
hand, an outline drawn anew and a part that was left behind all win over it.
What the outline is moved by, its parts move by (``moved``, from
``project.update_shape_geometry``).

Qt-free, DB-free and network-free; what it works out it keeps (:func:`apart` is
cached, so what it gives is shared: change none of it in place).
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Optional

from src import scene_roofs
from src.geometry import in_ring, signed_area

#: The property a building's low parts are kept under.
KEY = "roof_parts"
#: A low part is at least this much lower than the building, metres; and its
#: eave no lower than this, so that somebody can stand under it.
LOWER_M, LEAST_EAVE_M = 1.0, 1.9
#: How many of a building's parts are read, and how far off its outline's first
#: corner one may be, metres.
MOST, NEAR_M = 4, 120.0
#: A side of a part this near one of the outline's, or of another part's, is on
#: it, metres; and how far off the house's own two directions its corners may be.
SAME_LINE_M, ASKEW_M = 0.45, 0.6
#: What share of a part must be in the outline, and how much of one side on its
#: edge.
WITHIN_SHARE, EDGE_SHARE = 0.85, 0.5
#: A piece of the house left narrower than this beside a low part belongs to the
#: part, metres (the step in a garage's front wall).
SLIVER_M = 1.5
#: The house itself keeps at least this: m², and a share of the whole. A piece
#: of it that a low part cuts off is at least this, m²: a smaller one is no
#: building, it is a line on the map that the roofs do not follow.
LEAST_REST_M2, LEAST_REST_SHARE, LEAST_BODY_M2 = 25.0, 0.3, 12.0

_SIDES = ("v0", "u1", "v1", "u0")           # as a part's ring runs


def _number(value, low: float, high: float) -> Optional[float]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    got = float(value)
    return got if math.isfinite(got) and low <= got <= high else None


def clean(raw) -> list:
    """What of a building's :data:`KEY` can be read: ``[{"ring": [[lng, lat],
    …4], "height_m", "eave_m", "falls": [i, …]}]``, all of it numbers, nothing
    else of the file's."""
    out = []
    for one in raw if isinstance(raw, list) else []:
        if len(out) >= MOST or not isinstance(one, dict):
            continue
        ring = one.get("ring")
        if not isinstance(ring, list) or len(ring) != 4:
            continue
        corners = [[_number(p[0], -180.0, 180.0), _number(p[1], -90.0, 90.0)]
                   for p in ring if isinstance(p, (list, tuple))
                   and len(p) >= 2]
        top = _number(one.get("height_m"), 2.0, 60.0)
        if len(corners) != 4 or top is None \
                or any(q is None for p in corners for q in p):
            continue
        eave = _number(one.get("eave_m"), 0.0, 60.0)
        falls = one.get("falls")
        out.append({
            "ring": corners, "height_m": top,
            "eave_m": min(top, max(LEAST_EAVE_M, top if eave is None
                                   else eave)),
            "falls": sorted({i for i in falls if isinstance(i, int)
                             and not isinstance(i, bool) and 0 <= i < 4})
            if isinstance(falls, list) else []})
    return out


def in_metres(raw, to_xy) -> list:
    """:func:`clean`'s parts with their rings in metres: ``to_xy(lat, lng)``."""
    return [dict(p, ring=[list(to_xy(lat, lng)) for lng, lat in p["ring"]])
            for p in clean(raw)]


# ── the outline, cut ─────────────────────────────────────────────────────────

class _Grid:
    """The lines every wall stands on, and whose each square between them is:
    ``-1`` the house's, ``k`` a part's, ``None`` outside."""

    def __init__(self, corners: list, boxes: list):
        self.us = sorted({round(p[0], 6) for p in corners}
                         | {round(b[k], 6) for b in boxes for k in (0, 2)})
        self.vs = sorted({round(p[1], 6) for p in corners}
                         | {round(b[k], 6) for b in boxes for k in (1, 3)})
        self.nu, self.nv = len(self.us) - 1, len(self.vs) - 1
        self.whose = []
        for i in range(self.nu):
            row = []
            for j in range(self.nv):
                u = (self.us[i] + self.us[i + 1]) / 2
                v = (self.vs[j] + self.vs[j + 1]) / 2
                if not in_ring(u, v, corners):
                    row.append(None)
                    continue
                row.append(next((k for k, b in enumerate(boxes)
                                 if b[0] < u < b[2] and b[1] < v < b[3]), -1))
            self.whose.append(row)

    def at(self, i: int, j: int):
        return self.whose[i][j] if 0 <= i < self.nu and 0 <= j < self.nv \
            else None

    def size(self, i: int, j: int) -> tuple:
        return self.us[i + 1] - self.us[i], self.vs[j + 1] - self.vs[j]

    def cells(self, who) -> list:
        return [(i, j) for i in range(self.nu) for j in range(self.nv)
                if self.whose[i][j] == who]

    def area(self, who) -> float:
        return sum(a * b for a, b in (self.size(*c) for c in self.cells(who)))

    def past(self, who, side: str) -> dict:
        """How many metres of a body's side have each other body past them."""
        di, dj = {"u0": (-1, 0), "u1": (1, 0), "v0": (0, -1),
                  "v1": (0, 1)}[side]
        out: dict = {}
        for i, j in self.cells(who):
            over = self.at(i + di, j + dj)
            if over != who:
                long = self.size(i, j)[1 if di else 0]
                out[over] = out.get(over, 0.0) + long
        return out

    def thin(self, who) -> list:
        """A body's squares that no rectangle of it :data:`SLIVER_M` wide
        covers."""
        full = [[0] * (self.nv + 1) for _ in range(self.nu + 1)]
        for i in range(self.nu):
            for j in range(self.nv):
                full[i + 1][j + 1] = (full[i][j + 1] + full[i + 1][j]
                                      - full[i][j]
                                      + (self.whose[i][j] == who))
        wide = set()
        for i0 in range(self.nu):
            for i1 in range(i0 + 1, self.nu + 1):
                if self.us[i1] - self.us[i0] < SLIVER_M - 1e-6:
                    continue
                for j0 in range(self.nv):
                    for j1 in range(j0 + 1, self.nv + 1):
                        if self.vs[j1] - self.vs[j0] < SLIVER_M - 1e-6:
                            continue
                        if (full[i1][j1] - full[i0][j1] - full[i1][j0]
                                + full[i0][j0]) != (i1 - i0) * (j1 - j0):
                            break
                        wide.update((i, j) for i in range(i0, i1)
                                    for j in range(j0, j1))
        return [c for c in self.cells(who) if c not in wide]

    def rings(self, who) -> list:
        """A body's outlines against the clock, the largest first."""
        steps: dict = {}
        for i, j in self.cells(who):
            a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
            for p, q in ((a, b), (b, c), (c, d), (d, a)):
                if q in steps and p in steps[q]:
                    steps[q].remove(p)                 # walked both ways
                else:
                    steps.setdefault(p, []).append(q)
        out = []
        while any(steps.values()):
            start = next(p for p, to in steps.items() if to)
            ring, here, way = [], start, None
            while True:
                to = steps[here]
                # Where two squares touch by a corner, keep to the same one:
                # the sharpest turn to the left.
                nxt = to[0] if len(to) == 1 or way is None else max(
                    to, key=lambda q: way[0] * (q[1] - here[1])
                    - way[1] * (q[0] - here[0]))
                to.remove(nxt)
                step = (nxt[0] - here[0], nxt[1] - here[1])
                if step != way:
                    ring.append(here)
                here, way = nxt, step
                if here == start:
                    break
            if len(ring) > 2 and ring[0][0] * 0 == 0:
                (a, b), (c, d), (e, f) = ring[-1], ring[0], ring[1]
                if (c - a) * (f - d) == (d - b) * (e - c):
                    ring = ring[1:]                    # begun half along a wall
            pts = [(self.us[i], self.vs[j]) for i, j in ring]
            if signed_area(pts) > 0.0:
                out.append(pts)
        return sorted(out, key=lambda r: -signed_area(r))


def _boxes(parts: list, turn: float, corners: list) -> list:
    """``(box, falls)`` of each part in the house's own axes, its sides on the
    outline's lines where they are near them; ``None`` for one that stands
    askew."""
    c, s = math.cos(turn), math.sin(turn)
    lines = {0: sorted({p[0] for p in corners}),
             1: sorted({p[1] for p in corners})}
    out = []
    for part in parts:
        own = [(x * c + y * s, -x * s + y * c) for x, y in part["ring"]]
        box = [min(p[0] for p in own), min(p[1] for p in own),
               max(p[0] for p in own), max(p[1] for p in own)]
        square = all(min(abs(u - box[0]), abs(u - box[2])) <= ASKEW_M
                     and min(abs(v - box[1]), abs(v - box[3])) <= ASKEW_M
                     for u, v in own)
        if not square or min(box[2] - box[0], box[3] - box[1]) < 1.0:
            out.append(None)
            continue
        falls = set()
        for i in part["falls"]:
            (au, av), (bu, bv) = own[i], own[(i + 1) % 4]
            mu, mv = (au + bu) / 2, (av + bv) / 2
            falls.add(min((("u0", abs(mu - box[0])), ("u1", abs(mu - box[2])),
                           ("v0", abs(mv - box[1])), ("v1", abs(mv - box[3]))),
                          key=lambda q: q[1])[0])
        for k in range(4):
            near = min(lines[k % 2], key=lambda at: abs(at - box[k]))
            if abs(near - box[k]) <= SAME_LINE_M:
                box[k] = near
            else:
                lines[k % 2].append(box[k])
        out.append((box, falls) if box[2] - box[0] > 1.0
                   and box[3] - box[1] > 1.0 else None)
    return out


def apart(ring: list, parts: list, height_m: float) -> Optional[tuple]:
    """``(the house's rings, its low parts)`` of a building outlined by
    ``ring`` in metres, or ``None`` where it has no low part that stands.

    ``parts`` are :func:`in_metres`'. A low part is ``{"ring": its outline,
    "turn": the house's axes, radians, "box": (u0, v0, u1, v1) in them, "falls":
    the box's sides its roof falls to, "free": those that look out of the
    building over half their length or more, "out": those that do at all,
    "height_m", "eave_m"}``."""
    if not parts:
        return None
    return _apart(
        tuple((round(float(p[0]), 3), round(float(p[1]), 3)) for p in ring),
        tuple((tuple((round(x, 3), round(y, 3)) for x, y in p["ring"]),
               p["height_m"], p["eave_m"], tuple(p["falls"])) for p in parts),
        round(float(height_m), 2))


@lru_cache(maxsize=256)
def _apart(ring: tuple, parts: tuple, height_m: float) -> Optional[tuple]:
    got = scene_roofs.squared(list(ring))
    if got is None:
        return None
    x0, y0 = ring[0]
    low = [{"ring": r, "height_m": h, "eave_m": e, "falls": f}
           for r, h, e, f in parts if h <= height_m - LOWER_M
           and all(math.hypot(x - x0, y - y0) <= NEAR_M for x, y in r)]
    turn, corners = got
    found = [(p, b) for p, b in zip(low, _boxes(low, turn, corners)) if b]
    while found:
        grid = _Grid(corners, [b[0] for _p, b in found])
        stands = [_stands(grid, k, box) for k, (_p, (box, _f))
                  in enumerate(found)]
        if all(stands):
            break
        found = [f for f, ok in zip(found, stands) if ok]
    else:
        return None
    _slivers(grid)
    whole = abs(signed_area(corners))
    mains = grid.rings(-1)
    if (grid.area(-1) < max(LEAST_REST_M2, LEAST_REST_SHARE * whole)
            or any(signed_area(r) < LEAST_BODY_M2 for r in mains)):
        return None
    place = _placer(turn, corners, ring)
    lows = []
    for k, (part, (box, falls)) in enumerate(found):
        rings = grid.rings(k)
        box = _round(grid, k)
        past = {s: grid.past(k, s) for s in _SIDES}
        open_ = {s: p.get(None, 0.0) / max(1e-6, sum(p.values()))
                 for s, p in past.items()}
        free = [s for s in _SIDES if open_[s] >= EDGE_SHARE]
        lows.append({"ring": [place(p) for p in rings[0]], "turn": turn,
                     "box": box, "falls": tuple(s for s in _SIDES
                                                if s in falls and s in free),
                     "free": tuple(free),
                     "out": tuple(s for s in _SIDES if open_[s] > 0.05),
                     "height_m": part["height_m"], "eave_m": part["eave_m"]})
    return [[place(p) for p in r] for r in mains], lows


def _stands(grid: _Grid, k: int, box: list) -> bool:
    """Whether a part is still one of this building: in its outline, and on
    its edge."""
    if grid.area(k) < WITHIN_SHARE * (box[2] - box[0]) * (box[3] - box[1]) \
            or len(grid.rings(k)) != 1:
        return False
    edge = against = 0.0
    for side in _SIDES:
        past = grid.past(k, side)
        edge = max(edge, past.get(None, 0.0) / max(1e-6, sum(past.values())))
        against += past.get(-1, 0.0)
    return edge >= EDGE_SHARE and against >= 1.0


def _slivers(grid: _Grid) -> None:
    """What is left of the house too narrow to stand by itself goes to the low
    part it runs beside (in place)."""
    for i, j in grid.thin(-1):
        beside: dict = {}
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            who = grid.at(i + di, j + dj)
            if who is not None and who >= 0:
                beside[who] = beside.get(who, 0.0) \
                    + grid.size(i, j)[1 if di else 0]
        if beside:
            grid.whose[i][j] = max(beside, key=lambda who: beside[who])


def _round(grid: _Grid, k: int) -> tuple:
    """The box round a part's squares."""
    cells = grid.cells(k)
    return (grid.us[min(i for i, _j in cells)],
            grid.vs[min(j for _i, j in cells)],
            grid.us[max(i for i, _j in cells) + 1],
            grid.vs[max(j for _i, j in cells) + 1])


def _placer(turn: float, corners: list, ring: tuple):
    """From the house's own axes back to where it stands. A corner of the
    outline goes to the corner it was squared from: the walls stay on the line
    the map shows."""
    c, s = math.cos(turn), math.sin(turn)
    back = {}
    for u, v in corners:
        x, y = u * c - v * s, u * s + v * c
        near = min(ring, key=lambda p: math.hypot(p[0] - x, p[1] - y))
        if math.hypot(near[0] - x, near[1] - y) <= SAME_LINE_M:
            back[round(u, 6), round(v, 6)] = [round(near[0], 2),
                                              round(near[1], 2)]

    def place(p):
        kept = back.get((round(p[0], 6), round(p[1], 6)))
        return list(kept) if kept else [round(p[0] * c - p[1] * s, 2),
                                        round(p[0] * s + p[1] * c, 2)]
    return place


# ── for whoever reads the map's own coordinates ──────────────────────────────

def bodies(props: dict, ring: list) -> list:
    """``[(ring [[lng, lat], …], height_m), …]``: a building as it stands, the
    house first and then its low parts, or its outline alone at its height where
    it has none."""
    whole = [(ring, float(props.get("height_m") or 0.0))]
    raw = props.get(KEY)
    if not raw or len(ring or []) < 4:
        return whole
    from src.projection import Projector
    try:
        proj = Projector(float(ring[0][1]), float(ring[0][0]))
        got = apart([proj.to_xy(p[1], p[0]) for p in ring],
                    in_metres(raw, proj.to_xy), whole[0][1])
    except (TypeError, ValueError, IndexError):
        return whole
    if got is None:
        return whole

    def map_ring(xy):
        pts = [proj.to_latlng(x, y) for x, y in xy]
        return [[lng, lat] for lat, lng in pts + pts[:1]]
    mains, lows = got
    return ([(map_ring(r), whole[0][1]) for r in mains]
            + [(map_ring(p["ring"]), p["height_m"]) for p in lows])


def moved(props: dict, before: list, after: list) -> None:
    """A building's outline was ``before`` and is ``after``: where that is a
    move and no more, its parts make it too (``props``, in place)."""
    parts = clean(props.get(KEY))
    if not parts or len(before or []) != len(after or []) or not before:
        return
    east, north = after[0][0] - before[0][0], after[0][1] - before[0][1]
    if not (east or north) or any(
            abs(b[0] - a[0] - east) > 2e-7 or abs(b[1] - a[1] - north) > 2e-7
            for a, b in zip(before, after)):
        return
    props[KEY] = [dict(p, ring=[[round(lng + east, 7), round(lat + north, 7)]
                                for lng, lat in p["ring"]]) for p in parts]
