"""
src/scene_site.py — what the ground is, in the 3D scene (V3.45, F262).

Design principle P2 (the best designs disappear into their context), P5
(perception is constructed) and P9 (uncertainty is a feature: never false
precision) — see docs/DESIGN_PHILOSOPHY.md.

The V3.43 review, findings 2 and 3: nothing drawn on the ground reached the 3D
preview. A bed, mulch, a lawn, a path, a patio and a pond were all one meadow
texture running to the horizon, a hedge or a fence was not in the scene at all,
there was no street though the app has known the street side since V3.29, and a
house was a tan box. The plants had years of care and the yard round them none.

This module decides, once, what the viewer then only draws (the V2.88 lesson),
as additive fields of the scene (:func:`src.scene_contract.build_scene`):

* ``ground``: ``"quiet_lawn"`` for a yard (:data:`GROUND_QUIET`), and for a walk
  through a wild community that community's own (``src/wild_ground.py``, V5.14,
  which says what lies on it too).
* ``surfaces``: the outline's inside as lawn, what reaches across a gap that no
  mower fits (``src/scene_seams.py``), then every drawn area by kind.
* ``lines``: hedges, fences, living fences and windbreaks.
* ``street``: a sidewalk against the yard's own street edge and a road, only
  where the street side is known; of a scanned yard the recorded streets, as one
  piece of asphalt, and the sidewalk going on along them (``src/scene_roads.py``).
* a ``roof`` hint on each building.

**Where nothing is recorded** there is lawn inside the outline (the owner's D3,
13 November 2026) and a quiet lawn outside it, paler than the yard's own (26
December 2026; it was a pale neutral ground until V4.97, and beside a real lawn
it read as empty space). It says "a street", not "this is what is there": no
neighbour's bed, tree or fence is drawn that nobody recorded. Houses are plain
massing.

**Nothing here is measured that the design does not hold.** A line's height,
a road's width, a sidewalk's place and a roof's pitch are not recorded
anywhere, so each is one stated estimate below, drawn pale and plain. Where
even the *side* of the street is only assumed, no street is drawn.

Qt-free, DB-free, network-free: plain arithmetic in scene metres (+x east,
+y north).
"""

from __future__ import annotations

import math
from typing import Optional

from src import scene_roads, yard_kinds

GROUND_QUIET = "quiet_lawn"

# ── surfaces ────────────────────────────────────────────────────────────────

#: A drawn area's ``shape_type`` → the kind the viewer has a look for
#: (``html/scene3d/02c-site.js``: ``SURFACE_LOOK``, held equal by a test).
#: One vocabulary with ``yard_overview.BED_SHAPES`` / ``NOT_PLANTED``,
#: the Yard palette's kinds and ``lawn_zones.ZONE_TYPES``: a test fails on a
#: type any of them offers that is not here.
#: Read from ``src/yard_kinds.py`` since V3.71 (each kind's ``look``): a lawn to
#: convert is lawn today, a year-1 restoration prepared ground newly seeded.
def _surface_kinds() -> dict:
    from src import yard_kinds
    return yard_kinds.surface_looks()


SURFACE_KINDS = _surface_kinds()

#: What a type the table does not know is drawn as: the person's own colour.
CUSTOM = "custom"

#: Every kind a surface can have: every kind's look in the table, a kind that
#: has no shape type of its own (a deck, a rock garden) included since V3.72.
#: ``lawn`` is also the outline's inside (D3).
def _all_looks() -> tuple:
    from src import yard_kinds
    return tuple(sorted({k.look for k in yard_kinds.KINDS if k.look}
                        | set(yard_kinds.MATERIAL_LOOKS.values())))


KINDS = _all_looks()

# ── lines ───────────────────────────────────────────────────────────────────

#: ``style`` → metres tall. **Estimates by form**: a rail fence a person can
#: see over, a wall. A hedge carries its own height since V3.75
#: (``yard_kinds.line_height``); a fence its kind's.
LINE_HEIGHT_M = {"fence": 1.2, "hedge": 1.2, "wall": yard_kinds.WALL_HEIGHT_M}
#: A wall's thickness, and a raised bed's frame's (V3.72): stated estimates,
#: like the heights above.
WALL_WIDTH_M = 0.2
FRAME_WIDTH_M = 0.05
#: The width a line is drawn when the design holds none.
LINE_WIDTH_M = 1.5
#: A fence is boards, not a planting: it is drawn this thick whatever the
#: width the line carries (which the map tool fills in for every line).
FENCE_WIDTH_M = 0.1
#: The lines drawn at their own thickness, whatever width the line carries.
_SOLID_WIDTH_M = {"fence": FENCE_WIDTH_M, "wall": WALL_WIDTH_M}

