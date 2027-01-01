"""
shade.py — Cast-shade estimation for the design grid (V1.48; polygon V1.53).

Design principle P9 (uncertainty is a feature — ship an honest model, never
false precision) — see docs/DESIGN_PHILOSOPHY.md. A bare deciduous crown does
NOT cast a solid winter shadow, so V2.13 gives declared-deciduous trees a
leaf-off weight in Oct–Apr instead of pretending the shade is full; untagged
trees stay opaque because we don't actually know their foliage.

Estimates which patches of ground are shaded a meaningful fraction of the day,
so the generator can put shade-tolerant plants where it is actually shady —
under existing trees, north of buildings, beneath the design's own canopy.

Casters are:
  * existing on-site trees / buildings the user marked (project features
    ``existing_tree`` / ``existing_building``),
  * user-drawn canopy / structure perimeters (``canopy_footprint``, or a
    ``custom_shape`` tagged ``cast_shade``) with a height attribute,
  * the design's own trees & shrubs (mature height + canopy), and
  * already-placed plants/structures,

less any existing feature switched off in Sun & Shade (``SHADE_OFF``, V3.37).

The model is deliberately simple and **Qt-free**, reusing ``src/solar.py``:
for a handful of representative dates/times we get the sun's altitude/azimuth
and accumulate, per grid cell, the fraction of sampled daylight moments it lies
in shadow. Cells over a threshold are "shaded".

Two shadow geometries, selected at import time:
  * **Polygon (V1.53, preferred):** when ``shapely`` is installed, each caster's
    true 2D footprint is projected down-sun into a swept shadow polygon and the
    union is rasterized onto the grid (see ``src/shadow_geometry.py``).
  * **Circle (legacy fallback):** without shapely, each caster's shadow is a
    circle of its canopy radius displaced down-sun by ``height / tan(altitude)``.

Both share the same ``[[fraction]]`` grid contract, so ``src/zoning.py``,
``src/placement_score.py`` and the map overlay are unaffected by which path
runs. ``shapely`` is optional — headless installs / CI use the circle fallback.
Accurate enough to steer planting; not a ray-traced shadow study.

**Terrain self-shadowing (V1.55):** when the site's elevation grid carries real
relief, ``src/terrain_shade.py`` adds a per-moment DEM horizon mask (a ridge or
hillside shading ground down-sun) that is unioned with the footprint shadows
below — so a valley floor reads shady even with no caster nearby. Flat grids
yield no terrain mask, leaving the footprint-only result unchanged.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta
from typing import Optional

from src.log import get_logger
from src.projection import M_PER_DEG_LAT

_log = get_logger(__name__)

try:
    from src import shadow_geometry
    _HAVE_SHAPELY = shadow_geometry._HAVE_SHAPELY
except ImportError:  # pragma: no cover - shadow_geometry is in-repo
    shadow_geometry = None
    _HAVE_SHAPELY = False

# Representative sampling — solstices + equinox capture the seasonal envelope;
# a few daylight hours capture the east→west sweep without a heavy loop.
_SAMPLE_MONTHS_DAYS = [(3, 20), (6, 21), (9, 22)]
_SAMPLE_HOURS_LOCAL = [9, 12, 15]          # mid-morning, noon, mid-afternoon
_MIN_SUN_ALT = 5.0                          # below this the sun casts no useful
                                            # shadow (and 1/tan blows up)
_MAX_SHADOW_M = 60.0                        # clamp absurd low-sun shadows
#: The map's shade at one moment draws a sun this low (V3.97): opened in
#: December it starts on 21 December at 15:00, with the sun 3.6° up in
#: Edmonton, and drew nothing at all while the 3D drew the long shadows.
#: Every average over the year keeps ``_MIN_SUN_ALT``.
INSTANT_MIN_SUN_ALT = 0.5

# Leaf-off phenology (V2.13). A deciduous crown is bare in Alberta from
# roughly October through April (flush ~mid-May, drop ~late September), and a
# bare crown is mostly light: dense twigging still intercepts ~20–40% of
# direct sun, so leaf-off deciduous casters contribute a reduced weight rather
# than vanishing. Only casters that *declare* foliage="deciduous" get the
# reduction — untagged trees keep the old opaque behaviour, so the model only
# changes where the user (or the plant catalogue) supplied real information.
_LEAF_OFF_MONTHS = {10, 11, 12, 1, 2, 3, 4}
_LEAF_OFF_WEIGHT = 0.3

#: A feature's property: unticked in Sun & Shade › Existing features (V3.37).
#: It stays in the design (drawn, kept out of, shown in 3D) but casts no shade
#: here, so the shade map, the planting zones, Plan My Yard and the over-time
#: model all leave it out alike. Absent means it casts.
SHADE_OFF = "shade_off"


def _caster(lat: float, lng: float, height_m: float, radius_m: float,
            footprint: Optional[list] = None, kind: str = "building",
            foliage: Optional[str] = None) -> dict:
    """A shade caster. ``footprint`` (a ring of ``(lng, lat)`` pairs), when
    present, is the true perimeter used by the shapely polygon path; the
    circle fallback always uses ``lat``/``lng`` + ``radius_m``. ``kind`` is
    ``"tree"`` (rounded crown that tapers — cast as a tapering canopy) or
    ``"building"`` (vertical extrusion of the footprint). ``foliage``
    ("deciduous" / "evergreen", trees only) drives the leaf-off winter
    weighting; ``None`` = unknown = always-opaque legacy behaviour."""
    c = {"lat": lat, "lng": lng, "height_m": max(0.0, float(height_m)),
         "radius_m": max(0.5, float(radius_m)), "kind": kind}
    if footprint:
        c["footprint"] = footprint
    if foliage:
        c["foliage"] = foliage
    return c


def _part_casters(props: dict, ring: list) -> list[dict]:
    """A building with a garage or a porch one storey high casts as it stands
    (V5.36, F579): each of its bodies from its own height."""
    from src import house_parts
    from src.osm_features import ring_centroid, ring_radius_m
    out = []
    for part, high in house_parts.bodies(props, ring):
        lat, lng = ring_centroid(part)
        out.append(_caster(lat, lng, high, ring_radius_m(part),
                           footprint=part, kind="building"))
    return out


def _line_casters(feature: dict) -> list[dict]:
    """A wall's or a board fence's shade, the owner's Q3 (V3.74), and an
    existing hedge's (V3.75): each segment a strip extruded to its height, as
    a building's footprint is (``yard_kinds.SHADE_STRIP_M`` wide, a hedge at
    its own width). A deciduous hedge carries its foliage, so it takes the
    leaf-off break a deciduous crown does. Any other line casts nothing."""
    from src import yard_kinds
    height = yard_kinds.shade_height(feature)
    if height <= 0:
        return []
    out = []
    pts = (feature.get("geometry") or {}).get("coordinates") or []
    foliage = yard_kinds.hedge_foliage(feature)
    width = yard_kinds.SHADE_STRIP_M
    if foliage:
        props = feature.get("properties") or {}
        width = float(props.get("width_m") or width)
    for ring in yard_kinds.line_strips(pts, width):
        body = ring[:-1]
        lng = sum(p[0] for p in body) / len(body)
        lat = sum(p[1] for p in body) / len(body)
        # A hedge is extruded as a building is (every reader asks only
        # whether a caster is a tree); its own kind lets its leaves drop.
        c = _caster(lat, lng, height, width / 2, footprint=ring,
                    kind="hedge" if foliage else "building",
                    foliage=foliage or None)
        # What it is, for the 3D timeline's notes ("the fence", "the
        # cotoneaster hedge"), which would otherwise call it a building.
        c["what"] = _line_words(feature)
        out.append(c)
    return out


def _line_words(feature: dict) -> str:
    from src import yard_kinds
    what = yard_kinds.hedge_kind(feature)
    if what and what != "other":
        words = dict(yard_kinds.HEDGE_KINDS)[what].lower()
        return f"{words} hedge"
    return (yard_kinds.kind_of(feature).words or "").lower()


#: The design's trees and shrubs cast shade from this height (V3.81, F293;
#: 2 m until then, any plant): a shrub a metre tall shades the ground beside it
#: as the 3D shows. Herbaceous plants never cast: they die back each autumn,
#: and what they do to each other is crowding, which the timeline says.
WOODY_CASTS_FROM_M = 1.0
WOODY_TYPES = ("tree", "shrub")
#: A placed object casts from this height at the height the 3D draws it
#: (``scene_structures.drawn_height``): a snag, a bee hotel, a rain barrel, a
#: compost bin, a brush pile. A fire pit or a bee log (0.45 m) throws a shadow
#: that falls mostly inside its own kept-out ground. Objects on a wall (a door,
#: a downspout, a spigot) are the building's.
OBJECT_CASTS_FROM_M = 1.0


def casters_from_project(project_dict: dict, *,
                         plants_year: Optional[int] = None,
                         get_plant=None) -> list[dict]:
    """Collect shade casters from a project FeatureCollection: marked existing
    trees/buildings, placed objects at the height the 3D draws them, and the
    design's trees and shrubs from 1 m.

    ``plants_year`` (V3.81, F293, the owner's D6) sizes the design's plants as
    the 3D does at that year (``scene3d.plant_3d_state``: 0 is fully grown,
    5 the fifth summer); ``None`` keeps them at their grown size from the
    catalogue, which Plan My Yard reads (it plans for the long run).
    ``get_plant`` is injectable for tests (defaults to the DB)."""
    casters: list[dict] = []
    feats = (project_dict or {}).get("features") or []
    from src import fruit_trees, house_parts
    from src.reference_ecosystem import stood
    before = stood(project_dict)

    # Lazy plant lookup so this module stays import-light / DB-optional.
    def _plant_dims(pid, lat, lng, props):
        try:
            if get_plant is None:
                from src.db.plants import get_plant as _gp
            else:
                _gp = get_plant
            row = _gp(pid) or {}
            if (row.get("plant_type") or "").lower() not in WOODY_TYPES:
                return (0.0, 0.5, None)
            fol = (row.get("deciduous_evergreen") or "").strip().lower()
            if fol not in ("deciduous", "evergreen"):
                fol = None                    # unknown → legacy opaque
            if plants_year is not None:
                from src.scene3d import first_summer, plant_3d_state
                st = plant_3d_state(row, lat, lng, int(plants_year),
                                    planted_year=first_summer(props),
                                    stood=before)
                return (float(st.get("height_m") or 0.0),
                        max(0.25, float(st.get("canopy_m") or 0.5) / 2), fol)
            h = row.get("mature_height_meters") or row.get("mature_height_m")
            cw = row.get("mature_canopy_m") or row.get("spacing_meters")
            return (float(h) if h else 0.0, float(cw) / 2 if cw else 0.5, fol)
        except Exception:  # noqa: BLE001
            return (0.0, 0.5, None)

    for f in feats:
        props = f.get("properties", {}) or {}
        et = props.get("element_type")
        geom = f.get("geometry", {}) or {}
        coords = geom.get("coordinates")
        if not coords or (et != "plant" and props.get(SHADE_OFF)):
            continue
        if et == "hedgerow":
            casters.extend(_line_casters(f))
            continue
        # Point geometry → (lng, lat); polygon → centroid proxy + keep the ring
        # so the shapely path can cast the true footprint.
        ring = None
        if geom.get("type") == "Point":
            lng, lat = coords[0], coords[1]
        else:
            try:
                ring = coords[0]
                lng = sum(p[0] for p in ring) / len(ring)
                lat = sum(p[1] for p in ring) / len(ring)
            except Exception:  # noqa: BLE001
                continue
        # A footprint/canopy tagged caster_kind="tree" (or an existing_tree)
        # casts a tapering tree shadow; everything else extrudes as a building.
        kind = "tree" if props.get("caster_kind") == "tree" else "building"
        # Foliage (deciduous / evergreen) only means something for tree crowns;
        # it drives the leaf-off winter weighting (V2.13).
        foliage = (props.get("tree_foliage") or None) if kind == "tree" or \
            et == "existing_tree" else None
        if et == "existing_tree":
            high = props.get("height_m", 6.0)
            wide = props.get("canopy_radius_m", 3.0)
            grows = fruit_trees.growing(props)     # one to plant (V5.21)
            if grows and plants_year is not None:
                high, wide = fruit_trees.size_in(props, plants_year)
                wide /= 2.0
            casters.append(_caster(lat, lng, high, wide, footprint=ring,
                                   kind="tree", foliage=foliage))
            if grows:
                casters[-1]["grows"] = grows
        elif et == "existing_building":
            casters.append(_caster(lat, lng, props.get("height_m", 5.0),
                                   props.get("canopy_radius_m", 4.0),
                                   footprint=ring, kind="building"))
        elif et == "canopy_footprint":
            # User-drawn canopy/structure perimeter with a height attribute.
            h = props.get("height_m", 0.0)
            if h and h > 0 and kind == "building" and props.get(
                    house_parts.KEY):
                casters.extend(_part_casters(props, ring))
            elif h and h > 0:
                casters.append(_caster(lat, lng, h,
                                       props.get("canopy_radius_m", 3.0),
                                       footprint=ring, kind=kind,
                                       foliage=foliage))
        elif et == "custom_shape" and props.get("cast_shade"):
            # A generic drawn shape opted in as a shade caster.
            h = props.get("height_m", 0.0)
            if h and h > 0:
                casters.append(_caster(lat, lng, h,
                                       props.get("canopy_radius_m", 3.0),
                                       footprint=ring, kind=kind,
                                       foliage=foliage))
        elif et == "plant":
            pid = props.get("plant_id")
            h, r, fol = _plant_dims(pid, lat, lng, props)
            if h >= WOODY_CASTS_FROM_M:
                casters.append(_caster(lat, lng, h, r, kind="tree",
                                       foliage=fol))
        elif et == "structure":
            c = _object_caster(f, lat, lng)
            if c is not None:
                casters.append(c)
    return casters


def _object_caster(feature: dict, lat: float, lng: float) -> Optional[dict]:
    """A placed object's caster (V3.81, F293): its outline as the map draws
    it, at the height the 3D draws it, or ``None`` below
    :data:`OBJECT_CASTS_FROM_M`, on a wall, or with no model. A pergola's is
    its roof alone (V5.21): ``takes`` the share of the sun it takes, ``from_m``
    how high the light comes in under it."""
    from src import scene_structures, yard_kinds
    from src.db.structures import open_roof
    props = feature.get("properties") or {}
    sd = props.get("struct_def") or {}
    if sd.get("on_wall") or props.get("on_wall"):
        return None
    h = scene_structures.drawn_height(props)
    if h < OBJECT_CASTS_FROM_M:
        return None
    roof = open_roof(props.get("struct_id") or sd.get("id")) or {}
    past = roof.get("past_m", 0.0)
    ring = yard_kinds.footprint_ring(feature, past)
    fp = scene_structures.footprint(props)
    radius = max(fp["size_m"], fp["width_m"]) / 2.0 + past
    c = _caster(lat, lng, h, radius, footprint=ring, kind="building")
    if roof:
        c.update(takes=roof["takes"], from_m=roof["from_m"])
    return c


def plants_year_words(year: Optional[int], from_3d: bool = False) -> str:
    """Which year the design's own plants are counted at, in words (V3.81,
    F293): what Sun & Shade's first line says."""
    if year is None or int(year) <= 0:
        when = "fully grown"
    else:
        from src.scene3d_stops import when_words
        when = when_words(int(year)).lower()        # "fifth summer", "year 12"
        when = f"in {when}" if when.startswith("year") else f"in their {when}"
    where = " (the 3D window's year)" if from_3d else ""
    return f"your own plants {when}{where}"


