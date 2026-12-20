"""
runoff.py — where a downspout's water runs, and where a rain garden would
catch it (V3.83, F281).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The tester (V3.69): "Wanted the water locations to be considered in the design
and possible recommendations where to place things based on location of water
(downspouts and rain gardens)." Rain is invisible on a plan; a roof is the
biggest thing in most yards that makes it, and a downspout is where it comes
down. This module follows that water over the ground, says how much there is,
and offers a spot for a rain garden on its way. It never places one: a rain
garden is a hole somebody digs, near a house, under rules the app can only
quote (P11: the site knows things the screen does not), so the person adds it
with one click when they agree.

* Where the water lands: the end of a splash block :data:`DISCHARGE_M` out
  from the wall the downspout is on.
* :func:`roof_share_m2`: the roof it drains, the building's outline shared
  among the downspouts on it.
* :func:`trace`: the water's path over the ground, steepest way down on the
  depression-filled surface (``src/hydrology.py``'s D8 routing, the map's
  water overlay since V2.13), until it leaves the yard, pools in a low spot, is
  caught by a rain garden, pond or swale, or runs on past :data:`MAX_PATH_M`.
  On ground too flat to tell, or with heights too coarse to tell
  (``src/site_heights.py``), it says that, not a guess (P9).
* :func:`spot_for`: the first place along the path (or, with no path, straight
  out from the downspout) where a rain garden of the size the roof asks for
  sits :data:`SETBACK_M` from every building and inside the lot line, clear of
  paths, patios, trees and plants.
* :func:`barrel_spot` (V3.86): where a rain barrel would stand at the
  downspout's foot, against the wall beside it, when none is there yet; a
  barrel already within :data:`BARREL_NEAR_M` is counted instead.
* :func:`words`: the sentences the Yard tab shows; :func:`barrel_words` its
  offer of a barrel.

**V3.87 (F297, F298)**: the water goes round what stands on the ground. The
trace is ``src/runoff_ground.py``'s walk on a 0.5 m grid with the design's
buildings (the neighbours' too), walls, raised beds and solid objects in it,
the rain gardens, ponds and swales as cells (a narrow one is no longer
stepped over), and paving; water that stands against a wall is said, a rain
garden's overflow is followed, a swale that falls carries the water to its
lower end, and where it leaves the yard is said against the street's side. A
downspout's water is led out as far as its ``extension_m`` (2 m unless the
person sets it, in the Yard tab, or adds a rain garden straight out from it,
which sets it to reach the garden), never into a building or past the lot
line: :func:`landing`.

The distances and the size are guidance, quoted with their sources, not rules
the app enforces; the person's own city may say otherwise, and the plan for
V3.83 asks the owner which apply. Qt-free and network-free.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional

from src import runoff_ground as _ground
from src import yard_kinds
from src.geometry import in_ring
from src.projection import M_PER_DEG_LAT

#: Where a downspout's water should land, metres from the house: "at least 2
#: metres away from the house" (City of Edmonton, lot grading and surface
#: drainage FAQ; EPCOR's eavestrough page says 1.5 to 2 m).
DISCHARGE_M = 2.0
#: A rain garden's edge from a building's foundation, metres: "at least 10
#: feet" (City of Saskatoon, Healthy Yards: rain gardens). EPCOR's RainWise
#: programme asks for the distance but we could not read a figure from it.
SETBACK_M = 3.0
#: Its size, as a share of the roof that drains to it: "at least 5% of the
#: drainage area" (Saskatoon) to about 10% (City of Portland's how-to).
SIZE_SHARE = (0.05, 0.10)
#: Kept this far inside the lot line, metres: a stated estimate. The City of
#: Edmonton calls water sent onto a neighbour's property a bylaw violation.
LOT_LINE_M = 1.0
#: A rain garden's area is kept between these, m².
MIN_GARDEN_M2, MAX_GARDEN_M2 = 2.0, 15.0
#: With no roof drawn, the garden offered, m².
DEFAULT_GARDEN_M2 = 3.0
#: Less fall than this along the path, metres: too flat for the heights to say
#: which way it goes (the contours are 0.5 m apart).
MIN_FALL_M = _ground.MIN_FALL_M
#: A path is followed this far, metres.
MAX_PATH_M = _ground.MAX_PATH_M
#: A downspout's water is led no closer than this to the lot line, metres:
#: "at least 15 cm from the neighbouring property" (City of Edmonton, lot
#: grading FAQ, as V3.83 quoted it).
LOT_LINE_LEAD_M = 0.15
#: Nor nearer another building's wall than this, metres: a stated estimate,
#: a splash block's water kept off the wall it would run into.
WALL_LEAD_M = 0.3
#: The extension a person may set, metres: from a splash block to a long
#: buried pipe.
LEAD_RANGE_M = (0.5, 15.0)
#: The rain the litres are given for, mm: a heavy summer storm, a stated
#: example (1 mm on 1 m² is 1 litre).
STORM_MM = 25.0
#: With no path, the spot is looked for this far straight out, metres.
STRAIGHT_OUT_M = 12.0
#: A downspout this close to a building's outline is on it, metres.
ON_BUILDING_M = 3.5
#: A rain barrel holds this many litres: the catalogue's barrel is "200-300L"
#: and the Water page has counted 200 since V3.05.
BARREL_L = 200.0
#: A rain barrel whose middle is this close to a downspout is at its foot,
#: metres: a stated estimate, a barrel's width and a little.
BARREL_NEAR_M = 1.5
#: The share of a summer's rain a roof sends down its downspouts, over a
#: season of light rains that each wet the roof first: a stated estimate,
#: the Water page's since V3.05. A single heavy storm (:data:`STORM_MM`) is
#: counted whole.
ROOF_SHED = 0.8

LEAVES, POOLS, CAUGHT, RUNS_ON, FLAT, UNKNOWN, AGAINST = (
    _ground.LEAVES, _ground.POOLS, _ground.CAUGHT, _ground.RUNS_ON,
    _ground.FLAT, _ground.UNKNOWN, _ground.AGAINST)

_M_PER_DEG = M_PER_DEG_LAT
_DIRS = ("north", "north-east", "east", "south-east", "south", "south-west",
         "west", "north-west")


@dataclass
class Runoff:
    """One downspout's water."""
    key: str                          # the downspout's place, its key
    start: tuple                      # (lat, lng) where its water lands
    path: list = field(default_factory=list)     # [(lat, lng)]
    ends: str = UNKNOWN
    caught_by: str = ""               # "rain garden", "pond", "swale"
    length_m: float = 0.0
    fall_m: float = 0.0
    roof_m2: Optional[float] = None
    why_unknown: str = ""             # site_heights' why
    spot: Optional[tuple] = None      # (lat, lng, radius_m)
    straight_out: bool = False        # the spot is not on a traced path
    area_m2: float = 0.0
    no_room: bool = False
    small: bool = False               # under the guides' 5% of the roof
    barrels: int = 0                  # rain barrels at its foot (V3.86)
    barrel_spot: Optional[tuple] = None   # (lat, lng) where one would stand
    # V3.87 (F297, F298).
    spout: Optional[tuple] = None     # (lat, lng) of the downspout
    asked_m: float = DISCHARGE_M      # how far out its water is to be led
    lead_m: float = 0.0               # how far out it lands
    lead_stop: str = ""               # what stopped it short, in words
    against: str = ""                 # the wall it stands against
    exit: str = ""                    # runoff_ground.TO_STREET, OUT_BACK, a
                                      # side's compass word, or ""
    crosses: list = field(default_factory=list)   # paving it runs over
    carried: list = field(default_factory=list)   # [(swale words, m)]
    along: list = field(default_factory=list)     # [(wall words, m)] it
                                                  # runs beside
    overflow: Optional[dict] = None   # a full rain garden's spill

    def as_map(self) -> dict:
        """What the map draws (``html/map/05g-runoff.js``)."""
        out = {"key": self.key, "start": list(self.start),
               "path": [list(p) for p in self.path], "ends": self.ends}
        if self.spot is not None:
            out["spot"] = {"lat": self.spot[0], "lng": self.spot[1],
                           "r": self.spot[2]}
        if self.spout is not None and self.lead_m > 0.05:
            out["lead"] = [list(self.spout), list(self.start)]
        if self.overflow and len(self.overflow.get("path") or []) > 1:
            out["overflow"] = [list(p) for p in self.overflow["path"]]
        return out


