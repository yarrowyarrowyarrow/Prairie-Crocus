"""
src/landing_check.py — where a placement landed, in words (F198, V3.05).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md: inform, never refuse.

The V2.98 review placed a row of four shrubs that came down half outside the
yard's boundary, on top of grasses and wildflowers, and nothing said so. V2.99's
footprint shows a placement's size *before* the click; this says what happened
*after* it: how many of the plants just placed are outside every drawn boundary,
and which sit inside another plant's circle.

It informs and never refuses. Overlap is often the design (a groundcover under
a shrub, bulbs through a mat), and a boundary drawn loosely is still the yard,
so the note says what is so and offers Undo; whether that is a problem is the
designer's to decide. A circle here is the one the map draws for a plant, half
its spacing (``html/map/03-plants.js``), so "inside its circle" means what the
person can see.

Qt-free; ``src/placement_bar_flow.py`` runs it after each placement.
"""

from __future__ import annotations

import math
from typing import Callable, Iterable, NamedTuple, Optional

#: The map's floor on a marker's radius, in metres (03-plants.js).
MIN_RADIUS_M = 0.05


class Landing(NamedTuple):
    placed: int                   # plants in this placement
    outside: int                  # of them, outside every boundary drawn
    on_top: list                  # [(new name, existing name)], each new once
    has_boundary: bool


def _metres(a_lat, a_lng, b_lat, b_lng) -> float:
    """Planar distance in metres by the cos-lat metric src/projection.py uses
    at yard scale."""
    k = 111320.0
    dx = (b_lng - a_lng) * k * math.cos(math.radians((a_lat + b_lat) / 2.0))
    dy = (b_lat - a_lat) * k
    return math.hypot(dx, dy)


def _inside(lat: float, lng: float, ring: list) -> bool:
    """Ray-casting point-in-polygon on a ``[[lat, lng], ...]`` ring."""
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        yi, xi = ring[i][0], ring[i][1]
        yj, xj = ring[j][0], ring[j][1]
        if (yi > lat) != (yj > lat):
            x_cross = xi + (lat - yi) * (xj - xi) / ((yj - yi) or 1e-15)
            if lng < x_cross:
                inside = not inside
        j = i
    return inside


def boundary_rings(project: dict) -> list:
    """Every property boundary as a ``[[lat, lng], ...]`` ring."""
    rings = []
    for f in (project or {}).get("features", []) or []:
        props = f.get("properties", {}) or {}
        geom = f.get("geometry", {}) or {}
        if (props.get("element_type") == "property_boundary"
                and geom.get("type") == "Polygon" and geom.get("coordinates")):
            rings.append([[pt[1], pt[0]] for pt in geom["coordinates"][0]])
    return rings


def check(new: Iterable[dict], existing: Iterable[dict], rings: list,
          radius_m: Callable[[object], float]) -> Landing:
    """Where the plants in ``new`` landed, against the plants already placed
    (``existing``) and the boundary ``rings``. Each plant is a placed-plant
    record (``plant_id``, ``common_name``, ``lat``, ``lng``); ``radius_m``
    gives a plant id's circle on the map."""
    new = [p for p in new if p.get("lat") is not None]
    existing = [p for p in existing if p.get("lat") is not None]
    outside = 0
    if rings:
        outside = sum(1 for p in new
                      if not any(_inside(p["lat"], p["lng"], r) for r in rings))
    on_top = []
    radii: dict = {}

    def r(pid):
        if pid not in radii:
            try:
                radii[pid] = max(float(radius_m(pid)), MIN_RADIUS_M)
            except (TypeError, ValueError):
                radii[pid] = MIN_RADIUS_M
        return radii[pid]

    for p in new:
        for q in existing:
            d = _metres(p["lat"], p["lng"], q["lat"], q["lng"])
            # One centre inside the other's drawn circle.
            if d < max(r(p.get("plant_id")), r(q.get("plant_id"))):
                on_top.append((p.get("common_name") or "a plant",
                               q.get("common_name") or "a plant"))
                break
    return Landing(len(new), outside, on_top, bool(rings))