def _split_casters_by_leaf(casters, month):
    """Partition casters into (full-shade, leaf-off-reduced) for a sample
    month. Outside the leaf-off window — or with no month — everything is
    full; inside it, declared-deciduous tree crowns and hedges (V3.75) move to
    the reduced list. Untagged trees always stay full (unknown ≠ transparent),
    and a building never does, whatever it carries."""
    if month is None or month not in _LEAF_OFF_MONTHS:
        return list(casters or []), []
    full, reduced = [], []
    for c in casters or []:
        if c.get("kind") in ("tree", "hedge") and c.get("foliage") == "deciduous":
            reduced.append(c)
        else:
            full.append(c)
    return full, reduced


def _accumulate_moment(out, casters, sun, lat, lng, rows, cols, bbox,
                       terrain_elev=None, month=None) -> bool:
    """Foliage-aware accumulation of one sun-moment (V2.13): full casters (and
    terrain) add 1.0 per shaded cell as before; declared-deciduous trees in a
    leaf-off month add ``_LEAF_OFF_WEIGHT`` instead — bare branches, not a
    solid crown — and a roof that lets light through what it ``takes`` (V5.21).
    A cell under several takes the strongest (max), never the sum.
    Delegates to ``_accumulate_shade`` when no reduced casters apply, so
    summer/untagged behaviour is bit-for-bit unchanged."""
    full, bare = _split_casters_by_leaf(casters, month)
    some: dict = {_LEAF_OFF_WEIGHT: bare} if bare else {}
    for c in full:
        if c.get("takes"):
            some.setdefault(c["takes"], []).append(c)
    if not some:
        return _accumulate_shade(out, full, sun, lat, lng, rows, cols, bbox,
                                 terrain_elev=terrain_elev)
    full = [c for c in full if not c.get("takes")]
    tmp_full = [[0.0] * cols for _ in range(rows)]
    ok = _accumulate_shade(tmp_full, full, sun, lat, lng, rows, cols, bbox,
                           terrain_elev=terrain_elev)
    if not ok:
        return False
    part = [[0.0] * cols for _ in range(rows)]
    for weight, some_casters in sorted(some.items()):     # the strongest last
        tmp = [[0.0] * cols for _ in range(rows)]
        _accumulate_shade(tmp, some_casters, sun, lat, lng, rows, cols, bbox,
                          terrain_elev=None)
        for r in range(rows):
            for c in range(cols):
                if tmp[r][c]:
                    part[r][c] = weight
    for r in range(rows):
        row_full, row_part, out_r = tmp_full[r], part[r], out[r]
        for c in range(cols):
            out_r[c] += 1.0 if row_full[c] else row_part[c]
    return True


