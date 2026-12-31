"""
exclusion.py — Keep-out zones for the design generator (V1.50).

Stops generated plants from landing on top of things that are already there:
user-marked / auto-imported existing trees and buildings, and the design's own
water structures (a pond/swale/rain garden shouldn't sprout plants in its
middle). A point is kept out by a circle ``(lat, lng, radius_m)``; a candidate
position is rejected when it falls inside any circle.

**A drawn shape is kept out as the shape (V3.18, PY-3).** Until V3.18 a path, a
patio or a building footprint was kept out as one circle about its centre,
reaching its farthest corner, so a 1 x 10 m path blotted out a circle of 5 m
radius and half of a 15 x 10 m yard (42 plants fell to 18), and a patio over
the south 60% of a yard left room for 5. :func:`keepout_areas` keeps those as
polygons, tested in plain Python on a small local metric frame, and the
generator reads it; :func:`keepout_circles` remains the coarse view, every
keep-out as a circle.

Qt-free, no deps. Distance uses the same local cos-lat metric projection as
``src/layout.py`` / ``src/llm_design.py`` so it agrees with placement and
clipping (≈1 % error under ~2 km, well within planting tolerance).

Feature sources (project FeatureCollection):
  * ``existing_tree``     → canopy_radius_m (fallback size_m/2): the whole
    crown, which trees, shrubs, the plan's drifts and its structures keep out
    of. The ground under a crown is planted by a rule of its own since V5.13
    (F463, ``src/under_trees.py``), which asks with ``under=True`` and is
    given only the trunk's circle of a tree a plan plants under.
  * ``existing_building`` → canopy_radius_m (footprint half-width).
  * ``canopy_footprint`` Polygons (OSM buildings, hand-drawn building/canopy
    perimeters, nDSM-extracted footprints) → canopy_radius_m + a centroid
    (stored for OSM, else derived from the ring). They are polygons, not points,
    but still keep planting out.
  * ``structure`` whose struct id is a water feature → struct size_m / 2.
"""

from __future__ import annotations

import math

from src import yard_kinds
from src.geometry import in_ring
from src.projection import M_PER_DEG_LAT

_M_PER_DEG = M_PER_DEG_LAT

# Design-placed structures that exclude planting on top: since V3.71 every one
# whose kind Plan My Yard keeps out of (``src/yard_kinds.py``), at the footprint
# the map draws for it. Until then only the water structures and a brush pile
# were (V3.29), and a plan put plants inside a shed or a fire pit.
#: A rain garden is planted by a rule of its own since V3.83 (F281,
#: ``src/rain_garden_planting.py``), so the main pass keeps out of it too.
EXCLUDING_STRUCTURE_IDS = frozenset(
    yard_kinds.struct_ids(planting=yard_kinds.KEEP_OUT)
    + yard_kinds.struct_ids(own_planting=True))

#: A structure feature's id, wherever it was stored.
_struct_id_of = yard_kinds.struct_id_of


# What the generator plants AROUND, not on, and what it plants INTO: one answer
# with the overview's planting area since V3.28 (PY-2), so a plan goes where the
# overview measures. Until then a Lawn Area was planted (32 of 42 plants on a
# lawn over 60% of a yard) and a Garden Bed was ignored (1 of 42 in it). Read
# from each feature's kind since V3.72 (``src/yard_kinds.py``): a deck or a rain
# garden is stored with an older copy's shape type.
_AREA_TYPES = ("custom_shape", "canopy_footprint")


def fill_regions(project_dict: dict) -> list:
    """Rings ``[[lng, lat], …]`` of the beds and conversion zones, drawn or
    (since V3.71) placed: the areas the generator plants INTO. Empty when
    there are none."""
    out: list = []
    for f in (project_dict or {}).get("features", []) or []:
        props = f.get("properties", {}) or {}
        if (props.get("element_type") in _AREA_TYPES + ("structure",)
                and yard_kinds.is_fill(f)
                and not yard_kinds.own_planting_of(f)):
            ring = yard_kinds.footprint_ring(f)
            if ring and len(ring) >= 3:
                out.append(ring)
    return out


#: A bed reaches out of the outline when this much of it does, m²: a hand that
#: drew a bed a little over the line has drawn a bed on the line.
OUTSIDE_M2 = 1.0


