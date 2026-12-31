"""
zoning.py — Derive wet / dry / shaded micro-zones for a property (V1.48).

The design generator uses these zones to place the right plant in the right
spot: moisture-loving and aquatic plants in the low/wet pockets, drought-
tolerant plants on the dry high slopes, shade-tolerant plants where the terrain
(and cast shade — see ``src/shade.py``) keeps the ground cool.

Everything here is **Qt-free** and **degrades gracefully**: if no elevation
grid can be obtained (offline, no boundary, network down) the public entry
points return ``None`` / empty and the caller falls back to property-wide fit.

Reuses ``src/terrain.py`` for the elevation grid + slope, and the row-major
grid geometry (row 0 = north edge) so cell→(lat,lng) matches the rest of the
app. On the coarse model wetness is a *relative* terrain signal (low ground +
local depressions), not a hydrology model — enough to steer placement, honest
about its limits.

**On the fine heights (V3.86, F295)** — the City of Edmonton's bare ground
(V5.13, F386; its LiDAR contours until then, and where that does not answer),
or NRCan's HRDEM where it is read — Plan My Yard's grid is
:func:`plan_elevation_grid`'s, and a cell is wet where the ground's water
gathers (``src/hydrology.py``: a basin it stands in, or a draw that gathers
the runoff of :data:`WET_UPSLOPE_M2` or more), not because it is in the
yard's lowest quarter: on a lot graded to drain, the low end of an even slope
sheds its water like the rest. Ground the contours read as level within one
interval (``site_heights.level_grid``) has no wet or dry spot by its height.
Until V3.86 the plan asked the coarse model at 10 m even in Edmonton, where a
whole lot is one or two of its cells.

**Round what stands on it (V3.87, F297).** The fine heights are bare earth,
so until V3.87 the water was routed through the house and a roof's cells were
counted as ground draining where they stood. Given the design's features,
:func:`_fine_wet` reads the same ground the downspouts' paths do
(``runoff.ground``): the water goes round buildings, walls and raised beds on
a 0.5 m grid, and each downspout's share of its roof arrives where its water
lands, so the wet ground follows the roofs' water.
"""

from __future__ import annotations

import math
from typing import Optional

from src.plant_conditions import condition_tokens
from src.projection import M_PER_DEG_LAT

# Zone labels (module-level constants so callers compare symbolically).
WET = "wet"
DRY = "dry"
SHADED = "shaded"
NEUTRAL = "neutral"

# Tuning. A cell is DRY when its slope exceeds this and it sits in the upper
# half of the elevation range; WET when it is in the lowest quartile or a local
# depression. These thresholds favour *clear* signals — ambiguous cells stay
# NEUTRAL rather than being mislabelled.
_DRY_SLOPE_PCT = 12.0
_WET_QUANTILE = 0.25
_DEFAULT_RADIUS_M = 30.0          # half-extent of the bbox around a bare pin
_MIN_GRID_RES_M = 10.0            # matches terrain._MIN_RESOLUTION_M intent
#: On the fine heights, a cell through which the runoff of at least this much
#: ground runs is a draw, and wet: **a stated estimate**, about a city lot's
#: area. Measured V3.86 on four Edmonton yards in the plan's own box: the
#: most any cell gathered was 260 and 380 m² on the two with under half a
#: metre of fall, 500 and 1,430 m² on the two with more.
WET_UPSLOPE_M2 = 400.0


def _boundary_bbox(boundary) -> Optional[dict]:
    """North/south/east/west bbox dict (terrain.py convention) from a boundary
    given as ``(lat, lng)`` tuples. ``None`` for a degenerate boundary."""
    if not boundary or len(boundary) < 3:
        return None
    lats = [float(p[0]) for p in boundary]
    lngs = [float(p[1]) for p in boundary]
    return {"north": max(lats), "south": min(lats),
            "east": max(lngs), "west": min(lngs)}