def _accumulate_shade(out, casters, sun, lat, lng, rows, cols, bbox,
                      terrain_elev=None) -> bool:
    """Add one sun-moment's shadow footprint into ``out`` (in place). Returns
    True when the sun was high enough to cast (so the caller can count valid
    samples). Shared by the season-averaged and single-instant entry points.

    Dispatches on shapely availability: the polygon path (preferred) casts the
    true footprints and rasterizes the union; the circle path is the legacy
    fallback used when shapely is absent (or the polygon path yields nothing).

    When ``terrain_elev`` (a real elevation grid dict) is supplied, terrain
    self-shadowing for this moment is unioned in alongside the footprint
    shadows, so a ridge / hillside shades cells even with no caster nearby
    (V1.55; ``src/terrain_shade.py``). It is ``None`` on flat sites, so the
    footprint-only behaviour is unchanged there."""
    if sun.altitude < _MIN_SUN_ALT:
        return False
    # Terrain self-shadow mask for this moment (caster-independent). None on a
    # flat grid / no elevation, so the footprint paths below are untouched there.
    tmask = None
    if terrain_elev is not None:
        try:
            from src import terrain_shade
            tmask = terrain_shade.terrain_shadow_mask(
                terrain_elev, sun.azimuth, sun.altitude)
        except Exception:  # noqa: BLE001 — terrain shadow is best-effort
            tmask = None
    # Polygon path only when there ARE casters; an empty caster list goes
    # straight to the circle helper, which applies the terrain mask alone
    # without calling shadow_geometry with no footprints.
    if casters and _HAVE_SHAPELY:
        elev = {"grid": out, "rows": rows, "cols": cols, "bbox": bbox}
        inc = shadow_geometry.shade_increment_for_moment(
            casters, elev, sun.azimuth, sun.altitude)
        if inc is not None:
            for r in range(rows):
                row_inc = inc[r]
                out_r = out[r]
                trow = tmask[r] if tmask is not None else None
                for c in range(cols):
                    if row_inc[c] or (trow is not None and trow[c]):
                        out_r[c] += 1.0
            return True
        # Polygon path produced nothing usable (e.g. degenerate footprints) —
        # fall through to the circle model so a marked caster still casts.
    return _accumulate_shade_circle(out, casters, sun, lat, lng, rows, cols,
                                    bbox, tmask=tmask)


