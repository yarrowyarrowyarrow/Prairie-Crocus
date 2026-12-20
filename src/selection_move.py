"""
src/selection_move.py — what a drag of the selection moved, and a line's
corners, written into the design (V3.85, F279).

Until V3.85 a drag moved only the plants in a selection: a pond or a brush pile
was selected and stayed put (the V3.69 tester, item 5), and a fence, wall,
hedge or swale could be neither moved nor reshaped (the owner, V3.77 item 6).
The map (``html/map/04b-move.js``) now moves every selected thing a person
placed or drew and tells Python once, with the lot; this module moves each in
the design, inside one undo step. Plants go through the single write path
(``ProjectStore.move_plant``); every other kind is a feature found by its own
id (or, for an object, its kind and where it stood) and shifted by the same
amount, coordinates and all.

What marks what is really there is left where it is, by the map, and said
here: a building, a tree already there, the lot line, and a door, downspout or
spigot on a wall, which stays with its wall.

Qt-free apart from ``on_dragged`` and ``on_line_corners``, which take the
window.
"""

from __future__ import annotations

import json
from typing import Optional

from src import yard_kinds

_NEAR = 1e-7          # degrees: the tolerance every handler matches points by


def shift(coords, dlat: float, dlng: float):
    """GeoJSON coordinates (``[lng, lat]``, nested to any depth) moved."""
    if (isinstance(coords, (list, tuple)) and len(coords) >= 2
            and all(isinstance(c, (int, float)) for c in coords[:2])):
        return [coords[0] + dlng, coords[1] + dlat] + list(coords[2:])
    return [shift(c, dlat, dlng) for c in coords or []]


def _shift_feature(f: dict, dlat: float, dlng: float) -> None:
    geom = f.get("geometry") or {}
    if geom.get("coordinates") is not None:
        geom["coordinates"] = shift(geom["coordinates"], dlat, dlng)
    props = f.setdefault("properties", {})
    # A path drawn as a line keeps its middle (V3.82), in [lat, lng].
    if props.get("centre_line"):
        props["centre_line"] = [[round(la + dlat, 7), round(ln + dlng, 7)]
                                for la, ln in props["centre_line"]]
    if isinstance(props.get("lat"), (int, float)) and \
            isinstance(props.get("lng"), (int, float)):      # a stored centre
        props["lat"] += dlat
        props["lng"] += dlng


def _by_prop(features, key: str, wanted) -> list:
    wanted = {str(w) for w in wanted or []}
    return [f for f in features
            if str((f.get("properties") or {}).get(key, "")) in wanted]


def apply_drag(project: dict, store, payload: dict) -> int:
    """Move what ``payload`` names by its ``dlat``/``dlng``; how many things
    moved. ``store`` is the design's ProjectStore (plants)."""
    dlat = float(payload.get("dlat") or 0.0)
    dlng = float(payload.get("dlng") or 0.0)
    feats = project.setdefault("features", [])
    moved = 0
    plants = payload.get("plants") or {}
    new_at = {m.get("markerId"): m for m in plants.get("moved") or []}
    for old in plants.get("originals") or []:
        new = new_at.get(old.get("markerId"))
        if new and store.move_plant(old.get("plantId"),
                                    float(old["lat"]), float(old["lng"]),
                                    float(new["lat"]), float(new["lng"])):
            moved += 1
    if abs(dlat) < 1e-12 and abs(dlng) < 1e-12:
        return moved
    taken = set()
    for struct_id, lat, lng in payload.get("structures") or []:
        for i, f in enumerate(feats):
            props = f.get("properties") or {}
            c = (f.get("geometry") or {}).get("coordinates") or []
            if (i not in taken and props.get("element_type") == "structure"
                    and props.get("struct_id") == struct_id and len(c) >= 2
                    and abs(c[1] - lat) < _NEAR and abs(c[0] - lng) < _NEAR):
                _shift_feature(f, dlat, dlng)
                taken.add(i)
                moved += 1
                break
    for key, ids in (("shape_id", payload.get("shapes")),
                     ("hedge_id", payload.get("lines")),
                     ("measurement_id", payload.get("measurements")),
                     ("annotation_id", payload.get("notes"))):
        for f in _by_prop(feats, key, ids):
            _shift_feature(f, dlat, dlng)
            moved += 1
    return moved


def _join(parts: list) -> str:
    return parts[0] if len(parts) == 1 else \
        ", ".join(parts[:-1]) + " and " + parts[-1]


