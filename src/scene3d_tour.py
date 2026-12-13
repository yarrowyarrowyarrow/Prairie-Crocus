"""
src/scene3d_tour.py — the 3D window's *Tour the year*: which months it flies,
and what would flower for its creature in a month the yard has nothing for it
(V4.01, F319).

Design principle P5 (perception is constructed: a month with nothing in flower
for an animal is a gap made visible, and what would fill it is named) and P9
(a flight season nobody recorded tours the whole year rather than guessing a
window) — see docs/DESIGN_PHILOSOPHY.md.

The owner, after using it (docs/feedback/2026-12-12-owner-3d-notes.txt):

    *"Tour the year rapidly flies through as many plants as it can before the
    month moves forward. It should be able to get through all the plants
    before the month moves forward. If there are no plants it states this
    before moving forward. It should only be flying during the months listed
    that it flies."*

Until V4.01 the window moved the month every four seconds, whatever the flyer
had reached, and started the tour in whatever month the slider stood at, inside
the flight season or not. Now the viewer paces it (``html/scene3d/06b-tour.js``:
one flower of each kind in bloom for the creature, nearest first, then it asks
for the next month). "All the plants" is read as every kind: a month of the
worked example has 27 flowers of 7 kinds for its bumble bee, and the next 60 of
9, which at a flower every few seconds is minutes a month. This module answers
the questions Python owns: the months, the next one, and the plants that would
flower in each.

Qt-free; the catalogue is read through ``get_plant`` (``src.db.plants`` by
default), so a test hands in rows.
"""

from __future__ import annotations

from typing import Callable, Iterable, Mapping, Optional

from src.habitat_score import parse_month_range

#: How many plants a month with nothing in flower names.
WOULD_LIMIT = 3


def _given(flight_months: Iterable[int]) -> set:
    out = set()
    for m in flight_months or ():
        try:
            m = int(m)
        except (TypeError, ValueError):
            continue
        if 1 <= m <= 12:
            out.add(m)
    return out


def months(flight_months: Iterable[int]) -> list:
    """The months the tour flies: the creature's flight months, in order, or
    all twelve when its season is undocumented (P9: a blank is not a window)."""
    return sorted(_given(flight_months)) or list(range(1, 13))


def recorded(flight_months: Iterable[int]) -> bool:
    """Whether the creature's flight season is recorded at all. The viewer
    says so when it is not, in a month with nothing in flower for it."""
    return bool(_given(flight_months))


def next_month(tour: list, current: int) -> int:
    """The tour's next month after ``current``, round the year."""
    later = [m for m in tour if m > current]
    return later[0] if later else tour[0]


def first_month(tour: list, current: int) -> int:
    """Where a tour starts: this month when the creature flies in it, else the
    next month it does. A tour started in November for a bee out from April
    to September starts in April."""
    return current if current in tour else next_month(tour, current)


def would_flower(plant_ids: Iterable[int], tour: list, *,
                 placed_ids: Iterable[int] = (),
                 counts_native: Optional[Callable[[Mapping], bool]] = None,
                 get_plant: Optional[Callable[[int], Optional[dict]]] = None,
                 limit: int = WOULD_LIMIT, ids: bool = False) -> dict:
    """``{month: [common names]}`` for each tour month: up to ``limit`` of the
    plants the creature drinks from (``plant_ids``) that flower in it, are
    native by the design's rule (``counts_native``, ``design_native.rule``)
    and are not in the design. The ones that flower in the most of its months
    come first, then by name. A plant with no recorded bloom period is left
    out: the scene's summer fallback for one is a drawing, not a record (P9).
    The viewer names them when a month has nothing in flower for it here.
    ``ids=True`` gives their plant ids instead, in the same order, for *Plant
    one* beside each name (V4.09, F335)."""
    if get_plant is None:
        from src.db.plants import get_plant              # noqa: PLC0415
    placed = {int(p) for p in placed_ids if p is not None}
    tour_set = set(tour)
    rows = []
    for pid in sorted({int(p) for p in plant_ids or () if p is not None}):
        if pid in placed:
            continue
        row = get_plant(pid)
        if not row or (counts_native is not None and not counts_native(row)):
            continue
        bloom = set(parse_month_range(row.get("bloom_period") or "")) & tour_set
        name = (row.get("common_name") or "").strip()
        if bloom and name:
            rows.append((-len(bloom), name.lower(), name, bloom, pid))
    rows.sort()
    out = {}
    for m in tour:
        out[m] = [pid if ids else name
                  for _n, _k, name, bloom, pid in rows if m in bloom][:limit]
    return out


def plan(nectar_ids: Iterable[int], flight_months: Iterable[int], scene: Mapping,
         site_config: Optional[Mapping] = None, **inject) -> dict:
    """What the window pushes when a creature is chosen: ``{"months": [m…],
    "would": {month: [names]}, "would_ids": {month: [plant_id…]},
    "recorded": bool}``, the ids in the names' order (V4.09, F335). The design's plants are
    every placed plant in the scene, standing yet or not: one still to come in
    a later year is in the design, and is not suggested."""
    from src import design_native                         # noqa: PLC0415
    tour = months(flight_months)
    placed = [p.get("plant_id") for p in (scene or {}).get("plants") or ()]
    rule = design_native.rule(site_config)
    ask = dict(placed_ids=placed, counts_native=rule, **inject)
    return {"months": tour,
            "would": would_flower(nectar_ids, tour, **ask),
            "would_ids": would_flower(nectar_ids, tour, ids=True, **ask),
            "recorded": recorded(flight_months)}