# ── the street ──────────────────────────────────────────────────────────────

#: The sidewalk lies against the yard (V4.94, F403). The owner, of the example
#: park, whose outline follows the City's walk on the aerial photograph: *"the
#: sidewalk is some distance from the edge of the design in the 3D but in the
#: map they appear adjacent. The sidewalk should connect to the gravel paths."*
#: Until then it was drawn 3.25 m off every yard, and each front path ended at
#: nothing. A yard is drawn up to the walk that people come along.
SIDEWALK_WIDTH_M = 1.5
#: And it is never narrower than this where a corner of the yard stands into it.
SIDEWALK_LEAST_M = 1.0
#: An edge of the outline is the street's where it faces the street within this
#: many degrees; where such an edge falls back from the street (a cut corner, a
#: bow) the walk fills what is left, up to so many metres.
STREET_FACES_DEG = 60.0
SIDEWALK_FILLS_M = 5.0
#: Edges that differ by less than this are one line: a bow, or a corner barely turned.
_ONE_LINE_DEG = 25.0
#: A road drawn from the person's answer alone (no road line is recorded): its
#: near edge, out from the yard's street edge, and its width. A residential
#: street with three metres of boulevard between the walk and the curb, drawn
#: pale. :func:`src.scene_views.street_view` stands the neighbour at that curb.
ROAD_NEAR_M = 4.5
ROAD_WIDTH_M = 8.0
#: The boulevard there has to be, or the walk is not drawn: beside a road line
#: that runs along the yard, or over it, nobody knows where one would be.
BOULEVARD_LEAST_M = 0.5
#: And a yard whose road is farther off than this stands back from the street
#: (an acreage): its edge is no sidewalk's.
SIDEWALK_ROAD_M = 12.0
#: How far a schematic sidewalk and road run past the frontage's ends.
STREET_RUN_M = 150.0
#: A recorded road line is drawn this wide, by OpenStreetMap's class.
ROAD_CLASS_WIDTH_M = {
    "motorway": 14.0, "trunk": 14.0, "primary": 12.0, "secondary": 10.0,
    "tertiary": 9.0, "unclassified": 8.0, "residential": 8.0,
    "living_street": 6.0, "service": 4.0,
}
#: Road lines further than this from the scene's origin are not drawn.
ROAD_REACH_M = 250.0

# ── roofs ───────────────────────────────────────────────────────────────────

#: A part of a building wider than this is no house's: its roof is flat. One the
#: survey saw pitched may be this wide.
GABLE_MAX_SHORT_SIDE_M, MEASURED_MAX_SHORT_SIDE_M = 14.0, 20.0
GABLE_MIN_SIDE_M = 3.0
_SQUARE_WITHIN_DEG = 12.0
#: Rise over half the short side: about a 5-in-12 roof. Nothing records a
#: pitch; this is a common one, and the ridge stays at the recorded height.
GABLE_PITCH = 0.42
#: The walls under a gable are never lower than this, nor the gable more than
#: this share of the building's height.
GABLE_MIN_WALL_M = 2.2
GABLE_MAX_SHARE = 0.45
#: A building the person says is a shed (V5.12): smaller than a house may be and
#: lower in the wall, and its roof runs less far past it. A garden shed's own
#: sizes, estimates as the house's are.
SHED_MIN_SIDE_M, SHED_MIN_WALL_M, SHED_OVERHANG_M = 1.5, 1.75, 0.15


def is_walk(project: dict) -> bool:
    """A walk through a wild community, not a yard (it records the version of
    the community it was laid out from). One taken into Design is a yard: until
    V5.13 it stood on a meadow there and had no view from the street (F515)."""
    props = (project or {}).get("properties") or {}
    return "reference_version" in props and not props.get("graduated_from")


def ground_kind(project: dict) -> str:
    if not is_walk(project):
        return GROUND_QUIET
    from src import wild_ground
    return wild_ground.wild_of(project).ground


