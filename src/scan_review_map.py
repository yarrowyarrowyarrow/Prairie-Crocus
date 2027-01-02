"""
scan_review_map.py — the scan's review on the map (V3.96, F307).

Each row of *What the scan found* is numbered, and its find carries the same
number on the map (``html/map/14-scan-review.js``): the chosen row's find is
ringed, the one under the pointer ringed lightly, an unticked one is off the
map until the review closes, and a click on a number chooses its row (a
click on a crown or an outline keeps its own job: moving it, or editing its
corners). The owner could not tell which row was which find, so choosing which
to keep was guesswork.

**My yard's finds come first (V5.13, F457).** A scan reads the houses and the
trees round a yard too, for their shade and the 3D view: 49 rows for one
bungalow, every one "Building" or "Tree", and the map had gone to a neighbour's
house before anything was pressed. ``in_order`` puts what stands inside the
outline first and says which is the house, and a chosen find that is out of
sight brings the map back only as far as shows it and the yard both.

**What is only offered (V5.37, F581)**, the driveway ``src/driveway.py`` guesses
and the walk ``src/front_walk.py`` does (V5.40), is on the map nowhere else: its
spot says ``offer`` and in which colours, and the page draws it, its outline
broken until the row is ticked.

This is the Qt-free half: what a find is on the map (``spot``), which find a
click is in (``spot_at``), and the calls the page is sent. The page finds a
building's layer by its ``shape_id`` and a tree's (or an outline-less
building's) by its kind and place, as ``project.project_to_map_data`` drew it.
"""

from __future__ import annotations

import json
from typing import Optional

from src.geometry import point_in_ring
from src.projection import Projector
from src.sun_shade import default_anchor, feature_centre, is_tree

#: A crown too small to click is ringed and clicked at this, metres.
MIN_RADIUS_M = 1.0


def spot(feature: dict, n: int, *, offer: bool = False) -> Optional[dict]:
    """What the page needs of the ``n``th find: its number's place, the ring
    round it (an outline's corners ``[lat, lng]``, else a circle of its
    crown) and how the map knows its layer. ``None`` for a find with no
    place. ``offer``: it is in no design yet."""
    where = feature_centre(feature)
    if where is None:
        return None
    props = feature.get("properties") or {}
    geom = feature.get("geometry") or {}
    out = {"n": n, "lat": where[0], "lng": where[1]}
    if geom.get("type") == "Polygon":
        ring = (geom.get("coordinates") or [[]])[0]
        out["ring"] = [[lat, lng] for lng, lat in ring]
        out["shape_id"] = props.get("shape_id") or ""
        if offer:
            out["offer"] = {"fill": props["fill_color"],
                            "stroke": props["stroke_color"],
                            "opacity": props["fill_opacity"]}
    else:
        out["struct_id"] = props.get("element_type") or ""
        out["radius"] = radius_of(props)
    return out


def offered_as(feature: dict) -> str:
    """What the review calls a thing it only offers."""
    from src import yard_kinds
    return {"path": "front walk"}.get(
        getattr(yard_kinds.kind_of(feature), "key", ""), "driveway")


def in_order(found: list, project: Optional[dict]) -> tuple:
    """``(mine, others, house)``: the finds inside the outline, the house
    first; the rest; and the one that is the house, or ``None``. Buildings
    before trees in each, a yard's own the largest first and the others the
    nearest first. Without an outline all are ``others``."""
    from src import frontage
    ring = frontage.boundary_ring(project)
    middle = default_anchor(project, None)
    house = frontage.house_in(project) if middle else None

    def off(f) -> float:
        at = feature_centre(f)
        if at is None or middle is None:
            return 0.0
        return Projector(*middle).distance_m(*middle, *at)
    mine, others = [], []
    for f in found:
        at = feature_centre(f)
        inside = (middle is not None and at is not None
                  and point_in_ring(at[0], at[1], ring))
        (mine if inside or f is house else others).append(f)
    mine.sort(key=lambda f: (f is not house, is_tree(f.get("properties") or {}),
                             -(area_m2(f) or 0.0), off(f)))
    others.sort(key=lambda f: (is_tree(f.get("properties") or {}), off(f)))
    return mine, others, next((f for f in found if f is house), None)


def area_m2(feature: dict) -> Optional[float]:
    """How much ground an outline takes, or ``None`` for a point."""
    from src.yard_kinds import ring_area_m2
    geom = feature.get("geometry") or {}
    ring = (geom.get("coordinates") or [[]])[0]
    if geom.get("type") != "Polygon" or len(ring) < 4:
        return None
    return ring_area_m2(ring)


def radius_of(props: dict) -> float:
    return max(MIN_RADIUS_M, float(props.get("canopy_radius_m") or 0.0))


def spot_at(spots: list, lat: float, lng: float) -> Optional[int]:
    """The index in ``spots`` of the find a click at ``(lat, lng)`` is in:
    inside an outline, or within a crown; the nearest middle when several
    hold it. A number's click comes at its own find's middle, so it is always
    its own; a click on open ground (with a tool chosen, the only other map
    click that reaches here) may fall in one too. ``None`` outside all."""
    proj = Projector(lat, lng)
    best = None
    for i, s in enumerate(spots):
        if s is None:
            continue
        d = proj.distance_m(lat, lng, s["lat"], s["lng"])
        if s.get("ring"):
            inside = point_in_ring(lat, lng, [[b, a] for a, b in s["ring"]])
        else:
            inside = d <= s["radius"]
        if inside and (best is None or d < best[0]):
            best = (d, i)
    return None if best is None else best[1]


# ── What the page is sent ────────────────────────────────────────────────────

def show(spots: list) -> str:
    """Number every find on the map."""
    return f"scanReviewShow({json.dumps([s for s in spots if s])});"


def ring(found: Optional[dict], how: str = "chosen", *,
         show: bool = False) -> str:
    """Ring a find (``how``: ``"chosen"`` or ``"hover"``), or take the ring
    away (``found`` ``None``). ``show`` brings one that is out of sight into
    it, the yard still in the picture."""
    tail = ", true" if show and found else ""
    return f"scanReviewRing({json.dumps(found)}, {json.dumps(how)}{tail});"


def hide(found: dict, hidden: bool) -> str:
    """Take an unticked find off the map, or put it back."""
    return f"scanReviewHide({json.dumps(found)}, {json.dumps(bool(hidden))});"


def clear() -> str:
    """The review closed: every find back, the numbers and rings gone."""
    return "scanReviewClear();"