def around(boundary, project_dict: dict):
    """The outline a plan looks for its places on, ``[[lat, lng], …]``: the
    yard's own; with none, the box round its beds (V3.28, PY-10: a bed alone
    is enough to plan); and with a bed past it, both together (F467, V5.13): a
    boulevard's garden is drawn beyond the lot line, and was left bare."""
    from src.geometry import hull
    rings = fill_regions(project_dict) + [
        ring for ring, _rule, _f in own_planted(project_dict)]
    if not boundary:
        lats = [p[1] for r in rings for p in r]
        lngs = [p[0] for r in rings for p in r]
        return ([[min(lats), min(lngs)], [min(lats), max(lngs)],
                 [max(lats), max(lngs)], [max(lats), min(lngs)]]
                if rings else None)
    step = SPOT_STEPS_M[0]
    past = [p for ring in rings for p in _spots(ring, step)
            if not in_ring(p[0], p[1], boundary)]
    if len(past) * step * step < OUTSIDE_M2:
        return boundary
    return hull([(float(p[0]), float(p[1])) for p in boundary]
                + [(p[1], p[0]) for r in rings for p in r])


def _spots(ring, step: float) -> list:
    """``[(lat, lng)]`` every ``step`` metres over a GeoJSON ring."""
    lats, lngs = [p[1] for p in ring], [p[0] for p in ring]
    dlat = step / _M_PER_DEG
    dlng = dlat / (math.cos(math.radians(lats[0])) or 1e-9)
    return [(la, ln)
            for la in (min(lats) + (j + 0.5) * dlat
                       for j in range(int((max(lats) - min(lats)) / dlat) + 1))
            for ln in (min(lngs) + (i + 0.5) * dlng
                       for i in range(int((max(lngs) - min(lngs)) / dlng) + 1))
            if in_ring(ln, la, ring)]


#: How far apart :func:`open_spots` looks, metres, from the widest step to the
#: narrowest it goes down to.
SPOT_STEPS_M = (0.5, 0.25, 0.12)


def open_spots(rings: list, keepout) -> list:
    """``[(lat, lng)]`` on the open ground of a plan's beds (``rings`` as
    :func:`fill_regions` gives them), as near together as it takes to find
    some; ``[]`` when they hold none, a bed wholly under a spruce.

    F467 (V5.13): a plan starts its drifts from a grid laid over the yard, a
    metre and more apart, and a strip 40 cm wide lay between two of its lines.
    The plan then took the whole yard for its bed, and 12 plants of 18 went out
    on the lawn."""
    for step in SPOT_STEPS_M:
        out = [p for ring in rings or [] for p in _spots(ring, step)
               if is_clear(p[0], p[1], keepout)]
        if out:
            return out
    return []


def own_planted(project_dict: dict) -> list:
    """``(ring, rule, feature)`` for each area planted by a rule of its own
    (V3.83, F281: a rain garden, drawn or placed): ground the plan plants, but
    not with its main pass, which keeps out of it (:func:`keepout_areas`)."""
    out: list = []
    for f in (project_dict or {}).get("features", []) or []:
        props = f.get("properties", {}) or {}
        rule = yard_kinds.own_planting_of(f)
        if rule and props.get("element_type") in _AREA_TYPES + ("structure",):
            ring = yard_kinds.footprint_ring(f)
            if ring and len(ring) >= 3:
                out.append((ring, rule, f))
    return out