def surface_kind(shape_type: str) -> str:
    return SURFACE_KINDS.get(shape_type or "", CUSTOM)


def _open_ring(coords, proj) -> list:
    ring = []
    for pt in coords or []:
        x, y = proj.to_xy(pt[1], pt[0])
        ring.append([round(x, 2), round(y, 2)])
    if len(ring) > 1 and ring[0] == ring[-1]:
        ring = ring[:-1]
    return ring


def _flat_areas(project: dict, proj):
    """Each drawn area that lies flat, as ``(feature, its open ring in scene
    metres)``, in the order it was drawn. A shape with a height is a building or
    a tree's crown and is in ``buildings``."""
    for f in (project or {}).get("features", []) or []:
        props = f.get("properties") or {}
        geom = f.get("geometry") or {}
        if (props.get("element_type") != "custom_shape"
                or geom.get("type") != "Polygon"
                or float(props.get("height_m") or 0.0) > 0.0):
            continue
        ring = _open_ring((geom.get("coordinates") or [[]])[0], proj)
        if len(ring) >= 3:
            yield f, ring


def _closed(ring: Optional[list]) -> list:
    """An outline as something an area may lie against (scene_kinds.against)."""
    return [([*ring, ring[0]], 0.0)] if ring and len(ring) >= 3 else []


def pond_rings(project: dict, proj) -> list:
    """The drawn ponds' outlines: where what floats is on water, and not on the
    ground (``src/pond_habit.py``, V4.75)."""
    from src import yard_kinds
    return [ring for f, ring in _flat_areas(project, proj)
            if yard_kinds.look_of(f) == "water"]


def surfaces(project: dict, proj, boundary_xy: Optional[list],
             beside=()) -> list:
    """The ground's surfaces, bottom first: ``[{kind, ring, color?, label?,
    base?}]``. ``beside`` is what else a drawn area may lie against, a house or a
    fence: ``(points, half its width)`` each.

    The outline's inside comes first, as lawn (``base``: where nothing else is
    drawn, D3). Then every drawn area that lies flat, in the order it was
    drawn. A shape the table does not know keeps the person's colour."""
    out = []
    if boundary_xy and len(boundary_xy) >= 3 and not is_walk(project):
        out.append({"kind": "lawn", "ring": [list(p) for p in boundary_xy],
                    "base": True})
    from src import scene_kinds
    planted = None                       # where the plants stand, once
    # Their outlines as soil and plants make one (V5.12): a curve through the
    # points, where nobody built a corner and nothing lies against it.
    areas = list(_flat_areas(project, proj))
    rings = scene_kinds.outlines(areas, proj, [*beside, *_closed(boundary_xy)])
    for (f, _drawn), ring in zip(areas, rings):
        props = f.get("properties") or {}
        # By the feature's kind (V3.72): a deck or a rock garden is stored with
        # an older copy's shape type.
        from src import yard_kinds
        kind = yard_kinds.look_of(f)
        row = {"kind": kind, "ring": ring}
        if props.get("raised_cm"):
            # A raised bed's soil, at its frame's top (lines() draws the frame).
            row["lift_m"] = round(float(props["raised_cm"]) / 100.0, 2)
        # A pond's shore, a rain garden's floor, a rock garden's rocks (V3.73).
        if planted is None:
            planted = scene_kinds.plants_xy(project, proj)
        scene_kinds.dress(row, f, ring, planted)
        if kind == CUSTOM:
            row["color"] = props.get("fill_color") or "#9e9e9e"
        if props.get("label"):
            row["label"] = str(props["label"])
        out.append(row)
    return out


