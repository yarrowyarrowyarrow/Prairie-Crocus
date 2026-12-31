"""
src/frontage.py — which edge faces the street (V2.58).

Design principle P9 (uncertainty is a feature — ship ranges and confidence,
never false precision) — see docs/DESIGN_PHILOSOPHY.md.

:mod:`src.cues_to_care` needs to know which side of a property the public sees,
because "a mown strip along the frontage" is the strongest cue there is. Until
now it could not: nothing in this app knew where the road was, so it reused the
assumption the ``sidewalk`` camera already documents — *the south edge, "because
that is the street side of a north-facing prairie lot far more often than not"*
— and said so in the line it affected.

    Author's request (V2.58): *"lets find a way to add the road data."*

So this measures it. :func:`src.osm_features.fetch_roads` pulls street
centrelines from the same Overpass source that already supplies trees and
buildings; this module turns those plus a property boundary into *which edge*.

**The assumption does not go away, it gets demoted.** There is no road data for
every property, no network on every run, and no guarantee OSM has the street.
So the result always says which of the two it is — measured or assumed — and the
caller prints that word. A measurement that cannot say when it is a guess is
worse than a guess that admits it.

**Which side, since V5.13 (F454).** Until then the street was whatever road lay
nearest the middle of the lot, and its direction the way from there to that
point. Of 40 house lots drawn at random from Edmonton's, 18 have a back lane,
and on all 18 the lane is the nearer: the front yard, the neat edge, the
sidewalk and the first 3D view all faced the garages. So a lot has sides
(:func:`sides_of`), and its front is the side a street runs square past, the
nearer and the narrower first; a lane counts only where no street is in reach.
Measured on 570 surveyed lots in St. Albert, whose addresses say which street
is theirs: 99 in a hundred right, 86 before. ``bearing`` is the way that side
faces, square to it, and no longer the way to a point on the road.

A person's answer is one of eight words and a lot stands as it stands, so the
word is read as the lot's own side nearest to it (:func:`side_toward`), and
where a recorded street runs past that side the street is the recorded one.

Qt-free and network-free: roads come in as data, so every case here is testable
without touching Overpass.
"""

from __future__ import annotations

import math
from typing import NamedTuple, Optional

#: A road further than this from the middle of the lot is not this property's
#: frontage — it is the next street over. Generous enough for a deep rural lot.
MAX_ROAD_DISTANCE_M = 60.0

#: OpenStreetMap's class for a back lane, a driveway and a car park's aisle.
LANES = ("service",)
#: Edges of an outline that turn less than this into one another are one side:
#: a street that bends takes the lot line with it.
ONE_SIDE_DEG = 30.0
#: A street is a side's own where it runs past it square, within this. The cut
#: corner of a corner lot looks at two streets from 45 degrees and is neither's.
SQUARE_DEG = 30.0
#: How far off its middle a side's own street can run.
REACH_M = 40.0
#: Of two sides that streets run past, a lot is entered over the narrower: what
#: a metre of a side's length counts beside a metre to its street.
NARROW = 0.3
#: A shorter piece of the outline than this is a jog in a line, not a side.
LEAST_SIDE_M = 5.5
#: How far the side a person means can stand from the word they chose.
TOLD_DEG = 60.0
#: How far behind a lot its own back lane runs, to the lane's middle.
LANE_M = 12.0
#: And the longest a cut corner is, which nobody means.
CUT_CORNER_M = 10.0

#: Compass names for the eight sectors, used when reporting which edge it is.
_COMPASS = ("north", "north-east", "east", "south-east",
            "south", "south-west", "west", "north-west")
_BEARINGS = {name: 45.0 * i for i, name in enumerate(_COMPASS)}


