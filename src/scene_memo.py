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
* ``memo["timeline"]``: the notes over the picture per year
  (:func:`timeline_notes`), and which drawn area each plant is in, which no
  year changes (V4.25: on the example park's 2,033 plants finding it was a
  quarter of a year tick);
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


def timeline_notes(memo, engine, year, placed, plants, surfaces, buildings,
                   boundary, focus, street, house):
    """``scene["timeline_notes"]`` (:mod:`src.scene_timeline`), kept in
    ``memo`` per year while the shade simulation and the ground are what they
    were: naming what shades each lost plant is the one part of a scene that
    costs more with every plant lost. Best-effort, like the simulation.

    Which drawn area each plant is in is kept apart, for every year (V4.25):
    on the same ground, a plant where it stood is in the same area."""
    if int(year) <= 0 or not placed:
        return None
    try:
        from src import scene3d_stops, scene_timeline
        words = scene3d_stops.when_words(year)
        when = ("the " if not words.startswith("Year") else "") + words.lower()

        def build(plant_places=None):
            return scene_timeline.notes(
                year=year, when_words=when, engine=engine, placed=placed,
                plants=plants, surfaces=surfaces, buildings=buildings,
                boundary=boundary, focus=focus,
                street_bearing=street[0] if street[1] else None, house=house,
                plant_places=plant_places)
        if memo is None or engine is None:
            return build()
        ground = repr(surfaces)
        key = (year, ground, repr(boundary), street,
               tuple((p.get("gone"), p.get("health_state"))
                     for p in placed.values()), len(plants))
        held = memo.get("timeline")
        if not held or held[0] is not engine:
            held = memo["timeline"] = (engine, {}, {})
        if key not in held[1]:
            spots = (ground, tuple((i, p["x"], p["y"])
                                   for i, p in placed.items()))
            if spots not in held[2]:
                held[2].clear()
                held[2][spots] = scene_timeline.places(placed, surfaces)
            held[1][key] = build(held[2][spots])
        return held[1][key]
    except Exception:                                      # noqa: BLE001
        return None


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
