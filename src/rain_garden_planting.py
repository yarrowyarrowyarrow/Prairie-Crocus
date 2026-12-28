"""
rain_garden_planting.py — what Plan My Yard plants in a rain garden, and where
(V3.83, F281).

Design principle P1 — see docs/DESIGN_PHILOSOPHY.md.

The tester (V3.69): "Wanted the water locations to be considered in the design".
Until V3.83 a rain garden was ground the plan kept out of, so it planted around
one and never in it, which is the opposite of what one is for: a rain garden
holds a roof's water for a day after a storm and is dry for weeks after it, and
it works because its plants' roots open the soil to drink it.

Neither of the plan's usual pools suits that ground. ``zoning.needs_standing_
water`` is the 23 plants of a pond's water, which die in a rain garden's dry
weeks; most of the catalogue is a dry-ground plant, which drowns in its floor.
So a rain garden is planted by a rule of its own, read off what the catalogue
records about water (``water_needs``):

* **its floor**, the inside, with plants recorded for wet ground (``high`` among
  their water needs) that do not need standing water;
* **its rim**, a band round the edge a quarter of its width (0.3 to 1 m), with
  plants recorded for both dry and moist ground (``low`` and ``medium``), which
  take its dry weeks and the wet soil after a storm.

Never a tree, a vine or a water plant; never one rarely sold (the catalogue's
``rare``: its bog plants and orchids, which a rain garden is not) or a known
aggressive spreader beside a house; nothing wider than half the garden. Each
zone's kinds take a sector of it by angle, so they read as drifts round the dip
(P1), each at a spacing from its own grown width that covers the share of the
ground the plan was asked for. A plant already in the garden keeps its place.

The main pass and its follow-ups keep out of a rain garden (``exclusion``), so
only this rule plants one, and the shade fit and the rust rule that come after
are refused a dry-ground plant here (:func:`refuser`).

Qt-free and network-free; needs shapely, as the Overview does.
"""

from __future__ import annotations

import math
from typing import Callable, Iterable, Optional

from src import plan_budget, why_here, yard_kinds
from src.projection import M_PER_DEG_LAT

FLOOR, RIM = "floor", "rim"

#: The rim's width, as a share of the garden's width, from 0.3 to 1 m. A
#: rain garden's sides are its driest ground; a stated estimate.
RIM_SHARE = 0.2
RIM_MIN_M, RIM_MAX_M = 0.3, 1.0
#: A floor smaller than this share of the garden leaves no room for a rim.
MIN_FLOOR_SHARE = 0.2
#: At most this share of a zone's kinds are of one type (all sedges reads as
#: a ditch, P13).
MAX_TYPE_SHARE = 0.5
#: About one kind per this many m² of garden, from 2 to 7.
M2_PER_KIND = 2.0
MIN_KINDS, MAX_KINDS = 2, 7
#: Nothing wider than this share of the garden's width.
MAX_WIDTH_SHARE = 0.5
#: Never closer than this to the garden's edge, metres.
EDGE_M = 0.1
MIN_STEP_M = 0.3
#: The fine grid spots are taken from, metres.
_GRID_M = 0.1
#: Kinds this wide or wider are chosen first: the same cover in fewer plants
#: (``plan_cover.MIN_SPREAD_M``'s reasoning).
WIDE_M = 0.4
#: Types never chosen for a rain garden.
NOT_TYPES = ("tree", "vine", "aquatic")
#: Types tried after the others: a shrub only where nothing smaller suits.
LAST_TYPES = ("shrub",)

FLOOR_WHY = ("In the rain garden's floor: it takes a soaking after a storm "
             "and dry weeks after it")
RIM_WHY = ("On the rain garden's rim: it takes dry spells, and wet soil after "
           "a storm")


def _water(row: dict) -> set:
    from src.zoning import condition_tokens
    return set(condition_tokens((row or {}).get("water_needs")))


