"""
geometry.py — Shared 2-D geometry helpers (Qt-free, no external deps).

**The one point-in-polygon test and the one ring area** (V3.93, C6 of the
V3.90 plan). Until then thirteen modules carried a ray-casting test of their
own and six a shoelace sum: each a place for two parts of the app to disagree
about whether a point is inside a bed. Extracted from ``src/ecoregion.py`` in
V1.48, it backs everything that asks now.

- :func:`in_ring` works in any plane and either axis order, so long as the
  point and the ring agree: ``(x, y)`` metres, ``(lat, lng)`` or ``(lng,
  lat)``. A ray cast along one axis gives the same answer as one cast along
  the other, so swapping both changes nothing.
- :func:`point_in_ring` and :func:`point_in_polygon` take a **GeoJSON** ring
  (``[lng, lat]`` pairs) or polygon (``[exterior, *holes]``) with the point as
  ``(lat, lng)``, the order the rest of the app passes it.
- :func:`ring_box` is the padded box a point must be in to be inside a ring
  (V4.25), for a caller testing many points against many rings: test the box,
  then the ring.
- :func:`signed_area` is the shoelace sum over planar points. Projecting a
  ``[lng, lat]`` ring to metres first is the caller's (``src/projection.py``,
  or ``yard_kinds.ring_area_m2``), because one of them must match the map's
  own JavaScript.

Pure Python, no projection: a point is inside the same ring whether or not
the plane is distorted.
"""

from __future__ import annotations


def in_ring(a: float, b: float, ring) -> bool:
    """Whether the point ``(a, b)`` is inside ``ring``, a sequence of ``(a,
    b)`` pairs in the same order as the point (extra values in a pair, a
    height, are ignored). Open or closed, either winding.

    Casts a ray from the point along ``+a`` and counts the edges it crosses:
    odd is inside. An edge is crossed only when its ends lie on either side of
    the point's ``b``, so a flat edge is never divided by zero."""
    inside = False
    n = len(ring)
    if n < 3:
        return False
    j = n - 1
    for i in range(n):
        ai, bi = ring[i][0], ring[i][1]
        aj, bj = ring[j][0], ring[j][1]
        if ((bi > b) != (bj > b)) and (
                a < (aj - ai) * (b - bi) / (bj - bi) + ai):
            inside = not inside
        j = i
    return inside


#: How far outside its ring's box :func:`ring_box` still sends a point to
#: :func:`in_ring` (V4.25): a micrometre in metres, about 11 cm in degrees.
#: A crossing ``in_ring`` computes lies between its edge's ends up to a few
#: units in the last place (nanometres even at a UTM northing), far inside
#: this. A wider pad only sends more points to the exact test.
RING_BOX_PAD = 1e-6


def ring_box(ring, pad: float = RING_BOX_PAD
             ) -> tuple[float, float, float, float]:
    """The box a point must be in to be inside ``ring``, as ``(min_a, min_b,
    max_a, max_b)`` in the ring's own plane and order (:func:`in_ring`'s),
    widened by ``pad`` on every side (V4.25, F338).

    A point outside it is outside the ring: no edge straddles its ``b``, or
    every crossing lies on one side of its ``a`` (an even number of them when
    all are ahead, since a closed ring crosses a line an even number of times).
    So a caller testing many points against many rings tests the box first and
    walks a ring only for the points in its box, with :func:`in_ring`'s answer.
    Raises ValueError on an empty ring."""
    if not ring:
        raise ValueError("empty ring")
    a = [p[0] for p in ring]
    b = [p[1] for p in ring]
    return (min(a) - pad, min(b) - pad, max(a) + pad, max(b) + pad)


def point_in_ring(lat: float, lng: float, ring: list[list[float]]) -> bool:
    """``(lat, lng)`` inside a GeoJSON ring of ``[lng, lat]`` pairs."""
    return in_ring(lng, lat, ring)


def point_in_polygon(lat: float, lng: float,
                     polygon: list[list[list[float]]]) -> bool:
    """GeoJSON Polygon = exterior ring + zero or more holes. Inside =
    point in the exterior ring AND not in any hole."""
    if not polygon:
        return False
    exterior = polygon[0]
    if not point_in_ring(lat, lng, exterior):
        return False
    for hole in polygon[1:]:
        if point_in_ring(lat, lng, hole):
            return False
    return True


def ring_bbox(ring: list[list[float]]) -> tuple[float, float, float, float]:
    """Bounding box of a [lng, lat] ring as ``(min_lat, min_lng, max_lat,
    max_lng)``. Raises ValueError on an empty ring."""
    if not ring:
        raise ValueError("empty ring")
    lngs = [p[0] for p in ring]
    lats = [p[1] for p in ring]
    return (min(lats), min(lngs), max(lats), max(lngs))


def signed_area(points) -> float:
    """The shoelace area of a planar ring of ``(x, y)`` points, open or
    closed: positive when they run anticlockwise. ``abs()`` it for a size."""
    pts = list(points)
    return sum(p[0] * q[1] - q[0] * p[1]
               for p, q in zip(pts, pts[1:] + pts[:1])) / 2.0