def stayed_words(stayed: Optional[dict]) -> str:
    """What a drag of everything left where it was, in a sentence, or ``""``."""
    s = stayed or {}
    parts, n = [], 0
    for key, one, many in (("building", "the building", "{} buildings"),
                           ("tree", "the tree", "{} trees"),
                           ("boundary", "the lot line", "the {} lot lines")):
        k = int(s.get(key) or 0)
        if k:
            parts.append(one if k == 1 else many.format(k))
            n += k
    walls: dict = {}
    for name in s.get("wall") or []:
        name = (name or "thing on a wall").lower()
        walls[name] = walls.get(name, 0) + 1
    for name, k in walls.items():
        parts.append(f"the {name}" if k == 1 else f"{k} {name}s")
        n += k
    if not parts:
        return ""
    first = _join(parts)
    first = first[0].upper() + first[1:]
    if n == 1:
        return (f"{first} stays where it is: it marks what is really there. "
                "Move it on its own if it is out of place.")
    return (f"{first} stay where they are: they mark what is really there. "
            "Move one on its own if it is out of place.")


def moved_words(count: int, stayed: Optional[dict]) -> str:
    if not count:
        head = "Nothing moved."
    else:
        head = "Moved 1 thing." if count == 1 else f"Moved {count} things."
    rest = stayed_words(stayed)
    return head + (" " + rest if rest else "")


def set_line_corners(project: dict, hedge_id: str, points: list) -> bool:
    """A line's corners moved on the map (``[lat, lng]`` each): its geometry
    and length follow. False when no line has that id."""
    if not points or len(points) < 2:
        return False
    coords = [[float(p[1]), float(p[0])] for p in points]
    for f in project.get("features") or []:
        props = f.get("properties") or {}
        if props.get("element_type") == "hedgerow" and \
                props.get("hedge_id") == hedge_id:
            f["geometry"] = {"type": "LineString", "coordinates": coords}
            props["length_m"] = round(yard_kinds.line_length_m(coords), 2)
            return True
    return False


def _after_edit(main, *, plants: bool) -> None:
    main._mark_modified()
    main._sync_planning_panel()          # the notes list, the plant counts
    if plants:
        try:
            from src import snow_microsite_flow, wind_shadow_flow
            wind_shadow_flow.on_plants_changed(main)
            snow_microsite_flow.on_plants_changed(main)
        except Exception:                # pragma: no cover - optional overlays
            pass
    refresh = getattr(getattr(main, "_map_events", None),
                      "_refresh_shade_if_active", None)
    if refresh:
        refresh()


def on_dragged(main, payload_json: str) -> int:
    """The map's ``onSelectionDragged``: everything one drag moved, as one
    undo step, and the status line saying what moved and what stayed."""
    try:
        payload = json.loads(payload_json or "{}")
    except ValueError:
        return 0
    if not isinstance(payload, dict):
        return 0
    from src.project_store import store_for
    if payload.get("stage_year"):
        # Nothing moved: what is picked goes in in another year (V4.37, F378).
        from src import planting_years_panel
        return planting_years_panel.on_selection_staged(main, payload)
    if payload.get("turn"):
        # The selection turned as a whole (V4.37, F376): the same call, the
        # same one undo step, ``selection_turn``'s arithmetic.
        from src import selection_turn
        with main._persistence.checkpoint("turn"):
            count = selection_turn.apply_turn(main._project, store_for(main),
                                              payload)
        words = selection_turn.turned_words(
            count, float((payload["turn"] or {}).get("deg") or 0.0))
        rest = stayed_words(payload.get("stayed"))
        words += " " + rest if rest else ""
    else:
        with main._persistence.checkpoint("move"):
            count = apply_drag(main._project, store_for(main), payload)
        words = moved_words(count, payload.get("stayed"))
    if count:
        _after_edit(main, plants=bool((payload.get("plants") or {})
                                      .get("originals")))
    if count or stayed_words(payload.get("stayed")):
        main.statusBar().showMessage(words, 8000)
    return count


def on_line_corners(main, hedge_id: str, points_json: str) -> bool:
    """The map's ``onLineGeomChanged``: a fence, wall, hedge or swale with its
    corners moved, one undo step."""
    try:
        points = json.loads(points_json or "[]")
    except ValueError:
        return False
    with main._persistence.checkpoint("move a line's corners"):
        done = set_line_corners(main._project, hedge_id, points)
    if done:
        _after_edit(main, plants=False)
    return done
