"""
src/front_walk.py: the walk from a front door to the street (V5.40, F586).

Design principle P9 (uncertainty is a feature: never false precision). See
docs/DESIGN_PHILOSOPHY.md.

Nobody crosses a lawn to a front door. Where the walk runs is in no record, as no
driveway is (``src/driveway.py``), but it goes by where the door is, and that the
app works out by rule (``src/house_doors.py``). Looked at from above on real
Edmonton streets it is one of two:

* **With a garage in front, it runs along the garage's side wall and into the
  driveway.** The door stands back beside the garage, and between that wall and
  the grass lies a strip of concrete as wide as the door and its frame.
* **With none, straight out to the sidewalk**, where the house shows where its
  door is: under a porch, or in an entry that stands out of the front. Along a
  plain wall the door is only where such houses mostly have one, and a walk worked
  out from there lay beside the real one more often than on it: there is none.

:func:`way` is that rule, for the two who ask:

* :func:`guess`, for the scan: the walk a person's own yard may be missing, which
  *What the scan found* offers as it offers a driveway: one more row, unticked and
  called a guess (``src/scan_review.py``). None where something laid comes to the
  door already, or something drawn says that nobody walks there.
* ``src/scene_drives.py``, for the neighbours' front doors in 3D, as it gives
  their garages a driveway.

It is a line along the middle and a width, as a path that a person draws along its
middle is (``src/path_line.py``), so it is one thing that can be taken by its
corners. Qt-free, DB-free, network-free. Needs shapely; without it there is none.
"""

from __future__ import annotations

import math
from typing import NamedTuple, Optional

#: How wide a walk is that stands free, and the most one along a wall is, metres.
WIDE_M, WIDEST_M = 1.2, 1.8
#: A wall this near the door's middle line is the walk's edge, metres: no sliver
#: of grass is left between the two.
BESIDE_M = 1.5
#: What of that wall stands back by more than this has ground before it, metres.
STEPS_BACK_M = 0.35
#: How far askew of the door a wall may run and still be walked along, a metre out.
LEANS = 0.27
#: How far before the door a walk may turn, metres: past the foot of its steps.
TURNS_M = 1.0
#: A garage stands in front where the walk goes on along it at least this far.
GARAGE_M = 1.6
#: The farthest the driveway may lie to one side, and the longest walk.
ASIDE_M, MOST_M = 6.0, 20.0
#: How far out from the door the walls beside it are looked at, metres.
LANE_M = 6.0
#: The shortest worth drawing, and half of what one needs to get by.
LEAST_M, BY_M = 1.0, 0.35
#: A door with something laid this near it has its walk, metres.
COMES_M = 1.2
#: How much of a walk is left where its end and the lot's line have cut it, or it
#: is none; and how wide what is left has to be, metres.
KEPT, SLIVER_M = 0.55, 0.3
#: What one is made of here, unless the person says otherwise.
SURFACE = "concrete"


class Way(NamedTuple):
    """A walk: the line along its middle, door first, and how wide it is. Its far
    end runs on a little over what it comes to, for whoever lays it to cut; one
    that sets off askew begins a little behind the wall, or a wedge of grass lay
    before the door."""
    line: tuple
    width: float


