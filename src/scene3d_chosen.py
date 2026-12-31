"""
scene3d_chosen.py — the 3D opens at the plant chosen on the map (V4.22, the
last of F308; docs/plans/V4.22-the-3d-at-the-chosen-plant.md).

Design principle P13 — see docs/DESIGN_PHILOSOPHY.md: no new control. The
owner's V4.16 rule is that a new 3D feature joins something already there or
happens by rule.

**The rule.** A plant clicked on the map opens its page over the map (F19,
``species_flyout.on_plant_clicked``): that plant, at that spot, is *the plant
chosen on the map* for as long as its page stays open. When the 3D view is
opened or raised in that time, by any of its ways (View › 3D, the plan bar,
Beside the map), its camera goes there and the plant's card opens, in the
Look door. Close the page, or open another plant's page from the list, and
the 3D opens as it always did. A named viewpoint asked for (the Overview's
street item) wins.

Which placement: the scene's standing plant of that species nearest the
clicked spot (``standing_plants``, never ``scene["plants"]``), so a plant
that has died back by the 3D's year is not looked for. None within
:data:`NEAR_M` and the camera does not move.

Qt-free except :func:`look`, which drives a window it is given.
"""

from __future__ import annotations

from typing import Optional

#: How far from the clicked spot the scene's plant may stand, in metres.
NEAR_M = 1.5


def remember(main, plant_id: int, lat: float, lng: float) -> None:
    main._chosen_on_map = {"plant_id": int(plant_id), "lat": float(lat),
                           "lng": float(lng)}


def forget(main) -> None:
    main._chosen_on_map = None


def chosen(main) -> Optional[dict]:
    """The plant chosen on the map, while its page is open."""
    c = getattr(main, "_chosen_on_map", None)
    fly = getattr(main, "species_flyout", None)
    if not c or (fly is not None and hasattr(fly, "isVisible")
                 and not fly.isVisible()):
        return None
    return c


def target(scene: dict, choice: dict) -> Optional[dict]:
    """Where in ``scene`` the chosen plant stands: ``{plant_id, x, y, h}``."""
    from src.projection import Projector                     # noqa: PLC0415
    from src.scene_contract import standing_plants           # noqa: PLC0415
    origin = (scene or {}).get("origin") or {}
    if not choice or origin.get("lat") is None:
        return None
    x, y = Projector(origin["lat"], origin["lng"]).to_xy(choice["lat"],
                                                         choice["lng"])
    best, far = None, NEAR_M
    for p in standing_plants(scene):
        if p.get("plant_id") != choice["plant_id"]:
            continue
        d = ((p["x"] - x) ** 2 + (p["y"] - y) ** 2) ** 0.5
        if d <= far:
            best, far = p, d
    if best is None:
        return None
    return {"plant_id": best["plant_id"], "x": best["x"], "y": best["y"],
            "h": round(float(best.get("height_m") or 1.0), 2)}


def look(main, win) -> bool:
    """Send ``win``'s camera to the chosen plant and open its card, in the
    Look door. Whether it went."""
    t = target(getattr(win, "_scene", None) or {}, chosen(main) or {})
    if t is None:
        return False
    from src import scene3d_doors_flow as doors_flow         # noqa: PLC0415
    doors_flow.enter(win, "look")
    if win._fly_btn.isChecked():
        win._fly_btn.setChecked(False)
    win.viewer.look_at_plant(t, ease=True)
    return True
