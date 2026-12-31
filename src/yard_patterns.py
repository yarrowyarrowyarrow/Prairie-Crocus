"""
yard_patterns.py — several yard things put down at once (V3.82, F290).

Design principle P1 — see docs/DESIGN_PHILOSOPHY.md.

The owner (V3.77): "The yard features, I'd like to be able to place multiple,
like a row of raised beds for instance. Or a fill area of bee logs. Basically,
bring over the placement options from plants/communities." Until V3.82 an
object stayed armed, one click each, and an area was one outline a press.

The Yard tab now offers the plants' patterns for an object and for an area
placed as a rectangle or a circle: **One**, **A row**, **A grid**, **A circle**
and **Fill an area**, spaced at the thing's own size plus a gap the person
sets. Since V4.37 (F375, the owner: "ability to place a half circle (this can
be added within the circle option)") a circle of things can go half way round
(:data:`ARCS`), and an area placed as a circle can be half of one
(:func:`half_circle`). A row, a grid and a circle are laid out on the map
(``html/map/05f-yardpatterns.js``, which draws them under the cursor before the
second click) and arrive here as points; Fill an area arrives as the outline
drawn, and :func:`fill_positions` lays it out. Either way :func:`features` makes
the lot, which the flow adds as **one undo step and one placement group**.

The outlines are the map's: a rectangle ``length`` along its bearing (clockwise
from north) by ``width``, as ``_structureCorners`` draws one, and a circle
``across`` wide. Qt-free, network-free; plain cosLat arithmetic, as the map's.
"""

from __future__ import annotations

import math
import uuid
from typing import Iterable, Optional

from src import yard_kinds
from src.geometry import point_in_ring
from src.projection import M_PER_DEG_LAT

#: The patterns, in the Yard tab's order: (key, words).
PATTERNS = (("single", "One"), ("row", "A row"), ("grid", "A grid"),
            ("circle", "A circle"), ("fill", "Fill an area"))
#: How a row of rectangles lies: each one's long side along the row, or
#: across it (a row of raised beds side by side).
TURNS = (("along", "Along the row"), ("across", "Across the row"))
#: How far round a circle of things goes (V4.37, F375): (key, words). A half
#: circle's middle is toward the second click.
ARCS = (("", "All the way round"), ("half", "Half way round"))
#: An area placed as a circle: all of it, or half (R turns it on the map).
CIRCLE_PARTS = ((False, "Whole circle"), (True, "Half circle"))
#: The gap between two of them a pattern starts with, metres: a path's width
#: between raised beds, a stated guess the person changes.
GAP_M = 0.6
#: More than this many in one go is not a yard (a fill of an outline drawn
#: round a whole block at a 0 m gap), and is not put down.
MAX_ITEMS = 300
_CIRCLE_SIDES = 32
_M_PER_DEG = M_PER_DEG_LAT


def _kx(lat: float) -> float:
    return _M_PER_DEG * (math.cos(math.radians(lat)) or 1e-9)


def rectangle(lat: float, lng: float, length_m: float, width_m: float,
              bearing_deg: float = 0.0) -> list:
    """A closed ``[lng, lat]`` ring: ``length_m`` along ``bearing_deg``
    (clockwise from north) by ``width_m``, centred on ``(lat, lng)``, the
    corners the map's ``_structureCorners`` draws."""
    b = math.radians(bearing_deg or 0.0)
    cb, sb = math.cos(b), math.sin(b)
    hn, he = length_m / 2.0, width_m / 2.0
    kx = _kx(lat)
    ring = []
    for e0, n0 in ((-he, -hn), (he, -hn), (he, hn), (-he, hn)):
        e = e0 * cb + n0 * sb
        n = -e0 * sb + n0 * cb
        ring.append([lng + e / kx, lat + n / _M_PER_DEG])
    return ring + [list(ring[0])]


def circle(lat: float, lng: float, across_m: float) -> list:
    """A closed ``[lng, lat]`` ring ``across_m`` wide, as the map draws a
    circle placed whole (``areaOutline``)."""
    r = across_m / 2.0
    kx = _kx(lat)
    ring = []
    for i in range(_CIRCLE_SIDES):
        a = 2 * math.pi * i / _CIRCLE_SIDES
        ring.append([lng + r * math.sin(a) / kx,
                     lat + r * math.cos(a) / _M_PER_DEG])
    return ring + [list(ring[0])]


def half_circle(lat: float, lng: float, across_m: float,
                bearing_deg: float = 0.0) -> list:
    """A closed ``[lng, lat]`` ring: half a circle ``across_m`` wide about
    ``(lat, lng)``, the middle of the box it fills, its straight side behind
    and its round side toward ``bearing_deg`` (clockwise from north). The
    map's ``halfCircleOutline`` (V4.37, F375), point for point."""
    r = across_m / 2.0
    half = _CIRCLE_SIDES // 2
    b = math.radians(bearing_deg or 0.0)
    cb, sb = math.cos(b), math.sin(b)
    kx = _kx(lat)
    ring = []
    for i in range(half + 1):
        t = math.pi * i / half
        e0, n0 = r * math.cos(t), r * math.sin(t) - r / 2.0
        ring.append([lng + (e0 * cb + n0 * sb) / kx,
                     lat + (-e0 * sb + n0 * cb) / _M_PER_DEG])
    return ring + [list(ring[0])]