def _pin_bbox(site_config, radius_m: float = _DEFAULT_RADIUS_M
              ) -> Optional[dict]:
    """A square bbox of half-extent ``radius_m`` around the property pin."""
    sc = site_config or {}
    lat, lng = sc.get("latitude"), sc.get("longitude")
    if lat is None or lng is None:
        return None
    lat = float(lat); lng = float(lng)
    cos_lat = math.cos(lat * math.pi / 180) or 1e-9
    dlat = radius_m / M_PER_DEG_LAT
    dlng = radius_m / (M_PER_DEG_LAT * cos_lat)
    return {"north": lat + dlat, "south": lat - dlat,
            "east": lng + dlng, "west": lng - dlng}


def site_elevation_grid(boundary, site_config,
                        resolution_m: float = _MIN_GRID_RES_M) -> Optional[dict]:
    """Fetch (cache-first) an elevation grid covering the boundary, or a default
    radius around the pin. Returns the ``terrain`` grid dict
    ``{grid, cols, rows, bbox}`` or ``None`` on any failure — callers then fall
    back to property-wide placement."""
    bbox = _boundary_bbox(boundary) or _pin_bbox(site_config)
    if bbox is None:
        return None
    try:
        from src import terrain
        if terrain.validate_bbox(bbox, resolution_m):   # returns an error string
            # Too small/dense/large — try a coarser sample once, else give up.
            resolution_m = max(resolution_m, _MIN_GRID_RES_M * 2)
            if terrain.validate_bbox(bbox, resolution_m):
                return None
        return terrain.fetch_openmeteo_grid(bbox, resolution_m)
    except Exception:  # noqa: BLE001 — zoning is best-effort
        return None


def plan_elevation_grid(boundary, site_config) -> Optional[dict]:
    """The grid Plan My Yard's zones are read from (V3.86, F295): the fine
    heights where there are any (``site_heights.fine_grid``, the same source
    and box the downspouts' traces read), marked ``fine``, else
    :func:`site_elevation_grid`'s coarse model as before. ``None`` when
    neither answers. Network-bound: the planner runs off the window's
    thread."""
    try:
        from src import site_heights
        if boundary and len(boundary) >= 3:
            bbox = site_heights.bbox_round(boundary)
        else:
            bbox = _pin_bbox(site_config)
        if bbox is not None:
            elev, source, res = site_heights.fine_grid(bbox, lot=boundary)
            if elev is not None:
                return dict(elev, fine=True, source=source, resolution_m=res)
    except Exception:  # noqa: BLE001 — zoning is best-effort
        pass
    return site_elevation_grid(boundary, site_config)


#: How far past the outline the 3D's ground reaches for what the scene draws
#: round it, metres (V4.26, F341): the trees and buildings Scan this area
#: brings in (30 m past the outline unless asked for more), and the ravine
#: forest round the example park (60 m). Anything farther out stands on the
#: ground as it goes on from the nearest edge (``heightPast``, 02-plants.js).
SCENE_REACH_M = 60.0


def scene_points(project: Optional[dict]) -> list:
    """``(lat, lng)`` of everything in a design: each point, and the corners
    of each line and outline. What the 3D preview stands on its ground."""
    out = []
    for f in (project or {}).get("features") or []:
        geom = f.get("geometry") or {}
        kind, coords = geom.get("type"), geom.get("coordinates")
        if not coords:
            continue
        pts = ([coords] if kind == "Point" else coords if kind == "LineString"
               else coords[0] if kind == "Polygon" else [])
        for p in pts:
            try:
                out.append((float(p[1]), float(p[0])))    # GeoJSON is lng, lat
            except (TypeError, ValueError, IndexError):
                continue
    return out


