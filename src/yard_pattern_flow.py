"""
yard_pattern_flow.py — several yard things put down at once, into the design
(V3.82, F290).

Free functions taking ``main``, wired from ``app.py`` (the window and the map
controller are at their ceilings). :func:`on_placed` takes what the map laid
out as a row, a grid or a circle (``html/map/05f-yardpatterns.js``,
``bridge.onYardPatternPlaced``); :func:`fill` takes the outline drawn for *Fill
an area*. Either way the lot is added as **one undo step and one placement
group**, and the map is drawn again from the design, so what is on it is what
was stored. The geometry is ``yard_patterns``'.
"""

from __future__ import annotations

import json
from contextlib import nullcontext

from src import yard_patterns


def _checkpoint(main, label: str):
    persistence = getattr(main, "_persistence", None)
    return (persistence.checkpoint(label) if persistence is not None
            else nullcontext())


def _object_def(payload: dict) -> dict:
    """The catalogue definition at the size and width the palette set."""
    from src.db.structures import get_structure
    sid = payload.get("id") or ""
    sd = dict(get_structure(sid) or {"id": sid,
                                     "name": payload.get("name") or sid})
    for key in ("size_m", "width_m"):
        if payload.get(key):
            sd[key] = float(payload[key])
    return sd


def _area_config(main, payload: dict) -> dict:
    """An area's kind, options and size: carried in the payload by *Fill an
    area* (the map draws its outline in the fill tool), else the shape tool's
    stash (``mode._enter_shape_mode``)."""
    return dict(payload.get("config")
                or getattr(main, "_area_config", None) or {})


def add(main, features: list, name: str) -> int:
    """Add ``features`` as one undo step and say so. Returns how many."""
    if not features:
        return 0
    with _checkpoint(main, f"place {len(features)} {name or 'things'}"):
        main._project.setdefault("features", []).extend(features)
    main._mark_modified()
    persistence = getattr(main, "_persistence", None)
    if persistence is not None:
        persistence.render_project_to_map()
    if hasattr(main, "_sync_planning_panel"):
        main._sync_planning_panel()
    bar = getattr(main, "statusBar", None)
    if bar is not None:
        bar().showMessage(yard_patterns.words(len(features), name), 5000)
    return len(features)


def _make(main, payload: dict, items: list) -> tuple:
    """``(features, name)`` for ``items`` of what ``payload`` names."""
    items = list(items)[:yard_patterns.MAX_ITEMS]
    if payload.get("what") == "object":
        sd = _object_def(payload)
        return yard_patterns.object_features(sd, items), sd.get("name", "")
    cfg = _area_config(main, payload)
    if not cfg.get("kind"):
        return [], ""
    from src.yard_kinds import BY_KEY
    words = BY_KEY[cfg["kind"]].words if cfg["kind"] in BY_KEY else "area"
    return yard_patterns.area_features(cfg, items), words


def on_placed(main, payload_json: str) -> int:
    """The map laid out a row, a grid or a circle and the second click came."""
    try:
        payload = json.loads(payload_json or "{}")
    except (TypeError, ValueError):
        return 0
    features, name = _make(main, payload, payload.get("items") or [])
    return add(main, features, name)


def fill(main, ring: list, spec: dict) -> int:
    """*Fill an area*: as many of the thing as fit wholly inside ``ring``
    (``[lng, lat]``), a gap apart, as one undo step."""
    payload = spec.get("payload") or {}
    gap = float(spec.get("gap_m", yard_patterns.GAP_M))
    if payload.get("what") == "object":
        length, width, round_ = yard_patterns.footprint({}, _object_def(payload))
    else:
        length, width, round_ = yard_patterns.footprint(
            _area_config(main, payload))
    spots = yard_patterns.fill_positions(ring, length, width, gap,
                                         round_=round_)
    items = [{"lat": la, "lng": ln, "bearing": 0.0} for la, ln in spots]
    features, name = _make(main, payload, items)
    return add(main, features, name)


def arm_fill(main, spec: dict) -> None:
    """The Yard tab's *Fill an area*: the map's fill tool draws the outline,
    and ``app._on_fill_area_complete`` hands it to :func:`fill`."""
    main._pending_fill = dict(spec, kind="yard")
    main._mode._enter_fill_mode()
    things = (spec.get("words") or "thing").lower()
    main._mode._set_mode_label(
        f"Fill an area: click to draw its outline, double-click to finish; "
        f"as many of the {things} as fit go inside it")