def _tree_halfwidth(t: float, radius_m: float) -> float:
    """Tree-shadow half-width at fraction ``t`` along the base→tip segment: a
    thin trunk up to the crown base, ramping to the full canopy radius at the
    crown's widest point, then tapering to ~0 at the tip. Mirrors the silhouette
    of ``shadow_geometry.cast_tree_shadow`` for the raster fallback."""
    tf = getattr(shadow_geometry, "_TREE_TRUNK_FRAC", 0.30)
    cf = getattr(shadow_geometry, "_TREE_CROWN_FRAC", 0.65)
    tw = max(0.2, radius_m * getattr(shadow_geometry, "_TREE_TRUNK_W", 0.15))
    if t <= tf:
        return tw
    if t <= cf:
        return tw + (radius_m - tw) * (t - tf) / (cf - tf)
    return radius_m * (1.0 - (t - cf) / (1.0 - cf))


def _tree_halfwidth_max(radius_m: float) -> float:
    """The widest :func:`_tree_halfwidth` is anywhere along the shadow: the
    crown's radius, or the trunk's width when the crown is narrower than it
    (V4.25, F338). A point farther than this from the shadow's axis is in no
    part of it, so the succession engine asks it before the width at a point.

    Padded by a billionth: the ramp's arithmetic can land a few units in the
    last place above the radius, and the bound must never be below a width."""
    tw = max(0.2, radius_m * getattr(shadow_geometry, "_TREE_TRUNK_W", 0.15))
    return max(tw, radius_m) * (1.0 + 1e-9)