def zone_of(row: dict) -> Optional[str]:
    """Where in a rain garden ``row`` may go: :data:`FLOOR`, :data:`RIM` or
    ``None`` (not in a rain garden at all)."""
    from src.zoning import needs_standing_water
    row = row or {}
    if (row.get("plant_type") or "").lower() in NOT_TYPES:
        return None
    if needs_standing_water(row):
        return None
    water = _water(row)
    if "high" in water:
        return FLOOR
    if {"low", "medium"} <= water:
        return RIM
    return None


def suits(row: dict) -> bool:
    """Whether ``row`` is chosen for a rain garden automatically: it has a
    zone, it is sold, and it does not spread by running roots."""
    row = row or {}
    return (zone_of(row) is not None
            and (row.get("availability_class") or "") != "rare"
            and (row.get("spread_habit") or "") != "aggressive_rhizomatous")


def _width(row: dict) -> float:
    from src.yard_overview import canopy_m
    return max(0.15, float(canopy_m(row) or 0.3))


def step_for(row: dict, target: float) -> float:
    """How far apart a kind is planted for its grown discs to cover about
    ``target`` of the ground on a triangular lattice."""
    t = min(0.95, max(0.15, float(target or 0.6)))
    return max(MIN_STEP_M,
               _width(row) * math.sqrt(math.pi / (2.0 * math.sqrt(3.0) * t)))


def choose(pool: Iterable[dict], area_m2: float, width_m: float,
           has_rim: bool = True) -> dict:
    """``{FLOOR: rows, RIM: rows}``: the kinds for a garden of ``area_m2`` and
    ``width_m`` across, from ``pool`` in its order (the plan's ranking), a
    shrub only after the rest."""
    n = max(MIN_KINDS, min(MAX_KINDS, int(round(area_m2 / M2_PER_KIND))))
    n_rim = (max(1, int(round(n * 0.4))) if has_rim else 0)
    n_floor = max(1, n - n_rim)
    widest = max(0.3, width_m * MAX_WIDTH_SHARE)
    rows = [r for r in pool or [] if suits(r) and _width(r) <= widest]

    def order(r):
        return ((r.get("plant_type") or "") in LAST_TYPES, _width(r) < WIDE_M)
    rows = sorted(rows, key=order)              # stable: the pool's rank kept
    out = {FLOOR: [], RIM: []}
    seen = set()
    for strict in (True, False):
        for r in rows:
            z = zone_of(r)
            want = n_floor if z == FLOOR else n_rim
            if r.get("id") in seen or len(out[z]) >= want:
                continue
            same = sum(1 for o in out[z]
                       if o.get("plant_type") == r.get("plant_type"))
            if strict and same + 1 > max(1, int(want * MAX_TYPE_SHARE)):
                continue
            seen.add(r.get("id"))
            out[z].append(r)
    if not out[RIM] and has_rim:
        out[RIM] = [r for r in out[FLOOR][n_floor:]]
    return out


# ── geometry, in local metres ──────────────────────────────────────────────

_M_PER_DEG = M_PER_DEG_LAT


class _Frame:
    def __init__(self, ring):
        self.lat0 = sum(p[1] for p in ring[:-1]) / max(1, len(ring) - 1)
        self.lng0 = sum(p[0] for p in ring[:-1]) / max(1, len(ring) - 1)
        self.kx = _M_PER_DEG * (math.cos(math.radians(self.lat0)) or 1e-9)

    def xy(self, lat, lng):
        return ((lng - self.lng0) * self.kx, (lat - self.lat0) * _M_PER_DEG)

    def latlng(self, x, y):
        return (self.lat0 + y / _M_PER_DEG, self.lng0 + x / self.kx)


