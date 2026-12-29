"""
src/hollow.py — ground that is dug out, drawn as a map draws a hollow (V5.21,
F529; docs/plans/V5.21-a-second-park.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The owner, on the example park: "The path of water that currently has 2 wooden
path parts across I would like to be integrated into a proper rain garden/swale(?)
design that is more clear from the visual." On paper a swale was a thin grey
line, whatever width had been typed, and a rain garden a bed like any other.

So a swale is as wide as it is, and it and a rain garden have the sign a
surveyor's map has for a hollow: short ticks along the edge that point down into
it. They say that the ground goes down there, and not which way the water runs,
which a drawing does not know (the Water page does).

The map draws the same (``html/map/05k-hollows.js``, whose ``stripEdges`` and
``hollowTicks`` are :func:`edges` and :func:`ticks`; ``tests/test_hollows.py``
holds each pair equal). What is dug is ``yard_kinds.is_dug``'s to say.

Qt-free: metres in, metres out.
"""

from __future__ import annotations

import math

from src.geometry import in_ring, signed_area

#: A tick this often along an edge (m), or as often as a drawing can show.
EACH_M = 0.62
#: How far a tick goes in: a share of a swale's width; for a rain garden a share
#: of its area over its edge, and no more than this (m).
SWALE, GARDEN, MOST_M = 0.27, 0.34, 0.6
#: Every other tick is this much of the one before it.
SHORT = 0.55


def edges(line: list, wide: float) -> list:
    """The two edges of a strip ``wide`` metres across along ``line`` ([(x,
    y)]), each with the strip on its left: along its right side, and back down
    its left. A corner is mitred, up to twice the width."""
    pts = [p for i, p in enumerate(line)
           if not i or math.dist(p, line[i - 1]) > 1e-3]
    if len(pts) < 2 or wide <= 0:
        return []
    right, left, last = [], [], len(pts) - 1
    for i, b in enumerate(pts):
        a, c = pts[max(0, i - 1)], pts[min(last, i + 1)]
        u = (b[0] - a[0], b[1] - a[1]) if i else (c[0] - b[0], c[1] - b[1])
        v = (c[0] - b[0], c[1] - b[1]) if i < last else u
        lu, lv = math.hypot(*u), math.hypot(*v)
        nx, ny = u[1] / lu + v[1] / lv, -(u[0] / lu + v[0] / lv)
        long = math.hypot(nx, ny) or 1.0
        far = wide / 2 * min(2.0, 2 / long)
        right.append((b[0] + nx / long * far, b[1] + ny / long * far))
        left.insert(0, (b[0] - nx / long * far, b[1] - ny / long * far))
    return [right, left]


def ticks(edge: list, closed: bool, deep: float, each: float = EACH_M) -> list:
    """Ticks along ``edge``, whose hollow is on its left: ``[(from, to)]``, one
    long and one short in turn, ``each`` metres apart and ``deep`` long."""
    out, left, k = [], each / 2, 0
    pts = list(edge) + [edge[0]] if closed else list(edge)
    for a, b in zip(pts, pts[1:]):
        long = math.dist(a, b)
        if long < 1e-6:
            continue
        ux, uy = (b[0] - a[0]) / long, (b[1] - a[1]) / long
        while left < long:
            x, y = a[0] + ux * left, a[1] + uy * left
            d = deep * (SHORT if k % 2 else 1.0)
            out.append(((x, y), (x - uy * d, y + ux * d)))
            k, left = k + 1, left + each
        left -= long
    return out


def swale(line: list, wide: float, each: float = EACH_M) -> tuple:
    """A swale along ``line``: its outline as a closed ring, and its ticks."""
    sides = edges(line, wide)
    if not sides:
        return [], []
    ring = sides[0] + sides[1]
    return ring + ring[:1], [t for side in sides
                             for t in ticks(side, False, SWALE * wide, each)]


def garden(ring: list, each: float = EACH_M) -> list:
    """The ticks inside a rain garden's outline."""
    pts = list(ring[:-1] if len(ring) > 1 and ring[0] == ring[-1] else ring)
    if len(pts) < 3:
        return []
    area = signed_area(pts)
    if area < 0:
        pts.reverse()                              # the inside on the left
    round_it = sum(math.dist(a, b) for a, b in zip(pts, pts[1:] + pts[:1]))
    return ticks(pts, True, min(MOST_M, GARDEN * 2 * abs(area) / (round_it or 1)),
                 each)


def drawn(feature: dict, points: list, each: float = EACH_M) -> tuple:
    """``(ring, ticks)`` of a feature that is dug (``yard_kinds.is_dug``), whose
    line or outline is ``points`` in metres."""
    if (feature.get("geometry") or {}).get("type") != "LineString":
        return list(points), garden(points, each)
    wide = (feature.get("properties") or {}).get("width_m")
    try:
        return swale(points, float(wide or 1.5), each)
    except (TypeError, ValueError):
        return swale(points, 1.5, each)


def every(width_m: float) -> float:
    """How far apart the ticks of a drawing ``width_m`` of ground across are:
    never so near that they run together on the paper."""
    return max(EACH_M, width_m / 110.0)


def in_sight(marks: list, ring: list, others: list) -> list:
    """``marks`` of the hollow ``ring`` less those under something that lies on
    it: a smaller thing of ``others``, such as the deck across a swale."""
    size = abs(signed_area(ring))
    over = [o for o in others if abs(signed_area(o)) < size]
    return [m for m in marks if not any(in_ring(*m[0], o) for o in over)]
