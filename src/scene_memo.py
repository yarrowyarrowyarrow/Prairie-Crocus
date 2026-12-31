"""
scene_memo.py — what ``build_scene`` keeps between slider ticks (V3.44;
moved out of ``scene_contract`` in V4.25, F338).

The 3D window builds a scene on the main thread at every tick of its Year,
Season and Time sliders, and passes the same ``memo`` dict each time
(``scene3d_window._push_scene``). What is kept in it is kept on a key of
everything it is made from, so an edit to the design makes it anew:

* ``memo["succession"]``: the shade simulation (:func:`engine`), which keeps
  each plant's shade per year itself, so a year already shown costs nothing
  more;
* ``memo["ahead"]``: how far :func:`work_ahead` has got with the years the
  Year slider has not reached yet (V4.38, F340).

Without a memo every call starts over and gives the same answers. Qt-free;
nothing here may reach the network (``build_scene`` runs on every tick).
"""

from __future__ import annotations

import time


def engine(memo, placed_recs, get_plant, casters, origin, stood=0):
    """The shade simulation for these plants, from ``memo`` when it was made
    for the same ones (V3.44).

    ``SuccessionEngine`` keeps what it has worked out per plant and year, and
    a new engine for every scene threw that away: on a 367-plant lot a scene
    cost 0.24 s at year 0 and 0.86 s at year 25, and stepping from year 24 to
    25 cost the same as starting at 25. The key is everything the engine is
    built from, so an edit to the design, a moved pin or another ``get_plant``
    makes a new one.
    """
    from src.succession_engine import SuccessionEngine
    if memo is None:
        return SuccessionEngine(placed_recs, get_plant=get_plant, stood=stood,
                                static_casters=casters, origin=origin)
    key = (tuple((r.get("plant_id"), r.get("lat"), r.get("lng"),
                  r.get("planted_year"), r.get("stage_year"))
                 for r in placed_recs), repr(casters), origin, stood)
    held = memo.get("succession")
    if held and held[0] == key and held[1] is get_plant:
        return held[2]
    made = SuccessionEngine(placed_recs, get_plant=get_plant, stood=stood,
                            static_casters=casters, origin=origin)
    memo["succession"] = (key, get_plant, made)
    return made


def work_ahead(memo, years, budget_s: float = 0.008) -> bool:
    """Work out the shade simulation's ``years`` before the Year slider asks
    for them, a piece at a time (V4.38, F340); ``True`` while some is left.

    The slider's steps from 10 on are five years, each year about 0.05 s of
    shade on the example park, so a step cost a quarter of a second more than
    a month's. The 3D window calls this while it is idle, and each call stops
    once ``budget_s`` has gone, so a hand on a slider waits no longer than a
    piece. It asks the simulation what a scene of that year would ask
    (``health_at`` for every plant), which keeps each answer, so the scene
    later asks it again and gets the same number: an answer does not depend
    on when it was first asked (``tests/test_big_design_tick.py``)."""
    held = (memo or {}).get("succession")
    if not held:
        return False
    sim = held[2]
    years = tuple(int(y) for y in years)
    state = memo.get("ahead")
    if not state or state[0] is not sim or state[1] != years:
        state = memo["ahead"] = [sim, years, 0, 0]
    _, years, yi, i = state
    count = len(sim._plants)
    stop_at = time.perf_counter() + budget_s
    while yi < len(years):
        while i < count:
            sim.health_at(i, years[yi])
            i += 1
            if not i % 16 and time.perf_counter() > stop_at:
                state[2], state[3] = yi, i
                return True
        yi, i = yi + 1, 0
    state[2], state[3] = yi, i
    return False
