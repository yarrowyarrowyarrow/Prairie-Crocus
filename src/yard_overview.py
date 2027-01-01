"""
yard_overview.py — what the yard overview measures (V3.20: the planting area).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

The homeowner plan's overview (docs/homeowner/06-yard-overview.md, OV-1) grows
here. V3.20 (OV-3) brings its first measure forward because five places needed
it already: the Report card's cost, the planting plan export, and three pages
of the PDF each summed the area of **every** drawn shape and costed mulch for
it, lawn, path, patio and pond included (OVF-3). Drawing a path made the mulch
dearer.

V3.27 (OV-1, OV-9, PY-12) adds what the overview measures on it: how much
the plants cover once grown (:func:`cover`), the ground they leave bare
(:func:`bare_ground`) and the yard either side of the house
(:func:`yard_parts`). The six items themselves are ``yard_overview_items``.

The planting area, as part 06 §5.1 defines it:

  * the union of the bed-like shapes, when any is drawn (Garden Bed, Mulch
    Area, and the conversion zones: Lawn — to convert, Restoration — Year 1
    and Year 3, Established native);
  * otherwise the property boundary, less Lawn Area, Pathway, Patio / Deck (a
    driveway is one), Water Feature, an existing remnant and building footprints;
  * nothing, with neither.

**A plan made for the whole outline is measured on it** (F471, V5.13), beds or
none (:func:`whole_yard`): 27 plants across a yard were "6 of 138 m²", the
ground of the beds they had not been asked to keep to.

Qt-free. Geometry through shapely (a hard requirement) in local metres from
``src.projection.Projector``; without shapely, the same rule by the shapes'
stored areas, which is what the map labels them with, overlaps counted twice.
"""

from __future__ import annotations

from collections import Counter
from typing import Optional

from src import yard_kinds

#: Shapes a person plants in: their union is the planting area when any exists.
#: Plan My Yard plants exactly here (V3.28, PY-2; ``exclusion`` reads these).
#: *Lawn — to convert* is one since V3.28: a person who draws it and asks for a
#: plan means "turn this into garden" (part 07 §2); V3.20 had counted it as lawn.
#: Read from ``src/yard_kinds.py`` since V3.71, which also makes a placed raised
#: bed or rock garden one (:func:`_parts`).
BED_SHAPES = yard_kinds.shape_types(planting=yard_kinds.FILL)

#: Shapes nobody plants in, taken off the boundary when no bed is drawn, and
#: kept out of a plan (the remnant is left undisturbed). Since V3.71 a placed
#: pond, rain garden, native lawn patch, shed or object is one too.
NOT_PLANTED = yard_kinds.shape_types(planting=yard_kinds.KEEP_OUT)

#: Where each plan was asked for, among the design's properties: ``{the plan's
#: run: "beds" or "yard"}``. The last few are kept: an undo, or *Add to it
#: instead*, has more than the last of them standing.
WHERE, WHERE_KEPT = "plan_where", 12


def _ring(feature) -> Optional[list]:
    geom = (feature or {}).get("geometry") or {}
    if geom.get("type") != "Polygon" or not geom.get("coordinates"):
        return None
    ring = geom["coordinates"][0]
    return ring if ring and len(ring) >= 3 else None


def _parts(project: dict) -> tuple:
    """``(boundaries, beds, holes)``: the rings (``[lng, lat]``) of each."""
    from src.exclusion import WAY
    bounds, beds, holes = [], [], []
    for f in (project or {}).get("features", []) or []:
        props = f.get("properties", {}) or {}
        ring = _ring(f)
        if ring is None:
            continue
        et = props.get("element_type")
        if et == "property_boundary":
            bounds.append(ring)
        elif yard_kinds.is_building_footprint(props):
            holes.append(ring)
        # A drawn area by its kind (V3.72), so a deck, a rain garden or a
        # native lawn, stored with an older copy's shape type, is what it is.
        elif et == "custom_shape" and yard_kinds.is_fill(f):
            beds.append(ring)
        elif et == WAY or (et == "custom_shape" and yard_kinds.is_keep_out(f)):
            holes.append(ring)
    # A placed structure is what its kind is (V3.71): a raised bed or a rock
    # garden is a bed, a pond or a shed is not planted, at the footprint the
    # map draws for it. A swale drawn as a line is its strip (V3.72).
    for f in (project or {}).get("features", []) or []:
        et = (f.get("properties") or {}).get("element_type")
        if et not in ("structure", "hedgerow"):
            continue
        if yard_kinds.is_fill(f):
            beds.extend(yard_kinds.footprint_rings(f))
        elif yard_kinds.is_keep_out(f):
            holes.extend(yard_kinds.footprint_rings(f))
    return bounds, beds, holes