def lines(project: dict, proj) -> list:
    """Hedges, fences, living fences and windbreaks: ``[{kind, points,
    width_m, height_m}]``. The height is :data:`LINE_HEIGHT_M`'s estimate,
    or a fence kind's (``scene_kinds.FENCE_HEIGHT_M``, V3.73)."""
    from src import scene_kinds
    out = []
    for f in (project or {}).get("features", []) or []:
        props = f.get("properties") or {}
        geom = f.get("geometry") or {}
        if (props.get("element_type") != "hedgerow"
                or geom.get("type") != "LineString"):
            continue
        pts = []
        for pt in geom.get("coordinates") or []:
            x, y = proj.to_xy(pt[1], pt[0])
            pts.append([round(x, 2), round(y, 2)])
        if len(pts) < 2:
            continue
        from src import yard_kinds
        k = yard_kinds.kind_of(f)
        if k is not None and k.look:
            # A line with a look (a swale) lies on the ground as a strip at
            # its width (V3.72), in that look until V3.73 draws it.
            width = float(props.get("width_m") or LINE_WIDTH_M)
            deep, bank = scene_kinds.dip(width, scene_kinds.SWALE_DIP_M)
            pts = scene_kinds.soft(pts, False, scene_kinds.against(
                [thing for _f, ring in _flat_areas(project, proj)
                 for thing in _closed(ring)], width / 2))
            out.append({"kind": "strip", "look": k.look, "points": pts,
                        "sunk_m": deep, "bank_m": bank,
                        "height_m": 0.0, "width_m": round(width, 2),
                        # Its floor down the middle (V3.73).
                        "floor_m": round(width * scene_kinds.SWALE_FLOOR_SHARE,
                                         2)})
            continue
        style = props.get("kind") or props.get("style")
        kind = style if style in LINE_HEIGHT_M else "hedge"
        width = _SOLID_WIDTH_M.get(kind) or float(props.get("width_m")
                                                   or LINE_WIDTH_M)
        row = {"kind": kind, "points": pts, "width_m": round(width, 2),
               "height_m": LINE_HEIGHT_M[kind]}
        if kind == "hedge":
            # An existing hedge at its own height, in its own green (V3.75).
            row["height_m"] = round(yard_kinds.line_height(f), 2)
            row["hedge_kind"] = yard_kinds.hedge_kind(f) or "other"
        if props.get("fence_kind"):          # rail, board, chain link (V3.72)
            row["fence_kind"] = props["fence_kind"]
            row["height_m"] = scene_kinds.fence_height(props["fence_kind"],
                                                       row["height_m"])
        out.append(row)
    # A raised bed's frame, along its outline at its height (V3.72).
    for f in (project or {}).get("features", []) or []:
        props = f.get("properties") or {}
        geom = f.get("geometry") or {}
        if (props.get("element_type") != "custom_shape"
                or not props.get("raised_cm")
                or geom.get("type") != "Polygon"):
            continue
        ring = _open_ring((geom.get("coordinates") or [[]])[0], proj)
        if len(ring) >= 3:
            out.append({"kind": "frame", "points": ring + [ring[0]],
                        "width_m": FRAME_WIDTH_M,
                        "height_m": round(float(props["raised_cm"]) / 100.0,
                                          2)})
    # A placed Fence / Wall is drawn as the same fence (V3.70).
    from src.scene_structures import fence_lines
    return out + fence_lines(project, proj)


# ── the street ──────────────────────────────────────────────────────────────

def _facing(ring: list, bearing: float) -> tuple:
    """Which way the yard's own street side faces, as ``(east, north)``:
    square to the side that is there (``frontage.side_toward``), for a street
    drawn square to the compass runs into one corner of a lot that is turned
    ten degrees and four metres off the other."""
    from src.frontage import side_toward
    b = math.radians(side_toward(ring, bearing))
    return (math.sin(b), math.cos(b))