def _accumulate_shade_circle(out, casters, sun, lat, lng, rows, cols, bbox,
                             tmask=None) -> bool:
    """Capsule shadow model: each caster's shadow is the swept region — width =
    its canopy radius — from the caster's base to its down-sun tip displaced by
    ``height / tan(altitude)``. Used when shapely is unavailable, when the
    polygon path yields nothing, and for the terrain-only pass (empty caster
    list).

    Sweeping the whole base→tip segment (rather than parking a circle at the
    tip) matters at a low sun: the tip can fall off the grid, but the lit cells
    *between* the caster and the tip — what the user actually sees — still land
    inside the capsule, so evening / early-morning shadows no longer vanish.

    Casters and the terrain mask ``tmask`` (when given) are combined into a
    single per-moment boolean union, so a cell shaded by several casters and/or
    terrain still contributes at most 1.0 for the moment."""
    from src.solar import shadow_azimuth, shadow_length_factor
    if sun.altitude < _MIN_SUN_ALT:
        return False
    cos_lat = math.cos(lat * math.pi / 180) or 1e-9
    shadow_dir = math.radians(shadow_azimuth(sun.azimuth))
    length_factor = shadow_length_factor(sun.altitude)

    def _cell_ll(r, c):
        t = r / max(1, rows - 1)
        u = c / max(1, cols - 1)
        return (bbox["north"] - t * (bbox["north"] - bbox["south"]),
                bbox["west"] + u * (bbox["east"] - bbox["west"]))

    moment = [[False] * cols for _ in range(rows)]
    for cv in casters:
        shadow_len = min(cv["height_m"] * length_factor, _MAX_SHADOW_M)
        radius_m = cv["radius_m"]
        is_tree = cv.get("kind") == "tree"
        # Down-sun tip offset from the caster, in metres. Azimuth is degrees
        # clockwise from north → north component = cos, east component = sin.
        tip_n = shadow_len * math.cos(shadow_dir)
        tip_e = shadow_len * math.sin(shadow_dir)
        seg_len2 = tip_n * tip_n + tip_e * tip_e
        r2 = radius_m * radius_m
        for r in range(rows):
            for c in range(cols):
                clat, clng = _cell_ll(r, c)
                # Cell offset from the caster, in metres.
                pe = (clng - cv["lng"]) * M_PER_DEG_LAT * cos_lat
                pn = (clat - cv["lat"]) * M_PER_DEG_LAT
                # Project onto the base→tip segment (t clamped to [0,1]).
                if seg_len2 <= 1e-9:
                    t = 0.0
                else:
                    t = (pe * tip_e + pn * tip_n) / seg_len2
                    t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
                de = pe - t * tip_e
                dn = pn - t * tip_n
                d2 = de * de + dn * dn
                # A building is a constant-radius capsule; a tree tapers — thin
                # trunk near the base, full radius at the crown, → 0 at the tip.
                if is_tree:
                    w = _tree_halfwidth(t, radius_m)
                    shaded = d2 <= w * w
                else:
                    shaded = d2 <= r2
                if shaded:
                    moment[r][c] = True
    if tmask is not None:
        for r in range(rows):
            trow = tmask[r]
            mrow = moment[r]
            for c in range(cols):
                if trow[c]:
                    mrow[c] = True
    for r in range(rows):
        out_r = out[r]
        mrow = moment[r]
        for c in range(cols):
            if mrow[c]:
                out_r[c] += 1.0
    return True


def _terrain_elev_or_none(elev: dict):
    """Return ``elev`` when it carries enough vertical relief for terrain
    self-shadowing to matter, else ``None`` — flat sites then keep the
    footprint-only behaviour bit-for-bit. Cheap min/max scan via
    ``terrain_shade.has_relief``; degrades to ``None`` if that import fails."""
    try:
        from src import terrain_shade
        return elev if terrain_shade.has_relief(elev) else None
    except Exception:  # noqa: BLE001 — terrain shadow is best-effort
        return None