def _asked(project: dict) -> dict:
    said = ((project or {}).get("properties") or {}).get(WHERE)
    return said if isinstance(said, dict) else {}


def where_asked(project: dict, run: str) -> str:
    """Where plan ``run`` was asked for (Plan My Yard's *Where*): ``"beds"``,
    ``"yard"``, or ``""`` when the design does not say."""
    said = _asked(project).get(run) if isinstance(run, str) else ""
    return said if said in ("beds", "yard") else ""


def keep_where(project: dict, run: str, where: str) -> None:
    """Write down that plan ``run`` was asked for ``where``."""
    others = [(k, v) for k, v in _asked(project).items() if k != run]
    project.setdefault("properties", {})[WHERE] = dict(
        others[1 - WHERE_KEPT:] + [(run, where)])


def whole_yard(project: dict) -> bool:
    """Whether a plan that stands in the design was asked for anywhere in the
    outline: taken back, or replaced by one in the beds, it no longer is."""
    if "yard" not in _asked(project).values():
        return False
    return any(where_asked(project, (f.get("properties") or {}).get(
        "plan_run")) == "yard" for f in project.get("features") or [])


def _grounds(project: dict) -> tuple:
    """``(rings, holes, beds)`` of the planting area: the beds alone, or the
    outline, what comes off it (for a plan that was asked for anywhere the
    ways past the buildings too, F472), and the beds drawn on that."""
    from src.exclusion import opened_rings, way_rings
    bounds, beds, holes = _parts(project)
    whole = bool(bounds) and whole_yard(project)
    if beds and not whole:
        return beds, [], []
    feats = (project or {}).get("features") or []
    return (bounds, holes + (way_rings(bounds, feats) if whole else []),
            beds + opened_rings(feats))


def _ground(proj, rings, holes=(), beds=()):
    """``rings`` less ``holes``, but for the ``beds`` drawn on those, as one
    shape in ``proj``'s metres."""
    from shapely.ops import unary_union

    def joined(some):
        return unary_union([_poly(proj, r) for r in some])
    whole = area = joined(rings)
    if holes:
        area = whole.difference(joined(holes))
        if beds:
            area = area.union(joined(beds).intersection(whole))
    return area


def local_area(project: dict) -> tuple:
    """``(projector, planting area)``: the area as a shapely geometry in local
    metres (east, north of the rings' centroid) and the projector that put it
    there, or ``(None, None)`` with nothing to plant in. Needs shapely."""
    from src.projection import Projector
    rings, holes, beds = _grounds(project)
    if not rings:
        return None, None
    proj = Projector.for_positions(
        [(p[1], p[0]) for r in rings for p in r])
    area = _ground(proj, rings, holes, beds)
    return (None, None) if area.is_empty else (proj, area)


def for_a_plan(features) -> list:
    """``features`` as a plan that is not of the rain gardens alone measures
    its ground: they are the planting area when a bed is, and with no other
    drawn part of the outline (F471, V5.13). One of four square metres had
    been all the ground there was: a plan for anywhere in a yard of 500 chose
    seven kinds that fit it, and stopped at 27 plants when it was full."""
    features = list(features or [])
    if any(yard_kinds.is_fill(f) and not yard_kinds.own_planting_of(f)
           for f in features):
        return features
    return [f for f in features if not yard_kinds.own_planting_of(f)]


def _poly(proj, ring):
    from shapely.geometry import Polygon
    shape = Polygon([proj.to_xy(p[1], p[0]) for p in ring])
    return shape if shape.is_valid else shape.buffer(0)