class _Along:
    """A yard's ring as its street sees it: ``t`` metres toward the street and
    ``s`` along it, from the ring's middle. ``edge``: the ``t`` of the yard's
    street edge, the line most of it runs along; ``most``: of its corner that
    stands out farthest."""

    def __init__(self, ring: list, d: tuple):
        self.cx = sum(p[0] for p in ring) / len(ring)
        self.cy = sum(p[1] for p in ring) / len(ring)
        self.d, self.n = d, (d[1], -d[0])
        ts = [self.to(x, y) for x, y in ring]
        self.most = max(t for t, _ in ts)
        self.lo, self.hi = min(s for _, s in ts), max(s for _, s in ts)
        self.run = self._street_edge(ts)
        line = [(abs(s1 - s0), (t0 + t1) / 2.0)
                for (t0, s0), (t1, s1) in zip(self.run, self.run[1:])
                if abs(t1 - t0) <= math.tan(math.radians(_ONE_LINE_DEG)) * abs(s1 - s0)]
        long = sum(r for r, _ in line)
        self.edge = sum(r * t for r, t in line) / long if long else self.most

    def to(self, x: float, y: float) -> tuple:
        ex, ey = x - self.cx, y - self.cy
        return (ex * self.d[0] + ey * self.d[1], ex * self.n[0] + ey * self.n[1])

    def at(self, t: float, s: float) -> list:
        return [round(self.cx + self.d[0] * t + self.n[0] * s, 2),
                round(self.cy + self.d[1] * t + self.n[1] * s, 2)]

    def strip(self, t0: float, t1: float) -> list:
        """A band of the street from ``t0`` to ``t1``, a long side first."""
        lo, hi = self.lo - STREET_RUN_M, self.hi + STREET_RUN_M
        return [self.at(*p) for p in ((t0, lo), (t0, hi), (t1, hi), (t1, lo))]

    def _street_edge(self, ts: list) -> list:
        """The points of the outline's street side, ``(t, s)`` in the order of
        ``s``: of the runs of edges that face the street, the one that is most
        of the frontage and nearest the street."""
        if sum(a[1] * b[0] - b[1] * a[0] for a, b in zip(ts, ts[1:] + ts[:1])) > 0:
            ts = ts[::-1]                                  # so that the street side is gone along by rising s
        n, steep = len(ts), math.tan(math.radians(STREET_FACES_DEG))
        faces = [ts[(i + 1) % n][1] > ts[i][1]
                 and abs(ts[(i + 1) % n][0] - ts[i][0]) <= steep * (ts[(i + 1) % n][1] - ts[i][1])
                 for i in range(n)]
        best = (None, [])
        for i in range(n):
            if not faces[i] or faces[i - 1]:
                continue
            run, k = [ts[i]], i
            while faces[k % n] and len(run) <= n:
                k += 1
                run.append(ts[k % n])
            much = sum((b[1] - a[1]) * (1.0 if self.most - max(a[0], b[0]) < SIDEWALK_FILLS_M else 0.0)
                       for a, b in zip(run, run[1:]))
            if best[0] is None or much > best[0]:
                best = (much, run)
        return best[1]

    def road_at(self, roads: list, circles: tuple = ()) -> Optional[float]:
        """How far out the near edge of the nearest recorded road comes, along
        the yard's own width, or of a circle that one ends in; ``None`` where
        none of them passes in front."""
        round_ = [self.to(x + r * math.cos(k / 16 * math.pi), y + r * math.sin(k / 16 * math.pi))
                  for x, y, r in circles for k in range(32)]
        near = min((t for t, s in round_ if self.lo <= s <= self.hi and t > self.edge), default=None)
        for road in roads:
            for (x0, y0), (x1, y1) in zip(road["points"], road["points"][1:]):
                steps = max(1, int(math.hypot(x1 - x0, y1 - y0)))
                for i in range(steps + 1):
                    t, s = self.to(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps)
                    if self.lo <= s <= self.hi and t > self.edge:          # (a lane behind the yard is no street)
                        near = min(t - road["width_m"] / 2.0, near if near is not None else math.inf)
        return near

    def walk(self, on: bool = True) -> list:
        """The sidewalk: along the yard's own street edge, and straight ``on``
        past both its ends. Its street side is one line, first in the ring; its
        other side is the outline, corner for corner, so that whatever leads out
        of the yard leads onto it."""
        far = max(self.edge + SIDEWALK_WIDTH_M, self.most + SIDEWALK_LEAST_M)
        deep = self.most - SIDEWALK_FILLS_M
        near = []
        for (t0, s0), (t1, s1) in zip(self.run, self.run[1:]):      # (what falls back farther is not the street's)
            cut = [(t, s) for t, s in ((t0, s0), (t1, s1)) if t >= deep]
            if t0 != t1 and min(t0, t1) < deep < max(t0, t1):
                cut.append((deep, s0 + (s1 - s0) * (deep - t0) / (t1 - t0)))
            near += [p for p in sorted(cut, key=lambda p: p[1]) if p not in near]
        # Past an end the walk goes on as wide as it is there, or along the yard's line where a corner is cut.
        ends = [(t if abs(t - self.edge) <= SIDEWALK_LEAST_M else self.edge, s)
                for t, s in (near[0], near[-1])] if near else [(self.edge, self.lo), (self.edge, self.hi)]
        lo, hi = (self.lo - STREET_RUN_M, self.hi + STREET_RUN_M) if on else (ends[0][1], ends[1][1])
        side = [(ends[0][0], lo), ends[0], *near, ends[1], (ends[1][0], hi)]
        side = [p for i, p in enumerate(side) if not i or p != side[i - 1]]
        return [self.at(far, lo), self.at(far, hi)] + [self.at(t, s) for t, s in reversed(side)]