# ── the downspouts and their roofs ─────────────────────────────────────────

_DOWNSPOUTS = frozenset(yard_kinds.struct_ids(water="downspouts"))


def key_of(lat: float, lng: float) -> str:
    return f"{float(lat):.7f},{float(lng):.7f}"


def downspouts(features) -> list:
    """Every placed downspout: ``(key, lat, lng, props)``."""
    out = []
    for f in features or []:
        props = (f or {}).get("properties") or {}
        geom = (f or {}).get("geometry") or {}
        if (props.get("element_type") != "structure"
                or yard_kinds.struct_id_of(props) not in _DOWNSPOUTS
                or geom.get("type") != "Point"):
            continue
        c = geom.get("coordinates") or []
        if len(c) >= 2:
            lat, lng = float(c[1]), float(c[0])
            out.append((key_of(lat, lng), lat, lng, props))
    return out


def _xy(lat0, lng0):
    kx = _M_PER_DEG * (math.cos(math.radians(lat0)) or 1e-9)

    def to_xy(lat, lng):
        return ((lng - lng0) * kx, (lat - lat0) * _M_PER_DEG)

    def to_ll(x, y):
        return (lat0 + y / _M_PER_DEG, lng0 + x / kx)
    return to_xy, to_ll


def lead_of(props: dict) -> float:
    """How far out a downspout's water is to be led, metres: its
    ``extension_m`` (V3.87), else :data:`DISCHARGE_M`."""
    try:
        got = float((props or {}).get("extension_m"))
    except (TypeError, ValueError):
        return DISCHARGE_M
    return max(LEAD_RANGE_M[0], min(LEAD_RANGE_M[1], got))