def way(at: tuple, shown: bool, solid, drives, ends) -> Optional[Way]:
    """The walk from a door ``at`` ``(x, y, out x, out y)``, or from the edge of
    the porch before it; ``None`` where there is no way out, none is needed, or
    nothing says where it runs.

    ``shown``: whether the house shows where the door is (``house_doors.Door``);
    ``solid``: what stands round it, its own house with it; ``drives``: its
    driveways; ``ends``: what a walk straight out comes to (the sidewalk, or all
    that is not the yard). Shapely shapes, in metres."""
    from shapely.affinity import affine_transform
    from shapely.geometry import LineString, Point, box
    x, y, ux, uy = at
    # The door's own frame: how far out, and how far to the left of it.
    turned = (ux, uy, -uy, ux, -x * ux - y * uy, x * uy - y * ux)
    near = box(-0.5, -ASIDE_M - 1.0, MOST_M + 2.0, ASIDE_M + 1.0)
    solid, drives, ends = (affine_transform(g, turned).intersection(near)
                           for g in (solid, drives, ends))
    if (solid.intersects(Point(0.25, 0.0)) or ends.intersects(Point(0.1, 0.0))
            or drives.distance(Point(0.5, 0.0)) < WIDE_M / 2):
        return None                     # shut in, or it opens on to something
    out = ends.intersection(LineString([(0.1, 0.0), (MOST_M, 0.0)]))
    straight = None if out.is_empty else out.bounds[0]
    across = _to_drive(solid, drives)
    if across is not None and across[1] < GARAGE_M and not shown:
        return None
    if across is not None and (straight is None
                               or across[1] + across[2] <= straight):
        side, turn, over = across
        start, lean, wide = _lane(solid, turn + WIDE_M)
        corner = turn + wide / 2
        line = [None, (corner, start + lean * corner)]
        if over > abs(line[1][1] + side * wide / 2) + 0.05:
            line.append((corner, side * (over + 0.3)))
        else:                                   # it lies along the drive's edge
            line[1] = (turn + wide, start + lean * (turn + wide))
    elif shown and straight is not None and straight >= LEAST_M:
        start, lean, wide = _lane(solid, min(straight, LANE_M))
        lean = lean if straight <= LANE_M else 0.0
        line = [None, (straight + wide, start + lean * (straight + wide))]
    else:
        return None
    behind = -abs(lean) * wide / 2
    line[0] = (behind, start + lean * behind)
    if wide < 2 * BY_M or solid.intersects(LineString(
            [(0.15, start + lean * 0.15), *line[1:]]).buffer(
                BY_M, cap_style=2, join_style=2).difference(ends)):
        return None                             # nobody gets by there
    return Way(tuple((x + a * ux - c * uy, y + a * uy + c * ux)
                     for a, c in line), round(wide, 2))


def guess(project: dict, drives=()) -> list:
    """The front walk a design may be missing, as a feature ready to go into it
    (a ``path``, kept as one that was drawn along its middle is); ``[]`` without
    an outline, without a front door, and where one comes to the door already.
    ``drives``: the driveways offered beside it (``driveway.guess``)."""
    from src import driveway, frontage, scene_parts, yard_kinds
    from src.projection import Projector
    ring = frontage.boundary_ring(project)
    if not ring or len(ring) < 3:
        return []
    try:
        from shapely.geometry import Point, Polygon
        from shapely.ops import unary_union
    except ImportError:                                     # pragma: no cover
        return []
    doors = [d for d in scene_parts.doors_of(project) if d["kind"] == "front"]
    if not doors:
        return []
    proj = Projector(doors[0]["lat"], doors[0]["lng"])

    def area(points):
        return Polygon([proj.to_xy(p[1], p[0]) for p in points]).buffer(0)
    yard, there = area(ring), driveway.There(project, proj)
    driven = unary_union([
        area(r) for f in [*(project.get("features") or []), *drives]
        if getattr(yard_kinds.kind_of(f), "key", "") == "driveway"
        for r in yard_kinds.footprint_rings(f) if len(r) >= 3] or [Polygon()])
    outside, out = yard.buffer(MOST_M + 10.0).difference(yard), []
    for d in doors:
        lat, lng, bearing = d["step"]
        x, y = proj.to_xy(lat, lng)
        ux, uy = (f(math.radians(bearing)) for f in (math.sin, math.cos))
        if there.paved.distance(Point(x + 0.3 * ux, y + 0.3 * uy)) < COMES_M:
            continue
        walk = way((x, y, ux, uy), d["shown"], there.solid, driven, outside)
        cut = walk and laid(walk, unary_union([outside, driven]))
        if cut and not there.says_no(cut, walk=True):
            out.append(_feature(walk, cut, proj))
    return out


def laid(walk: Way, minus):
    """A walk's ground, its far end cut by what it comes to (``minus``); ``None``
    where less than most of it is left. No sliver is left along the edge of what
    cut it."""
    from shapely.geometry import Point, Polygon
    from src.path_line import strip_m
    whole = Polygon(strip_m(walk.line, walk.width))
    (ax, ay), (bx, by) = walk.line[:2]
    long = math.hypot(bx - ax, by - ay)
    here = Point(ax + 0.3 * (bx - ax) / long, ay + 0.3 * (by - ay) / long)
    left = whole.difference(minus)
    for by_m in (-SLIVER_M / 2, SLIVER_M / 2):
        left = left.buffer(by_m, join_style=2)
    cut = next((p for p in _polygons(left.intersection(whole))
                if p.contains(here)), None)
    if cut is None or cut.interiors or cut.area < KEPT * whole.area:
        return None
    return cut.simplify(0.02)