class _Shape:
    """A drawn keep-out polygon, in metres east and north of its first vertex.

    Built once a pass, so the per-candidate test is a bounding-box check and,
    near the shape, a ray cast and a distance to its edges: plain arithmetic on
    a handful of vertices, with no geometry library in the scoring loop."""

    __slots__ = ("lat0", "lng0", "kx", "pts", "box", "beds")

    def __init__(self, ring, beds=()):
        self.beds = list(beds)      # rings the shape gives way to (F468)
        self.lat0, self.lng0 = float(ring[0][1]), float(ring[0][0])
        self.kx = _M_PER_DEG * (math.cos(math.radians(self.lat0)) or 1e-9)
        pts = [((float(p[0]) - self.lng0) * self.kx,
                (float(p[1]) - self.lat0) * _M_PER_DEG) for p in ring]
        if pts[0] == pts[-1]:
            pts.pop()
        self.pts = pts
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        self.box = (min(xs), min(ys), max(xs), max(ys))

    def blocks(self, lat: float, lng: float, margin: float = 0.0) -> bool:
        """True when ``(lat, lng)`` is inside the shape or within ``margin``
        metres of its edge, and in no bed that is on top of it."""
        return self._reaches(lat, lng, margin) and not any(
            in_ring(lng, lat, bed) for bed in self.beds)

    def _reaches(self, lat: float, lng: float, margin: float) -> bool:
        x = (lng - self.lng0) * self.kx
        y = (lat - self.lat0) * _M_PER_DEG
        x0, y0, x1, y1 = self.box
        if x < x0 - margin or x > x1 + margin or y < y0 - margin or y > y1 + margin:
            return False
        pts = self.pts
        inside = in_ring(x, y, pts)
        if inside or margin <= 0:
            return inside
        m2 = margin * margin
        for i in range(len(pts)):
            (ax, ay), (bx, by) = pts[i - 1], pts[i]
            dx, dy = bx - ax, by - ay
            t = 0.0
            if dx or dy:
                t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy)
                                 / (dx * dx + dy * dy)))
            ex, ey = ax + t * dx - x, ay + t * dy - y
            if ex * ex + ey * ey < m2:
                return True
        return False


class KeepOut:
    """Everything a pass keeps planting out of: ``circles`` for points
    (existing trees, structures) and ``shapes`` for drawn areas and footprints.
    Adding two (or a list of circles) merges them; empty is falsy."""

    __slots__ = ("circles", "shapes")

    def __init__(self, circles=(), shapes=()):
        self.circles = list(circles)
        self.shapes = list(shapes)

    def __add__(self, other):
        o = as_keepout(other)
        return KeepOut(self.circles + o.circles, self.shapes + o.shapes)

    def __radd__(self, other):
        return as_keepout(other) + self

    def __bool__(self) -> bool:
        return bool(self.circles or self.shapes)

    def geometry(self, proj):
        """All of it as one shapely shape in ``proj``'s metres, or ``None``
        when empty (F463). Needs shapely, which no pass here does."""
        from shapely.geometry import Point, Polygon
        from shapely.ops import unary_union
        parts = [Point(*proj.to_xy(la, ln)).buffer(r, 24)
                 for la, ln, r in self.circles]
        for s in self.shapes:
            ring = Polygon([proj.to_xy(s.lat0 + y / _M_PER_DEG,
                                       s.lng0 + x / s.kx) for x, y in s.pts])
            ring = ring if ring.is_valid else ring.buffer(0)
            for bed in s.beds:
                ring = ring.difference(Polygon(
                    [proj.to_xy(p[1], p[0]) for p in bed]).buffer(0))
            parts.append(ring)
        return unary_union(parts) if parts else None

    def __repr__(self) -> str:
        return (f"KeepOut({len(self.circles)} circles, "
                f"{len(self.shapes)} shapes)")


#: How near the trunk of a tree already here a plan plants (F463, V5.13): no
#: nearer than this share of the crown's radius, and never than this. The
#: tree's thickest roots leave it there. (Penn State Extension plants from a
#: foot out, Prairie Nursery from three.)
TRUNK_SHARE, TRUNK_MIN_M = 0.15, 0.6


def crown_radius_m(props: dict) -> float:
    """The crown a tree (or the footprint a building) already here keeps
    planting out of, from its middle, metres."""
    r = props.get("canopy_radius_m")
    if not r:
        r = float(props.get("size_m", 6.0)) / 2.0
    return max(0.5, float(r))


def trunk_radius_m(crown_m: float) -> float:
    """What is kept clear round the trunk under a crown of this radius."""
    return max(TRUNK_MIN_M, TRUNK_SHARE * crown_m)


#: A tree already here under this height has its branches at the ground:
#: nothing is planted under it.
UNDER_FROM_M = 2.5


def planted_under(props: dict) -> bool:
    """Whether a plan plants the ground under a tree already here (F463): not
    under one known for a conifer, nor one too low to plant under. Nobody
    having said what a tree is does not make it a conifer (P9)."""
    props = props or {}
    return (props.get("element_type") == "existing_tree"
            and (props.get("tree_foliage") or "").lower() != "evergreen"
            and float(props.get("height_m") or UNDER_FROM_M) >= UNDER_FROM_M)