def _blocking_rings(features) -> list:
    """``(ring, words)`` of everything the water goes round, ``[lng, lat]``
    rings (a wall line as its strip)."""
    out = []
    for f in features or []:
        if yard_kinds.blocks_water(f):
            words = _ground.thing_words(f)
            for ring in yard_kinds.footprint_rings(f):
                if ring and len(ring) >= 4:
                    out.append((ring, words))
    return out


def landing(lat: float, lng: float, props: dict, features,
            boundary: Optional[list] = None) -> tuple:
    """``((lat, lng), lead_m, stopped_by)``: where a downspout's water lands,
    led out along its facing as far as :func:`lead_of` asks, but never into
    a building or anything else solid (it stops :data:`WALL_LEAD_M` short)
    and never past the lot line (:data:`LOT_LINE_LEAD_M` inside it, V3.87).
    ``stopped_by`` says what stopped it short ("the lot line", "the house
    next door"), ``""`` when nothing did."""
    facing = props.get("facing_deg")
    if facing is None:
        return (lat, lng), 0.0, ""
    asked = lead_of(props)
    to_xy, to_ll = _xy(lat, lng)
    b = math.radians(float(facing))
    ux, uy = math.sin(b), math.cos(b)
    solid = [([to_xy(p[1], p[0]) for p in ring], words)
             for ring, words in _blocking_rings(features)]
    lot = ([to_xy(p[0], p[1]) for p in boundary]
           + [to_xy(*boundary[0])] if boundary else None)
    near = [_dist_to_ring(0.0, 0.0, xy) for xy, _w in solid]
    ok, d, stop = 0.0, 0.0, ""
    while d < asked - 1e-9 and not stop:
        d = min(asked, d + 0.1)
        x, y = ux * d, uy * d
        for i, (xy, words) in enumerate(solid):
            gap = _dist_to_ring(x, y, xy)
            # Into it, or up to a wall it is heading for (not the one the
            # downspout is on, which it is leaving).
            if in_ring(x, y, xy) or (gap < WALL_LEAD_M and gap < near[i]):
                stop = words
                break
            near[i] = gap
        if not stop and lot is not None and (
                not in_ring(x, y, lot)
                or _dist_to_ring(x, y, lot) < LOT_LINE_LEAD_M):
            stop = "the lot line"
        if not stop:
            ok = d
    return to_ll(ux * ok, uy * ok), round(ok, 2), stop


def _buildings(features) -> list:
    out = []
    for f in features or []:
        props = (f or {}).get("properties") or {}
        if yard_kinds.is_building_footprint(props):
            ring = yard_kinds.footprint_ring(f)
            if ring and len(ring) >= 4:
                out.append(ring)
    return out