def planting_area(project: dict):
    """The planting area as a shapely geometry in local metres, or ``None``
    with nothing to plant in. Needs shapely."""
    return local_area(project)[1]


#: A building with no name of its own (a scan's outline) is taken for a house
#: from this size: a double garage is about 36 m².
HOUSE_M2 = 40.0


def buildings_here(project: dict) -> set:
    """Which of ``yard_kinds.BUILDINGS`` are on the map, by key: what the
    Building form opens on, and what Plan My Yard says is missing (V5.13)."""
    from src.project import _ring_area_m2                    # noqa: PLC0415
    out = set()
    for f in (project or {}).get("features", []) or []:
        props = f.get("properties", {}) or {}
        ring = _ring(f)
        if ring is None or not yard_kinds.is_building_footprint(props):
            continue
        named = props.get("building")
        if named:
            out.add(named)
        elif _ring_area_m2(ring) >= HOUSE_M2:
            out.add(yard_kinds.BUILDINGS[0][0])
    return out


def where_areas(project: dict) -> dict:
    """What Plan My Yard's *Where* question offers (V3.28, PY-1): ``{"beds":
    how many beds, "rain_gardens": how many of them are rain gardens, which
    take plants of their own and no others (F508), "beds_m2": their area,
    "yard_m2": the outline less what is not for planting, "house": whether one
    is drawn}``; an area is ``0.0`` when there is none.
    ``"ground"`` is what its figures are worked out on
    (F471, V5.13): ``{"beds" or "yard": plan_cover.Ground}``. Needs shapely for
    an area; without it every area is ``0.0``."""
    from src.exclusion import own_planted, way_rings          # noqa: PLC0415
    bounds, beds, holes = _parts(project)
    out = {"beds": len(beds), "rain_gardens": len(own_planted(project)),
           "beds_m2": 0.0, "yard_m2": 0.0, "ground": {},
           "house": yard_kinds.BUILDINGS[0][0] in buildings_here(project)}
    try:
        import shapely  # noqa: F401
        from src.projection import Projector
    except ImportError:
        return out
    rings = beds + bounds
    if not rings:
        return out
    proj = Projector.for_positions([(p[1], p[0]) for r in rings for p in r])
    from src.plan_cover import ground_for                     # noqa: PLC0415
    feats = [f for f in project.get("features") or []
             if (f.get("properties") or {}).get("element_type") != "plant"]
    holes = holes + way_rings(bounds, feats)
    for key, ground in (("beds", beds and _ground(proj, beds)),
                        ("yard", bounds and _ground(proj, bounds, holes,
                                                    beds))):
        if ground:
            out[key + "_m2"] = float(ground.area)
            out["ground"][key] = ground_for(proj, ground, feats)
    return out


def bed_area_m2(project: dict) -> float:
    """The planting area in m²: what mulch is bought for and the site-prep
    sheet clears (OV-3). ``0.0`` with no boundary and no bed."""
    try:
        import shapely  # noqa: F401
    except ImportError:
        from src.project import _ring_area_m2
        rings, holes, _ = _grounds(project)  # overlaps count twice without it
        return max(0.0, sum(_ring_area_m2(r) for r in rings)
                   - sum(_ring_area_m2(r) for r in holes) if rings else 0.0)
    area = planting_area(project)
    return float(area.area) if area is not None else 0.0


# ── Cover once grown (OV-1, §5.1) ───────────────────────────────────────────

#: The share of the planting area that reads as well filled once grown (O3).
WELL_FILLED = 0.70

#: Words for a share, from the top (§5.1): ``(at least, words)``.
#: "About two fifths" since V3.80: a 40% plan had read "about a third".
SHARE_WORDS = ((0.85, "almost all"), (0.72, "about three quarters"),
               (0.60, "about two thirds"), (0.45, "about half"),
               (0.37, "about two fifths"), (0.28, "about a third"),
               (0.18, "about a quarter"), (0.0, "less than a fifth"))

#: Bare patches smaller than this are not worth planting (OV-9).
SLIVER_M2 = 0.5


def share_words(share: float) -> str:
    return next(w for floor, w in SHARE_WORDS if share >= floor)


