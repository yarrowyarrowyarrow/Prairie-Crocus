"""
src/driveway.py: the driveway a scan offers (V5.37, F581).

Design principle P9 (uncertainty is a feature: never false precision). See
docs/DESIGN_PHILOSOPHY.md.

Nothing a scan reads says where a driveway is. The map's tiles hold houses and
roads, the survey from the air sees how high things stand and not what they are
made of, and the City publishes none. What is known, by rule, is where a garage's
door is (``src/house_doors.py``), and a car comes to it: of 72 front garages in
three neighbourhoods looked at over the satellite picture, every one has a
driveway before it, and 61 of the strips worked out here lie on it (the other 11
a metre or two to one side, where the map's outline of the house is off).

So it is *offered*. :func:`guess` says where it would be, *What the scan found*
(``src/scan_review.py``) has it as one more row, unticked and called a guess, and
it is no part of the design until the person keeps it. Then it is a driveway as
if they had drawn it, and its corners can be moved.

The guess: out of the garage's door, straight, to the outline, as wide as the
door and a shoulder more on either side. None where a thing the person drew says
otherwise (:class:`There`): whoever planted the ground before a door, or fenced
it, knows that nobody drives there.

Qt-free, DB-free, network-free. Needs shapely; without it nothing is offered.
"""

from __future__ import annotations

import math
import uuid

#: How much wider than its door the drive is, each side, metres
#: (``scene_drives.BESIDE_M``, the neighbours' in 3D).
BESIDE_M = 0.3
#: Two doors this near each other share one, metres.
TOGETHER_M = 1.5
#: The shortest worth drawing, and the longest that is only a door's way out.
LEAST_M, MOST_M = 1.0, 30.0
#: What of it may be paved already, or planted, before it is no guess any more.
PAVED, PLANTED = 1 / 3, 0.1
#: How near its edge a plant may stand, metres; and a tree, whose trunk a scan
#: takes to be in the middle of its crown.
EDGE_M, TRUNK_M = 0.3, 1.0
#: What one is made of here, unless the person says otherwise.
SURFACE = "concrete"


def guess(project: dict) -> list:
    """The driveways the design may be missing, each a feature ready to go into
    it (``yard_kinds``' ``"driveway"``); ``[]`` without an outline, without a
    garage door, and where one is drawn already."""
    from src import frontage, scene_parts
    from src.projection import Projector
    ring = frontage.boundary_ring(project)
    if not ring or len(ring) < 3:
        return []
    try:
        from shapely.geometry import Polygon
    except ImportError:                                     # pragma: no cover
        return []
    doors = [d for d in scene_parts.doors_of(project) if d["kind"] == "garage"]
    if not doors:
        return []
    proj = Projector(doors[0]["lat"], doors[0]["lng"])
    yard = Polygon([proj.to_xy(p[1], p[0]) for p in ring]).buffer(0)
    there = There(project, proj)
    out = []
    for x, y, ux, uy, wide in _runs(doors, proj):
        strip = _strip(x, y, ux, uy, wide, yard)
        if strip is None or there.says_no(strip):
            continue
        out.append(_feature([proj.to_latlng(*p)
                             for p in strip.exterior.coords[:-1]]))
    return out


def _runs(doors: list, proj) -> list:
    """``[(x, y, out x, out y, width), …]``: the middle of each door, those
    beside each other in one wall as one."""
    runs: list = []                            # [x, y, ux, uy, from, to] along it
    for d in doors:
        x, y = proj.to_xy(d["lat"], d["lng"])
        b, half = math.radians(d["bearing"]), d["width_m"] / 2.0
        ux, uy = math.sin(b), math.cos(b)
        for run in runs:
            px, py, ox, oy, lo, hi = run
            along = (y - py) * ox - (x - px) * oy
            if (ux * ox + uy * oy > 0.99
                    and abs((x - px) * ox + (y - py) * oy) < TOGETHER_M
                    and lo - TOGETHER_M < along + half
                    and along - half < hi + TOGETHER_M):
                run[4:] = [min(lo, along - half), max(hi, along + half)]
                break
        else:
            runs.append([x, y, ux, uy, -half, half])
    out = []
    for x, y, ux, uy, lo, hi in runs:
        mid = (lo + hi) / 2.0
        out.append((x - uy * mid, y + ux * mid, ux, uy, hi - lo + 2 * BESIDE_M))
    return out


