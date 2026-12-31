"""
src/scene_seams.py: the ground between two drawn areas that were meant to meet
(V4.94, F403).

Design principle P9 (uncertainty is a feature: never false precision). See
docs/DESIGN_PHILOSOPHY.md.

The owner, 25 December 2026, of the example park: *"There's a discrepency in the
map and the 3d"*. That was the sidewalk; the pictures taken to cure it showed
another. The park's beds and paths lie side by side on the map, and by the
numbers they miss each other by four to twenty centimetres, as shapes drawn by
hand do. What is left between them is the outline's inside, which is lawn
(D3), so in 3D every bed was edged with a hand's breadth of mown grass, and
beds drawn as one were cut up by lines of it: 34 m² of the park.

Nobody keeps a strip of lawn no mower fits on. So a gap narrower than
:data:`SEAM_M` is the drawing's and not the yard's, and what lies beside it
reaches across: a bed before a path, so that a path keeps the width it was drawn
at. Up to a wall, a fence and the outline's own edge as well.

**It is a picture and nothing else.** Every drawn area is as it was, and so is
every number made from one. These are pieces of ground of their own, laid over
the lawn and under all that is drawn, and marked ``base`` as the lawn is: what
is in one is not in a drawn area.

Qt-free, DB-free, network-free. Without shapely there are none, and the gaps are
lawn as they were.
"""

from __future__ import annotations

from functools import lru_cache

from src import yard_kinds

#: The widest gap that is the drawing's, in metres: the narrowest of the push
#: mowers cuts a strip a little wider.
SEAM_M = 0.3
#: How far anything reaches: across the widest of them, corner to corner.
REACH_M = SEAM_M * 1.42
#: How far a piece goes in under what is beside it, so that no line of lawn is
#: left by rounding.
UNDER_M = 0.02
#: Pieces smaller than this are left, in m²: they are corners, not strips.
LEAST_M2 = 0.004

#: A lawn is there already, and a gap beside one that was drawn is its edge.
LAWNS = ("lawn",)
#: What stays where it was drawn: a lawn, water, what lies on something else,
#: a colour a person chose, and what is drawn as a line (a swale, whose run is
#: taken out below). (And soil at a raised bed's top.)
STAYS = LAWNS + ("water", "leaves", "bare", "custom") + tuple(
    k.look for k in yard_kinds.KINDS if k.verb == yard_kinds.LINE and k.look)


def _reaching() -> tuple:
    """What reaches across, by the looks the table of kinds has
    (``src/yard_kinds.py``): what is laid, the loose before the hard; and what
    is planted, which is the rest of what is drawn as an area."""
    look = lambda key: yard_kinds.BY_KEY[key].look                    # noqa: E731
    hard = yard_kinds.PAVED_SURFACES
    laid = tuple(dict.fromkeys([s for s in yard_kinds.MATERIAL_LOOKS.values() if s not in hard]
                               + [look("path"), *hard, look("patio"), look("deck")]))
    return laid, tuple(dict.fromkeys(k.look for k in yard_kinds.KINDS if k.verb == yard_kinds.AREA
                                     and k.look and k.look not in laid + STAYS))


#: What is planted reaches first, and then what is laid; but where there is
#: paving on both sides of a gap, the paving does.
PAVED, PLANTED = _reaching()


def seams(rows: list, boundary_xy, buildings=(), lines=()) -> list:
    """The pieces of ground for ``rows`` (:func:`src.scene_site.surfaces`),
    ``[{kind, ring, base}]``, in the order they are laid."""
    if not boundary_xy or len(boundary_xy) < 3:
        return []
    areas = tuple((r["kind"], bool(r.get("lift_m")), tuple(map(tuple, r["ring"])))
                  for r in rows if not r.get("base") and len(r.get("ring") or ()) >= 3)
    if not areas:
        return []
    solid = tuple(tuple(map(tuple, b["ring"])) for b in buildings or ()
                  if b.get("kind") != "canopy" and len(b.get("ring") or ()) >= 3)
    runs = tuple((tuple(map(tuple, ln["points"])), float(ln.get("width_m") or 0.0))
                 for ln in lines or () if len(ln.get("points") or ()) >= 2)
    return [{"kind": kind, "ring": [list(p) for p in ring], "base": True}
            for kind, ring in _pieces(areas, tuple(map(tuple, boundary_xy)), solid, runs)]


@lru_cache(maxsize=4)
def _pieces(areas: tuple, outline: tuple, solid: tuple, runs: tuple) -> tuple:
    """``((kind, ring), …)``. Kept: no month and no year changes any of it."""
    try:
        from shapely.geometry import LineString, Polygon
        from shapely.ops import unary_union
    except ImportError:                                     # pragma: no cover
        return ()
    shape = lambda ring: Polygon(ring).buffer(0)                      # noqa: E731
    yard = shape(outline)
    drawn = [(kind, lifted, shape(ring)) for kind, lifted, ring in areas]
    there = unary_union([g for kind, _lifted, g in drawn if kind not in LAWNS]
                        + [shape(ring) for ring in solid]
                        + [LineString(pts).buffer(max(0.01, width / 2), cap_style="flat") for pts, width in runs])
    left = yard.difference(there)
    half = SEAM_M / 2
    # What a disc of that width fits into is lawn; the rest is too narrow for it. (Mitred, so that a lawn keeps its corners.)
    wide = left.buffer(-half, join_style="mitre").buffer(half + 1e-6, join_style="mitre")
    gaps = left.difference(wide)
    for kind, _lifted, g in drawn:
        if kind in LAWNS:
            gaps = gaps.difference(g.buffer(REACH_M))
    paving = unary_union([g for kind, lifted, g in drawn if kind in PAVED and not lifted])
    paved = paving.buffer(half, join_style="mitre").buffer(-half, join_style="mitre")
    out = []

    def reach(kinds, of):
        """What each of ``kinds`` in turn reaches of ``of``, laid; and what none of them does."""
        for kind in kinds:
            mine = [g.buffer(REACH_M) for k, lifted, g in drawn if k == kind and not lifted]
            if not mine or of.is_empty:
                continue
            mine = unary_union(mine)
            for piece in _polygons(of.intersection(mine)):
                if piece.area >= LEAST_M2:
                    out.extend((kind, ring) for ring in _rings(piece.buffer(UNDER_M, join_style="mitre").intersection(yard)))
            of = of.difference(mine)
        return of
    left = reach(PAVED, gaps.intersection(paved))
    reach(PAVED, reach(PLANTED, unary_union([gaps.difference(paved), left])))
    return tuple(out)


def _polygons(g) -> list:
    if g.geom_type == "Polygon":
        return [g]
    return [p for part in getattr(g, "geoms", ()) for p in _polygons(part)]


def _rings(g) -> list:
    """``g`` as open rings to the centimetre. A piece that goes round something is
    cut through it: a surface is one ring and has no holes."""
    from shapely.geometry import box
    out = []
    for p in _polygons(g):
        if p.interiors:
            x0, y0, x1, y1 = p.bounds
            at = p.interiors[0].centroid.x            # (and the two go in under each other)
            out += _rings(p.intersection(box(x0 - 1, y0 - 1, at + UNDER_M, y1 + 1)))
            out += _rings(p.intersection(box(at, y0 - 1, x1 + 1, y1 + 1)))
            continue
        ring = [(round(x, 2), round(y, 2)) for x, y in p.exterior.coords[:-1]]
        ring = [q for i, q in enumerate(ring) if q != ring[i - 1]]
        if len(ring) >= 3:
            out.append(tuple(ring))
    return out