def zones(ring: list):
    """``(frame, whole, floor, rim, width_m)`` for a garden's ``[lng, lat]``
    ring, as shapely shapes in local metres; ``floor`` is the whole garden
    when it is too small for a rim (then ``rim`` is ``None``)."""
    from shapely.geometry import Polygon
    frame = _Frame(ring)
    whole = Polygon([frame.xy(p[1], p[0]) for p in ring])
    if not whole.is_valid:
        whole = whole.buffer(0)
    if whole.is_empty or whole.area <= 0:
        return frame, None, None, None, 0.0
    width = 4.0 * whole.area / max(1e-6, whole.length)
    band = max(RIM_MIN_M, min(RIM_MAX_M, RIM_SHARE * width))
    floor = whole.buffer(-band)
    if floor.is_empty or floor.area < MIN_FLOOR_SHARE * whole.area:
        return frame, whole, whole, None, width
    return frame, whole, floor, whole.difference(floor), width


def _sector(angle: float, i: int, n: int, turn: float) -> bool:
    a = (angle - turn) % math.tau
    return i * math.tau / n <= a < (i + 1) * math.tau / n


#: The spacing is tightened by these steps until the plants cover the
#: target (the greedy packing is looser than a lattice, and the edges lose).
TIGHTEN = (1.0, 0.88, 0.77, 0.68, 0.6)


def cover_of(ring: list, spots: list) -> float:
    """The share of the garden ``spots``' grown discs cover."""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    frame, whole, *_rest = zones(ring)
    if whole is None or not spots:
        return 0.0
    discs = unary_union([Point(*frame.xy(la, ln)).buffer(_width(row) / 2.0)
                         for row, la, ln, _z in spots])
    return discs.intersection(whole).area / whole.area


def lay_out(ring: list, kinds: dict, target: float, *, taken=(),
            clear: Optional[Callable] = None, turn: float = 0.0) -> list:
    """:func:`lay_out_at` at the loosest spacing of :data:`TIGHTEN` whose
    plants cover ``target`` of the garden, else the tightest."""
    spots: list = []
    for scale in TIGHTEN:
        spots = lay_out_at(ring, kinds, target, taken=taken, clear=clear,
                           turn=turn, scale=scale)
        if cover_of(ring, spots) >= target:
            break
    return spots


def lay_out_at(ring: list, kinds: dict, target: float, *, taken=(),
               clear: Optional[Callable] = None, turn: float = 0.0,
               scale: float = 1.0) -> list:
    """``[(row, lat, lng, zone)]``: each zone's kinds in drifts, a sector of
    the zone each by angle round the garden's middle, each plant at least
    :func:`step_for` from the next (half of two kinds' steps between them).
    Spots are taken greedily off a fine grid, so a thin rim is planted as
    well as a round floor. ``taken`` is ``[(lat, lng, width_m)]`` of plants
    already there; ``clear(lat, lng)`` turns a spot down (a trunk, an
    object)."""
    from shapely.geometry import Point
    frame, whole, floor, rim, _w = zones(ring)
    if whole is None:
        return []
    inside = whole.buffer(-EDGE_M)
    placed = [(frame.xy(la, ln), MIN_STEP_M) for la, ln, _wd in taken]
    out = []
    for zone_name, shape in ((FLOOR, floor), (RIM, rim)):
        rows = kinds.get(zone_name) or []
        if shape is None or not rows:
            continue
        n = len(rows)
        minx, miny, maxx, maxy = shape.bounds
        cands = []
        y = miny + _GRID_M / 2.0
        while y <= maxy:
            x = minx + _GRID_M / 2.0
            while x <= maxx:
                cands.append((x, y))
                x += _GRID_M
            y += _GRID_M
        for i, row in enumerate(rows):
            step = max(MIN_STEP_M, scale * step_for(row, target))
            for x, y in cands:
                if not _sector(math.atan2(y, x), i, n, turn):
                    continue
                if any(math.hypot(x - q[0][0], y - q[0][1]) < 0.5 * (step + q[1])
                       for q in placed):
                    continue
                pt = Point(x, y)
                if not (shape.contains(pt) and inside.contains(pt)):
                    continue
                lat, lng = frame.latlng(x, y)
                if clear is not None and not clear(lat, lng):
                    continue
                out.append((row, lat, lng, zone_name))
                placed.append(((x, y), step))
    return out


