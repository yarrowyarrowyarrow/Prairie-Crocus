"""
yard_footprints.py — where a thing of a yard lies on the map, and how big it is:
its outline, a line's strip, an area in square metres, a length in metres (out
of ``yard_kinds.py`` in V5.22, which hands all of it on).

What a kind *is* stays in ``yard_kinds.KINDS``. This reads a feature's geometry
and its own sizes, never its kind. Rings and lines are ``[lng, lat]``, as
GeoJSON has them; metres are ``src/projection.py``'s cosLat model.

Qt-free, DB-free and network-free.
"""

from __future__ import annotations

import math
from typing import Optional

from src.projection import M_PER_DEG_LAT

_M_PER_DEG = M_PER_DEG_LAT
#: A round thing's outline has this many sides.
_CIRCLE_SIDES = 32


def footprint_ring(feature: dict, past: float = 0.0) -> Optional[list]:
    """The feature's outline as a closed ring of ``[lng, lat]``: a drawn
    area's own ring, or a placed structure's as the 2D map draws it (a circle
    of ``size_m`` for a circle or an ellipse, otherwise a rectangle ``size_m``
    north-south by ``width_m`` east-west, ``src/scene_structures.footprint``),
    ``past`` metres bigger all round. ``None`` for a line or anything else."""
    geom = (feature or {}).get("geometry") or {}
    props = (feature or {}).get("properties") or {}
    if geom.get("type") == "Polygon":
        ring = (geom.get("coordinates") or [None])[0]
        return ring if ring and len(ring) >= 3 else None
    if props.get("element_type") != "structure" or geom.get("type") != "Point":
        return None
    coords = geom.get("coordinates") or []
    if len(coords) < 2:
        return None
    from src.scene_structures import footprint
    fp = footprint(props)
    lng0, lat0 = float(coords[0]), float(coords[1])
    kx = _M_PER_DEG * (math.cos(math.radians(lat0)) or 1e-9)
    if fp["shape"] in ("circle", "ellipse"):
        r = fp["size_m"] / 2.0 + past
        pts = [(r * math.cos(t), r * math.sin(t))
               for t in (i / _CIRCLE_SIDES * math.tau
                         for i in range(_CIRCLE_SIDES))]
    else:
        hn, he = fp["size_m"] / 2.0 + past, fp["width_m"] / 2.0 + past
        b = math.radians(fp.get("bearing_deg") or 0.0)
        cb, sb = math.cos(b), math.sin(b)
        # Turned clockwise from north, as the map turns it (V3.72).
        pts = [(e * cb + n * sb, -e * sb + n * cb)
               for e, n in ((-he, -hn), (he, -hn), (he, hn), (-he, hn))]
    ring = [[lng0 + e / kx, lat0 + n / _M_PER_DEG] for e, n in pts]
    return ring + [ring[0]]


def footprint_rings(feature: dict) -> list:
    """The ground a feature covers, as rings: an area's or a placed
    structure's one (:func:`footprint_ring`), or a line's strip, one
    rectangle a segment at its ``width_m`` (V3.72: a swale drawn as a line is
    still ground the planner keeps out of, as its placed rectangle was)."""
    ring = footprint_ring(feature)
    if ring:
        return [ring]
    geom = (feature or {}).get("geometry") or {}
    props = (feature or {}).get("properties") or {}
    if geom.get("type") != "LineString":
        return []
    return line_strips(geom.get("coordinates") or [],
                       float(props.get("width_m") or 1.0))


def line_strips(pts: list, width_m: float) -> list:
    """A ``[lng, lat]`` line as closed rings, one rectangle a segment,
    ``width_m`` across."""
    half = float(width_m) / 2.0
    out = []
    for a, b in zip(pts, pts[1:]):
        kx = _M_PER_DEG * math.cos(math.radians((a[1] + b[1]) / 2.0))
        de, dn = (b[0] - a[0]) * kx, (b[1] - a[1]) * _M_PER_DEG
        length = math.hypot(de, dn)
        if length <= 0:
            continue
        ue, un = -dn / length * half, de / length * half      # across it
        corners = [(a, 1), (b, 1), (b, -1), (a, -1)]
        ring = [[p[0] + s * ue / kx, p[1] + s * un / _M_PER_DEG]
                for p, s in corners]
        out.append(ring + [ring[0]])
    return out


def ring_area_m2(ring: list) -> float:
    """A ``[lng, lat]`` ring's area in square metres (the shoelace formula
    over the cosLat metric, ``src/projection.py``'s default)."""
    if not ring or len(ring) < 3:
        return 0.0
    lat0 = sum(p[1] for p in ring) / len(ring)
    kx = _M_PER_DEG * math.cos(math.radians(lat0))
    from src.geometry import signed_area
    return abs(signed_area((p[0] * kx, p[1] * _M_PER_DEG) for p in ring))


def line_length_m(points: list) -> float:
    """A ``[lng, lat]`` line's length in metres."""
    total = 0.0
    for a, b in zip(points or [], (points or [])[1:]):
        kx = _M_PER_DEG * math.cos(math.radians((a[1] + b[1]) / 2.0))
        total += math.hypot((b[0] - a[0]) * kx, (b[1] - a[1]) * _M_PER_DEG)
    return total