def street(project: dict, proj, boundary_xy: Optional[list],
           buildings: Optional[list] = None) -> Optional[dict]:
    """The street beside the yard, or ``None``.

    ``None`` without an outline (nothing says where the yard ends) and where
    the street's side is only assumed: a road in the picture would state as
    fact what the Overview says in words is "taken to be the south side".

    Told by the person (Plan My Yard's front-yard question), and no recorded
    road past that side: a sidewalk along the yard's street edge, a boulevard
    and a road, all schematic. With the road lines kept with the design: those
    lines, as wide as their class, and the sidewalk only where it lies clear
    of them (since V5.13, F454, where the side was told as well).

    What the recorded lines are on the ground (V5.13, F476, additive):
    ``asphalt`` (rings, no holes), ``kerbs`` (its outlines, closed, asphalt on
    their left) and ``tracks`` (``[{points, width_m}]``, where the wheels run),
    all by :mod:`src.scene_roads`; ``sidewalk`` is then the yard's own stretch
    and ``walks`` (``[{points, width_m}]``, lines) how it goes on past it. Until
    then it was one straight strip 150 m each way, through whatever stood there
    (as it still is where there is no ``asphalt``).

    The driveways' way over to it (``crossings``, ``lips``; V5.37, F581) is put in
    afterwards, when the garages' doors are known: :mod:`src.scene_drives`.
    """
    if not boundary_xy or len(boundary_xy) < 3 or is_walk(project):
        return None
    from src.frontage import frontage_for_project, roads_in_project
    try:
        front = frontage_for_project(project)
    except Exception:                                      # noqa: BLE001
        return None
    if not front.known:
        return None

    ring = [(float(p[0]), float(p[1])) for p in boundary_xy]
    if ring[0] == ring[-1]:
        ring = ring[:-1]
    if len(ring) < 3:
        return None
    yard = _Along(ring, _facing(ring, front.bearing))

    out = {"bearing": round(float(front.bearing) % 360.0, 1),
           "how": "told" if front.told else "measured"}

    roads = []
    for road in roads_in_project(project) if front.measured else []:
        line = [proj.to_xy(pt[1], pt[0]) for pt in road.get("line") or []]
        for pts in scene_roads.within(line, ROAD_REACH_M):
            roads.append({"points": [[round(x, 2), round(y, 2)] for x, y in pts],
                          "width_m": ROAD_CLASS_WIDTH_M.get(
                              road.get("highway") or "", 8.0),
                          "name": road.get("name") or ""})
    walk = yard.walk()
    far = yard.to(*walk[0])[0]                     # where it ends, toward the street
    streets = None
    if roads:
        streets = scene_roads.Streets(
            roads, ring, [b["ring"] for b in buildings or [] if b.get("kind") != "canopy"],
            SIDEWALK_WIDTH_M + BOULEVARD_LEAST_M, ROAD_REACH_M)
        out["roads"] = roads
        out.update(streets.fields())
        road_at = yard.road_at(roads, streets.turnings)
    else:
        road_at = max(yard.edge + ROAD_NEAR_M, far + BOULEVARD_LEAST_M)
        out["road"] = yard.strip(road_at, road_at + ROAD_WIDTH_M)
    if road_at is not None and far + BOULEVARD_LEAST_M <= road_at + 1e-6 <= yard.edge + SIDEWALK_ROAD_M:
        out["sidewalk"] = walk
        if "asphalt" in out:
            own = yard.walk(on=False)
            (_t, lo), (_t, hi) = yard.to(*own[0]), yard.to(*own[1])
            mid = far - SIDEWALK_WIDTH_M / 2.0
            out["sidewalk"] = own
            out["walks"] = streets.walks_on(
                [(yard.at(mid, lo), (-yard.n[0], -yard.n[1])), (yard.at(mid, hi), yard.n)],
                SIDEWALK_WIDTH_M, STREET_RUN_M)
    return out