def as_keepout(value) -> KeepOut:
    """A :class:`KeepOut` from one, from a list of circles, or from nothing."""
    if isinstance(value, KeepOut):
        return value
    return KeepOut(circles=list(value or []))


def _lies_in(ring, bed) -> bool:
    """Whether a lawn lies in a bed, a patch of it left in a bigger bed: every
    corner of it does, taken a tenth of the way to its middle."""
    mid = [sum(p[i] for p in ring) / len(ring) for i in (0, 1)]
    return all(in_ring(p[0] + 0.1 * (mid[0] - p[0]),
                       p[1] + 0.1 * (mid[1] - p[1]), bed) for p in ring)


#: A drawn bed as a plan for anywhere in the outline is handed it (F471).
OPENED = "opened_bed"


def opened(features, is_bed) -> list:
    """``features`` for a plan for anywhere in the outline (F471, V5.13): a bed
    is no longer the only ground to plant, and a lawn still gives way to it.
    With the beds only taken out, a bed in the middle of a lawn was lawn, and
    the back yard of a real lot was left bare."""
    out = []
    for f in features or []:
        if not is_bed(f):
            out.append(f)
        elif ring := yard_kinds.footprint_ring(f):
            out.append({"type": "Feature", "geometry": {
                "type": "Polygon", "coordinates": [ring]}, "properties": {
                    "element_type": OPENED,
                    "raised": yard_kinds.blocks_water(f)}})
    return out


def opened_rings(features) -> list:
    """The rings of the beds :func:`opened` handed over."""
    return [f["geometry"]["coordinates"][0] for f in features or []
            if (f.get("properties") or {}).get("element_type") == OPENED]


#: The way past a building, left open by a plan for anywhere (F472, V5.13).
WAY = "way_past"
#: Ground beside a building no wider than this is the way past it, metres. Of
#: 576 real lots 98 in 100 have a side as narrow, and half the sides are
#: under 1.6 m (the use test of December 2026).
SIDE_M = 3.0
#: What is left open of it along the wall, enough for a person and a barrow;
#: and all of it, where less than a row of plants would be left beside that.
WAY_M, ROW_M = 0.9, 0.7
#: A way is at least this long, metres: less is a corner.
WAY_LONG_M = 3.0


def ways_past(boundary, features) -> list:
    """The ways past the buildings of a yard, as features (F472): along a
    building's wall, where the ground between it and the lot line or another
    building is narrow (:data:`SIDE_M`). ``boundary`` is ``[(lat, lng), ...]``.

    A plan for anywhere in the outline filled them: 130 of 300 plants stood in
    the two metres beside a house, which was the only way to the back yard,
    and a plan lays no path. None where a path is drawn, for the person has
    said where they walk; and none where they would be most of the ground,
    for then they are the garden. Needs shapely; without it there are none."""
    try:
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
    except ImportError:
        return []
    from src.projection import Projector
    pts = [(float(p[0]), float(p[1])) for p in boundary or [] if p]
    built, walks = [], []
    for f in features or []:
        ring = yard_kinds.footprint_ring(f)
        if not ring or len(ring) < 4:
            continue
        if yard_kinds.is_building_footprint(f.get("properties") or {}):
            built.append((ring, f))
        elif getattr(yard_kinds.kind_of(f), "cue", "") == "path":
            walks.append(ring)
    if len(pts) < 3 or not built:
        return []
    from src.yard_overview import HOUSE_M2
    proj = Projector.for_positions(pts)

    def shape(ring):
        poly = Polygon([proj.to_xy(p[1], p[0]) for p in ring])
        return poly if poly.is_valid else poly.buffer(0)
    lot = shape([(p[1], p[0]) for p in pts])
    built = [(s, f) for s, f in ((shape(r).intersection(lot), f)
                                 for r, f in built) if s.area > 1.0]
    walls = unary_union([s for s, _f in built])
    ground = lot.difference(walls)
    names = [(f.get("properties") or {}).get("building") for _s, f in built]
    big = max([s.area for s, _f in built] + [HOUSE_M2])
    if yard_kinds.BUILDINGS[0][0] not in names:     # the biggest is the house
        names = [n or (yard_kinds.BUILDINGS[0][0] if s.area >= big else "")
                 for n, (s, _f) in zip(names, built)]

    def narrow(m):
        """The ground a square of ``m`` metres does not get into."""
        return ground.difference(ground.buffer(-m / 2, join_style=2).buffer(
            m / 2 + 0.01, join_style=2))
    ways = narrow(SIDE_M).intersection(
        walls.buffer(WAY_M, join_style=2)).union(narrow(WAY_M + ROW_M))
    walked = unary_union([shape(r) for r in walks])
    out, taken = [], 0.0
    for piece in getattr(ways, "geoms", [ways]):
        beside = [f"the {n}" if n else "a building"
                  for n, (s, _f) in zip(names, built)
                  if s.distance(piece) < 0.05]
        half = piece.length / 2.0           # its length and its width
        if (piece.geom_type != "Polygon" or not beside
                or half + math.sqrt(max(0.0, half * half - 4.0 * piece.area))
                < 2.0 * WAY_LONG_M
                or walked.intersection(piece).area > 0.2 * piece.area):
            continue
        taken += piece.area
        out.append({"type": "Feature", "geometry": {
            "type": "Polygon", "coordinates": [[
                list(reversed(proj.to_latlng(x, y)))
                for x, y in piece.exterior.coords]]}, "properties": {
                    "element_type": WAY, "past": beside}})
    return out if taken < ground.area / 2.0 else []