# ── the plan's step ─────────────────────────────────────────────────────────

def _plants_in(features) -> list:
    """``(lat, lng, plant_id)`` for every plant feature in ``features``."""
    out = []
    for f in features or []:
        props = (f or {}).get("properties") or {}
        geom = (f or {}).get("geometry") or {}
        if props.get("element_type") != "plant" or geom.get("type") != "Point":
            continue
        c = geom.get("coordinates") or []
        if len(c) >= 2:
            out.append((float(c[1]), float(c[0]), props.get("plant_id")))
    return out


def _inside(ring, lat, lng) -> bool:
    from src.geometry import point_in_polygon
    return point_in_polygon(lat, lng, [ring])


def gardens(features) -> list:
    """The rings of every rain garden in ``features``, drawn or placed."""
    from src.exclusion import own_planted
    return [ring for ring, rule, _f in own_planted({"features": features or []})
            if rule == yard_kinds.WET_AND_DRY]


def area_m2(features) -> float:
    """The ground of every rain garden in ``features``."""
    return sum(whole.area for _f, whole, *_rest in map(zones,
                                                       gardens(features))
               if whole is not None)


def plant(project, existing_features, pool: Iterable[dict], target: float, *,
          get_plant: Optional[Callable] = None, variant: int = 0,
          budget: Optional[float] = None) -> list:
    """Plant every rain garden in the design and in ``existing_features``
    with :func:`choose`'s kinds laid out by :func:`lay_out`, to ``target``
    cover, or as much of it as each one's share of ``budget`` buys (F466,
    V5.13). Returns the plan's notes: ``[(code, fields)]``."""
    if get_plant is None:
        from src.db.plants import get_plant                   # noqa: PLC0415
    try:
        import shapely  # noqa: F401
    except ImportError:                                       # pragma: no cover
        return []
    from src.exclusion import is_clear, keepout_areas
    feats = list(project.as_dict().get("features") or []) + list(
        existing_features or [])
    rings = gardens(feats)
    if not rings:
        return []
    others = keepout_areas({"features": [
        f for f in feats if not yard_kinds.own_planting_of(f)]},
        gardens=rings)
    pool = list(pool or [])
    notes, names, bare = [], [], 0
    money = plan_budget.split(budget, *(area_m2([f]) for f in feats
                                        if gardens([f])))
    for k, ring in enumerate(rings):
        here = [(la, ln, (get_plant(pid) or {})) for la, ln, pid
                in _plants_in(project.as_dict().get("features")) + _plants_in(
                    existing_features) if _inside(ring, la, ln)]
        frame, whole, _floor, rim, width = zones(ring)
        if whole is None:
            continue
        kinds = choose(pool, whole.area, width, has_rim=rim is not None)

        def laid(share, ring=ring, kinds=kinds, here=here, k=k):
            out = lay_out(ring, kinds, share * target,
                          taken=[(la, ln, _width(r)) for la, ln, r in here],
                          clear=lambda la, ln: is_clear(la, ln, others),
                          turn=(variant * 1.3 + k * 0.7) % math.tau)
            return out, plan_budget.middle([(r["id"], 1) for r, *_z in out],
                                           get_plant)
        (spots, _cost), _edge = plan_budget.afford(laid, money[k])
        if not spots:
            bare += 1
            continue
        for row, lat, lng, zone_name in spots:
            project.place_plant(row["id"], lat, lng, quantity=1)
            why_here.stamp(project, 1,
                           [FLOOR_WHY if zone_name == FLOOR else RIM_WHY])
        for row, *_ in spots:
            if row.get("common_name") and row["common_name"] not in names:
                names.append(row["common_name"])
    if names:
        notes.append(("rain_garden_planted", {"names": names[:4]}))
    if bare:
        notes.append(("rain_garden_bare", {}))
    return notes


