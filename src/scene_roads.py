"""
src/scene_roads.py: the recorded streets beside a yard, as one piece of asphalt
(V5.13, F476).

Design principle P2 (the best designs disappear into their context) and P9
(uncertainty is a feature: never false precision). See docs/DESIGN_PHILOSOPHY.md.

A scan keeps the road lines round a yard, and since V3.45 the 3D has drawn them:
each stretch of each line a rectangle of its own, with a gutter and a curb down
both its sides. On a straight street that is a street. The use test's third yard
stands on a crescent, and there it was a fan of planks: spikes of asphalt at
every bend, gutters lying across the road, and a sidewalk that ran on dead
straight for 150 m, over the road and through the neighbours' houses. Most of
Edmonton built since 1970 stands on a bend, a loop or a dead end.

What is recorded is a line and its class. This works out, once, what the viewer
then lays (``html/scene3d/02u-street.js``):

* a line on a map turns in corners and a street does not (:func:`smooth`);
* all the streets are **one shape**, with one kerb round the outside of it and
  round what it goes round (``asphalt``, ``kerbs``); a lane is asphalt beside
  them, with no kerb;
* a street that ends among houses ends in a circle to turn in
  (:func:`turnings`);
* where two meet, the greater runs through and the other ends at its side, and
  in a circle they go round (``tracks``: where the wheels run and the tar is);
* the sidewalk goes on from the yard's own along the kerb, round its corners,
  and stops at a wall (:func:`walks_on`).

**Nothing more is known than was.** The lines are where they were recorded, as
wide as their class (``scene_site.ROAD_CLASS_WIDTH_M``). How round a corner is,
and how wide a turning circle, are the stated estimates below; the circle is
measured (:data:`TURNING_M`), and drawn only where houses stand round the end.

``asphalt`` is given as rings with no holes, since the viewer's surfaces have
none (as ``scene_seams``' are): what goes round something is cut through it, and
the pieces go in under each other. ``kerbs`` are the true outlines, closed, each
with the asphalt on its **left**.

Qt-free, DB-free, network-free, in scene metres. Needs shapely; without it the
viewer draws the stretches as it did. What it answers is kept, since the 3D asks
at every step of a slider and no year moves a road: **never change it in place**.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Optional

#: A road wider than this has a kerb and a gutter; a lane has neither.
KERBED_M = 5.2
#: How round a kerb is where two streets meet (its radius), and how far back
#: from a corner of its line a street begins to turn: stated estimates.
CORNER_M = 3.0
TURN_M = 7.0
#: A bend is gone round in steps no greater than this, and a smaller one is left.
STEP_DEG = 9.0
#: From the end of a dead-end street to the kerb of its turning circle, and how
#: round the kerb is where the street opens into it. **Measured** on the map of
#: Edmonton and St. Albert: round 660 dead ends the houses stand 21 m from the
#: line's end, and 14 m from the line farther back, where the kerb is 4 m from
#: it; so there it is 11 (half of them between 9.4 and 13.6).
TURNING_M = 11.0
NECK_M = 8.0
#: A street can end at a ravine or a fence as well, and then it only stops. It
#: is a circle where a house stands beyond the end, no farther than this (626 of
#: 765 do), and no nearer to a wall than this; nor to the yard, whose sidewalk
#: and a strip of grass have to fit between.
BEYOND_M = 30.0
FRONT_M = 5.0
#: A piece of asphalt is no wider than this, so that whoever asks what lies at a
#: place asks a few short outlines; and goes in this far under the next.
PIECE_M = 40.0
UNDER_M = 0.02
#: What is smaller than this between two roads is not an island (m²).
ISLAND_M2 = 12.0
#: A track shorter than this is a corner's; and one car's is this wide.
TRACK_M = 3.0
LANE_M = 4.0
#: What there is left between a sidewalk and a wall.
WALL_M = 0.3


# ── a line ──────────────────────────────────────────────────────────────────

def within(points: list, reach: float) -> list:
    """The stretches of a line that lie inside ``reach`` metres of the scene's
    middle, each a list of points, cut where the line crosses it."""
    out, run = [], []
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        dx, dy = bx - ax, by - ay
        a, b, c = dx * dx + dy * dy, ax * dx + ay * dy, ax * ax + ay * ay - reach * reach
        root = b * b - a * c
        if a < 1e-9:
            continue
        t0, t1 = 1.0, 0.0                                  # it passes outside
        if root > 0:
            t0, t1 = max(0.0, (-b - math.sqrt(root)) / a), min(1.0, (-b + math.sqrt(root)) / a)
        if (t0 >= t1 or t0 > 0) and run:
            out.append(run)
            run = []
        if t0 < t1:
            run = run or [(ax + dx * t0, ay + dy * t0)]
            run.append((ax + dx * t1, ay + dy * t1))
    return out + ([run] if run else [])


def smooth(points: list) -> list:
    """A recorded line as a street runs: each corner gone round in an arc that
    leaves both its stretches where they were. Its two ends stay."""
    pts = [p for i, p in enumerate(points) if not i or math.dist(p, points[i - 1]) > 0.05]
    out = pts[:1]
    for (ax, ay), (bx, by), (cx, cy) in zip(pts, pts[1:], pts[2:]):
        la, lb = math.hypot(bx - ax, by - ay), math.hypot(cx - bx, cy - by)
        ux, uy, vx, vy = (bx - ax) / la, (by - ay) / la, (cx - bx) / lb, (cy - by) / lb
        turn = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        if not math.radians(STEP_DEG) / 2 < abs(turn) < math.radians(150):
            out.append((bx, by))                           # hardly a bend, or back the way it came
            continue
        back = min(0.45 * la, 0.45 * lb, TURN_M)
        r = back / math.tan(abs(turn) / 2) * (1 if turn > 0 else -1)
        x0, y0 = bx - ux * back, by - uy * back            # where the arc begins; its middle is square to that
        mx, my = x0 - uy * r, y0 + ux * r
        steps = max(1, math.ceil(abs(math.degrees(turn)) / STEP_DEG))
        for k in range(steps + 1):
            a = turn * k / steps
            out.append((mx + (x0 - mx) * math.cos(a) - (y0 - my) * math.sin(a),
                        my + (x0 - mx) * math.sin(a) + (y0 - my) * math.cos(a)))
    return [(round(x, 2), round(y, 2)) for x, y in out + pts[-1:]]


# ── all of them ─────────────────────────────────────────────────────────────

class Streets:
    """The streets of ``roads`` (``[{points, width_m}]``, as recorded) beside a
    yard (its ring), among ``walls`` (rings), out to ``reach`` metres."""

    def __init__(self, roads: list, yard: list = (), walls: list = (), room: float = 2.0,
                 reach: float = math.inf):
        key = tuple((float(r["width_m"]), tuple(smooth(r["points"]))) for r in roads)
        self._yard, self._walls = _rings([yard])[0:1], _rings(walls)
        self._key = (key, _turnings(key, self._yard, self._walls, room, reach))
        self._got = _paved(*self._key)

    @property
    def turnings(self) -> tuple:
        """The circles that dead ends among houses end in: ``((x, y, r), …)``."""
        return self._key[1]

    def fields(self) -> dict:
        """What the scene says of them: ``{"asphalt": [ring], "kerbs": [ring],
        "tracks": [{"points", "width_m"}]}``, or ``{}`` where that cannot be
        worked out."""
        return dict(self._got["fields"]) if self._got else {}

    def walks_on(self, ends: list, width: float, run: float) -> Optional[list]:
        """The sidewalk going on past the yard: a line from each of ``ends``
        (``[((x, y), (outward x, y))]``, the middle of the walk where the yard's
        own stretch of it stops), as far from the kerb as it is there, for up to
        ``run`` metres: round a corner with the street, off the yard and off the
        asphalt, and no farther than the first wall it would run into. ``None``
        where that cannot be worked out."""
        if not self._got:
            return None
        return _walks_on(self._key, tuple((tuple(p), tuple(o)) for p, o in ends),
                         self._yard, self._walls, width, run)


def _rings(rings) -> tuple:
    return tuple(tuple((float(x), float(y)) for x, y in ring) for ring in rings if len(ring) >= 3)


@lru_cache(maxsize=8)
def _turnings(key: tuple, yard: tuple, walls: tuple, room: float, reach: float) -> tuple:
    try:
        from shapely.geometry import LineString, Point, Polygon
        from shapely.ops import nearest_points
    except ImportError:                                     # pragma: no cover
        return ()
    lines = [LineString(pts) for _w, pts in key]
    houses = [p for p in (Polygon(w).buffer(0) for w in walls) if not p.is_empty]
    lots = [Polygon(r).buffer(0) for r in yard]
    out = []
    for i, (w, pts) in enumerate(key):
        if w <= KERBED_M or lines[i].length < 2 * TURNING_M:
            continue
        for way in (pts, pts[::-1]):
            end = Point(way[0])
            if math.hypot(*way[0]) > reach - 1.0 or any(
                    ln.distance(end) < 2.0 for j, ln in enumerate(lines) if j != i):
                continue                                   # cut there, or it goes on
            on = LineString(way)
            if _part(on, on.length, 1.5 * TURNING_M).distance(end) < 2.0:
                continue                                   # a loop that comes back to itself
            back = on.interpolate(TURNING_M)
            back = math.atan2(back.y - end.y, back.x - end.x)
            near, beyond = math.inf, False
            for house in houses:
                far = house.distance(end)
                if far > BEYOND_M:
                    continue
                near = min(near, far)
                at = nearest_points(house, end)[0]
                turn = math.atan2(at.y - end.y, at.x - end.x) - back
                beyond = beyond or math.cos(turn) < math.cos(math.radians(100))
            r = min([TURNING_M, near - FRONT_M] + [lot.distance(end) - room for lot in lots])
            if beyond and r >= w / 2 + 2.0:
                out.append((round(end.x, 2), round(end.y, 2), round(r, 2)))
    return tuple(out)


@lru_cache(maxsize=8)
def _paved(key: tuple, circles: tuple) -> Optional[dict]:
    try:
        from shapely.geometry import LineString, Point
        from shapely.geometry.polygon import orient
        from shapely.ops import unary_union
    except ImportError:                                     # pragma: no cover
        return None
    band = lambda w, pts: LineString(pts).buffer(w / 2, quad_segs=8)            # noqa: E731
    shut = lambda g, r: g.buffer(r, quad_segs=6).buffer(-r, quad_segs=6)        # noqa: E731
    streets = unary_union([band(w, pts) for w, pts in key if w > KERBED_M])
    ends = [Point(x, y).buffer(r, quad_segs=16) for x, y, r in circles]
    # Each opens out of its own street: whatever a wheel that size does not fit into.
    necks = [shut(end.union(streets.intersection(Point(x, y).buffer(r + 4 * NECK_M))), NECK_M)
             for end, (x, y, r) in zip(ends, circles)]
    streets = _whole(shut(unary_union([streets, *necks]), CORNER_M))
    lanes = _whole(unary_union([band(w, pts) for w, pts in key if w <= KERBED_M]).difference(streets))
    if streets.is_empty and lanes.is_empty:
        return None
    # The greater road runs through, and of two alike the longer; in a circle they go round.
    tracks = [_round(*circle) for circle in circles]
    taken = unary_union([Point(x, y).buffer(r - LANE_M / 2) for x, y, r in circles])
    for w, pts in sorted(key, key=lambda r: (-r[0], -LineString(r[1]).length)):
        line = LineString(pts)
        tracks += [{"points": _cm(run.coords), "width_m": w}
                   for run in _lines(line.difference(taken)) if run.length >= TRACK_M]
        taken = taken.union(line.buffer(w / 2, quad_segs=4, cap_style="flat"))
    kerbs = [_cm(ring.coords)[:-1] for p in _polygons(streets) for q in (orient(p, 1.0),)
             for ring in (q.exterior, *q.interiors)]
    return {"streets": streets, "fields": {
        "asphalt": [ring for g in (streets, lanes) for ring in _pieces(g)],
        "kerbs": kerbs, "tracks": tracks}}


def _round(x: float, y: float, r: float) -> dict:
    """The track of a turning circle: one car wide, a little way in from its kerb."""
    n, at = math.ceil(360 / STEP_DEG), max(LANE_M * 0.6, r - 0.8 * LANE_M)
    ring = [[round(x + at * math.cos(2 * math.pi * k / n), 2),
             round(y + at * math.sin(2 * math.pi * k / n), 2)] for k in range(n)]
    return {"points": ring + ring[:1], "width_m": LANE_M}


def _whole(g):
    """``g`` with its specks and pinholes gone, and no more corners than show."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    return unary_union([
        Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area >= ISLAND_M2])
        for p in _polygons(g.simplify(0.03)) if p.area >= 1.0])


