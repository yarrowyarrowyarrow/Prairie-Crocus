"""
wind_shadow.py — which ground is out of the wind, and behind what (V1.68).

Design principles P5 (make invisible ecology visible) and P9 (ranges, never
false precision) — see docs/DESIGN_PHILOSOPHY.md.

The leeward "wind shadow" of what stands in a yard, as merged, banded polygons
for the live map overlay, for Snow catch (``src/snow_microsite.py``) and for how
much each plant sways in 3D (``src/wind_scene.py``). Pure + Qt-free; reuses the
metric projection and lat/lng projection-back helpers from
``src/shadow_geometry.py`` and shapely for the union, so it's unit-testable
headlessly.

**What stands is the house too (V5.13, F438).** Until then only the design's own
trees and shrubs gave shelter, so on a city lot, where the house, the garage,
the fences and the neighbours do most of it, the overlay left the calmest corner
of the yard blank and drew the lee of a new saskatoon. The rest is read from the
list the sun's shade is cast from (``shade.casters_from_project``): buildings,
trees already there, walls and board fences, hedges, and objects wide enough to
matter (:data:`OBJECT_FROM_M`). A chain-link or a rail fence lets the wind
through and is in neither.

Model (schematic but honest about shelterbelt physics):
  * Shelter projects **downwind** — toward ``wind_from_deg + 180``.
  * Reach goes with **height** and **porosity**: a ~50%-porous barrier shelters
    farthest (~15× height); a solid barrier (turbulent) or a very open one both
    reach less (~8× H).
  * And with **width** (V5.13): the wind comes in round both ends, so nothing
    shelters farther than :data:`ENDS` times as wide as it stands across the
    wind. That is the rule that a belt needs ten heights of length for its full
    reach (University of Nebraska Extension, EC1763, *How Windbreaks Work*).
    Without it one saskatoon kept the wind off for 60 m and a bungalow for 48;
    with it the calmest band behind that bungalow is about the 8 m the published
    length of a building's wake gives it (Wilson 1979: ``B^0.67 · L^0.33``, the
    smaller and the larger of its height and its width).
  * What stands side by side across the wind, nearly touching, is **one belt**:
    ten shrubs in a row reach as a hedge does, and one of them does not.
  * Three distance **bands** (strong / moderate / weak) encode the calm→exposed
    gradient as discrete polygons (reliable on Leaflet; true gradients aren't).

The map has a quick copy of :func:`bands_of` for while the dial is turned or a
plant is dragged (``_windWedges``, ``html/map/06-overlays.js``), held to this
one by ``tests/test_wind_shadow.py``.

Public API: :func:`porosity_for`, :func:`reach_h_factor`, :func:`belts`,
:func:`bands_of`, :func:`merged_shelter`, :func:`casters_from_project`.
"""

from __future__ import annotations

import math
from typing import Optional

from src.shadow_geometry import _HAVE_SHAPELY, _MetricOrigin, latlng_rings

if _HAVE_SHAPELY:
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

# Distance bands as fractions of total reach, outer→inner (draw order: weak
# first, strong on top). Strengths drive the overlay opacity.
_BANDS = [(0.70, 1.00, "weak"), (0.40, 0.70, "moderate"), (0.0, 0.40, "strong")]
_MAX_REACH_M = 250.0          # clamp so a tall caster can't blanket the map
_PEAK_POROSITY = 0.5
#: How many of its own widths behind it a thing shelters at the most: fifteen
#: heights of reach ask for ten of length.
ENDS = 1.5
#: How far in from each end the wind has come round, for each metre downwind: a
#: thing that shelters as far as its width lets it keeps two fifths of it there.
ROUND = 0.2
#: Side by side: no more than this between two of them, and no farther apart
#: along the wind than across it, or than this.
GAP_M, LEVEL_M = 1.0, 3.0
#: Nothing shorter keeps the wind off, and an object must be this wide as well:
#: a bird bath's or a rain barrel's lee is no wider than it is.
FROM_M = 1.0
OBJECT_FROM_M = 1.5
#: How open a wall, a fence or a building is, and a tree or a hedge by its
#: leaves.
SOLID, LEAFY, NEEDLED = 0.0, 0.5, 0.3
_SIDES = 12                   # of the ring a crown is
_NIB_M = 0.6                  # what a band is drawn with (merged_shelter)


