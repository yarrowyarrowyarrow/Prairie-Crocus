"""
yard_sketch.py — the yard from above in a few flat shapes, for the Design
tab's small pictures (F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

"1,230 of 1,548 m²" does not say *where* the bare ground is, and "the farthest
plant is 61 m away" does not say which plants a hose misses. This is the same
lot the PDF's height map draws (``height_map.build_height_map``: one drawing of
a yard, not two), with the two things those sentences are about put on it: the
ground the plants are meant to cover (``yard_overview.local_area``) and the
spigots on the map.

Qt-free: metres, with ``y`` down the page as a painter counts it (north is up).
``yard_sketch_view`` draws it.
"""

from __future__ import annotations

from typing import Callable, NamedTuple, Optional


class Sketch(NamedTuple):
    """A yard from above, in metres from its north-west corner."""
    width_m: float = 0.0
    height_m: float = 0.0
    lot: tuple = ()             # ((x, y), …) the outline
    ground: tuple = ()          # ((outer ring, hole, …), …) to be planted
    areas: tuple = ()           # ((look, ring), …) house, path, water, …
    lines: tuple = ()           # ((look, points), …) fence, hedge, swale
    discs: tuple = ()           # ((x, y, r), …) plants as wide as they grow
    taps: tuple = ()            # ((x, y), …) spigots

    @property
    def empty(self) -> bool:
        return self.width_m <= 0 or self.height_m <= 0


def taps_of(project: dict) -> list:
    """``[(lat, lng)]`` of the spigots on the map (``yard_kinds``)."""
    from src import yard_kinds
    out = []
    for f in (project or {}).get("features") or []:
        geom = f.get("geometry") or {}
        kind = yard_kinds.kind_of(f)
        if (kind is not None and kind.water == "spigots"
                and geom.get("type") == "Point"):
            lng, lat = geom["coordinates"][:2]
            out.append((lat, lng))
    return out


def sketch(project: dict, *, get_plant: Optional[Callable] = None) -> Sketch:
    """``project`` from above; an empty :class:`Sketch` with nothing on it."""
    from src.height_map import build_height_map
    from src.projection import Projector
    hm = build_height_map(project or {}, get_plant=get_plant, sights=False)
    if not hm.frame:
        return Sketch()
    lat0, lng0, x0, y0 = hm.frame
    proj = Projector(lat0, lng0)
    tall = hm.height_m

    def down(points) -> tuple:
        return tuple((x, tall - y) for x, y in points)

    def here(lat, lng) -> tuple:
        x, y = proj.to_xy(lat, lng)
        return (x - x0, tall - (y - y0))

    # A neighbour's house, half of it off the drawing, is not the yard's.
    from src.geometry import point_in_ring
    lot = hm.boundary

    def inside(ring) -> bool:
        x = sum(q[0] for q in ring) / len(ring)
        y = sum(q[1] for q in ring) / len(ring)
        return not lot or point_in_ring(y, x, lot)

    return Sketch(
        hm.width_m, tall, down(lot), _ground(project, here),
        tuple((look, down(ring)) for look, ring in hm.areas if inside(ring)),
        tuple((look, down(pts)) for look, pts in hm.lines if look != "tick"),
        tuple((x, tall - y, r) for x, y, r, _band in hm.discs),
        tuple(here(lat, lng) for lat, lng in taps_of(project)))


def _ground(project: dict, here) -> tuple:
    """The planting area's polygons, each its outer ring and its holes."""
    try:
        from src.yard_overview import local_area
        proj, area = local_area(project)
    except ImportError:                       # no shapely: no such shape
        return ()
    if area is None:
        return ()

    def ring(coords) -> tuple:
        return tuple(here(*proj.to_latlng(x, y)) for x, y in coords)
    return tuple((ring(g.exterior.coords),
                  *(ring(h.coords) for h in g.interiors))
                 for g in getattr(area, "geoms", [area])
                 if getattr(g, "exterior", None) is not None)


def from_taps(at: Sketch) -> list:
    """Each disc's straight-line distance to the nearest spigot, in metres
    (``water_budget.tap_reach`` measures the same), ``[]`` with none."""
    if not at.taps:
        return []
    return [min(((x - tx) ** 2 + (y - ty) ** 2) ** 0.5 for tx, ty in at.taps)
            for x, y, _r in at.discs]