def _pieces(g) -> list:
    """``g`` as rings with no holes, each the way round that has its inside on
    its left, none wider than :data:`PIECE_M`, each going in under the next."""
    from shapely.geometry import box
    from shapely.geometry.polygon import orient
    out = []
    for p in _polygons(g):
        x0, y0, x1, y1 = p.bounds
        wide, high = x1 - x0, y1 - y0
        if max(wide, high) > PIECE_M:
            at = ((x0 + x1) / 2, None) if wide >= high else (None, (y0 + y1) / 2)
        elif p.interiors:
            at = (p.interiors[0].centroid.x, None)
        else:
            ring = _cm(orient(p, 1.0).exterior.coords)[:-1]
            if len(ring) >= 3:
                out.append(ring)
            continue
        x, y = at
        halves = ((box(x0 - 1, y0 - 1, x + UNDER_M, y1 + 1), box(x - UNDER_M, y0 - 1, x1 + 1, y1 + 1))
                  if x is not None else
                  (box(x0 - 1, y0 - 1, x1 + 1, y + UNDER_M), box(x0 - 1, y - UNDER_M, x1 + 1, y1 + 1)))
        for half in halves:
            out += _pieces(p.intersection(half))
    return out


# ── the sidewalk past the yard ──────────────────────────────────────────────