def fill_positions(ring: list, length_m: float, width_m: float,
                   gap_m: float = GAP_M, *, round_: bool = False) -> list:
    """Where things ``length_m`` north-south by ``width_m`` east-west go to
    fill the ``[lng, lat]`` outline ``ring``, a ``gap_m`` apart, every one
    wholly inside: ``[(lat, lng), ...]`` in rows south to north, at most
    :data:`MAX_ITEMS`. A round thing (``round_``) is ``length_m`` across."""
    pts = [(p[1], p[0]) for p in ring or []]
    if len(pts) < 3 or length_m <= 0 or width_m <= 0:
        return []
    lat0 = sum(p[0] for p in pts) / len(pts)
    kx = _kx(lat0)
    south, north = min(p[0] for p in pts), max(p[0] for p in pts)
    west, east = min(p[1] for p in pts), max(p[1] for p in pts)
    step_n = (length_m + max(0.0, gap_m)) / _M_PER_DEG
    step_e = (width_m + max(0.0, gap_m)) / kx
    hn, he = length_m / 2.0 / _M_PER_DEG, width_m / 2.0 / kx
    # Centred in the box, so a fill sits evenly in its outline.
    n_rows = max(1, int((north - south - 2 * hn) / step_n) + 1)
    n_cols = max(1, int((east - west - 2 * he) / step_e) + 1)
    lat_s = (south + north) / 2.0 - (n_rows - 1) * step_n / 2.0
    lng_w = (west + east) / 2.0 - (n_cols - 1) * step_e / 2.0
    out = []
    for r in range(n_rows):
        for c in range(n_cols):
            lat, lng = lat_s + r * step_n, lng_w + c * step_e
            if round_:
                corners = [(lat + hn * math.cos(a), lng + he * math.sin(a))
                           for a in (i * math.pi / 4 for i in range(8))]
            else:
                corners = [(lat + dn, lng + de) for dn in (-hn, hn)
                           for de in (-he, he)]
            if all(point_in_ring(la, ln, ring) for la, ln in corners + [(lat, lng)]):
                out.append((lat, lng))
                if len(out) >= MAX_ITEMS:
                    return out
    return out


def _group_id() -> str:
    from src.project import new_placement_group_id
    return new_placement_group_id()


def object_features(struct_def: dict, items: Iterable, *,
                    group_id: Optional[str] = None) -> list:
    """A placed object at each of ``items`` (``{lat, lng, bearing}``), as
    ``map_events._on_structure_placed`` stores one, turned to its bearing and
    sharing one placement group."""
    group_id = group_id or _group_id()
    out = []
    for it in items:
        sd = dict(struct_def)
        props = {"element_type": "structure", "struct_id": sd.get("id"),
                 "name": sd.get("name", ""), "size_m": sd.get("size_m"),
                 "struct_def": sd, "placement_group_id": group_id}
        bearing = float(it.get("bearing") or 0.0) % 360.0
        if bearing:
            props["bearing_deg"] = round(bearing, 1)
        out.append({"type": "Feature",
                    "geometry": {"type": "Point",
                                 "coordinates": [float(it["lng"]),
                                                 float(it["lat"])]},
                    "properties": props})
    return out


def area_features(config: dict, items: Iterable, *,
                  group_id: Optional[str] = None) -> list:
    """A drawn area of the Yard kind in ``config`` (the shape tool's
    configuration, with ``place`` and its sizes) at each of ``items``, as
    ``map_events._on_shape_complete`` stores one, sharing a placement
    group."""
    group_id = group_id or _group_id()
    kind = config.get("kind") or "custom"
    opts = {k: v for k, v in config.items()
            if k not in ("place", "pattern", "kind")}
    out = []
    for it in items:
        lat, lng = float(it["lat"]), float(it["lng"])
        if config.get("place") == "circle" and config.get("place_half"):
            ring = half_circle(lat, lng,
                               float(config.get("place_across_m") or 3.0),
                               float(it.get("bearing") or 0.0))
        elif config.get("place") == "circle":
            ring = circle(lat, lng, float(config.get("place_across_m") or 3.0))
        else:
            ring = rectangle(lat, lng,
                             float(config.get("place_length_m") or 3.0),
                             float(config.get("place_width_m") or 2.0),
                             float(it.get("bearing") or 0.0))
        props = yard_kinds.drawn_props(kind, **opts)
        props.update({"shape_id": f"shape_{uuid.uuid4().hex[:12]}",
                      "label": config.get("label") or "",
                      "area_m2": round(yard_kinds.ring_area_m2(ring), 1),
                      "placement_group_id": group_id})
        if props.get("element_type") == "canopy_footprint":
            from src.osm_features import ring_radius_m
            props["canopy_radius_m"] = max(0.5, ring_radius_m(ring))
        out.append({"type": "Feature",
                    "geometry": {"type": "Polygon", "coordinates": [ring]},
                    "properties": props})
    return out


def footprint(config: dict, struct_def: Optional[dict] = None) -> tuple:
    """``(length_m, width_m, round)`` of one thing: an object's map footprint
    (``size_m`` north-south by ``width_m``; a circle for a round object) or an
    area placed as a rectangle or a circle."""
    if struct_def is not None:
        size = float(struct_def.get("size_m") or 1.0)
        shape = struct_def.get("shape") or "rectangle"
        if shape in ("circle", "ellipse", "spiral", "keyhole"):
            return size, size, True
        return size, float(struct_def.get("width_m") or size), False
    if (config or {}).get("place") == "circle":
        across = float(config.get("place_across_m") or 3.0)
        if config.get("place_half"):        # the box a half circle fills
            return across / 2.0, across, False
        return across, across, True
    return (float((config or {}).get("place_length_m") or 3.0),
            float((config or {}).get("place_width_m") or 2.0), False)


def words(n: int, name: str) -> str:
    """The status line after a lot is put down."""
    name = (name or "thing").lower()
    return (f"Placed {n} {name}{'s' if n != 1 and not name.endswith('s') else ''}"
            f" as one group: Ctrl+Z takes them all back.")