def canopy_m(row: dict) -> float:
    """A plant's mature spread: ``mature_canopy_m``, else 1.5 × its planting
    spacing, which is how every catalogue value was made."""
    try:
        width = float(row.get("mature_canopy_m") or 0)
    except (TypeError, ValueError):
        width = 0.0
    if width > 0:
        return width
    from src.planting_spacing import spacing_to_plant_m       # noqa: PLC0415
    return 1.5 * float(spacing_to_plant_m(row) or 0.3)


#: The last plants' discs, and their union: ``(xs, ys, radii, geometry)``. The
#: Overview asks for them twice and Over time once more, and in a park of two
#: thousand plants they take a quarter of a second to join (V4.90).
_joined: tuple = ()


def _discs(proj, project: dict, get_plant):
    """The ground the placed plants cover once grown, as one shape in local
    metres; ``None`` with none."""
    import shapely
    from src.project_store import ProjectStore
    global _joined
    if get_plant is None:
        from src.db.plants import get_plant                   # noqa: PLC0415
    radii: dict = {}
    xs, ys, rs = [], [], []
    for p in ProjectStore(project).placed_plants:
        if p.get("lat") is None or p.get("lng") is None:
            continue
        pid = p.get("plant_id")
        if pid not in radii:
            radii[pid] = canopy_m(get_plant(pid) or {}) / 2.0
        x, y = proj.to_xy(p["lat"], p["lng"])
        xs.append(x)
        ys.append(y)
        rs.append(radii[pid])
    if not xs:
        return None
    kept = _joined
    if kept[:3] != (xs, ys, rs):
        discs = shapely.buffer(shapely.points(xs, ys), rs, quad_segs=24)
        kept = _joined = (xs, ys, rs, shapely.union_all(discs))
    return kept[3]


def cover(project: dict, *, get_plant=None) -> Optional[dict]:
    """``{"area_m2", "covered_m2", "share"}``: the planting area and how much
    of it the placed plants' mature spread covers, or ``None`` with no area.
    An estimate, said as "about" (every spread is a 1.5 × spacing default)."""
    proj, area = local_area(project)
    if area is None or area.area <= 0:
        return None
    discs = _discs(proj, project, get_plant)
    covered = discs.intersection(area).area if discs is not None else 0.0
    return {"area_m2": float(area.area), "covered_m2": float(covered),
            "share": float(covered / area.area)}


def bare_ground(project: dict, *, get_plant=None) -> tuple:
    """``(projector, geometry)``: the planting area the grown plants leave
    bare, patches under :data:`SLIVER_M2` dropped; ``(None, None)`` with no
    area."""
    from shapely.ops import unary_union
    proj, area = local_area(project)
    if area is None:
        return None, None
    discs = _discs(proj, project, get_plant)
    bare = area.difference(discs) if discs is not None else area
    parts = [g for g in getattr(bare, "geoms", [bare])
             if g.area >= SLIVER_M2]
    return proj, (unary_union(parts) if parts else None)


def fill_points(project: dict, spacing_m: float = 0.6, *,
                get_plant=None) -> list:
    """``[(lat, lng)]`` on a staggered grid ``spacing_m`` apart over the bare
    ground: where Fill the gaps plants (OV-9), off a tree's trunk and out from
    under a conifer, as a plan is (V5.13, F463)."""
    from shapely.geometry import Point
    from shapely.prepared import prep
    from src.exclusion import keepout_areas
    proj, bare = bare_ground(project, get_plant=get_plant)
    if bare is None or spacing_m <= 0:
        return []
    keep = keepout_areas({"features": [
        f for f in (project or {}).get("features") or []
        if (f.get("properties") or {}).get("element_type") == "existing_tree"
    ]}, under=True).geometry(proj)
    if keep is not None:
        bare = bare.difference(keep)
    if bare.is_empty:
        return []
    inside = prep(bare)
    x0, y0, x1, y1 = bare.bounds
    out, row, y = [], 0, y0 + spacing_m / 2
    while y <= y1:
        x = x0 + spacing_m / 2 + (spacing_m / 2 if row % 2 else 0.0)
        while x <= x1:
            if inside.contains(Point(x, y)):
                out.append(proj.to_latlng(x, y))
            x += spacing_m
        row, y = row + 1, y + spacing_m * 0.866
    return out


