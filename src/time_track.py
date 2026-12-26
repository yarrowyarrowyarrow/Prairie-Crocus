"""
time_track.py — where the 3D preview's Year and Time of year sliders spend
their length (V4.11, F324 and F325).

Design principle P4 (time is the most undervalued design variable) — see
docs/DESIGN_PHILOSOPHY.md.

The owner's notes on the 3D preview: the year slider ran 0 to 25 in equal
steps with year 0, the design fully grown, at its left end, and in the worked
example every kind is full size by the fifth summer, so four fifths of the
track showed nothing changing; the season slider gave every month the same
width, so November to March, when nothing flowers, took 42% of it.

**The year track** (YD5, answered yes): the planting summer on the left, the
first five summers a step each, then 7, 10, 15 and 20, and *Fully grown* (year
0 in the model, ``scene3d.summers_standing``) at the right, where a newcomer
expects the future.

**The season track** (YD6, answered *this design's own*): each month as wide
as what flowers in it in this design, by the drawer's own reading
(``what_it_feeds.month_by_month``'s plants in flower for pollinators, which
*In this garden* and the Design tab show), so winter is a sliver and the
summer takes the room. A design with nothing in flower keeps equal months.

A track is a tuple of values, one per slider position, a value repeated as
often as it is wide (``step_slider.StepSlider`` reads it). Qt-free.
"""

from __future__ import annotations

from typing import Callable, Iterable, Optional

#: The years the Year slider stops at, left to right; 0 is *Fully grown*.
YEAR_TRACK = (1, 2, 3, 4, 5, 7, 10, 15, 20, 0)

#: A month with nothing in flower is one position wide; the month with the
#: most is 1 + MONTH_SPREAD.
MONTH_SPREAD = 5


def month_track(in_flower: dict) -> tuple:
    """The Time of year track for ``{month: kinds in flower}``: each month
    ``1 + round(MONTH_SPREAD * n / most)`` positions wide, January to
    December; one position each when nothing flowers."""
    most = max((int(in_flower.get(m, 0) or 0) for m in range(1, 13)), default=0)
    out: list = []
    for m in range(1, 13):
        n = int(in_flower.get(m, 0) or 0)
        width = 1 + (int(round(MONTH_SPREAD * n / most)) if most else 0)
        out.extend([m] * width)
    return tuple(out)


def in_flower(plant_ids: Iterable, *,
              connect: Optional[Callable] = None) -> dict:
    """``{month: how many of these kinds are in flower}``, by
    ``what_it_feeds.month_by_month`` (the drawer's and the Design tab's
    reading). Empty on any hiccup: the track then keeps equal months."""
    ids = sorted({int(p) for p in plant_ids if p is not None})
    if not ids:
        return {}
    try:
        from src import what_it_feeds as feeds
        months = feeds.month_by_month(ids, connect=connect)["months"]
    except Exception:      # noqa: BLE001
        return {}
    return {slot["month"]: len(slot.get("pollinators") or ()) for slot in months}


def position_of(track: tuple, value: int) -> int:
    """The slider position that shows ``value``: the middle of its run, or,
    for a value the track does not hold, the run of the nearest value it does
    (a year 8 from an old saving shows as 7; *Fully grown*, 0, is nearest to
    nothing but itself)."""
    value = int(value)
    if value not in track:
        on = [v for v in set(track) if v != 0] or list(set(track))
        value = min(on, key=lambda v: (abs(v - value), v))
    first = track.index(value)
    last = len(track) - 1 - track[::-1].index(value)
    return (first + last) // 2


def share(track: tuple, values: Iterable) -> float:
    """The share of the track's length the given values take (for the plan's
    measurement and its test: November to March on the season track)."""
    want = set(values)
    return sum(1 for v in track if v in want) / float(len(track) or 1)