class Frontage(NamedTuple):
    """Which way the property faces, and how confidently.

    ``bearing`` is degrees clockwise from north: the way the side toward the
    street faces, square to it. ``measured`` is False when no recorded road
    runs past that side. ``distance_m`` is from the side to the street's
    centreline.
    """
    bearing: float
    side: str
    measured: bool
    road_name: str = ""
    distance_m: Optional[float] = None
    #: The person said which side the street is on (V3.29, PY-7).
    told: bool = False

    @property
    def known(self) -> bool:
        """Measured from roads or said by the person: not a guess."""
        return self.measured or self.told

    @property
    def note(self) -> str:
        """The phrase the caller puts in the sentence it affects."""
        if self.told:
            return f"the {self.side} side, as you said"
        if not self.measured:
            return ("assuming the street is on the south side, as the "
                    "sidewalk view does")
        where = f" ({self.road_name})" if self.road_name else ""
        return f"the {self.side} edge, from mapped road data{where}"


def compass(bearing: float) -> str:
    """The eight-point compass name for a bearing in degrees from north."""
    idx = int(((float(bearing) % 360.0) + 22.5) // 45.0) % 8
    return _COMPASS[idx]


#: What the app assumed before it could measure. Bearing 180 = due south.
ASSUMED = Frontage(bearing=180.0, side="south", measured=False)


class Side(NamedTuple):
    """One side of a lot, in metres."""
    faces: float                    #: the way out over it, degrees from north
    length_m: float
    middle: tuple                   #: ``(x, y)``, halfway along it
    cut: bool = False               #: the cut corner of a corner lot


def _turn(a: float, b: float) -> float:
    """The angle between two bearings, 0 to 180."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


def _bearing(dx: float, dy: float) -> float:
    return math.degrees(math.atan2(dx, dy)) % 360.0


def sides_of(ring_xy: Optional[list]) -> list:
    """The sides of an outline ``[(x, y), …]`` in metres, in order round it:
    edges that run into one another with less than :data:`ONE_SIDE_DEG` of
    turn are one. ``[]`` for a ring with no corners."""
    from src.geometry import signed_area
    ring = [(float(p[0]), float(p[1])) for p in ring_xy or []]
    ring = [p for i, p in enumerate(ring) if math.dist(p, ring[i - 1]) > 0.05]
    n = len(ring)
    if n < 3 or abs(signed_area(ring)) < 1.0:
        return []
    if signed_area(ring) < 0:
        ring.reverse()                  # round to the left: out is to the right
    way = [_bearing(ring[(i + 1) % n][0] - ring[i][0],
                    ring[(i + 1) % n][1] - ring[i][1]) for i in range(n)]
    corners = [i for i in range(n) if _turn(way[i], way[i - 1]) >= ONE_SIDE_DEG]
    out = []
    for a, b in zip(corners, corners[1:] + [n + corners[0]] if corners else []):
        run = [ring[k % n] for k in range(a, b + 1)]
        steps = [math.dist(p, q) for p, q in zip(run, run[1:])]
        dx, dy = run[-1][0] - run[0][0], run[-1][1] - run[0][1]
        if math.hypot(dx, dy) < 0.05:
            continue
        left, middle = sum(steps) / 2.0, run[0]
        for (x0, y0), (x1, y1), step in zip(run, run[1:], steps):
            if left <= step:
                t = left / step
                middle = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
                break
            left -= step
        out.append(Side(_bearing(dy, -dx), sum(steps), middle))
    return [s._replace(cut=_is_cut(out, i)) for i, s in enumerate(out)]


def _is_cut(sides: list, i: int) -> bool:
    """Whether side ``i`` is a corner cut off, as they are where two streets
    meet: short, between two longer sides, and turned from both."""
    s, before, after = sides[i], sides[i - 1], sides[(i + 1) % len(sides)]
    return (len(sides) > 4 and s.length_m <= CUT_CORNER_M
            and min(before.length_m, after.length_m) > s.length_m
            and all(ONE_SIDE_DEG <= _turn(s.faces, o.faces) <= 60.0
                    for o in (before, after)))


def side_toward(ring_xy: Optional[list], bearing: float) -> float:
    """The way the lot's own side nearest to ``bearing`` faces: a side told as
    one of eight words, on a lot that stands as it stands. ``bearing`` itself
    where no side is within :data:`TOLD_DEG` of it (a corner to the street).

    By the angle, and not by how long a side is: the long flank of a narrow
    lot won over its front as soon as the lot stood turned from the compass."""
    near = [(_turn(s.faces, bearing), -s.length_m, s.faces)
            for s in sides_of(ring_xy) if not s.cut
            and _turn(s.faces, bearing) <= TOLD_DEG]
    if not near:
        return float(bearing) % 360.0
    least = min(near)[0]
    return min((n for n in near if n[0] <= least + 2.0),
               key=lambda n: n[1])[2]


def _past(side: Side, line: list) -> tuple:
    """``(metres, degrees off square)`` from a side's middle to the nearest
    point of a street ``[(x, y), …]``."""
    (px, py), best = side.middle, (float("inf"), 180.0)
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        x, y = _nearest(px, py, ax, ay, bx, by)
        d = math.hypot(x - px, y - py)
        if d < best[0]:
            best = (d, _turn(_bearing(x - px, y - py), side.faces)
                    if d > 0.05 else 0.0)
    return best


def _nearest(px, py, ax, ay, bx, by) -> tuple:
    """The nearest point on a segment, and not its nearer end: a street runs
    well past the lot it serves, and both its ends lie off to a side."""
    dx, dy = bx - ax, by - ay
    long = dx * dx + dy * dy
    t = 0.0 if long == 0.0 else max(
        0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / long))
    return ax + t * dx, ay + t * dy


def _front(sides: list, roads: list, reach: float = REACH_M
           ) -> Optional[tuple]:
    """``(side, road, metres)``: the side one of ``roads`` runs square past
    within ``reach``, the nearer and the narrower first, or ``None``."""
    least = min(LEAST_SIDE_M, 0.3 * max((s.length_m for s in sides),
                                        default=0.0))
    best = None
    for s in sides:
        if s.length_m < least:
            continue
        # A line with a jog in it is as long as its pieces together.
        wide = sum(o.length_m for o in sides if _turn(o.faces, s.faces) < 15.0)
        for road in roads:
            d, off = _past(s, road["xy"])
            if d > reach or off > SQUARE_DEG:
                continue
            cost = d + NARROW * wide
            if best is None or cost < best[0]:
                best = (cost, s, road, d)
    return best[1:] if best else None


def _in_metres(boundary_ring: Optional[list], roads: Optional[list]) -> tuple:
    """``(ring, roads)`` about the lot's middle: the outline's corners as
    ``(x, y)``, and each road with its line as ``xy``."""
    from src.projection import Projector

    def pairs(line):
        return [(float(p[1]), float(p[0])) for p in line or []
                if isinstance(p, (list, tuple)) and len(p) >= 2]
    corners = pairs(boundary_ring)
    if len(corners) > 1 and corners[0] == corners[-1]:
        corners = corners[:-1]                     # the closing point, twice
    proj = Projector.for_positions(corners)
    lines = [(road, proj.project_many(pairs(road.get("line"))))
             for road in roads or []]
    return (proj.project_many(corners),
            [dict(road, xy=xy) for road, xy in lines if len(xy) >= 2])


def frontage_from_roads(boundary_ring: list, roads: Optional[list],
                        *, max_distance_m: float = MAX_ROAD_DISTANCE_M
                        ) -> Frontage:
    """Which edge faces the street, measured where possible.

    ``boundary_ring`` is ``[[lng, lat], …]``; ``roads`` are
    :func:`src.osm_features.fetch_roads` dicts. Returns :data:`ASSUMED` when
    there is no boundary, no road data, or nothing close enough — never raises,
    and never silently upgrades a guess into a measurement.
    """
    ring, lines = _in_metres(boundary_ring, roads)
    if not ring or not lines:
        return ASSUMED
    sides = sides_of(ring)
    lanes = [r for r in lines if (r.get("highway") or "") in LANES]
    for some in ([r for r in lines if r not in lanes], lanes):
        got = _front(sides, some)
        if got is None:
            # None runs square past a side near by (a lot behind another, a
            # bend): the side toward the nearest there is.
            got = _nearest_road(ring, some, max_distance_m)
        if got is None:
            # Nor is one near (a house that looks out over a green): the
            # street across it, before the lane behind.
            got = _front(sides, some, max_distance_m)
        if got is not None:
            return _measured(*got)
    return ASSUMED


def _nearest_road(ring: list, roads: list, reach: float) -> Optional[tuple]:
    """``(side, road, metres)`` for the road nearest the lot's middle."""
    best = None
    for road in roads:
        for (ax, ay), (bx, by) in zip(road["xy"], road["xy"][1:]):
            x, y = _nearest(0.0, 0.0, ax, ay, bx, by)
            d = math.hypot(x, y)
            if d <= reach and (best is None or d < best[2]):
                best = (_bearing(x, y), road, d)
    if best is None:
        return None
    return (Side(side_toward(ring, best[0]), 0.0, (0.0, 0.0)), *best[1:])


def _measured(side: Side, road: dict, dist: float) -> Frontage:
    return Frontage(bearing=side.faces, side=compass(side.faces),
                    measured=True, road_name=road.get("name") or "",
                    distance_m=round(dist, 1))


def frontage_for_project(project: dict, roads: Optional[list] = None,
                         *, told: str = "") -> Frontage:
    """The project's frontage, from its stored roads unless some are passed in.

    Roads are read off the project so the answer survives offline: they are
    fetched once and kept with the design, exactly like the building footprints
    and the site's climate readings.

    ``told`` is an answer the design does not hold yet (a plan being made).
    The person's answer wins over the measured and the assumed (V3.29, PY-7):
    they know where their street is. **An answer left as it was offered is the
    measured one** (F454): Plan My Yard fills in what the roads say, and until
    V5.13 pressing its button threw the street itself away and kept the word.
    """
    told = (told or (((project or {}).get("properties") or {}).get(
        "site_config") or {}).get("street_side") or "").strip().lower()
    ring = boundary_ring(project)
    if roads is None:
        roads = roads_in_project(project)
    seen = frontage_from_roads(ring, roads)
    if told not in _BEARINGS:
        if seen.measured or not ring:
            return seen
        return seen._replace(bearing=side_toward(_in_metres(ring, None)[0],
                                                 seen.bearing))
    if seen.measured and seen.side == told:
        return seen._replace(told=True)
    corners, lines = _in_metres(ring, roads)
    faces = side_toward(corners, _BEARINGS[told])
    said = Frontage(bearing=faces, side=told, measured=False, told=True)
    # The street that runs past the side they named, if one is on record.
    theirs = [s for s in sides_of(corners) if _turn(s.faces, faces) < 1.0]
    got = _front(theirs, [r for r in lines
                          if (r.get("highway") or "") not in LANES])
    if got is None:
        return said
    return _measured(*got)._replace(side=told, told=True)


def house_of(ring_xy: Optional[list], buildings_xy: list) -> Optional[list]:
    """Which of ``buildings_xy`` (rings in metres) is the lot's own house: the
    largest whose middle stands in the outline ``ring_xy``; where none does (a
    back yard outlined up to its house), the one nearest to it, the larger of
    two as near. With no outline the largest there is. ``None`` with none.

    Until V5.13 (F454) two places took the largest building in the design,
    which after *Scan this area* is a neighbour's as often as not."""
    from src.geometry import in_ring, signed_area
    rings = [r for r in buildings_xy or [] if len(r) >= 3]
    if not rings:
        return None

    def size(r):
        return abs(signed_area(r))
    lot = [(float(p[0]), float(p[1])) for p in ring_xy or []]
    if len(lot) < 3:
        return max(rings, key=size)
    inside = [r for r in rings
              if in_ring(sum(p[0] for p in r) / len(r),
                         sum(p[1] for p in r) / len(r), lot)]
    if inside:
        return max(inside, key=size)

    def off(r):
        edges = list(zip(lot, lot[1:] + lot[:1]))
        return min(math.dist(p, _nearest(*p, *a, *b))
                   for p in r for a, b in edges)
    return min(rings, key=lambda r: (round(off(r)), -size(r)))


def house_in(project: dict) -> Optional[dict]:
    """The feature of a design that is the lot's own house
    (:func:`house_of`), or ``None`` with no building."""
    lot, walls = _walls(project)
    house = house_of(lot, [ring for ring, _f in walls])
    return next((f for ring, f in walls if ring is house), None)


def roofs_in(project: dict) -> list:
    """The area of each roof of the yard's own, m², the largest first (V5.13,
    F459): the house, the garage, the shed, and not the neighbours' that a scan
    brings for their shade. With no outline to say whose is whose, the one
    building there is, and of several none."""
    from src.geometry import in_ring, signed_area
    lot, walls = _walls(project)
    if len(lot) >= 3:
        walls = [(ring, f) for ring, f in walls
                 if in_ring(sum(p[0] for p in ring) / len(ring),
                            sum(p[1] for p in ring) / len(ring), lot)]
    elif len(walls) > 1:
        return []
    return sorted((abs(signed_area(ring)) for ring, _f in walls), reverse=True)


def _walls(project: dict) -> tuple:
    """``(the outline, [(a building's ring, its feature), …])``, in metres."""
    from src import yard_kinds
    from src.projection import Projector
    walls = []
    for f in (project or {}).get("features", []) or []:
        if yard_kinds.is_building_footprint(f.get("properties") or {}):
            ring = yard_kinds.footprint_ring(f)
            if ring:
                walls.append((ring, f))
    if not walls:
        return [], []
    lng0, lat0 = walls[0][0][0][:2]
    proj = Projector(lat0, lng0)

    def metres(ring):
        return [proj.to_xy(p[1], p[0]) for p in ring]
    return (metres(boundary_ring(project)),
            [(metres(ring), f) for ring, f in walls])


def lane_behind(project: dict, front: Frontage) -> bool:
    """Whether a recorded back lane runs past the side of the lot away from its
    street (V5.13): what a back yard falls toward, or a gate opens on."""
    ring, lines = _in_metres(boundary_ring(project), roads_in_project(project))
    if not ring or not front.known:
        return False
    behind = [s for s in sides_of(ring) if _turn(s.faces, front.bearing) > 135.0]
    lanes = [r for r in lines if (r.get("highway") or "") in LANES]
    return any(d <= LANE_M and off <= SQUARE_DEG
               for s in behind for d, off in (_past(s, r["xy"]) for r in lanes))


def boundary_ring(project: dict) -> list:
    for f in (project or {}).get("features", []) or []:
        props = f.get("properties") or {}
        if props.get("element_type") != "property_boundary":
            continue
        coords = (f.get("geometry") or {}).get("coordinates") or []
        if coords and isinstance(coords[0], list):
            return coords[0] if isinstance(coords[0][0], list) else coords
    return []


#: Feature type the fetched roads are stored as on the project.
ROAD_ELEMENT_TYPE = "osm_road"


def roads_in_project(project: dict) -> list:
    out = []
    for f in (project or {}).get("features", []) or []:
        props = f.get("properties") or {}
        if props.get("element_type") != ROAD_ELEMENT_TYPE:
            continue
        coords = (f.get("geometry") or {}).get("coordinates") or []
        if len(coords) >= 2:
            out.append({"line": coords, "name": props.get("name") or "",
                        "highway": props.get("highway") or ""})
    return out


def store_roads(project: dict, roads: list) -> int:
    """Persist fetched roads on the project. Returns how many were stored.

    Replaces any previously stored set, so a re-fetch after the pin moves does
    not leave the old street behind.
    """
    feats = [f for f in (project or {}).get("features", []) or []
             if (f.get("properties") or {}).get("element_type")
             != ROAD_ELEMENT_TYPE]
    added = 0
    for road in roads or []:
        line = road.get("line") or []
        if len(line) < 2:
            continue
        feats.append({
            "type": "Feature",
            "geometry": {"type": "LineString", "coordinates": line},
            "properties": {"element_type": ROAD_ELEMENT_TYPE,
                           "name": road.get("name") or "",
                           "highway": road.get("highway") or ""},
        })
        added += 1
    project["features"] = feats
    return added