# ── roofs ───────────────────────────────────────────────────────────────────

def roof_for(ring: list, height_m: float,
             measured: Optional[dict] = None, shed: bool = False) -> dict:
    """The roof a building is drawn with: ``{"form": "gable", "ridge": [[x, y],
    [x, y]], "rise_m": r}``, ``{"form": "hip", ..., "hip_m": inset}``, the
    faces of a roof over several parts (below) or ``{"form": "flat"}``.

    A clean four-corner footprint of house size (four corners, each within a
    few degrees of square, neither side short of a shed nor the gable end wider
    than a house) has one ridge through its middle **at the recorded height**;
    the walls stop ``rise_m`` lower. So the building is never taller than the
    shade map's, only narrower at the top. **A house with its garage in front,
    or any other of square corners, is roofed in parts** (V5.13, F465:
    :mod:`src.scene_roofs`), its highest ridge at the recorded height. Until
    then it was flat, and so were three in four of the houses in Edmonton
    (39,093 of 52,696 outlines of house size round forty sample lots).

    **What the City's LiDAR saw comes first** (V4.17, F331): ``measured``, a
    building's ``roof_form``, ``roof_ridge_deg`` and ``roof_rise_m``
    (``lidar_features.roof_shape``). A roof it saw flat is flat; a gable's
    ridge picks the pair of sides the ridge runs between, its rise is the rise
    (within the same limits) and a hip is drawn as one, its ridge the long way
    whatever bearing was read: one pitch all round leaves it no other, and a
    ridge that stops short says little of its way (V5.13: a house 8 m by 15 was
    flat for it). With nothing measured, a gable the long way at
    :data:`GABLE_PITCH`, as since V3.45.

    ``shed``: the person says it is one (V5.12): the same roof at a shed's
    size, its edge ``over_m`` past the walls.
    """
    flat = {"form": "flat"}
    least_side, least_wall = ((SHED_MIN_SIDE_M, SHED_MIN_WALL_M) if shed
                              else (GABLE_MIN_SIDE_M, GABLE_MIN_WALL_M))
    measured = measured or {}
    form = measured.get("roof_form")
    pts = [(float(p[0]), float(p[1])) for p in ring or []]
    if (form == "flat" or len(pts) < 4
            or float(height_m or 0) < least_wall + (0.3 if shed else 0.5)):
        return flat
    most = min(float(height_m) * GABLE_MAX_SHARE, float(height_m) - least_wall)
    widest = (MEASURED_MAX_SHORT_SIDE_M if form in ("gable", "hip")
              else GABLE_MAX_SHORT_SIDE_M)
    if len(pts) != 4 or not _square_corners(pts):
        return flat if shed else _in_parts(pts, measured, most, widest)
    sides = []
    for i in range(4):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 4]
        sides.append((x1 - x0, y1 - y0))
    lengths = [math.hypot(dx, dy) for dx, dy in sides]
    if min(lengths) < least_side:
        return flat
    # The two pairs of opposite sides: the ridge joins one pair's middles, the
    # gable ends. Unmeasured, the short pair; measured, the pair across the
    # ridge the survey saw.
    a = (lengths[0] + lengths[2]) / 2.0
    b = (lengths[1] + lengths[3]) / 2.0
    first = 0 if a <= b else 1
    ridge_deg = measured.get("roof_ridge_deg")
    if form == "gable" and ridge_deg is not None:
        rx, ry = (math.sin(math.radians(float(ridge_deg))),
                  math.cos(math.radians(float(ridge_deg))))
        along = [abs(sides[i][0] * rx + sides[i][1] * ry) / lengths[i]
                 for i in (0, 1)]
        first = 0 if along[1] >= along[0] else 1
    across, run = (a, b) if first == 0 else (b, a)
    if across > widest:
        return flat

    def mid(i):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 4]
        return [round((x0 + x1) / 2.0, 2), round((y0 + y1) / 2.0, 2)]

    want = across / 2.0 * GABLE_PITCH
    if form in ("gable", "hip") and measured.get("roof_rise_m"):
        want = float(measured["roof_rise_m"])
    rise = min(want, most)
    if rise < (0.25 if shed else 0.3):
        return flat
    out = {"form": "gable", "ridge": [mid(first), mid(first + 2)],
           "rise_m": round(rise, 2)}
    if form == "hip":
        # Equal pitch all round: each hip runs in half the gable end's width,
        # and a square roof comes to a point.
        out.update(form="hip", hip_m=round(min(across / 2.0, run / 2.0), 2))
    if shed:
        out["over_m"] = SHED_OVERHANG_M
    return out