def reach_h_factor(porosity: float) -> float:
    """Shelter reach in multiples of height for a given porosity (0..1).
    Peaks at ~15×H near 50% porosity; ~8×H for solid (0) or very open (1)."""
    p = max(0.0, min(1.0, porosity))
    return 15.0 - 14.0 * abs(p - _PEAK_POROSITY)


def porosity_for(plant: dict) -> float:
    """Best porosity estimate for a plant: an explicit trait if present, else a
    per-type default (denser conifers/evergreens shelter less far)."""
    plant = plant or {}
    for key in ("wind_porosity", "porosity"):
        v = plant.get(key)
        if isinstance(v, (int, float)) and 0.0 < float(v) <= 1.0:
            return float(v)
    notes = (plant.get("notes") or "").lower()
    leaves = (plant.get("deciduous_evergreen") or "").strip().lower()
    if plant.get("evergreen") or leaves == "evergreen" or "conifer" in notes \
            or "spruce" in notes or "pine" in notes:
        return NEEDLED
    return LEAFY          # deciduous tree/shrub ≈ optimal


def _axes(wind_from_deg: float) -> tuple:
    """``(ux, uy, px, py)``: one metre downwind and one across it, east and
    north."""
    t = math.radians((wind_from_deg + 180.0) % 360.0)
    return math.sin(t), math.cos(t), math.cos(t), -math.sin(t)


def _outline(c: dict) -> list:
    """What a caster stands on, in metres east and north of its own middle:
    its ring, or a crown's circle."""
    ring = c.get("ring") or []
    if len(ring) >= 3:
        o = _MetricOrigin(c["lat"], c["lng"])
        return [o.to_xy(lng, lat) for lat, lng in ring]
    r = max(0.3, float(c["half_width_m"]))
    turn = 2.0 * math.pi / _SIDES
    return [(r * math.sin(i * turn), r * math.cos(i * turn))
            for i in range(_SIDES)]


def belts(casters: list, wind_from_deg: float) -> list:
    """How wide what each caster is part of stands across the wind: ``(from,
    to)`` in metres either side of its own middle, itself and whatever is
    beside it in one unbroken row."""
    if not casters:
        return []
    ux, uy, px, py = _axes(wind_from_deg)
    o = _MetricOrigin(casters[0]["lat"], casters[0]["lng"])
    row = []
    for i, c in enumerate(casters):
        x, y = o.to_xy(c["lng"], c["lat"])
        side = [a * px + b * py for a, b in _outline(c)]
        at = x * px + y * py
        row.append((at, x * ux + y * uy, at + min(side), at + max(side), i))
    row.sort()
    widest = max(hi - lo for _at, _al, lo, hi, _i in row)
    out: list = [None] * len(row)
    for k, (at, along, lo, hi, i) in enumerate(row):
        for step in (1, -1):
            j = k + step
            while 0 <= j < len(row):
                b_at, b_along, b_lo, b_hi, _ = row[j]
                away = abs(b_at - at)
                gap = b_lo - hi if step > 0 else lo - b_hi
                if gap <= GAP_M:
                    if abs(b_along - along) <= max(LEVEL_M, away):
                        lo, hi = min(lo, b_lo), max(hi, b_hi)
                elif gap > GAP_M + widest:
                    break
                j += step
        out[i] = (lo - at, hi - at)
    return out


def reach_of(c: dict, belt: tuple) -> float:
    """How far behind it a caster shelters, in metres."""
    return min(_MAX_REACH_M, ENDS * (belt[1] - belt[0]),
               reach_h_factor(c["porosity"]) * float(c["height_m"]))