def shade_grid(casters: list[dict], elev: dict,
               lat: Optional[float] = None,
               lng: Optional[float] = None,
               dates: Optional[list] = None,
               hours: Optional[list] = None,
               terrain: bool = True) -> list[list[float]]:
    """``[[fraction]]`` grid (same shape as ``elev['grid']``): per cell, the
    fraction of sampled daylight moments it is shaded by any caster or (when
    the grid carries relief) by upwind terrain.

    ``dates`` is a list of ``(month, day)`` and ``hours`` a list of local solar
    hours; both default to the season/day-spread sample (equinox + solstices ×
    morning/noon/afternoon) — the season-averaged shade used for placement.
    ``lat``/``lng`` default to the grid-bbox centre. ``terrain`` enables the DEM
    self-shadowing pass (``src/terrain_shade.py``); a no-op on flat grids."""
    grid = elev.get("grid") or []
    rows = elev.get("rows", len(grid))
    cols = elev.get("cols", len(grid[0]) if grid else 0)
    out = [[0.0] * cols for _ in range(rows)]
    if rows == 0 or cols == 0:
        return out
    # Terrain self-shadowing can shade cells with no nearby caster (a valley
    # floor, the lee of a ridge), so only bail when there is NEITHER a caster
    # NOR usable terrain relief. Flat grids → terrain_elev None → the
    # footprint-only result is identical to pre-V1.55.
    terrain_elev = _terrain_elev_or_none(elev) if terrain else None
    if not casters and terrain_elev is None:
        return out

    bbox = elev["bbox"]
    if lat is None:
        lat = (bbox["north"] + bbox["south"]) / 2.0
    if lng is None:
        lng = (bbox["east"] + bbox["west"]) / 2.0

    dates = dates or _SAMPLE_MONTHS_DAYS
    hours = hours or _SAMPLE_HOURS_LOCAL

    from src.solar import sun_position
    samples = 0
    for mo, day in dates:
        for hr in hours:
            # solar.sun_position expects UTC and adds lng/15 back to recover
            # local solar time, so convert the local sample hour to UTC first
            # (utc = local - lng/15). Without this, noon would read as dawn.
            dt = datetime(2025, mo, day) + timedelta(hours=hr - lng / 15.0)
            if _accumulate_moment(out, casters, sun_position(lat, lng, dt),
                                  lat, lng, rows, cols, bbox,
                                  terrain_elev=terrain_elev, month=mo):
                samples += 1

    if samples:
        for r in range(rows):
            for c in range(cols):
                out[r][c] = min(1.0, out[r][c] / samples)
    return out


def shade_grid_at(casters: list[dict], elev: dict, when: datetime,
                  lat: Optional[float] = None,
                  lng: Optional[float] = None,
                  terrain: bool = True) -> list[list[float]]:
    """Shade grid for a single instant ``when`` (a naive *local* solar
    datetime): 1.0 where shaded, 0.0 where lit — except declared-deciduous
    trees in a leaf-off month, whose cells read ``_LEAF_OFF_WEIGHT`` (bare
    branches pass most light, V2.13). Used by the time-of-day overlay slider
    so the user can watch shadows sweep across the day/season. ``terrain``
    unions in the DEM self-shadow for the instant (no-op on flat grids)."""
    grid = elev.get("grid") or []
    rows = elev.get("rows", len(grid))
    cols = elev.get("cols", len(grid[0]) if grid else 0)
    out = [[0.0] * cols for _ in range(rows)]
    if rows == 0 or cols == 0:
        return out
    terrain_elev = _terrain_elev_or_none(elev) if terrain else None
    if not casters and terrain_elev is None:
        return out
    bbox = elev["bbox"]
    if lat is None:
        lat = (bbox["north"] + bbox["south"]) / 2.0
    if lng is None:
        lng = (bbox["east"] + bbox["west"]) / 2.0
    from src.solar import sun_position
    dt_utc = when + timedelta(hours=-lng / 15.0)
    _accumulate_moment(out, casters, sun_position(lat, lng, dt_utc),
                       lat, lng, rows, cols, bbox, terrain_elev=terrain_elev,
                       month=when.month)
    return out


def shade_grid_for_design(project_dict: dict, elev: dict,
                          extra_casters: Optional[list] = None,
                          when: Optional[datetime] = None,
                          terrain: bool = True,
                          plants_year: Optional[int] = None
                          ) -> list[list[float]]:
    """Convenience wrapper: gather casters from the project (existing + placed)
    plus any ``extra_casters`` and compute the shade grid over ``elev``. With
    ``when`` set, returns the single-instant grid; otherwise the season-average.
    ``terrain`` toggles the DEM self-shadowing pass (default on).
    ``plants_year`` sizes the design's plants at that year (V3.81, F293);
    Plan My Yard leaves it out and reads them fully grown."""
    casters = casters_from_project(project_dict, plants_year=plants_year)
    if extra_casters:
        casters = casters + list(extra_casters)
    if when is not None:
        return shade_grid_at(casters, elev, when, terrain=terrain)
    return shade_grid(casters, elev, terrain=terrain)


# Shade colour ramp: translucent indigo that deepens with shade fraction.
# (upper-bound fraction, (r, g, b, a)) — first bucket whose bound exceeds the
# value wins. Fully-lit cells are transparent so only shade shows.
_SHADE_RAMP = [
    (0.15, (0, 0, 0, 0)),         # essentially lit → transparent
    (0.40, (63, 81, 181, 60)),   # light shade
    (0.70, (48, 63, 159, 110)),  # moderate
    (1.01, (26, 35, 126, 160)),  # deep shade
]


def _shade_to_rgba(frac: float) -> tuple[int, int, int, int]:
    for upper, rgba in _SHADE_RAMP:
        if frac < upper:
            return rgba
    return _SHADE_RAMP[-1][1]


def shade_ramp_rgba(shade_grid_vals: list[list[float]]) -> tuple[bytes, int, int]:
    """Convert a shade fraction grid to row-major RGBA bytes (mirrors
    ``terrain.slope_ramp_rgba``), ready for ``terrain.encode_png_rgba`` and the
    map's image overlay."""
    h = len(shade_grid_vals)
    w = len(shade_grid_vals[0]) if h else 0
    out = bytearray(w * h * 4)
    for y, row in enumerate(shade_grid_vals):
        for x, frac in enumerate(row):
            r, g, b, a = _shade_to_rgba(frac)
            i = (y * w + x) * 4
            out[i] = r
            out[i + 1] = g
            out[i + 2] = b
            out[i + 3] = a
    return bytes(out), w, h


