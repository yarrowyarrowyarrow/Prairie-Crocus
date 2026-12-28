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
- :func:`hull` is the convex outline round some points (V5.13), without
  shapely: a yard's outline and the bed drawn past it.
- :func:`join_lines` joins pieces into whole lines wherever their ends share
  a name, whichever way each runs (V4.43, F387): every contour the app draws,
  the City's bare ground's and the coarse heights' alike, is joined by it.

Pure Python, no projection: a point is inside the same ring whether or not
the plane is distorted.
"""

from __future__ import annotations

from collections import deque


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


def hull(points) -> list:
    """The convex outline round ``points``, pairs in any one plane, as a list
    of them (Andrew's two chains, along ``a`` and back)."""
    pts = sorted(set((float(a), float(b)) for a, b in points))
    if len(pts) < 3:
        return pts

    def chain(run) -> list:
        out: list = []
        for p in run:
            while len(out) > 1 and (
                    (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                    - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return chain(pts) + chain(pts[::-1])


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


def ring_within(points, width: float, height: float) -> list:
    """The part of a ring that lies in the frame ``(0, 0, width, height)``, as
    points; nothing where none of it does. For a drawing's own corner of a
    larger thing (``plan_drawing``), so a concave ring cut in two comes back as
    one joined along the frame's edge."""
    out = [(float(x), float(y)) for x, y in points]
    if len(out) > 1 and out[0] == out[-1]:
        out.pop()
    for axis, edge, keep in ((0, 0.0, 1), (0, width, -1),
                             (1, 0.0, 1), (1, height, -1)):
        ring, out = out, []
        for a, b in zip(ring, ring[1:] + ring[:1]):
            in_a, in_b = ((p[axis] - edge) * keep >= 0 for p in (a, b))
            if in_a:
                out.append(a)
            if in_a != in_b:
                t = (edge - a[axis]) / (b[axis] - a[axis])
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out if len(out) >= 3 else []


def join_lines(segments) -> list:
    """Pieces ``((name, point), (name, point))`` joined into whole lines of
    points wherever their ends share a name, whichever way each runs; a ring
    comes back with its first point last.

    A name says where two pieces meet. A contour's is the grid edge it
    crosses (``terrain.marching_squares``, ``city_ground._segments``): two
    cells share an edge, so a line never forks, and two crossings at one spot
    (a level exactly on a corner's height) stay apart, as matching on the
    points would not keep them. Written for the City's bare ground in V4.38
    (``city_ground.join``, F342) and moved here in V4.43 (F387), when the
    other contours stopped being joined only end to start: the marching
    squares' table runs complementary cases the same way round, so a line's
    pieces point whichever way their cells say, and a ramp's one line came
    back in 25."""
    ends: dict = {}
    for i, ((n0, _p0), (n1, _p1)) in enumerate(segments):
        ends.setdefault(n0, []).append((i, 0))
        ends.setdefault(n1, []).append((i, 1))
    used = [False] * len(segments)
    lines = []
    for i, seg in enumerate(segments):
        if used[i]:
            continue
        used[i] = True
        line = deque(seg)
        for at_tail in (True, False):
            while True:
                name = line[-1][0] if at_tail else line[0][0]
                nxt = None
                for j, e in ends.get(name, ()):
                    if not used[j]:
                        nxt = (j, e)
                        break
                if nxt is None:
                    break
                j, e = nxt
                used[j] = True
                if at_tail:
                    line.append(segments[j][1 - e])
                else:
                    line.appendleft(segments[j][1 - e])
        lines.append([p for _n, p in line])
    return lines