def note(landing: Optional[Landing]) -> str:
    """One plain sentence for the placement bar, or ``""`` when nothing
    landed anywhere worth mentioning."""
    if landing is None or not landing.placed:
        return ""
    parts = []
    n = landing.placed
    if landing.outside:
        parts.append(f"all {n} landed outside the boundary"
                     if landing.outside == n and n > 1
                     else ("it landed outside the boundary" if n == 1
                           else f"{landing.outside} of {n} landed outside "
                                "the boundary"))
    if landing.on_top:
        k = len(landing.on_top)
        first = landing.on_top[0][1]
        if n == 1:
            parts.append(f"it sits inside {first}'s circle")
        elif k == 1:
            parts.append(f"1 sits inside {first}'s circle")
        else:
            others = len({b for _, b in landing.on_top}) - 1
            parts.append(f"{k} sit inside other plants' circles ({first}"
                         + (f" and {others} more)" if others else ")"))
    if not parts:
        return ""
    text = "; ".join(parts)
    return text[0].upper() + text[1:] + "."


def rust_words(new: Iterable[dict], existing: Iterable[dict], *,
               get_plant: Optional[Callable] = None) -> str:
    """The juniper rule's sentence (F169, V3.79, ``src/rust_hosts.py``) when
    the plants just placed bring a juniper and a saskatoon or hawthorn into
    one yard, else ``""``. Placed-plant records carry no scientific name, so
    each kind is read once from the catalogue."""
    from src import rust_hosts
    if get_plant is None:
        from src.db.plants import get_plant
    rows: dict = {}

    def row(p):
        pid = p.get("plant_id")
        if pid not in rows:
            try:
                rows[pid] = get_plant(pid) or {}
            except Exception:                              # noqa: BLE001
                rows[pid] = {}
        return rows[pid]
    added = rust_hosts.sides(row(p) for p in new)
    if not added:
        return ""
    every = [row(p) for p in list(new) + list(existing)]
    return rust_hosts.risk(every)


def rain_garden_words(new: Iterable[dict], features, *,
                      get_plant: Optional[Callable] = None) -> str:
    """What the bar says when plants just placed are in a rain garden and
    would not live there (F281, V3.86), else ``""``. A rain garden's floor
    holds a roof's water for a day after a storm, so a plant not recorded for
    wet ground drowns there; the whole garden is dry for weeks between
    storms, so a plant that needs standing water dries out anywhere in it.
    Plan My Yard plants a rain garden by these rules
    (``src/rain_garden_planting.py``); a person placing by hand is told,
    never refused. Placed-plant records carry no water needs, so each kind is
    read once from the catalogue."""
    from src import rain_garden_planting as rg
    from src.zoning import needs_standing_water
    try:
        rings = rg.gardens(features)
    except Exception:                                      # noqa: BLE001
        return ""
    new = [p for p in new if p.get("lat") is not None]
    if not rings or not new:
        return ""
    if get_plant is None:
        from src.db.plants import get_plant
    rows: dict = {}

    def row(p):
        pid = p.get("plant_id")
        if pid not in rows:
            try:
                rows[pid] = get_plant(pid) or {}
            except Exception:                              # noqa: BLE001
                rows[pid] = {}
        return rows[pid]

    drown, dry, rim_ok = [], [], True
    for p in new:
        try:
            zone = next((z for z in (rg.zone_at(r, p["lat"], p["lng"])
                                     for r in rings) if z), None)
        except Exception:                                  # noqa: BLE001
            return ""                     # no shapely: nothing to say
        if zone is None:
            continue
        rec = row(p)
        name = p.get("common_name") or rec.get("common_name") or "a plant"
        if needs_standing_water(rec):
            dry.append(name)
        elif zone == rg.FLOOR and rg.zone_of(rec) != rg.FLOOR:
            drown.append(name)
            rim_ok = rim_ok and rg.zone_of(rec) == rg.RIM
    parts = []
    if drown:
        k, n = len(drown), len(new)
        who = ("It" if n == 1 else f"All {k}" if k == n
               else f"{k} of {n}")
        kinds = _and(drown)
        one = len(set(drown)) == 1
        parts.append(
            f"{who} landed in the rain garden's floor, where water stands "
            f"after a storm, and {kinds} {'is' if one else 'are'} not "
            f"recorded for wet ground: {'it' if k == 1 else 'they'} would "
            "drown there."
            + (f" The rim suits {'it' if k == 1 else 'them'}." if rim_ok
               else ""))
    if dry:
        one = len(set(dry)) == 1
        parts.append(
            f"{_and(dry)} {'needs' if one else 'need'} standing water, and a "
            "rain garden is dry for weeks between storms: a pond suits "
            f"{'it' if len(dry) == 1 else 'them'}.")
    return " ".join(parts)


def _and(names: list) -> str:
    """Each name once, in the order placed: "A", "A and B", "A, B and C"."""
    names = list(dict.fromkeys(names))
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]
