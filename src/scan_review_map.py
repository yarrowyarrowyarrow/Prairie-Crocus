"""
scan_review_map.py — the scan's review on the map (V3.96, F307).

Each row of *What the scan found* is numbered, and its find carries the same
number on the map (``html/map/14-scan-review.js``): the chosen row's find is
ringed, the one under the pointer ringed lightly, an unticked one is off the
map until the review closes, and a click on a number chooses its row (a
click on a crown or an outline keeps its own job: moving it, or editing its
corners). The owner could not tell which row was which find, so choosing which
to keep was guesswork.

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
from src.sun_shade import feature_centre

#: A crown too small to click is ringed and clicked at this, metres.
MIN_RADIUS_M = 1.0


def spot(feature: dict, n: int) -> Optional[dict]:
    """What the page needs of the ``n``th find: its number's place, the ring
    round it (an outline's corners ``[lat, lng]``, else a circle of its
    crown) and how the map knows its layer. ``None`` for a find with no
    place."""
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
    else:
        out["struct_id"] = props.get("element_type") or ""
        out["radius"] = radius_of(props)
    return out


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


def ring(found: Optional[dict], how: str = "chosen") -> str:
    """Ring a find (``how``: ``"chosen"`` or ``"hover"``), or take the ring
    away (``found`` ``None``)."""
    return f"scanReviewRing({json.dumps(found)}, {json.dumps(how)});"


def hide(found: dict, hidden: bool) -> str:
    """Take an unticked find off the map, or put it back."""
    return f"scanReviewHide({json.dumps(found)}, {json.dumps(bool(hidden))});"


def clear() -> str:
    """The review closed: every find back, the numbers and rings gone."""
    return "scanReviewClear();"