def _lee_edge(c: dict, axes: tuple) -> list:
    """The side of a caster away from the wind, from one end to the other:
    ``[(across, downwind), …]`` about its own middle."""
    ux, uy, px, py = axes
    tops: list = []                       # the farthest downwind at each place
    for s, a in sorted((x * px + y * py, x * ux + y * uy)
                       for x, y in _outline(c)):
        if tops and s - tops[-1][0] < 1e-6:
            tops[-1] = (tops[-1][0], max(a, tops[-1][1]))
        else:
            tops.append((s, a))
    edge: list = []
    for s, a in tops:
        while len(edge) > 1 and (
                (edge[-1][0] - edge[-2][0]) * (a - edge[-2][1])
                >= (edge[-1][1] - edge[-2][1]) * (s - edge[-2][0])):
            edge.pop()
        edge.append((s, a))
    return edge


def _between(edge: list, lo: float, hi: float) -> list:
    """The part of a lee edge from ``lo`` to ``hi`` across."""
    def at(s):
        for (s0, a0), (s1, a1) in zip(edge, edge[1:]):
            if s <= s1:
                return a0 + (a1 - a0) * max(0.0, s - s0) / (s1 - s0)
        return edge[-1][1]
    return ([(lo, at(lo))] + [p for p in edge if lo < p[0] < hi]
            + [(hi, at(hi))])


def bands_of(c: dict, wind_from_deg: float, belt: tuple) -> list:
    """One caster's shelter, ``[(strength, polygon), …]`` weak first, in metres
    east and north of its own middle: from the side of it away from the wind to
    as far as a band goes, less what the wind takes back coming round the ends
    of its belt (:data:`ROUND`)."""
    axes = _axes(wind_from_deg)
    ux, uy, px, py = axes
    edge, reach = _lee_edge(c, axes), reach_of(c, belt)
    lo, hi = edge[0][0], edge[-1][0]
    shut = min(hi - belt[0], belt[1] - lo) / ROUND - 1e-6
    out = []
    for f0, f1, strength in _BANDS:
        r0, r1 = f0 * reach, min(f1 * reach, shut)
        if r1 - r0 < 0.1 or hi - lo < 1e-6:
            continue
        pts = []
        for r, way in ((r0, 1), (r1, -1)):
            part = _between(edge, max(lo, belt[0] + ROUND * r),
                            min(hi, belt[1] - ROUND * r))
            pts += [(s, a + r) for s, a in part][::way]
        # (buffer: a side that comes in can cross the round edge of a crown.)
        out.append((strength, Polygon([(a * ux + s * px, a * uy + s * py)
                                       for s, a in pts]).buffer(0)))
    return out


def merged_shelter(casters: list, wind_from_deg: float,
                   origin: Optional["_MetricOrigin"] = None) -> dict:
    """Porosity-aware shelter, **merged** per strength band.

    ``casters`` are dicts ``{lat, lng, height_m, half_width_m, porosity}``, with
    ``ring`` (``[[lat, lng], …]``) where the thing has an outline.
    Returns ``{"bands": [{"strength", "rings": [[[[lat,lng]…]…]…]}, …],
    "wind_from_deg": ..}`` — bands ordered weak→strong, each the ground where
    that is the calmest anything makes it, less what the buildings stand on, as
    nested lat/lng rings for ``L.polygon`` (a list of polygons, each its outline
    and then its holes). Empty when shapely is absent or there are no
    casters."""
    if not _HAVE_SHAPELY or not casters:
        return {"bands": [], "wind_from_deg": wind_from_deg}
    if origin is None:
        alat = sum(c["lat"] for c in casters) / len(casters)
        alng = sum(c["lng"] for c in casters) / len(casters)
        origin = _MetricOrigin(alat, alng)
    from shapely.affinity import translate
    by_band: dict[str, list] = {}
    taken = []                               # the buildings, then calmer bands
    for c, belt in zip(casters, belts(casters, wind_from_deg)):
        x, y = origin.to_xy(c["lng"], c["lat"])
        if c.get("building"):
            taken.append(translate(Polygon(_outline(c)).buffer(0), x, y))
        for strength, poly in bands_of(c, wind_from_deg, belt):
            by_band.setdefault(strength, []).append(translate(poly, x, y))
    bands = []
    for _f0, _f1, strength in reversed(_BANDS):          # the calmest first
        polys = by_band.get(strength)
        if not polys:
            continue
        # Drawn with a broad nib: what nearly touches is one, and a sliver a
        # foot wide is nothing anybody could stand in.
        u = unary_union(polys).buffer(_NIB_M).buffer(-1.5 * _NIB_M).buffer(
            0.5 * _NIB_M)
        if taken:
            u = u.difference(unary_union(taken))
        taken.append(u)
        rings = latlng_rings(u, origin)
        if rings:
            bands.append({"strength": strength, "rings": rings})
    bands.reverse()
    return {"bands": bands, "wind_from_deg": float(wind_from_deg)}