def scene_box(boundary, site_config, around=()) -> Optional[dict]:
    """The box the 3D preview's ground is read over (V4.26, F341): the
    outline, or the pin's box with none, and the points of ``around`` up to
    :data:`SCENE_REACH_M` past it, ``site_heights.MARGIN_M`` wider each way
    (a crown's spread and the stage's edge). ``None`` with neither."""
    from src import site_heights
    core = _boundary_bbox(boundary) or _pin_bbox(site_config)
    if core is None:
        return None
    mid = math.radians(0.5 * (core["north"] + core["south"]))
    dlat = SCENE_REACH_M / M_PER_DEG_LAT
    dlng = SCENE_REACH_M / (M_PER_DEG_LAT * (math.cos(mid) or 1e-9))
    pts = [(core["south"], core["west"]), (core["north"], core["east"])]
    pts += [(lat, lng) for lat, lng in around or ()
            if core["south"] - dlat <= lat <= core["north"] + dlat
            and core["west"] - dlng <= lng <= core["east"] + dlng]
    return site_heights.bbox_round(pts)


def box_covers(outer: Optional[dict], inner: dict) -> bool:
    """Whether box ``outer`` holds all of box ``inner``; never when there is
    no ``outer``."""
    return bool(outer) and (outer["south"] <= inner["south"]
                            and inner["north"] <= outer["north"]
                            and outer["west"] <= inner["west"]
                            and inner["east"] <= outer["east"])


def ground_wanted(held_box: Optional[dict], boundary, site_config,
                  around=()) -> Optional[tuple]:
    """What the 3D window is to do about its ground (V4.26, F341): ``None``
    when the ground it holds, read over ``held_box``, reaches all of the
    design; else ``(box, keep)``, the box to read now and whether the ground
    held may stand in until it comes (it is the same place's: the two boxes
    meet). Until V4.26 the window kept the first ground it read for the whole
    session, and every design opened after it stood on that one's."""
    box = scene_box(boundary, site_config, around)
    if box is None or box_covers(held_box, box):
        return None
    keep = bool(held_box) and not (
        held_box["north"] < box["south"] or box["north"] < held_box["south"]
        or held_box["east"] < box["west"] or box["east"] < held_box["west"])
    return box, keep


def scene_elevation_grid(boundary, site_config, around=()) -> Optional[dict]:
    """The ground the 3D preview stands a design on (V4.26, F341): the fine
    heights (``site_heights.fine_grid``) over :func:`scene_box`, which reaches
    the trees and buildings round the outline, marked ``fine``; else
    :func:`plan_elevation_grid`'s answer, the fine heights round the outline
    alone and then the coarse model. Until V4.26 the 3D read only the coarse
    model, over the outline's own box: the example park, on the lip of a
    ravine, stood on a tilted plane, and the forest down the bank on a flat
    shelf at the lot's height. Network-bound: the window's terrain worker
    reads it."""
    try:
        from src import site_heights
        box = scene_box(boundary, site_config, around)
        if box is not None:
            elev, source, res = site_heights.fine_grid(box, lot=boundary)
            if elev is not None:
                return dict(elev, fine=True, source=source, resolution_m=res)
    except Exception:  # noqa: BLE001 — the ground is best-effort
        pass
    return plan_elevation_grid(boundary, site_config)


def _fine_wet(elev: dict, features=None, boundary=None) -> set:
    """The cells where the ground's water gathers, on a fine grid: a basin
    deeper than ``hydrology.PONDING_MIN_DEPTH_M``, or a draw that gathers
    :data:`WET_UPSLOPE_M2` of runoff. None on a level grid. With the
    design's ``features`` (V3.87), round what stands on the ground and with
    the roofs' water at the downspouts (``runoff.ground``); ``boundary`` is
    the lot's ``[(lat, lng)]``."""
    grid = elev.get("grid") or []
    flat = [v for row in grid for v in row]
    if elev.get("flat") or not flat:
        return set()
    from src import hydrology
    if max(flat) - min(flat) < hydrology.PONDING_MIN_DEPTH_M:
        return set()
    from src import runoff
    if features and runoff.stands_on(features):
        on = runoff.ground(features, boundary, elev)
        from src import runoff_ground
        return _onto(elev, on.elev,
                     runoff_ground.wet_cells(on, WET_UPSLOPE_M2), on.walls)
    flow = hydrology.flow_accumulation(elev)
    rows, cols = elev["rows"], elev["cols"]
    return {(r, c) for r in range(rows) for c in range(cols)
            if flow["ponding"][r][c] or flow["accum"][r][c] >= WET_UPSLOPE_M2}