def _dist_to_ring(x, y, xy) -> float:
    best = float("inf")
    for a, b in zip(xy, xy[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        d2 = dx * dx + dy * dy
        t = 0.0 if d2 <= 1e-12 else max(0.0, min(1.0, ((x - a[0]) * dx
                                                       + (y - a[1]) * dy) / d2))
        best = min(best, math.hypot(x - a[0] - t * dx, y - a[1] - t * dy))
    return best


def roof_share_m2(lat: float, lng: float, features) -> Optional[float]:
    """The roof a downspout drains, m²: the building it is on, its outline's
    area shared equally among the downspouts on it. ``None`` when it is on no
    drawn building."""
    to_xy, _ = _xy(lat, lng)
    spouts = downspouts(features)
    best = None
    for ring in _buildings(features):
        xy = [to_xy(p[1], p[0]) for p in ring]
        d = _dist_to_ring(0.0, 0.0, xy)
        if d <= ON_BUILDING_M and (best is None or d < best[0]):
            best = (d, ring, xy)
    if best is None:
        return None
    _d, ring, _xy0 = best
    n = 0
    for _k, la, ln, _p in spouts:
        to2, _ = _xy(la, ln)
        if _dist_to_ring(0.0, 0.0, [to2(p[1], p[0]) for p in ring]) \
                <= ON_BUILDING_M:
            n += 1
    return yard_kinds.ring_area_m2(ring) / max(1, n)


def sizes_m2(roof_m2: Optional[float]) -> list:
    """The sizes tried, largest first: :func:`garden_area_m2`, then the
    guides' least (5% of the roof), then :data:`MIN_GARDEN_M2`. A smaller
    rain garden catches less of a heavy rain, but some of it."""
    out = [garden_area_m2(roof_m2)]
    if roof_m2:
        out.append(max(MIN_GARDEN_M2, min(MAX_GARDEN_M2,
                                          SIZE_SHARE[0] * float(roof_m2))))
    out.append(MIN_GARDEN_M2)
    return sorted({round(a, 1) for a in out}, reverse=True)


def garden_area_m2(roof_m2: Optional[float]) -> float:
    """The rain garden offered for ``roof_m2`` of roof: the middle of
    :data:`SIZE_SHARE`, kept between the two limits."""
    if not roof_m2:
        return DEFAULT_GARDEN_M2
    mid = 0.5 * (SIZE_SHARE[0] + SIZE_SHARE[1]) * float(roof_m2)
    return max(MIN_GARDEN_M2, min(MAX_GARDEN_M2, mid))


# ── where the water goes ───────────────────────────────────────────────────

def lot_ring(boundary: Optional[list]) -> Optional[list]:
    """The lot's outline as ``[(lat, lng)]``, ``None`` with none drawn."""
    return [(float(p[0]), float(p[1])) for p in boundary] if boundary \
        else None


# ── where a rain garden would go ───────────────────────────────────────────

def _along(path: list, step_m: float = 0.25):
    """Points every ``step_m`` along ``path``, first to last."""
    if not path:
        return
    yield path[0]
    for a, b in zip(path, path[1:]):
        to_xy, to_ll = _xy(*a)
        bx, by = to_xy(*b)
        d = math.hypot(bx, by)
        n = max(1, math.ceil(d / step_m - 1e-9))
        for i in range(1, n + 1):
            yield to_ll(bx * i / n, by * i / n)


def _fits(lat, lng, radius, buildings, lot, keepout, plants) -> bool:
    from src.exclusion import is_clear
    to_xy, _ = _xy(lat, lng)
    for ring in buildings:
        xy = [to_xy(p[1], p[0]) for p in ring]
        if in_ring(0.0, 0.0, xy) or \
                _dist_to_ring(0.0, 0.0, xy) < SETBACK_M + radius:
            return False
    if lot is not None:
        xy = [to_xy(p[1], p[0]) for p in lot]
        if not in_ring(0.0, 0.0, xy) or \
                _dist_to_ring(0.0, 0.0, xy) < LOT_LINE_M + radius:
            return False
    if not is_clear(lat, lng, keepout, extra_margin_m=radius):
        return False
    for pla, pln in plants:
        if math.hypot(*to_xy(pla, pln)) < radius:
            return False
    return True


def spot_for(path: list, start: tuple, facing: Optional[float], area_m2: float,
             features, boundary: Optional[list] = None) -> tuple:
    """``(spot, straight_out)``: ``(lat, lng, radius_m)`` for a rain garden of
    ``area_m2`` on the first place along ``path`` where it fits, or with none
    there straight out from the downspout along ``facing``; ``(None, False)``
    when no place fits."""
    from src.exclusion import keepout_areas
    radius = math.sqrt(area_m2 / math.pi)
    buildings = _buildings(features)
    lot = ([[p[1], p[0]] for p in boundary] + [[boundary[0][1],
                                                boundary[0][0]]]
           if boundary else None)
    keepout = keepout_areas({"features": [
        f for f in features or [] if not yard_kinds.is_building_footprint(
            (f or {}).get("properties") or {})]})
    plants = [(float(g["coordinates"][1]), float(g["coordinates"][0]))
              for f in features or []
              if ((f or {}).get("properties") or {}).get("element_type")
              == "plant"
              and (g := (f.get("geometry") or {})).get("type") == "Point"]
    for la, ln in _along(path):
        if _fits(la, ln, radius, buildings, lot, keepout, plants):
            return (la, ln, round(radius, 2)), False
    if facing is not None:
        from src.geometry import point_in_polygon
        solid = [ring for ring, _w in _blocking_rings(features)]
        to_xy, to_ll = _xy(*start)
        b = math.radians(float(facing))
        d = 0.0
        while d <= STRAIGHT_OUT_M:
            la, ln = to_ll(d * math.sin(b), d * math.cos(b))
            # An extension does not run through a building or over the lot
            # line to reach it (V3.87).
            if any(point_in_polygon(la, ln, [ring]) for ring in solid) or (
                    lot is not None and not point_in_polygon(la, ln, [lot])):
                break
            if _fits(la, ln, radius, buildings, lot, keepout, plants):
                return (la, ln, round(radius, 2)), True
            d += 0.25
    return None, False


# ── a rain barrel at its foot (V3.86) ──────────────────────────────────────

_BARRELS = frozenset(yard_kinds.struct_ids(water="rain_barrels"))


def _structures(features) -> list:
    """``(struct_id, lat, lng, radius_m)`` of every placed object."""
    out = []
    for f in features or []:
        props = (f or {}).get("properties") or {}
        geom = (f or {}).get("geometry") or {}
        if (props.get("element_type") != "structure"
                or geom.get("type") != "Point"):
            continue
        c = geom.get("coordinates") or []
        if len(c) >= 2:
            sd = props.get("struct_def") or {}
            size = float(props.get("size_m") or sd.get("size_m") or 0.5)
            out.append((yard_kinds.struct_id_of(props), float(c[1]),
                        float(c[0]), size / 2.0))
    return out


def barrels_at(lat: float, lng: float, features) -> int:
    """How many rain barrels stand within :data:`BARREL_NEAR_M` of the
    downspout at ``(lat, lng)``."""
    to_xy, _ = _xy(lat, lng)
    return sum(1 for sid, la, ln, _r in _structures(features)
               if sid in _BARRELS
               and math.hypot(*to_xy(la, ln)) <= BARREL_NEAR_M)


def _barrel_def() -> dict:
    """The catalogue's rain barrel (``yard_kinds`` names its id)."""
    from src.db.structures import get_structure
    sid = min(_BARRELS)
    return dict(get_structure(sid) or {"id": sid, "size_m": 0.8})


def barrel_spot(lat: float, lng: float, props: dict,
                features) -> Optional[tuple]:
    """``(lat, lng)`` where a rain barrel would stand at the downspout's
    foot: against the wall, beside the downspout along it (either side,
    whichever is clear of buildings, other objects and plants). ``None`` for
    a downspout on no wall, or with no room either side."""
    facing, bearing = props.get("facing_deg"), props.get("bearing_deg")
    if facing is None:
        return None
    if bearing is None:                 # the wall runs across its facing
        bearing = (float(facing) + 90.0) % 180.0
    from src.wall_objects import WALL_GAP_M
    r = float(_barrel_def().get("size_m") or 0.8) / 2.0
    sd = props.get("struct_def") or {}
    spout_along = float(props.get("size_m") or sd.get("size_m") or 0.3) / 2.0
    f, b = math.radians(float(facing)), math.radians(float(bearing))
    fx, fy = math.sin(f), math.cos(f)
    bx, by = math.sin(b), math.cos(b)
    to_xy, to_ll = _xy(lat, lng)
    walls = [[to_xy(p[1], p[0]) for p in ring] for ring in _buildings(features)]
    wall = min((_dist_to_ring(0.0, 0.0, xy) for xy in walls), default=None)
    if wall is None or wall > ON_BUILDING_M:
        return None
    out = r + WALL_GAP_M - wall         # its back to the wall, as the spout's
    along = spout_along + r + 0.05
    others = [(to_xy(la, ln), rr) for sid, la, ln, rr in _structures(features)
              if math.hypot(*to_xy(la, ln)) > 0.05]       # not the downspout
    plants = [to_xy(float(g["coordinates"][1]), float(g["coordinates"][0]))
              for ft in features or []
              if ((ft or {}).get("properties") or {}).get("element_type")
              == "plant" and (g := (ft.get("geometry") or {})).get("type")
              == "Point"]
    for side in (1.0, -1.0):
        x = fx * out + bx * along * side
        y = fy * out + by * along * side
        if any(in_ring(x, y, xy) or _dist_to_ring(x, y, xy) < r
               for xy in walls):
            continue
        if any(math.hypot(x - ox, y - oy) < r + orr for (ox, oy), orr in
               others):
            continue
        if any(math.hypot(x - px, y - py) < r for px, py in plants):
            continue
        return to_ll(x, y)
    return None


def barrel_mm(roof_m2: Optional[float], barrels: int = 1) -> Optional[float]:
    """How many mm of rain on the roof fill ``barrels`` barrels."""
    if not roof_m2:
        return None
    return barrels * BARREL_L / float(roof_m2)


def _mm(mm: float) -> str:
    return "under 1" if mm < 0.5 else f"{int(mm + 0.5)}"


# ── one design's downspouts ────────────────────────────────────────────────

def ground(features, boundary: Optional[list], elev: dict):
    """The ground the design's water runs over (V3.87, F297):
    ``runoff_ground.ground_for`` with each downspout's share of its roof
    arriving where its water lands. The roofs' cells gather nothing where
    they stand: their rain is counted at the foot of the downspouts, as that
    much ground. A building with no downspout drawn sends its roof's water
    nowhere this can say. Plan My Yard's wet ground and the map's water
    overlay read it too, so all three route the same water."""
    roofs = []
    for _key, lat, lng, props in downspouts(features):
        roof = roof_share_m2(lat, lng, features)
        if roof:
            (la, ln), _lead, _stop = landing(lat, lng, props, features,
                                             boundary)
            roofs.append((la, ln, roof))
    return _ground.ground_for(features, elev, roofs)


def stands_on(features) -> bool:
    """Whether the design has anything the water goes round or that sends a
    roof's water down: without one, the bare ground's routing is the
    answer."""
    return any(yard_kinds.blocks_water(f) for f in features or []) or bool(
        downspouts(features))


def water_for(elev: dict, features=None, boundary=None) -> tuple:
    """``(on, flow)``, the Slope page's water: the grid it was routed on and
    ``hydrology.flow_accumulation``'s answer, round the design's buildings,
    walls and raised beds with the roofs' water at the downspouts
    (:func:`ground`), else over the bare ground. Both of the page's sources
    ask it (V4.38, F342), so they route the water one way."""
    from src import hydrology
    drawn = list(features or [])
    try:
        if stands_on(drawn):
            on = ground(drawn, boundary, elev)
            return on.elev, on.flow
    except Exception:  # noqa: BLE001 — the bare ground's routing stands
        pass
    return elev, hydrology.flow_accumulation(elev)


def follow(features, boundary: Optional[list], elev: Optional[dict] = None,
           why_unknown: str = "", *, street: Optional[float] = None) -> list:
    """A :class:`Runoff` for every downspout in ``features``, on ``elev`` (a
    fine grid, ``site_heights.fine_grid``, or ``None`` with ``why_unknown``
    its reason). ``street``: the street's bearing from the lot, when it is
    told or measured (``src/frontage.py``), so where the water leaves can be
    said against it."""
    spouts = downspouts(features)
    if not spouts:
        return []
    on = ground(features, boundary, elev) if elev is not None else None
    lot = lot_ring(boundary)
    out = []
    for key, lat, lng, props in spouts:
        start, lead, stop = landing(lat, lng, props, features, boundary)
        t = _ground.walk(on, start[0], start[1], lot=lot, street=street)
        roof = roof_share_m2(lat, lng, features)
        r = Runoff(key=key, start=start, path=t["path"], ends=t["ends"],
                   caught_by=t["caught_by"], length_m=t["length_m"],
                   fall_m=t["fall_m"], roof_m2=roof,
                   why_unknown=why_unknown if t["ends"] == UNKNOWN else "",
                   area_m2=round(garden_area_m2(roof), 1),
                   barrels=barrels_at(lat, lng, features),
                   spout=(lat, lng), asked_m=lead_of(props), lead_m=lead,
                   lead_stop=stop, against=t["against"], exit=t["exit"],
                   crosses=list(t["crosses"]), carried=list(t["carried"]),
                   along=list(t.get("along") or []), overflow=t["overflow"])
        if r.barrels == 0:
            r.barrel_spot = barrel_spot(lat, lng, props, features)
        if r.ends != CAUGHT:
            for size in sizes_m2(roof):
                r.spot, r.straight_out = spot_for(
                    r.path, start, props.get("facing_deg"), size, features,
                    boundary)
                if r.spot is not None:
                    r.area_m2 = size
                    break
            r.no_room = r.spot is None
            r.small = bool(roof and r.spot is not None
                           and r.area_m2 < SIZE_SHARE[0] * roof - 0.05)
        out.append(r)
    return out


def lead_to_spot(r: Runoff) -> Optional[float]:
    """The extension that lands ``r``'s water in the middle of the rain
    garden offered straight out from its downspout (V3.87), metres; ``None``
    when the offer is on the water's own path, or there is none."""
    if r.spot is None or not r.straight_out or r.spout is None:
        return None
    to_xy, _ = _xy(*r.spout)
    d = math.hypot(*to_xy(r.spot[0], r.spot[1]))
    return round(max(LEAD_RANGE_M[0], min(LEAD_RANGE_M[1], d)), 1)


# ── in words ───────────────────────────────────────────────────────────────

def _direction(path: list) -> str:
    if len(path) < 2:
        return ""
    to_xy, _ = _xy(*path[0])
    x, y = to_xy(*path[-1])
    b = math.degrees(math.atan2(x, y)) % 360.0
    return _DIRS[int((b + 22.5) // 45) % 8]


def _m(x: float) -> str:
    """"6 m", "1.2 m"."""
    return f"{x:.0f} m" if abs(x - round(x)) < 0.05 else f"{x:.1f} m"


#: Where it leaves the yard, after "leaves the yard" (V3.87).
_EXITS = {_ground.TO_STREET: " toward the street",
          _ground.OUT_BACK: " out the back"}
#: What to do about water by a wall, after where it was met (V3.87).
ADVICE = ("Watch it in the next rain, and lead the water further out (a "
          "longer extension, or a swale) if it does.")
#: Said once when the water leaves across a side lot line.
NEIGHBOUR = ("The City asks that a downspout's water not be sent onto a "
             "neighbour's property: lead it toward the street or out the "
             "back instead.")


def _exit_words(code: str) -> str:
    if not code:
        return ""
    return _EXITS.get(code, f" onto the neighbour's yard to the {code}")


def _ending(ends: str, caught: str, against: str, exit_: str) -> str:
    """How a run ends, after "Its water runs about 6 m east"."""
    return {
        LEAVES: f" and leaves the yard{_exit_words(exit_)}",
        POOLS: " and pools in a low spot",
        AGAINST: f" and stands against {against}",
        CAUGHT: f" into the {caught}",
        RUNS_ON: f", and on past {MAX_PATH_M:.0f} m",
    }.get(ends, "")


def _run_words(path: list, length_m: float, subject: str) -> str:
    where = _direction(path)
    return (f"{subject} runs about {length_m:.0f} m {where}"
            if length_m >= 1 and where else subject)


def words(r: Runoff) -> list:
    """The Yard tab's sentences for one downspout's water."""
    lines = []
    if r.roof_m2:
        litres = r.roof_m2 * STORM_MM
        lines.append(f"It drains about {r.roof_m2:.0f} m² of roof: a "
                     f"{STORM_MM:.0f} mm rain sends about "
                     f"{round(litres, -1):,.0f} litres down it.")
    if r.barrels:
        held = r.barrels * BARREL_L
        mm = barrel_mm(r.roof_m2, r.barrels)
        lines.append(
            (f"The rain barrel at its foot holds {held:,.0f} litres"
             if r.barrels == 1 else
             f"The {r.barrels} rain barrels at its foot hold {held:,.0f} "
             "litres")
            + (f", full after about {_mm(mm)} mm of rain on this roof; the "
               "rest overflows." if mm is not None else "."))
    # How far out it is led (V3.87).
    if r.lead_stop:
        lines.append(f"There is room to lead it only {_m(r.lead_m)} out, "
                     f"before {r.lead_stop}.")
    elif r.spout is not None and abs(r.asked_m - DISCHARGE_M) > 0.05 \
            and r.lead_m > 0:
        lines.append(f"An extension leads it {_m(r.lead_m)} out.")
    if r.ends in (FLAT, UNKNOWN):
        lines.append({
            FLAT: "The ground round it is too flat for the map's heights to "
                  "say which way its water runs. Watch where it goes in the "
                  "next rain.",
            UNKNOWN: ("The ground's heights could not be fetched just now, "
                      "so where its water runs is not known. Watch where it "
                      "goes in the next rain."
                      if r.why_unknown == "unreachable" else
                      "The map has no heights fine enough here to say where "
                      "its water runs. Watch where it goes in the next "
                      "rain."),
        }[r.ends])
    else:
        lines.append(_run_words(r.path, r.length_m, "Its water")
                     + _ending(r.ends, r.caught_by, r.against, r.exit) + ".")
        for swale, metres in r.carried:
            lines.append(f"The {swale} carries it about {_m(metres)} to its "
                         "lower end.")
        for thing, metres in r.along[:1]:
            lines.append(f"It runs along {thing} for about "
                         f"{_m(math.floor(metres + 0.5))} of that, within a "
                         "metre of it.")
        if r.ends == AGAINST:
            lines.append("On the map's heights the ground there falls "
                         "toward it. " + ADVICE)
        elif r.along:
            lines.append(ADVICE)
        if r.crosses:
            lines.append(f"On the way it runs over {_and(r.crosses)}, where "
                         "it can freeze in a thaw.")
        over = r.overflow
        if r.ends == CAUGHT and over and len(over.get("path") or []) > 1:
            lines.append(
                _run_words(over["path"], over["length_m"],
                           "When it fills in a heavy rain, the overflow")
                + _ending(over["ends"], over["caught_by"], over["against"],
                          over["exit"]) + ".")
        exits = [r.exit] + ([over["exit"]] if r.ends == CAUGHT and over
                            else [])
        if any(e and e not in _EXITS for e in exits):
            lines.append(NEIGHBOUR)
    if r.ends == CAUGHT:
        return lines
    lo = round(max(MIN_GARDEN_M2, SIZE_SHARE[0] * (r.roof_m2 or 0)))
    hi = round(max(MIN_GARDEN_M2, SIZE_SHARE[1] * (r.roof_m2 or 0)))
    span = ("" if not r.roof_m2 else f"{lo:.0f} m²" if lo == hi
            else f"{lo:.0f} to {hi:.0f} m²")
    if r.small:
        size = (f"about {r.area_m2:.0f} m² (the guides ask {span} for this "
                "roof, so it will overflow in a heavy rain)")
    elif r.roof_m2:
        size = f"about {r.area_m2:.0f} m² (5 to 10% of the roof, {span})"
    else:
        size = f"about {r.area_m2:.0f} m²"
    if r.no_room:
        size = (f"even {MIN_GARDEN_M2:.0f} m²" if not r.roof_m2 else
                f"{span} (5 to 10% of the roof)" if lo <= MIN_GARDEN_M2 else
                f"{span} (5 to 10% of the roof), or even {MIN_GARDEN_M2:.0f} m²")
    if r.spot is not None and r.straight_out:
        lines.append(f"A rain garden of {size} straight out from the "
                     f"downspout, at least {SETBACK_M:.0f} m from the house "
                     "and inside the lot line, could take it with an "
                     "extension leading the water there: the dashed circle "
                     "on the map. Adding it sets the extension.")
    elif r.spot is not None:
        lines.append(f"A rain garden of {size} where its water runs would "
                     f"catch it, at least {SETBACK_M:.0f} m from the house "
                     "and inside the lot line: the dashed circle on the map.")
    else:
        lines.append(f"There is no room for a rain garden of {size} at least "
                     f"{SETBACK_M:.0f} m from the house inside the lot line.")
    return lines


def _and(items: list) -> str:
    """"a", "a and b", "a, b and c"."""
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


#: What the Yard tab says under the offer, once: the guidance it rests on.
GUIDANCE = (f"Rain garden guides keep one at least {SETBACK_M:.0f} m from a "
            "house and size it at 5 to 10% of the roof that drains to it. "
            f"Send a downspout's water at least {DISCHARGE_M:.0f} m from the "
            "house, never onto a neighbour's yard. Have buried lines marked "
            "before you dig.")


def barrel_words(r: Runoff) -> str:
    """The Yard tab's offer of a rain barrel for one downspout, ``""`` when
    one is there already or there is no room for one."""
    if r.barrels or r.barrel_spot is None:
        return ""
    mm = barrel_mm(r.roof_m2)
    fills = (f": on this roof it fills in about the first {_mm(mm)} mm of a "
             "rain, so most of a storm still runs on" if mm is not None
             else "")
    return (f"A rain barrel at its foot would keep {BARREL_L:,.0f} litres "
            f"for watering in a dry week{fills}. Keep its lid on, or "
            "mosquitoes breed in it.")


def barrel_feature(r: Runoff) -> Optional[dict]:
    """The rain barrel :func:`barrel_spot` found for ``r``, as a placed
    object (``yard_patterns.object_features``), or ``None``."""
    if r.barrel_spot is None:
        return None
    from src import yard_patterns
    la, ln = r.barrel_spot
    return yard_patterns.object_features(
        _barrel_def(), [{"lat": la, "lng": ln, "bearing": 0.0}])[0]


def ring_for(spot: tuple, sides: int = 24) -> list:
    """A rain garden's outline at ``spot`` (``(lat, lng, radius_m)``), a
    closed ``[lng, lat]`` ring."""
    lat, lng, r = spot
    _to_xy, to_ll = _xy(lat, lng)
    pts = []
    for i in range(sides):
        t = i / sides * math.tau
        la, ln = to_ll(r * math.cos(t), r * math.sin(t))
        pts.append([ln, la])
    return pts + [pts[0]]


def find(results: list, key: str) -> Optional[Runoff]:
    return next((r for r in results or [] if r.key == key), None)

