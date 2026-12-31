"""
src/planted_areas.py — which drawn areas are ground the plants stand in, and
the View switch that takes them off the map (V4.37, F379).

The owner, 19 December 2026, on the example park: the areas "interfere a bit
with selecting a plant as they lay over top so they should be able to be
toggled off." The park has 33 of them (the woodland edge, the meadows, the
flower ring, the flowers along the paths), each drawn under the plants it
holds, and a box drawn round some plants catches the area too, so a drag then
moves the bed with them.

The View row's *Structures* switch already hides every drawn area, with the
paths, the benches and the fences, which is most of what says where a plant
is. **View → Planted Areas** takes off only the ground plants stand in:

* a drawn area ``yard_kinds`` says Plan My Yard plants into (a bed, a mulched
  area, a rock garden, a lawn being converted), which is the one question
  asked (:func:`is_planted_area`);
* **not a raised bed**: a bed with a height is a thing that was built, and
  stays with the paths.

An area that is off takes no click and is in no box or Select All
(``html/map/05h-planted-areas.js``). Nothing in the design changes: the switch
is the map's alone, it is not saved, and it starts on at every launch, so a
bed is never missing from a design a person has just opened.

Qt-free.
"""

from __future__ import annotations

from src import yard_kinds


def is_planted_area(feature: dict) -> bool:
    """Whether ``feature`` is a drawn area the plants stand in: ground the
    plan plants into, at ground level."""
    props = (feature or {}).get("properties") or {}
    if props.get("element_type") != "custom_shape":
        return False
    if not yard_kinds.is_fill(feature):
        return False
    try:
        return float(props.get("raised_cm") or 0.0) <= 0.0
    except (TypeError, ValueError):
        return True