def _square_corners(pts: list) -> bool:
    """Whether each of four corners is within a few degrees of square."""
    for i in range(4):
        (ax, ay), (bx, by), (cx, cy) = (pts[(i + k) % 4] for k in range(3))
        ux, uy, vx, vy = bx - ax, by - ay, cx - bx, cy - by
        run = math.hypot(ux, uy) * math.hypot(vx, vy)
        if run < 1e-9 or abs(math.degrees(math.asin(max(-1.0, min(
                1.0, (ux * vx + uy * vy) / run))))) > _SQUARE_WITHIN_DEG:
            return False
    return True


def _in_parts(pts: list, measured: dict, most_rise_m: float,
              widest_m: float) -> dict:
    """The roof over a house of more than one rectangle, as the survey saw it
    or, unmeasured, gabled at :data:`GABLE_PITCH`; flat over what is none."""
    from src import scene_roofs
    form = measured.get("roof_form")
    rise = measured.get("roof_rise_m") if form in ("gable", "hip") else None
    return scene_roofs.over(
        pts, form="hip" if form == "hip" else "gable",
        pitch=None if rise else GABLE_PITCH, rise_m=rise,
        ridge_deg=measured.get("roof_ridge_deg"), most_rise_m=most_rise_m,
        widest_m=widest_m) or {"form": "flat"}


def add_roofs(buildings: list) -> None:
    """Give each building (not a drawn tree crown) its ``roof`` hint, from
    what the LiDAR measured of it where it did (the fields are spent here:
    the viewer reads only the hint). A house with low parts has a roof over each
    instead, and gets them last (``scene_parts.finish``, V5.36)."""
    from src.lidar_features import ROOF_KEYS
    from src.scene_parts import TOLD
    for bld in buildings or []:
        measured = {k: bld.pop(k) for k in ROOF_KEYS if k in bld}
        shed = bool(bld.pop("small_roof", False))
        if bld.get("kind") == "canopy" or (bld.get(TOLD) or {}).get("low"):
            continue
        bld["roof"] = roof_for(bld.get("ring") or [], bld.get("height_m") or 0,
                               measured, shed)


def site_fields(project: dict, proj, boundary_xy: Optional[list],
                buildings: list, plants: Optional[list] = None,
                whole: Optional[dict] = None) -> dict:
    """The scene's ``ground``, ``surfaces``, ``lines`` and ``street``, and a
    ``roof`` and ``windows`` on each of ``buildings`` (in place; the
    windows by rule since V4.15, ``src/scene_house.py``; whose each is and
    your house's paint since V4.17). ``plants`` are the scene's: under a walk's
    trees lies what came down from them. ``whole``: the design with what has not
    gone in yet by this year (``planting_years.present``)."""
    add_roofs(buildings)
    from src import scene_house
    scene_house.dress(buildings, project, proj, boundary_xy)
    from src import mulch_rings, scene_seams
    runs = lines(project, proj)
    areas = surfaces(
        project, proj, boundary_xy,
        [thing for b in buildings if b.get("kind") != "canopy"
         for thing in _closed(b.get("ring"))]
        + [(ln["points"], ln["width_m"] / 2) for ln in runs])
    from src import decks, scene_kinds
    scene_kinds.bridges(areas, runs)              # a deck over a swale (V5.21)
    decks.stand(areas, whole or project, proj, boundary_xy, buildings,
                runs if whole is None or whole is project else None)
    if areas and areas[0].get("base"):
        # What was meant to meet does (V4.94): over the lawn, and under all that is drawn.
        areas[1:1] = scene_seams.seams(areas, boundary_xy, buildings, runs)
    if is_walk(project):
        from src import wild_ground
        areas = wild_ground.surfaces(project, plants) + areas
    return {
        "ground": ground_kind(project),
        "surfaces": areas,
        "lines": runs,
        "street": street(project, proj, boundary_xy, buildings),
        # A ring of mulch under a plant that asked for one (V3.76).
        "mulch_rings": mulch_rings.scene_rings(project, proj),
    }