def shade_overlay_payload(project_dict: dict, boundary, site_config,
                          when: Optional[datetime] = None,
                          plants_year: Optional[int] = None) -> Optional[dict]:
    """Qt-free orchestration for the shade map overlay (called by the GUI's
    ShadeWorker off-thread). Builds the elevation grid for the site, computes
    the shade grid (single-instant when ``when`` is given, else season-average),
    encodes it to a PNG data URL, and returns ``{"data_url", "bbox"}`` for
    ``map_widget.draw_shade_overlay``. ``None`` when no grid/casters are
    available (caller shows "no shade to display")."""
    try:
        from src import zoning, terrain
        elev = zoning.site_elevation_grid(boundary, site_config)
        if not elev:
            return None
        grid = shade_grid_for_design(project_dict, elev, when=when,
                                     plants_year=plants_year)
        # All-zero (no casters / nothing shaded) → nothing to draw.
        if not any(v > 0 for row in grid for v in row):
            return None
        rgba, w, h = shade_ramp_rgba(grid)
        png = terrain.encode_png_rgba(rgba, w, h)
        import base64
        data_url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
        b = elev["bbox"]
        return {"data_url": data_url,
                "bbox": {"south": b["south"], "north": b["north"],
                         "west": b["west"], "east": b["east"]}}
    except Exception:  # noqa: BLE001 — overlay is best-effort
        return None


def _casters_extent_bbox(casters: list) -> Optional[dict]:
    """South/north/west/east envelope of every caster (footprint vertices or the
    point lat/lng). Anchors the metric origin for the vector path without needing
    a DEM grid."""
    lats: list = []
    lngs: list = []
    for cv in casters:
        ring = cv.get("footprint")
        if ring:
            for p in ring:
                lngs.append(p[0])
                lats.append(p[1])
        else:
            lats.append(cv["lat"])
            lngs.append(cv["lng"])
    if not lats:
        return None
    return {"south": min(lats), "north": max(lats),
            "west": min(lngs), "east": max(lngs)}


def shadow_polygons_payload(project_dict: dict, boundary, site_config,
                            when: Optional[datetime] = None,
                            plants_year: Optional[int] = None
                            ) -> Optional[dict]:
    """Qt-free: build true-shape shadow polygons (lat/lng) for the map's vector
    overlay — crisp, real-shape shadows at any zoom, decoupled from the coarse
    elevation grid (which can drop a small building's short noon shadow).

    With ``when`` set the shadows are for that *exact instant*; with ``when=None``
    (Typical) they are the union of every season/day sample moment — the
    "ever-shaded" envelope. Returns ``{"polygons": [...], "bbox": {...}}`` where
    each polygon is a list of rings (exterior first, then holes) of ``[lat, lng]``
    pairs for ``map_widget.draw_shadow_polygons``. ``None`` when shapely is
    unavailable, no casters cast a shadow, or no site origin is known — the caller
    then falls back to the grid/PNG overlay."""
    if not _HAVE_SHAPELY:
        return None
    try:
        casters = casters_from_project(project_dict, plants_year=plants_year)
        casters = [c for c in casters if c.get("height_m", 0.0) > 0]
        if not casters:
            return None

        bbox = _casters_extent_bbox(casters)
        if bbox is None:
            return None
        origin = shadow_geometry.origin_for_bbox(bbox)

        # Build metric casters once; reuse across every sun moment. Buildings
        # extrude their footprint vertically; trees have a rounded crown that
        # tapers, so they're cast per-moment from their centre + radius via
        # cast_tree_shadow.
        metric_buildings: list = []     # (poly, height_m, from_m)
        metric_trees: list = []         # (center_xy, radius_m, height_m)
        for cv in casters:
            if cv.get("kind") == "tree":
                xy = origin.to_xy(cv["lng"], cv["lat"])
                metric_trees.append(
                    (xy, cv.get("radius_m", 3.0), cv["height_m"]))
                continue
            ring = cv.get("footprint")
            poly = None
            if ring:
                poly = shadow_geometry.footprint_to_metric(ring, origin)
            if poly is None or poly.is_empty:
                # No ring, or a degenerate ring shapely couldn't repair — keep
                # the caster by falling back to its radius circle instead of
                # dropping it, so a building never silently casts nothing.
                poly = shadow_geometry.point_footprint_metric(
                    cv["lng"], cv["lat"], cv.get("radius_m", 0.5), origin)
            if poly is not None and not poly.is_empty:
                metric_buildings.append((poly, cv["height_m"],
                                         cv.get("from_m", 0.0)))
        if not metric_buildings and not metric_trees:
            return None

        from src.solar import sun_position
        clat = (bbox["north"] + bbox["south"]) / 2.0
        clng = (bbox["east"] + bbox["west"]) / 2.0

        moments: list = []
        floor = _MIN_SUN_ALT if when is None else INSTANT_MIN_SUN_ALT
        if when is not None:
            moments.append(when)
        else:
            for mo, day in _SAMPLE_MONTHS_DAYS:
                for hr in _SAMPLE_HOURS_LOCAL:
                    moments.append(datetime(2025, mo, day) + timedelta(hours=hr))

        shadows: list = []
        for local_dt in moments:
            # sun_position expects UTC and re-derives local solar time from lng.
            dt_utc = local_dt + timedelta(hours=-clng / 15.0)
            sun = sun_position(clat, clng, dt_utc)
            if sun.altitude < floor:
                continue
            if metric_buildings:
                g = shadow_geometry.union_shadows(
                    metric_buildings, sun.azimuth, sun.altitude, floor)
                if g is not None and not g.is_empty:
                    shadows.append(g)
            for xy, rad, h in metric_trees:
                tg = shadow_geometry.cast_tree_shadow(
                    xy, rad, h, sun.azimuth, sun.altitude, floor)
                if tg is not None and not tg.is_empty:
                    shadows.append(tg)
        if not shadows:
            return None

        merged = shadow_geometry.union_geometries(shadows)
        polygons = shadow_geometry.latlng_rings(merged, origin)
        if not polygons:
            return None

        # Envelope of the drawn shadows (for fit/debug; vector layer needs no bbox).
        all_lat = [pt[0] for poly in polygons for ring in poly for pt in ring]
        all_lng = [pt[1] for poly in polygons for ring in poly for pt in ring]
        out_bbox = {"south": min(all_lat), "north": max(all_lat),
                    "west": min(all_lng), "east": max(all_lng)}
        out = {"polygons": polygons, "bbox": out_bbox}
        if when is not None:       # the status line says how low it is
            out["altitude"] = round(sun.altitude, 1)
        return out
    except Exception:  # noqa: BLE001 — overlay is best-effort
        _log.exception("the map's shade could not be worked out")
        return None