def _standing(project: dict, year: int = 0) -> list:
    """What stands in the yard and beside it, whatever is planted, from the
    sun's own list of it: a fruit tree of the yard's own as big as it is in
    ``year`` (0: grown)."""
    from src.shade import casters_from_project as standing
    there = [f for f in project.get("features") or []
             if (f.get("properties") or {}).get("element_type") != "plant"]
    out = []
    for c in standing(dict(project, features=there), plants_year=year):
        ring = [[p[1], p[0]] for p in c.get("footprint") or []]
        wide = 2.0 * c["radius_m"]
        if len(ring) >= 3:
            o = _MetricOrigin(c["lat"], c["lng"])
            xy = [o.to_xy(lng, lat) for lat, lng in ring]
            wide = max(max(v) - min(v) for v in zip(*xy))
        if c["height_m"] < FROM_M or (wide < OBJECT_FROM_M and "what" not in c):
            continue                         # ("what": a piece of a line)
        if c.get("takes"):
            continue                         # a pergola's roof: the wind goes under it
        leafy = c["kind"] in ("tree", "hedge")
        caster = {"id": None, "lat": c["lat"], "lng": c["lng"],
                  "height_m": c["height_m"], "half_width_m": wide / 2.0,
                  "porosity": SOLID if not leafy else
                  NEEDLED if c.get("foliage") == "evergreen" else LEAFY}
        if len(ring) >= 3:
            caster["ring"] = ring
        if c["kind"] == "building" and "what" not in c:
            caster["building"] = True
        out.append(caster)
    return out


def casters_from_project(project: dict, year: int = 0,
                         get_plant=None) -> list:
    """Everything in a project that keeps the wind off: what stands there
    already (:func:`_standing`), then its placed trees and shrubs, with heights
    scaled to the growth-timeline ``year`` (reuses ``scene3d``). Short plants
    (<1 m) are skipped — they don't shelter. ``get_plant`` injectable."""
    from src.project_store import plant_record_from_feature
    from src.reference_ecosystem import stood
    from src.scene3d import first_summer, plant_3d_state
    if get_plant is None:
        from src.db.plants import get_plant as _gp
        get_plant = _gp
    cache: dict = {}
    casters: list = _standing(project, year)
    before = stood(project)
    for f in project.get("features", []):
        rec = plant_record_from_feature(f)
        if rec is None:
            continue
        pid = rec["plant_id"]
        plant = cache.get(pid)
        if plant is None:
            plant = get_plant(pid) or {}
            cache[pid] = plant
        if (plant.get("plant_type") or "") not in ("tree", "shrub"):
            continue
        st = plant_3d_state(plant, rec["lat"], rec["lng"], year,
                            planted_year=first_summer(rec), stood=before)
        h = float(st.get("height_m") or 0.0)
        if h < FROM_M:
            continue
        casters.append({
            "id": pid,
            "lat": rec["lat"], "lng": rec["lng"],
            "height_m": h,
            "half_width_m": max(0.3, float(st.get("canopy_m") or 1.0) / 2.0),
            "porosity": porosity_for(plant),
        })
    return casters