def zone_at(ring: list, lat: float, lng: float) -> Optional[str]:
    """Which zone of the garden ``ring`` a spot is in, or ``None`` outside."""
    from shapely.geometry import Point
    frame, whole, floor, _rim, _w = zones(ring)
    if whole is None:
        return None
    pt = Point(*frame.xy(lat, lng))
    if not whole.contains(pt):
        return None
    return FLOOR if floor.contains(pt) else RIM


def fill_rows(project: dict, get_plant: Callable, place: str) -> dict:
    """``{FLOOR: rows, RIM: rows}`` for the Overview's *Fill the gaps* inside a
    rain garden: the design's own plants there, most numerous first, else the
    region's best-ranked natives that suit each zone; none rated highly
    poisonous to people (F410, V5.05)."""
    from src.plan_leaves_out import rated_high
    from src.project_store import ProjectStore
    counts: dict = {}
    for p in ProjectStore(project).placed_plants:
        counts[p.get("plant_id")] = counts.get(p.get("plant_id"), 0) + 1
    out = {FLOOR: [], RIM: []}
    for pid, _n in sorted(counts.items(), key=lambda kv: -kv[1]):
        row = get_plant(pid) or {}
        if (suits(row) and not rated_high(row)
                and len(out[zone_of(row)]) < 2):
            out[zone_of(row)].append(row)
    if out[FLOOR] and out[RIM]:
        return out
    from src import native_here, plant_priority
    from src.db.plants import get_all_plants
    names = native_here.native_names(place)
    pool = plant_priority.rank([r for r in get_all_plants()
                                if r.get("scientific_name") in names
                                and suits(r) and _width(r) <= 1.0
                                and not rated_high(r)],
                               place=place)
    for row in pool:
        z = zone_of(row)
        if len(out[z]) < 2 and all(o.get("id") != row.get("id")
                                   for o in out[z]):
            out[z].append(row)
    return out


def fill_records(project: dict, records: list, get_plant: Callable,
                 place: str) -> list:
    """``records`` (``(plant_id, lat, lng)``, *Fill the gaps*' plan) with each
    spot inside a rain garden given a plant that suits its zone, or dropped
    when none does: a gap filler there would drown (V3.83)."""
    rings = gardens((project or {}).get("features"))
    if not rings or not records:
        return records
    rows, turn, out = None, {FLOOR: 0, RIM: 0}, []
    for pid, lat, lng in records:
        zone = next((z for z in (zone_at(r, lat, lng) for r in rings) if z),
                    None)
        if zone is None:
            out.append((pid, lat, lng))
            continue
        rows = rows if rows is not None else fill_rows(project, get_plant,
                                                       place)
        if rows[zone]:
            out.append((int(rows[zone][turn[zone] % len(rows[zone])]["id"]),
                        lat, lng))
            turn[zone] += 1
    return out


def words(code: str, fields: dict) -> str:
    """The English note (the advanced Design notes, the command line)."""
    names = list(fields.get("names") or [])
    if code == "rain_garden_planted":
        joined = (", ".join(names[:-1]) + " and " + names[-1]
                  if len(names) > 1 else "".join(names))
        return (f"Planted the rain garden with {joined}: they take a soaking "
                "after a storm and dry weeks after it.")
    return ("Nothing that grows here suits the rain garden, so it was left "
            "for you to plant.")


def refuser(features, refuse: Optional[Callable] = None) -> Optional[Callable]:
    """``refuse(lat, lng, row)`` that also turns down, inside a rain garden,
    any plant :func:`zone_of` has no place for, so the steps after this one
    (the shade fit, the rust rule) cannot trade a rain garden's plant for one
    that drowns. ``refuse`` is kept; ``None`` back when nothing refuses."""
    rings = gardens(features)
    if not rings:
        return refuse

    def turned_down(lat, lng, row):
        if refuse is not None and refuse(lat, lng, row):
            return True
        return (zone_of(row) is None
                and any(_inside(r, lat, lng) for r in rings))
    return turned_down
