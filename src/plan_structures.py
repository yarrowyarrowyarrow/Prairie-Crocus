"""
src/plan_structures.py: what a back yard's plan adds besides plants (PY-7).

A brush pile and a bee hotel, each whole, inside the lot line and clear of
what is there. Out of ``llm_design`` in V5.13, unchanged.

Qt-free; shapely where it is there.
"""

from __future__ import annotations

import math

#: What a back-yard plan may add (Y5: at most two).
BACK_YARD = ("brush_pile", "bee_hotel")


def seat(project, ids, boundary, keepout, fills,
         existing_features=None) -> int:
    """Seat a back yard's structures (PY-7) where the plan is most open: the
    1 m cell farthest from any plant or structure, inside the planting ground
    and clear of keep-out. The main pass's anchors are spent by then. Returns
    how many.

    The plants already in the design count as taken too (V3.81): a bee hotel
    had been seated 0.35 m from a plant an earlier plan put there, which it
    shades once objects cast (F293). With nothing drawn, neither an outline
    nor a bed, there is no yard to stand one in: only the command line can ask
    for that, and it stopped here with a TypeError until V5.48."""
    if not boundary:
        return 0
    from src.exclusion import is_clear
    from src.geometry import point_in_ring
    from src.llm_design import _cell_dist_m as _apart_m
    from src.llm_design import positions_in_boundary
    cells = [c for c in positions_in_boundary(boundary, 10_000, None, 1.0)
             if is_clear(c[0], c[1], keepout, 1.0)
             and (not fills or any(point_in_ring(c[0], c[1], r)
                                   for r in fills))]
    taken = [(p["lat"], p["lng"]) for p in project.placed_plants]
    for f in existing_features or ():
        if (f.get("properties") or {}).get("element_type") == "plant":
            lng, lat = ((f.get("geometry") or {}).get("coordinates")
                        or (None, None))[:2]
            if lat is not None:
                taken.append((lat, lng))
    n = 0
    for sid in ids:
        fit = _cells(cells, sid, boundary, keepout)
        if not fit:
            continue                      # a smaller one may still fit
        best = max(fit, key=lambda c: min(
            (_apart_m(c, t) for t in taken), default=0.0))
        if taken and min(_apart_m(best, t) for t in taken) < 1.0:
            break                         # no open ground worth a structure
        project.place_structure(sid, best[0], best[1])
        taken.append(best)
        n += 1
    return n


def _cells(cells, sid, boundary, keepout) -> list:
    """The cells where structure ``sid`` stands whole: its footprint inside
    the outline and clear of keep-out, not its centre alone. A brush pile
    2.5 m across had hung a quarter to nearly half over the lot line in 7 of
    10 back-yard plans (V3.89). Without shapely, the centre alone."""
    from src.db.structures import get_structure
    from src.exclusion import is_clear
    s = get_structure(sid) or {}
    size = float(s.get("size_m") or 1.0)
    reach = (size / 2.0 if s.get("shape") in ("circle", "ellipse")
             else math.hypot(size, float(s.get("width_m") or size)) / 2.0)
    try:
        from shapely.geometry import Point, Polygon
        from src.projection import Projector
        proj = Projector(sum(p[0] for p in boundary) / len(boundary),
                         sum(p[1] for p in boundary) / len(boundary))
        inner = Polygon([proj.to_xy(p[0], p[1]) for p in boundary]
                        ).buffer(0).buffer(-reach)
    except Exception:                                      # noqa: BLE001
        inner = None
    return [c for c in cells
            if (inner is None or inner.covers(Point(*proj.to_xy(*c[:2]))))
            and is_clear(c[0], c[1], keepout, max(1.0, reach))]