def classify_zone_tags(project_dict: dict, boundary, site_config,
                       plants_year: Optional[int] = None) -> Optional[list]:
    """The season-average shade of the yard spot by spot, as rows for the
    SQLite cache (``src/db/shade_zones.py``): ``src/sun_spots.py`` says where
    the spots are, heights or none (F443, V5.13). ``None`` when nothing says
    where the yard is. No geometry is returned, only each spot's tag and
    middle: a project's geometry stays out of the shared database."""
    try:
        from src import sun_spots
        return sun_spots.tags(project_dict, boundary, site_config,
                              plants_year=plants_year)
    except Exception:  # noqa: BLE001 — classification is best-effort
        return None


# ── Qt worker thread (optional; mirrors terrain.TerrainWorker) ───────────────
# Defined only when PyQt6 is importable, so the pure compute above stays usable
# (and testable) without Qt. The GUI runs shade_overlay_payload off the UI
# thread because it can trigger a network elevation fetch.
try:
    from PyQt6.QtCore import QObject, pyqtSignal
    _HAVE_QT = True
except ImportError:
    _HAVE_QT = False

if _HAVE_QT:
    class ShadeWorker(QObject):
        """Compute the shade overlay payload off the UI thread.

            worker = ShadeWorker(project_dict, boundary, site_config, when)
            worker.ready.connect(on_ready)
            qt_safety.thread_for(worker, window).start()
        """

        ready = pyqtSignal(object)   # payload dict, or None

        def __init__(self, project_dict, boundary, site_config, when=None,
                     parent=None, plants_year=None):
            super().__init__(parent)
            self._project = project_dict
            self._boundary = boundary
            self._site_config = site_config
            self._when = when
            self._plants_year = plants_year

        def run(self):
            try:
                payload = shade_overlay_payload(
                    self._project, self._boundary, self._site_config, self._when,
                    plants_year=self._plants_year)
            except Exception:  # noqa: BLE001 — never crash the worker thread
                payload = None
            self.ready.emit(payload)

    class ShadowPolygonWorker(QObject):
        """Compute the true-shape vector shadow payload off the UI thread.
        Mirrors ShadeWorker; emits the ``shadow_polygons_payload`` result (or
        None) so the caller can fall back to the grid/PNG overlay."""

        ready = pyqtSignal(object)   # {"polygons", "bbox"} dict, or None

        def __init__(self, project_dict, boundary, site_config, when=None,
                     parent=None, plants_year=None):
            super().__init__(parent)
            self._project = project_dict
            self._boundary = boundary
            self._site_config = site_config
            self._when = when
            self._plants_year = plants_year

        def run(self):
            try:
                payload = shadow_polygons_payload(
                    self._project, self._boundary, self._site_config, self._when,
                    plants_year=self._plants_year)
                if payload is None:          # why, for the status line (V3.97)
                    from src import shade_words
                    payload = {"polygons": [], "words": shade_words.nothing(
                        self._project, self._when,
                        plants_year=self._plants_year)}
            except Exception:  # noqa: BLE001 — never crash the worker thread
                payload = None
            self.ready.emit(payload)

    class ShadeZoneWorker(QObject):
        """Classify planting zones (full sun / partial / full shade) off the UI
        thread. Mirrors ShadeWorker — the elevation fetch can be slow.

            worker = ShadeZoneWorker(project_dict, boundary, site_config)
            worker.ready.connect(on_ready)
            qt_safety.thread_for(worker, window).start()

        ``ready`` carries the list of tag rows (or None) for the caller to
        persist via ``src/db/shade_zones.py``."""

        ready = pyqtSignal(object)   # list[row] dicts, or None

        def __init__(self, project_dict, boundary, site_config, parent=None,
                     plants_year=None):
            super().__init__(parent)
            self._project = project_dict
            self._boundary = boundary
            self._site_config = site_config
            self._plants_year = plants_year

        def run(self):
            try:
                rows = classify_zone_tags(
                    self._project, self._boundary, self._site_config,
                    plants_year=self._plants_year)
            except Exception:  # noqa: BLE001 — never crash the worker thread
                rows = None
            self.ready.emit(rows)
