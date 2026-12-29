"""
src/selection_turn.py — a selection turned as a whole, written into the
design, and who was placed with whom, for the map (V4.37, F376).

The owner, 19 December 2026: "The ability to select and rotate/move as a
whole the beds (or other elements) that were placed together or selected
together." Moving is ``selection_move``'s (V3.85). This module adds the two
things that were missing:

* :func:`groups_for_map`: a row, a grid or a circle of yard things is stored
  as one placement group (``placement_group_id``, V3.82), and the map was never
  told. This is what it is told after every draw of the design, so the
  selection badge can offer the whole group
  (``html/map/04c-group-turn.js``).
* :func:`apply_turn`: the map turned everything selected about its middle and
  says so through the call a drag makes, with ``turn`` (degrees clockwise and
  the middle). Each feature the payload names is turned here by the map's own
  arithmetic (:func:`turned`, the map's ``turnedAbout``, held to it under
  node), and a placed object's ``bearing_deg`` turns with it. Plants go
  through the single write path, to where the map put them.

A group of one is no group. A wall object is never turned: the map leaves it
with its wall and says so (``selection_move.stayed_words``).

Qt-free.
"""

from __future__ import annotations

import math

from src.projection import metres_per_deg

_NEAR = 1e-7          # degrees: the tolerance every handler matches points by
_GROUPED = ("structure", "custom_shape")


def turned(lat: float, lng: float, degrees: float, clat: float,
           clng: float) -> tuple:
    """``(lat, lng)`` turned ``degrees`` clockwise, as seen on the map, about
    ``(clat, clng)``: in metres, so a shape keeps its size."""
    m_lat, m_lng = metres_per_deg(clat)
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    east, north = (lng - clng) * m_lng, (lat - clat) * m_lat
    return (clat + (-east * s + north * c) / m_lat,
            clng + (east * c + north * s) / m_lng)


def _turn_coords(coords, degrees: float, clat: float, clng: float):
    """GeoJSON coordinates (``[lng, lat]``, nested to any depth) turned."""
    if (isinstance(coords, (list, tuple)) and len(coords) >= 2
            and all(isinstance(c, (int, float)) for c in coords[:2])):
        lat, lng = turned(coords[1], coords[0], degrees, clat, clng)
        return [lng, lat] + list(coords[2:])
    return [_turn_coords(c, degrees, clat, clng) for c in coords or []]


def _turn_feature(f: dict, degrees: float, clat: float, clng: float) -> None:
    geom = f.get("geometry") or {}
    if geom.get("coordinates") is not None:
        geom["coordinates"] = _turn_coords(geom["coordinates"], degrees,
                                           clat, clng)
    props = f.setdefault("properties", {})
    if props.get("centre_line"):                 # a path's middle, [lat, lng]
        props["centre_line"] = [
            [round(v, 7) for v in turned(la, ln, degrees, clat, clng)]
            for la, ln in props["centre_line"]]
    if isinstance(props.get("lat"), (int, float)) and \
            isinstance(props.get("lng"), (int, float)):      # a stored centre
        props["lat"], props["lng"] = turned(props["lat"], props["lng"],
                                            degrees, clat, clng)


def _turn_bearing(props: dict, degrees: float) -> None:
    """A placed object faces the way it did, turned: the bearing the map, the
    planner's footprint and the 3D all read."""
    from src.scene_structures import bearing_of
    props["bearing_deg"] = round((bearing_of(props) + degrees) % 360.0, 1)


def apply_turn(project: dict, store, payload: dict) -> int:
    """Turn what ``payload`` names by its ``turn`` (``{deg, lat, lng}``); how
    many things turned. ``store`` is the design's ProjectStore (plants)."""
    turn = payload.get("turn") or {}
    try:
        degrees = float(turn["deg"])
        clat, clng = float(turn["lat"]), float(turn["lng"])
    except (KeyError, TypeError, ValueError):
        return 0
    if not all(map(math.isfinite, (degrees, clat, clng))):
        return 0
    feats = project.setdefault("features", [])
    count = 0
    plants = payload.get("plants") or {}
    new_at = {m.get("markerId"): m for m in plants.get("moved") or []}
    for old in plants.get("originals") or []:
        new = new_at.get(old.get("markerId"))
        if new and store.move_plant(old.get("plantId"),
                                    float(old["lat"]), float(old["lng"]),
                                    float(new["lat"]), float(new["lng"])):
            count += 1
    taken = set()
    for struct_id, lat, lng in payload.get("structures") or []:
        for i, f in enumerate(feats):
            props = f.get("properties") or {}
            c = (f.get("geometry") or {}).get("coordinates") or []
            if (i not in taken and props.get("element_type") == "structure"
                    and props.get("struct_id") == struct_id and len(c) >= 2
                    and abs(c[1] - lat) < _NEAR and abs(c[0] - lng) < _NEAR):
                _turn_feature(f, degrees, clat, clng)
                _turn_bearing(props, degrees)
                taken.add(i)
                count += 1
                break
    for key, ids in (("shape_id", payload.get("shapes")),
                     ("hedge_id", payload.get("lines")),
                     ("measurement_id", payload.get("measurements")),
                     ("annotation_id", payload.get("notes"))):
        wanted = {str(w) for w in ids or []}
        for f in feats:
            if str((f.get("properties") or {}).get(key, "")) in wanted:
                _turn_feature(f, degrees, clat, clng)
                count += 1
    return count


def turned_words(count: int, degrees: float) -> str:
    """The status line after a turn."""
    if not count:
        return "Nothing turned."
    way = "clockwise" if degrees >= 0 else "anticlockwise"
    what = "1 thing" if count == 1 else f"{count} things"
    return (f"Turned {what} {abs(degrees):g}° {way}, about their middle. "
            "Ctrl+Z turns them back.")


def tell_map(map_widget, project: dict) -> None:
    """Tell the map who was placed with whom (:func:`groups_for_map`): after
    every draw of the design, and once a plan is on it."""
    from src import map_js
    map_widget.run_js(map_js.set_placement_groups(groups_for_map(project)))


def groups_for_map(project: dict) -> dict:
    """Who was placed with whom, for the map: ``{"shapes": {shape_id: group},
    "objects": [[struct_id, lat, lng, group], ...], "plans": [group, ...]}``,
    for every drawn area and placed object in a placement group of two or more.
    ``plans`` are the groups Plan My Yard placed: one group each, which the
    map does not drag as one (V5.13, F487, ``html/map/05j-plants-first.js``)."""
    members: dict = {}
    plans = []
    for f in project.get("features") or []:
        props = f.get("properties") or {}
        gid = props.get("placement_group_id")
        if gid and props.get("element_type") in _GROUPED:
            members.setdefault(str(gid), []).append(f)
        elif gid and gid not in plans and props.get("pattern_kind") == "generated":
            plans.append(gid)
    shapes, objects = {}, []
    for gid, feats in members.items():
        if len(feats) < 2:
            continue
        for f in feats:
            props = f["properties"]
            if props["element_type"] == "custom_shape":
                if props.get("shape_id"):
                    shapes[str(props["shape_id"])] = gid
                continue
            c = (f.get("geometry") or {}).get("coordinates") or []
            if len(c) >= 2:
                objects.append([props.get("struct_id") or "", c[1], c[0], gid])
    return {"shapes": shapes, "objects": objects, "plans": plans}