def _strip(x, y, ux, uy, wide, yard):
    """The ground from a door out to the outline, or ``None`` where that is no
    driveway's length, or the outline is not what it comes to."""
    from shapely.geometry import LineString, Point, Polygon
    far, half = MOST_M + 1.0, wide / 2.0
    whole = Polygon([(x + a * ux - c * uy, y + a * uy + c * ux)
                     for a, c in ((0.0, -half), (far, -half), (far, half),
                                  (0.0, half))])
    parts = whole.intersection(yard)
    here = Point(x + 0.1 * ux, y + 0.1 * uy)
    part = next((p for p in getattr(parts, "geoms", [parts])
                 if p.geom_type == "Polygon" and p.contains(here)), None)
    if part is None or part.interiors:
        return None
    middle = LineString([(x, y), (x + far * ux, y + far * uy)])
    long = middle.intersection(part).length
    if not LEAST_M <= long <= MOST_M:
        return None
    return part.simplify(0.02)


class There:
    """What a design has on the ground already, in metres."""

    def __init__(self, project: dict, proj):
        from shapely.geometry import LineString, Point, Polygon
        from shapely.ops import unary_union
        from src import yard_kinds
        from src.sun_shade import is_tree
        solid, paved, planted = [], [], []
        self.feet, self.trunks, self.lines = [], [], []
        for f in project.get("features") or []:
            props, geom = f.get("properties") or {}, f.get("geometry") or {}
            at = geom.get("coordinates") or []
            if geom.get("type") == "Point" and len(at) > 1:
                here = Point(proj.to_xy(at[1], at[0]))
                if is_tree(props):
                    self.trunks.append(here)
                elif (props.get("element_type") == "plant"
                      or props.get("element_type") == "structure"
                      and not yard_kinds.is_door(
                          yard_kinds.struct_id_of(props))):
                    self.feet.append(here)            # (and no note, which lies)
            elif geom.get("type") == "LineString" and len(at) > 1:
                if yard_kinds.bed_edge(f) == "back":       # a fence, wall, hedge
                    self.lines.append(LineString(
                        [proj.to_xy(p[1], p[0]) for p in at]))
            else:
                kind = yard_kinds.kind_of(f)
                into = (None if is_tree(props) else solid
                        if yard_kinds.is_building_footprint(props)
                        else paved if yard_kinds.is_laid(f)
                        else planted if kind is not None and (
                            kind.planting == yard_kinds.FILL
                            or kind.ground == yard_kinds.WET) else None)
                if into is not None:
                    into += [Polygon([proj.to_xy(p[1], p[0]) for p in r])
                             .buffer(0) for r in yard_kinds.footprint_rings(f)
                             if len(r) >= 3]
        self.solid, self.paved, self.planted = (
            unary_union(g) if g else Polygon()
            for g in (solid, paved, planted))

    def says_no(self, strip, walk: bool = False) -> bool:
        """Whether something stands where the driveway would be, or the ``walk``
        (which keeps clear of walls itself, and no trunk fits beside one)."""
        inner = strip.buffer(-EDGE_M)
        core = inner if walk else strip.buffer(-TRUNK_M)
        return bool(
            self.paved.intersection(strip).area > PAVED * strip.area
            or self.planted.intersection(strip).area > PLANTED * strip.area
            or not walk and self.solid.intersection(inner).area > 0.05
            or any(inner.contains(p) for p in self.feet)
            or any(core.contains(p) for p in self.trunks)
            or any(line.intersects(inner) for line in self.lines))


def _feature(corners: list) -> dict:
    """A driveway on ``corners`` (``[(lat, lng), …]``), as the Yard list makes
    one."""
    from src import yard_kinds
    ring = [[round(lng, 7), round(lat, 7)] for lat, lng in corners]
    ring.append(list(ring[0]))
    props = yard_kinds.drawn_props("driveway", surface=SURFACE)
    props.update({"shape_id": f"shape_{uuid.uuid4().hex[:12]}", "label": "",
                  "area_m2": round(yard_kinds.ring_area_m2(ring), 1)})
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring]},
            "properties": props}
