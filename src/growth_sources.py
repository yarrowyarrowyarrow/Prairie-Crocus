"""
growth_sources.py — where a plant's growth rate comes from, and the range its
sources leave (V4.20, F326; docs/plans/V4.20-the-growth-rates-sourced.md).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md: say what is known, and by
whom, and where two sources disagree, show the range, not one of them.

Every catalogue plant carries ``growth_rate`` (slow, moderate, fast) and
``years_to_maturity``, the catalogue's own estimates. Since V4.20, 200 of the
424 also have the USDA PLANTS database's growth rate for the species, read by
the owner's run of ``scripts/fetch_growth_sources.py`` into
``data/growth_sources.json``. This module is the one reader of that file.

**The band.** The catalogue's years stay the expected value. Where the USDA
rates the plant faster than the catalogue does, the band reaches down to fewer
years; slower, up to more. Each step of rate (slow to moderate, moderate to
fast) is taken as **a factor of 1.5 in years** (:data:`STEP`), a rule of thumb
and named as one, not a measurement: the USDA gives a word, never a number of
years. Where the two agree there is no band, and the page says the USDA agrees.
Where the USDA rates nothing, the page says the years are the catalogue's
estimate (unknown is not absent: such a plant is never treated as slow).

**A tree has no band** (V4.99, F407). The USDA also gives most trees' height at
twenty years, and two planting guides do too; ``src/woody_growth.py`` grows a
tree by those, and its page says them instead of a word for its rate.

Qt-free and DB-free: a function of a plant record (any mapping with
``scientific_name``, ``growth_rate`` and ``years_to_maturity``).
"""

from __future__ import annotations

import functools
import json
import os
from typing import Mapping, NamedTuple, Optional

#: The years of one step of growth rate, a rule of thumb (see the docstring).
STEP = 1.5

_RANK = {"slow": 0, "moderate": 1, "fast": 2}

#: How the source is named on a page, at the start of a sentence.
SOURCE_NAME = "The USDA's PLANTS database"


@functools.lru_cache(maxsize=1)
def _data() -> dict:
    from src.resources import resource_path                  # noqa: PLC0415
    path = os.path.join(resource_path("data"), "growth_sources.json")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def usda(scientific_name: str) -> dict:
    """The USDA's facts for a plant (``rate``, ``lifespan``, ``height_20y_m``,
    ``height_mature_m``, ``symbol``), ``{}`` where it has none."""
    return dict((_data().get("plants") or {}).get(scientific_name or "") or {})


def fetched() -> str:
    """The date the USDA was read, ``YYYY-MM-DD``."""
    return _data().get("fetched") or ""


class Band(NamedTuple):
    low: int
    expected: int
    high: int
    ours: str           # the catalogue's rate, '' where it has none
    theirs: str         # the USDA's rate

    @property
    def agrees(self) -> bool:
        return self.ours == self.theirs

    @property
    def spread(self) -> bool:
        return self.low != self.high


def _years(plant: Mapping) -> Optional[int]:
    try:
        y = int(float(str(plant.get("years_to_maturity") or "").strip()))
    except ValueError:
        return None
    return y if y > 0 else None


def _round(x: float) -> int:
    return int(x + 0.5)


def _is_tree(plant: Mapping) -> bool:
    return (plant.get("plant_type") or "").strip().lower() == "tree"


def band(plant: Mapping) -> Optional[Band]:
    """The range the plant's sources leave, or ``None`` where no outside
    source rates its growth (or it has no years of its own). None for a tree
    either (V4.99): the sources give a tree's height at twenty years, which
    says more than a word for its rate, and ``woody_growth.after_twenty`` is
    the range they leave."""
    theirs = usda(plant.get("scientific_name") or "").get("rate", "")
    years = _years(plant)
    if theirs not in _RANK or years is None or _is_tree(plant):
        return None
    ours = (plant.get("growth_rate") or "").strip().lower()
    steps = _RANK[theirs] - _RANK[ours] if ours in _RANK else 0
    low = high = years
    if steps > 0:                       # the USDA: faster, fewer years
        low = max(1, _round(years / STEP ** steps))
    elif steps < 0:                     # the USDA: slower, more years
        high = _round(years * STEP ** -steps)
    return Band(low, years, high, ours if ours in _RANK else "", theirs)


def years_text(plant: Mapping) -> str:
    """``'6'``, or ``'4 to 6'`` where the sources leave a range; ``''`` with
    no years at all."""
    b = band(plant)
    if b and b.spread:
        return f"{b.low} to {b.high}"
    y = _years(plant)
    if y and y >= 100 and _is_tree(plant):
        return "100 or more"            # nobody knows the figure (V4.99)
    return str(y) if y else ""


def source_words(plant: Mapping) -> str:
    """One sentence saying where the plant's growth rate comes from; a
    tree's says how tall it is after twenty years, and by whom."""
    if _is_tree(plant):
        from src.woody_growth import after_words             # noqa: PLC0415
        return after_words(plant)
    b = band(plant)
    if b is None:
        if not _years(plant) or not plant.get("scientific_name"):
            return ""                   # nothing to say whose estimate
        return ("The years are this catalogue's estimate: no outside source "
                "rates its growth yet.")
    if b.agrees:
        return f"{SOURCE_NAME} rates its growth {b.theirs} too."
    if not b.ours:
        return f"{SOURCE_NAME} rates its growth {b.theirs}."
    return (f"{SOURCE_NAME} rates its growth {b.theirs}, where this catalogue says {b.ours}, so it may take "
            f"{b.low} to {b.high} years.")