@lru_cache(maxsize=8)
def _walks_on(key: tuple, ends: tuple, yard: tuple, walls: tuple, width: float, run: float) -> list:
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    streets = _paved(*key)["streets"]
    if streets.is_empty:
        return []
    lot = unary_union([Polygon(r).buffer(0) for r in yard])
    houses = unary_union([Polygon(w).buffer(0).buffer(width / 2 + WALL_M) for w in walls])
    out = []
    for (x, y), way in ends:
        here = Point(x, y)
        far, off = streets.distance(here), lot.distance(here)
        if not width / 2 < far < 2 * TURNING_M:            # no street of its own beside it
            continue
        # Where it may lie: as near the kerb as here, and off the yard. It follows the edge of that.
        room = streets.buffer(far, quad_segs=8).difference(lot.buffer(max(0.0, min(width / 2, off) - 0.01)))
        rings = [r for p in _polygons(room) for r in (p.exterior, *p.interiors)]
        ring = min(rings, key=here.distance, default=None)
        if ring is None or ring.distance(here) > 0.5:
            continue
        line = _along(ring, ring.project(here), run, way)
        hit = line.intersection(houses.union(streets.buffer(min(far, width / 2 + 0.1) - 0.02)))
        if not hit.is_empty:
            line = _part(line, min(line.project(Point(q)) for g in _parts(hit) for q in g.coords))
        if line.length >= width:
            out.append({"points": _cm(line.simplify(0.04).coords), "width_m": width})
    return out