# ── Front and back (PY-12, the owner's L3) ──────────────────────────────────

def _house(project: dict, proj):
    """The lot's own house, in local metres, or ``None``
    (``frontage.house_of``: a scan brings the neighbours' too)."""
    from src.frontage import house_of
    from shapely.geometry import Polygon

    def metres(ring):
        return [proj.to_xy(p[1], p[0]) for p in ring]
    lots = _parts(project)[0]
    walls = [metres(ring) for ring in
             (_ring(f) for f in (project or {}).get("features", []) or []
              if yard_kinds.is_building_footprint(f.get("properties") or {}))
             if ring is not None]
    house = house_of(metres(lots[0]) if lots else None, walls)
    return Polygon(house).buffer(0) if house else None


def yard_parts(project: dict) -> Optional[dict]:
    """The planting area either side of the house: ``{"front", "back"}`` in
    m², split by a line through the house's middle across the way to the
    street (``cues_to_care.frontage_for``: the road when known, else the south
    side, and ``assumed`` says which); ``{"whole"}`` with no building drawn;
    ``None`` with no area."""
    from shapely.geometry import Polygon
    import math
    proj, area = local_area(project)
    if area is None:
        return None
    house = _house(project, proj)
    if house is None:
        return {"whole": float(area.area)}
    from src.cues_to_care import frontage_for                 # noqa: PLC0415
    side = frontage_for(project)
    b = math.radians(side.bearing)
    ux, uy = math.sin(b), math.cos(b)            # towards the street
    cx, cy = house.centroid.x, house.centroid.y
    reach = 4 * max(area.bounds[2] - area.bounds[0],
                    area.bounds[3] - area.bounds[1], 1.0)
    px, py = -uy * reach, ux * reach             # along the line
    street = Polygon([(cx + px, cy + py), (cx - px, cy - py),
                      (cx - px + ux * reach, cy - py + uy * reach),
                      (cx + px + ux * reach, cy + py + uy * reach)])
    front = area.intersection(street).area
    return {"front": float(front), "back": float(area.area - front),
            "assumed": not side.known}


def about_m2(m2: float) -> str:
    """"about 60 m²": to 5 m² under 100, else to 10 (P9)."""
    step = 5 if m2 < 100 else 10
    return f"about {max(step, int(round(m2 / step)) * step):,} m²"


def parts_words(parts: Optional[dict]) -> str:
    """"Front yard about 60 m², back yard about 140 m²." or ``""``."""
    if not parts or "front" not in parts:
        return ""
    return (f"Front yard {about_m2(parts['front'])}, back yard "
            f"{about_m2(parts['back'])}.")


# ── What filling the gaps takes (OV-9) ──────────────────────────────────────

#: Low plants for the gaps: these types, or a wildflower this short.
FILLER_TYPES = ("grass", "sedge", "groundcover")
FILLER_MAX_HEIGHT_M = 0.6
FILL_SPACING_M = 0.6


def _low(row: dict) -> bool:
    """Whether a gap may be filled with ``row``: low, for ordinary ground
    (a rain garden's marsh plants had gone into dry beds until V5.13), and not
    rated highly poisonous to people (F410, V5.05)."""
    from src.plan_leaves_out import rated_high
    from src.zoning import condition_tokens
    try:
        tall = float(row.get("mature_height_meters") or 9)
    except (TypeError, ValueError):
        tall = 9.0
    return (not rated_high(row)
            and "high" not in condition_tokens(row.get("water_needs"))
            and (row.get("plant_type") in FILLER_TYPES
                 or (row.get("plant_type") == "wildflower"
                     and tall <= FILLER_MAX_HEIGHT_M)))