def _feature(walk: Way, cut, proj) -> dict:
    from shapely.geometry import LineString
    from src import path_line, yard_kinds
    line = LineString(walk.line).intersection(cut)
    points = [proj.to_latlng(*p) for p in (
        line.coords if line.geom_type == "LineString" else walk.line)]
    f = path_line.feature(points, {"kind": "path", "surface": SURFACE,
                                   "width_m": walk.width})
    ring = [[round(lng, 7), round(lat, 7)] for lat, lng in (
        proj.to_latlng(*p) for p in cut.exterior.coords[:-1])]
    ring.append(list(ring[0]))
    f["geometry"]["coordinates"] = [ring]
    f["properties"]["area_m2"] = round(yard_kinds.ring_area_m2(ring), 1)
    return f


def pieces(walk: Way) -> list:
    """A walk as the straight pieces it is poured in, ``(corners, (x, y, ux,
    uy))`` each: the one from the door runs on across the turn, and the next
    begins at its side."""
    from src.path_line import strip_m
    out, half = [], walk.width / 2
    for i, ((ax, ay), (bx, by)) in enumerate(zip(walk.line, walk.line[1:])):
        long = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / long, (by - ay) / long
        if i:
            ax, ay = ax + half * ux, ay + half * uy
        if i + 2 < len(walk.line):
            bx, by = bx + half * ux, by + half * uy
        if (bx - ax) * ux + (by - ay) * uy > 0.05:
            out.append((strip_m([(ax, ay), (bx, by)], walk.width),
                        (ax, ay, ux, uy)))
    return out


def _lane(solid, far: float) -> tuple:
    """Where the walk's middle runs, from the door out to ``far``: ``(how far to
    the left of the door it begins, how much farther a metre out, how wide it
    is)``. Half its width to either side of the door's middle, or to the wall
    beside it, along which it then runs."""
    from shapely.geometry import LineString
    long, lean = 0.5, 0.0
    for p in _polygons(solid):
        ring = list(p.exterior.coords)
        for (a0, c0), (a1, c1) in zip(ring, ring[1:]):
            on = min(max(a0, a1), far) - max(min(a0, a1), 0.0)
            if (on > long and abs(c1 - c0) < LEANS * abs(a1 - a0)
                    and min(abs(c0), abs(c1)) < BESIDE_M):
                long, lean = on, (c1 - c0) / (a1 - a0)
    sides = []
    for side in (-1, 1):
        gaps = []
        for k in range(9):
            a = 0.2 + (far - 0.4) * k / 8
            hit = solid.intersection(LineString(
                [(a, lean * a), (a, lean * a + side * BESIDE_M)]))
            if not hit.is_empty:
                _a0, c0, _a1, c1 = hit.bounds
                gaps.append(min(abs(c0 - lean * a), abs(c1 - lean * a)))
        near = min(gaps, default=BESIDE_M)
        sides.append(None if len(gaps) < 3 and near > WIDE_M / 2 else max(
            g for g in gaps if g - near <= STEPS_BACK_M))
    half = WIDE_M / 2
    right, left = (half if w is None else w for w in sides)
    if sides[0] is None and sides[1] is not None:
        right = max(WIDE_M - left, half - 0.1, min(half, WIDEST_M - left))
    elif sides[1] is None and sides[0] is not None:
        left = max(WIDE_M - right, half - 0.1, min(half, WIDEST_M - right))
    return (left - right) / 2, lean, left + right


def _to_drive(solid, drives) -> Optional[tuple]:
    """``(which side, how far out the walk turns, how far across to the drive)``,
    or ``None`` where no driveway lies beside the way out. It turns as soon as
    there is no wall between: at the garage's front (which may stand a little
    askew to the door)."""
    from shapely.geometry import LineString, Point
    best = None
    turns = sorted({TURNS_M} | {
        round(a + on, 2) for p in _polygons(drives) for a, _c in p.exterior.coords
        for on in (0.05, 0.25, 0.5, 0.8) if TURNS_M < a + on < MOST_M / 2})
    for side in (-1, 1):
        for a in turns:
            line = LineString([(a, 0.0), (a, side * ASIDE_M)])
            hit = drives.intersection(line)
            if hit.is_empty:
                continue
            here = Point(a, 0.0)
            over, wall = hit.distance(here), solid.intersection(line)
            if wall.is_empty or wall.distance(here) > over - 0.05:
                if best is None or a + over < best[1] + best[2]:
                    best = (side, a, over)
                break
    return best


def _polygons(g) -> list:
    if g.geom_type == "Polygon":
        return [] if g.is_empty else [g]
    return [p for part in getattr(g, "geoms", ()) for p in _polygons(part)]