def _along(ring, start: float, run: float, way: tuple):
    """``run`` metres of a closed line from ``start``, the way that sets off
    toward ``way``; never more than half of it, or two of them would meet."""
    from shapely.geometry import LineString, Point
    full = ring.length
    a, b = ring.interpolate((start + 1.0) % full), ring.interpolate((start - 1.0) % full)
    sign = 1 if (a.x - b.x) * way[0] + (a.y - b.y) * way[1] >= 0 else -1
    run = min(run, full * 0.45)
    # Its own corners in the order they are come to, and the two ends.
    at = sorted((d, p) for p in ring.coords[:-1]
                for d in ((ring.project(Point(p)) - start) * sign % full,) if 0.02 < d < run)
    ends = [ring.interpolate(start), ring.interpolate((start + sign * run) % full)]
    return LineString([ends[0].coords[0]] + [p for _d, p in at] + [ends[1].coords[0]])


# ── small helpers ───────────────────────────────────────────────────────────

def _part(line, to: float, since: float = 0.0):
    """What of a line lies between two places along it."""
    from shapely.ops import substring
    return substring(line, min(since, to), to)


def _parts(g) -> list:
    """What a line and a shape have in common, as things with coordinates."""
    return [p for part in g.geoms for p in _parts(part)] if hasattr(g, "geoms") else [g]


def _polygons(g) -> list:
    if g.geom_type == "Polygon":
        return [] if g.is_empty else [g]
    return [p for part in getattr(g, "geoms", ()) for p in _polygons(part)]


def _lines(g) -> list:
    if g.geom_type == "LineString":
        return [] if g.is_empty else [g]
    return [ln for part in getattr(g, "geoms", ()) for ln in _lines(part)]


def _cm(coords) -> list:
    """To the centimetre, and no place said twice in a row (a closed line stays
    closed)."""
    pts = [[round(x, 2), round(y, 2)] for x, y in coords]
    return [p for i, p in enumerate(pts) if not i or p != pts[i - 1]]