def _fillers(project: dict, get_plant, place: str,
             light: str = "full_sun") -> list:
    """Up to two low plants to fill ground of this ``light`` with, each
    recorded for it (V5.13): the design's own, most numerous first; else the
    region's two best-ranked grasses or sedges (PR-1), or in shade its two
    best-ranked low plants of any kind."""
    from src import zoning
    from src.project_store import ProjectStore
    open_ground = light == "full_sun"

    def lives(row):
        needs = zoning.condition_tokens(row.get("sun_requirement"))
        return light in needs if needs else open_ground
    counts: dict = {}
    for p in ProjectStore(project).placed_plants:
        counts[p.get("plant_id")] = counts.get(p.get("plant_id"), 0) + 1
    rows = [get_plant(pid) or {} for pid, _n in
            sorted(counts.items(), key=lambda kv: -kv[1])]
    own = [r for r in rows if _low(r) and lives(r)]
    # The widest of them, as Plan My Yard's own fill chooses (V3.29): until
    # V3.54 the two most numerous whatever their size, on the example's lot a
    # strawberry and a violet 60 cm apart, so a filled bed came back to 59%.
    from src.plan_cover import MIN_SPREAD_M
    wide = [r for r in own if canopy_m(r) >= MIN_SPREAD_M]
    if len(wide) >= 2:
        return wide[:2]
    if own:
        return own[:2]
    from src import native_here, plant_priority
    from src.db.plants import get_all_plants
    names = native_here.native_names(place)
    pool = [r for r in get_all_plants()
            if (r.get("plant_type") in ("grass", "sedge") if open_ground
                else _low(r) and canopy_m(r) >= MIN_SPREAD_M
                and r.get("spread_habit") != "aggressive_rhizomatous")
            and r.get("scientific_name") in names and lives(r)
            and not zoning.needs_standing_water(r)]
    return plant_priority.rank(pool, place=place)[:2]


def _by_light(project: dict, points: list, get_plant, place: str) -> list:
    """``[(row, lat, lng)]``: for each of ``points`` a low plant recorded for
    the light the house and the trees leave there, two kinds in turn for each
    of the three lights (V5.13, F499). The same two had gone everywhere: on
    one example yard 114 of 378 stood in more shade than they take, by the
    house and under the trees, where the 3D preview shows them dying."""
    from src.plan_shade import Light, light_word
    light = Light(None, (project or {}).get("features") or [])
    kinds, turn, out = {}, Counter(), []
    for la, ln in points:
        there = light_word(light.shade(la, ln))
        if there not in kinds:
            kinds[there] = _fillers(project, get_plant, place, there)
        rows = kinds[there]
        if rows:
            out.append((rows[turn[there] % len(rows)], la, ln))
            turn[there] += 1
    return out


def fill_plan(project: dict, *, get_plant=None, place: str = "") -> dict:
    """``{"bare_m2", "points", "fillers", "records", "cost", "spacing_m"}``:
    where Plant
    them would put low plants their own width apart (40 to 60 cm), which ones
    (by the light there, the most planted first), and what they would cost,
    before anything is placed."""
    from src import region
    from src.sourcing import estimate_cost
    if get_plant is None:
        from src.db.plants import get_plant                   # noqa: PLC0415
    _proj, bare = bare_ground(project, get_plant=get_plant)
    if not place:
        site = ((project or {}).get("properties") or {}).get(
            "site_config") or {}
        place = region.for_site(site).key
    from src.plan_cover import fill_spacing            # their width, V3.80
    spacing = fill_spacing(_fillers(project, get_plant, place),
                           FILL_SPACING_M)
    picked = _by_light(project, fill_points(project, spacing,
                                            get_plant=get_plant),
                       get_plant, place)
    rows = {row["id"]: row for row, _la, _ln in picked}
    fillers = [rows[pid] for pid, _n in Counter(
        row["id"] for row, _la, _ln in picked).most_common()]
    points = [(la, ln) for _row, la, ln in picked]
    from src.rain_garden_planting import fill_records   # its own rule, V3.83
    records = fill_records(project, [(int(row["id"]), la, ln)
                                     for row, la, ln in picked],
                           get_plant, place)
    cost = estimate_cost([(pid, 1) for pid, _la, _ln in records],
                         get_plant=get_plant)
    return {"bare_m2": float(bare.area) if bare is not None else 0.0,
            "points": points, "fillers": fillers, "records": records,
            "cost": cost, "spacing_m": spacing}