def _onto(elev: dict, fine: dict, cells: set, walls=()) -> set:
    """``cells`` of ``fine`` (the same box at a finer step) as the cells of
    ``elev`` they fall in, leaving out a cell whose middle something stands
    on (``walls``, cells of ``fine``)."""
    if fine is elev or (fine["rows"], fine["cols"]) == (elev["rows"],
                                                        elev["cols"]):
        return set(cells) - set(walls)
    kr = (elev["rows"] - 1) / max(1, fine["rows"] - 1)
    kc = (elev["cols"] - 1) / max(1, fine["cols"] - 1)
    out = {(int(round(r * kr)), int(round(c * kc))) for r, c in cells}
    return {(r, c) for r, c in out
            if (int(round(r / kr)) if kr else 0,
                int(round(c / kc)) if kc else 0) not in walls}


def cell_latlng(elev: dict, r: int, c: int) -> tuple[float, float]:
    """(lat, lng) of grid cell (r, c). Row 0 = north edge — same geometry as
    ``terrain._grid_points``."""
    bbox = elev["bbox"]
    rows = elev.get("rows", len(elev["grid"]))
    cols = elev.get("cols", len(elev["grid"][0]) if elev["grid"] else 0)
    t = r / max(1, rows - 1)
    u = c / max(1, cols - 1)
    lat = bbox["north"] - t * (bbox["north"] - bbox["south"])
    lng = bbox["west"] + u * (bbox["east"] - bbox["west"])
    return (lat, lng)


def _is_depression(grid, r, c, rows, cols) -> bool:
    """True when a cell is lower than every existing neighbour (a local sink)."""
    here = grid[r][c]
    lower_than_all = True
    saw_neighbour = False
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            rr, cc = r + dr, c + dc
            if 0 <= rr < rows and 0 <= cc < cols:
                saw_neighbour = True
                if grid[rr][cc] <= here:
                    lower_than_all = False
    return saw_neighbour and lower_than_all


def classify_zones(elev: Optional[dict],
                   shade_grid: Optional[list] = None,
                   wet: Optional[set] = None) -> dict:
    """Classify each grid cell into WET / DRY / SHADED / NEUTRAL.

    Returns ``{(r, c): zone}``. ``shade_grid`` (optional, from
    ``src.shade.shade_grid``) is a parallel ``[[fraction]]``; cells shaded a
    meaningful fraction of the day become SHADED (this takes priority since a
    cool shaded hollow should grow shade plants, not be called merely "wet"),
    except where the fine heights say water gathers: there WET wins (F296,
    V4.38), because the shade by a house and its roofs' water fall together.
    Empty dict when there is no grid. ``wet``: the fine grid's wet cells
    when the caller has them (:func:`_fine_wet` with the design's features,
    V3.87)."""
    if not elev or not elev.get("grid"):
        return {}
    grid = elev["grid"]
    rows = elev.get("rows", len(grid))
    cols = elev.get("cols", len(grid[0]) if grid else 0)

    flat = [v for row in grid for v in row]
    if not flat:
        return {}
    lo, hi = min(flat), max(flat)
    span = (hi - lo) or 1e-9
    srt = sorted(flat)
    wet_cut = srt[max(0, int(_WET_QUANTILE * (len(srt) - 1)))]

    try:
        from src import terrain
        slope = terrain.compute_slope_grid(elev)
    except Exception:  # noqa: BLE001
        slope = [[0.0] * cols for _ in range(rows)]

    shade_thresh = 0.4
    # The fine heights say where water gathers (V3.86); the coarse model only
    # which ground is lower.
    fine_wet = ((wet if wet is not None else _fine_wet(elev))
                if elev.get("fine") else None)
    zones: dict = {}
    for r in range(rows):
        for c in range(cols):
            # On the fine heights, water where it gathers outranks shade
            # (F296, V4.38): once the house casts, the cells by its north
            # wall are both, and the roofs' water gathers there. Shade first
            # called 37 of the review lot's 68 wet cells shaded, and the plan's
            # note stopped counting them. The coarse model's "wet" is only the
            # low quarter of its grid, which shade may still overrule.
            if fine_wet is not None and (r, c) in fine_wet:
                zones[(r, c)] = WET
                continue
            if (shade_grid is not None and r < len(shade_grid)
                    and c < len(shade_grid[r])
                    and shade_grid[r][c] >= shade_thresh):
                zones[(r, c)] = SHADED
                continue
            elev_frac = (grid[r][c] - lo) / span
            if fine_wet is not None:
                wet = (r, c) in fine_wet
            else:
                wet = (grid[r][c] <= wet_cut
                       or _is_depression(grid, r, c, rows, cols))
            if wet:
                zones[(r, c)] = WET
            elif slope[r][c] >= _DRY_SLOPE_PCT and elev_frac >= 0.5:
                zones[(r, c)] = DRY
            else:
                zones[(r, c)] = NEUTRAL
    return zones