def with_ways(boundary, features) -> list:
    """``features`` and, for a plan for anywhere in the outline, the ways
    past its buildings. With beds drawn a plan goes nowhere else."""
    features = list(features or [])
    if not boundary or any(yard_kinds.is_fill(f)
                           and not yard_kinds.own_planting_of(f)
                           for f in features):
        return features
    return features + ways_past(boundary, features)


def way_rings(bounds, features) -> list:
    """The rings of the ways past the buildings inside each of ``bounds``
    (rings of ``[lng, lat]``)."""
    return [w["geometry"]["coordinates"][0] for b in bounds
            for w in ways_past([(p[1], p[0]) for p in b], features)]


def beds_on(features, gardens=()):
    """``(feature, ring) -> [rings]``: the beds a drawn surface gives way to
    (F468, V5.13), as the map and the 3D draw the two.

    **A lawn gives way to a bed drawn on it**, which is how a bed is made: the
    whole back yard drawn as lawn, then a bed in the middle of it. Until V5.13
    that bed was lawn to a plan: its drifts and shrubs found no place in it,
    ten plants of 61 went outside, and what stood there was under 20 cm, as
    beside a lawn (``sight_lines``, which asks here too). A patch of lawn left
    in a bigger bed stays lawn. **Paving gives way to a raised bed**, which
    stands on it, and to no other: a path through a bed stays a path."""
    beds, raised = [list(r) for r in gardens], []
    for f in features:
        props = f.get("properties") or {}
        if yard_kinds.is_fill(f) or props.get("element_type") == OPENED:
            ring = yard_kinds.footprint_ring(f)
            if ring and len(ring) >= 3:
                beds.append(ring)                    # raised: built in a frame
                if yard_kinds.blocks_water(f) or props.get("raised"):
                    raised.append(ring)

    def on(f, ring) -> list:
        if (f.get("properties") or {}).get("element_type") == WAY:
            return beds                     # a bed drawn there is planted
        cue = getattr(yard_kinds.kind_of(f), "cue", "")
        if cue == "lawn":
            return [b for b in beds if not _lies_in(ring, b)]
        return raised if cue == "path" else []
    return on


def _keepout_items(project_dict: dict, under: bool = False, gardens=()):
    """Each keep-out in a project, as ``("circle", (lat, lng, r))`` or
    ``("shape", ring, beds on it, (lat, lng, r))``, the circle being the coarse
    view of the shape. ``under``: a tree :func:`planted_under` is its trunk
    alone; ``gardens``: more rings a lawn gives way to."""
    from src.osm_features import ring_centroid, ring_radius_m   # ring helpers
    on = beds_on((project_dict or {}).get("features", []) or [], gardens)
    for f in (project_dict or {}).get("features", []) or []:
        props = f.get("properties", {}) or {}
        et = props.get("element_type")
        geom = f.get("geometry", {}) or {}
        # Drawn "existing remnant" / hardscape areas, and since V3.72 a swale
        # drawn as a line (its strip) → keep planting out. A building's
        # outline is kept out of below, by its stored radius.
        if et == WAY or (et in _AREA_TYPES + ("hedgerow",)
                         and (yard_kinds.is_keep_out(f)
                              or yard_kinds.own_planting_of(f))
                         and not yard_kinds.is_building_footprint(props)):
            for ring in yard_kinds.footprint_rings(f):
                c = ring_centroid(ring)
                if c is not None:
                    yield ("shape", ring, on(f, ring), (
                        float(c[0]), float(c[1]),
                        max(0.5, ring_radius_m(ring, c))))
            continue
        if geom.get("type") != "Point":
            # canopy_footprint Polygons (OSM buildings, hand-drawn building/canopy
            # perimeters, and nDSM-extracted footprints) carry a canopy_radius_m
            # and must keep planting out. OSM imports also stamp a centroid; for
            # the others derive it from the ring. Any other non-point geometry is
            # skipped defensively.
            if et == "canopy_footprint":
                r = props.get("canopy_radius_m")
                ring = (geom.get("coordinates") or [None])[0]
                la, ln = props.get("lat"), props.get("lng")
                if (la is None or ln is None):
                    c = ring_centroid(ring) if ring else None
                    if c is not None:
                        la, ln = c
                if la is not None and ln is not None and r:
                    circle = (float(la), float(ln), max(0.5, float(r)))
                    if ring and len(ring) >= 3:
                        yield ("shape", ring, (), circle)
                    else:
                        yield ("circle", circle)
            continue
        coords = geom.get("coordinates") or []
        if len(coords) < 2:
            continue
        lng, lat = coords[0], coords[1]

        if et in ("existing_tree", "existing_building"):
            r = crown_radius_m(props)
            if under and planted_under(props):
                r = trunk_radius_m(r)
            yield ("circle", (lat, lng, r))
        elif et == "structure":
            sid = _struct_id_of(props)
            if sid in EXCLUDING_STRUCTURE_IDS:
                size = props.get("size_m") or (
                    props.get("struct_def") or {}).get("size_m") or 4.0
                circle = (lat, lng, max(0.5, float(size) / 2.0))
                # The footprint the map draws (V3.71): a swale is its 10 x
                # 1.5 m strip, not a circle 10 m across.
                ring = yard_kinds.footprint_ring(f)
                yield (("shape", ring, on(f, ring), circle) if ring
                       else ("circle", circle))


def keepout_areas(project_dict: dict, under: bool = False,
                  gardens=()) -> KeepOut:
    """What the generator keeps planting out of: points as circles, drawn
    areas and footprints as the polygons they are (V3.18), a lawn without the
    beds drawn on it (F468) or the ``gardens`` a caller names. With ``under``,
    what the low plants under a tree already here keep out of (F463)."""
    keep = KeepOut()
    for item in _keepout_items(project_dict, under, gardens):
        if item[0] == "shape":
            keep.shapes.append(_Shape(item[1], item[2]))
        else:
            keep.circles.append(item[1])
    return keep


def keepout_circles(project_dict: dict) -> list[tuple[float, float, float]]:
    """Every keep-out as a circle ``(lat, lng, radius_m)``, a drawn area as
    one about its centre reaching its farthest corner. The coarse view: the
    generator reads :func:`keepout_areas`. Empty when there's nothing."""
    return [item[-1] for item in _keepout_items(project_dict)]


def is_clear(lat: float, lng: float, circles,
             extra_margin_m: float = 0.0) -> bool:
    """True when ``(lat, lng)`` is outside every keep-out (optionally enlarged
    by ``extra_margin_m``, e.g. half a plant's canopy so the plant body — not
    just its centre — clears the obstacle). ``circles`` is a list of circles
    or a :class:`KeepOut`."""
    if not circles:
        return True
    keep = as_keepout(circles)
    cos_lat = math.cos(lat * math.pi / 180) or 1e-9
    for clat, clng, radius in keep.circles:
        dx = (lng - clng) * _M_PER_DEG * cos_lat
        dy = (lat - clat) * _M_PER_DEG
        if dx * dx + dy * dy < (radius + extra_margin_m) ** 2:
            return False
    for shape in keep.shapes:
        if shape.blocks(lat, lng, extra_margin_m):
            return False
    return True