def zone_positions(elev: Optional[dict], zones: dict, boundary=None
                   ) -> dict:
    """Group in-boundary cell centres by zone:
    ``{zone: [(lat, lng), ...]}``. When a boundary is supplied, only cells that
    fall inside it are kept (so zoned placement is also clipped)."""
    out: dict = {WET: [], DRY: [], SHADED: [], NEUTRAL: []}
    if not elev or not zones:
        return out
    poly = None
    if boundary and len(boundary) >= 3:
        ring = [[float(p[1]), float(p[0])] for p in boundary]  # (lat,lng)→[lng,lat]
        if ring[0] != ring[-1]:
            ring.append(ring[0])
        poly = [ring]
    from src.geometry import point_in_polygon
    for (r, c), z in zones.items():
        lat, lng = cell_latlng(elev, r, c)
        if poly is not None and not point_in_polygon(lat, lng, poly):
            continue
        out.setdefault(z, []).append((lat, lng))
    return out


def preferred_zone_for_plant(plant: dict) -> str:
    """Map a plant row to the zone it most wants, using existing columns only:
    aquatic / riparian / high-water → WET; full-shade or partial-shade →
    SHADED; low-water → DRY; otherwise NEUTRAL. (WET and SHADED both apply to
    e.g. a shade-loving bog plant — WET wins, since moisture is the harder
    constraint.)"""
    ptype = (plant.get("plant_type") or "").lower()
    eco = (plant.get("ab_ecoregion") or "").lower()
    # water_needs / sun_requirement may list several tolerances (V1.84); treat
    # each as a set and match on membership.
    water = set(condition_tokens(plant.get("water_needs")))
    sun = set(condition_tokens(plant.get("sun_requirement")))
    if (ptype == "aquatic" or "high" in water
            or "wet_meadow" in eco or "riparian" in eco):
        return WET
    if sun & {"full_shade", "partial_shade"}:
        return SHADED
    if "low" in water:
        return DRY
    return NEUTRAL


#: Habits that stand in water (V2.90's `growth_form` vocabulary).
WATER_HABITS = frozenset({"emergent", "floating", "submerged"})


def needs_standing_water(plant: dict) -> bool:
    """True for a plant that grows only in standing water or saturated ground:
    one filed ``aquatic``, one whose habit stands in water, or one whose only
    recorded moisture is ``high``. That is 23 species (V2.91), the pond's own.

    Narrower than ``preferred_zone_for_plant``'s WET on purpose: a willow wants
    the wet end of a yard and grows in the rest of it, a buckbean does not
    (F183). The catalogue records no wetland indicator, so this reads what it
    does record."""
    ptype = (plant.get("plant_type") or "").lower()
    form = (plant.get("growth_form") or "").lower()
    water = set(condition_tokens(plant.get("water_needs")))
    return ptype == "aquatic" or form in WATER_HABITS or water == {"high"}

