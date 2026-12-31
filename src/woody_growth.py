"""
woody_growth.py — how tall and how wide a tree or a shrub is, summer by summer
(V4.99, F407; docs/plans/V4.99-trees-at-their-own-pace.md).

Design principle P4 (time is the most undervalued design variable) and P9 (say
what is known, by whom, and between what) — see docs/DESIGN_PHILOSOPHY.md.

The owner, 26 December 2026: the trees "are a bit more slow growing I think.
And also start smaller than year 1 indicates". Until then a tree was its full
height times a curve that ended at the catalogue's years: a poplar 6.5 m tall
on planting day and a 25 m spruce grown in 25 years.

**The rule**, for trees and shrubs (a flower or a grass is full size in a year
or three and keeps ``scene3d.growth_scale_factor``):

* **It starts as nursery stock** (:data:`START_M`), not as a share of what it
  will become.
* **A tree's height twenty years after planting** (:func:`after_twenty`) is
  the mean of what the sources say of it: the USDA's twenty-year height, taken
  as a share of the USDA's own full height and so of the full height the tree
  reaches here (both are for the best ground, so the share carries over), and
  the planting guides of ``data/tree_growth.json``. Where none speaks it goes
  by the catalogue's word for its growth (:data:`TREE_PACE_M`).
* **A shrub** is grown in the catalogue's ``years_to_maturity``, which ask no
  more of it than its pace allows (:data:`SHRUB_PACE_M`; a test holds the
  data to that). So is **a fruit tree**, in the years its own record says
  (``grown_years``, ``data/fruit_trees.json``, V5.21): it is grafted on a
  small root, and is near its full size at seven to ten.
* **In between**, ``start + (full - start) x (1 - e^(-k t))^p``, the curve
  foresters use: ``p`` is how slowly it starts, by the catalogue's
  ``growth_curve`` (:data:`SHAPE`), and ``k`` is what makes it pass through the
  height above.
* **A young tree is not a small old one**: its width over its height goes from
  the nursery's (:data:`START_WIDE`) to the grown tree's as it grows.

``years_to_maturity`` in the catalogue is :func:`years_to_full` of the same
curve, so a page, a filter and the picture say one thing.

Qt-free and DB-free: functions of a plant record.
"""

from __future__ import annotations

import functools
import json
import math
import os
from typing import Mapping, NamedTuple, Optional

#: As it comes from the nursery, in metres: a leafy tree in a big pot, an
#: evergreen one in a small one (which is how they are sold), a shrub, and one
#: that lies along the ground (a juniper). Never more than START_SHARE of its
#: full height.
START_M = {"leafy": 1.2, "evergreen": 0.5, "shrub": 0.45, "low": 0.25}
START_SHARE = 0.4
#: How wide it is then, over how tall.
START_WIDE = {"leafy": 0.45, "evergreen": 0.6, "shrub": 0.8, "low": 1.5}

#: The curve's ``p``, by the catalogue's ``growth_curve``; and what a shrub has
#: more: it makes roots before it makes wood (without it a pussy willow put on
#: a metre the year it was moved).
SHAPE = {"fast_early": 1.0, "steady": 1.3, "slow_start": 1.6}
ROOTS_FIRST = 0.4

#: What a tree adds in a year of its first twenty where no source says how
#: tall it is by then, by the catalogue's word for its growth.
TREE_PACE_M = {"fast": 0.40, "moderate": 0.30, "slow": 0.22}
#: The most a shrub adds in a year until it is grown (Alberta's shelterbelt
#: table: chokecherry 10 to 50 cm, dogwood 10 to 45, buffaloberry 10 to 30).
SHRUB_PACE_M = {"fast": 0.45, "moderate": 0.35, "slow": 0.20}

#: "Full grown" is nine tenths of its full height: the last tenth takes as
#: long again. A tree the sources call grown at twenty is this tall then.
GROWN = 0.9
#: From here it is drawn at its full size: nobody sees the difference, and a
#: plant that has stopped changing is not made again for the next year.
_DONE = 0.97

_FT = 0.3048


@functools.lru_cache(maxsize=1)
def _guides() -> dict:
    from src.resources import resource_path                  # noqa: PLC0415
    path = os.path.join(resource_path("data"), "tree_growth.json")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def is_woody(plant: Mapping) -> bool:
    return (plant.get("plant_type") or "").strip().lower() in ("tree", "shrub")


def _word(plant: Mapping, key: str) -> str:
    return str(plant.get(key) or "").strip().lower()


def _kind(plant: Mapping) -> str:
    if _word(plant, "plant_type") == "shrub":
        return "low" if _word(plant, "branching") == "prostrate" else "shrub"
    return ("evergreen" if _word(plant, "deciduous_evergreen") == "evergreen"
            else "leafy")


def start_height(plant: Mapping, full_h: float) -> float:
    """How tall it is on planting day, in metres."""
    return min(START_M[_kind(plant)], START_SHARE * full_h)


# ── A tree twenty years after planting ──────────────────────────────────────

class After(NamedTuple):
    """A tree's height twenty years after planting, in metres."""
    low: float
    expected: float
    high: float
    by: tuple           # who says so: "usda", and the guides' keys


def _says(name: str, full_h: float) -> dict:
    """``{source: metres}``: what each source says of this tree."""
    from src.growth_sources import usda                      # noqa: PLC0415
    out: dict = {}
    u = usda(name)
    if u.get("height_20y_m") and u.get("height_mature_m"):
        out["usda"] = full_h * float(u["height_20y_m"]) / float(u["height_mature_m"])
    row = (_guides().get("trees") or {}).get(name) or {}
    if row.get("montana_ft"):
        out["montana"] = sum(row["montana_ft"]) / 2.0 * _FT
    if row.get("alberta_cm"):
        out["alberta"] = sum(row["alberta_cm"]) / 2.0 * 20 / 100.0
    return {k: min(v, GROWN * full_h) for k, v in out.items()}


def after_twenty(plant: Mapping, full_h: Optional[float] = None,
                 only: str = "") -> Optional[After]:
    """What the sources say a tree stands at twenty years after planting.
    ``only`` one of them; ``None`` for anything but a tree, and where nobody
    says and nobody was asked for alone it goes by the word for its growth."""
    if _word(plant, "plant_type") != "tree":
        return None
    full_h = float(full_h or plant.get("mature_height_meters")
                   or plant.get("mature_height_m") or 0)
    if full_h <= 0:
        return None
    says = _says(plant.get("scientific_name") or "", full_h)
    if only:
        says = {k: v for k, v in says.items() if k == only}
        if not says:
            return None
    if not says:
        x = min(GROWN * full_h, start_height(plant, full_h) + 20
                * TREE_PACE_M.get(_word(plant, "growth_rate"),
                                  TREE_PACE_M["moderate"]))
        return After(x, x, x, ())
    x = sum(says.values()) / len(says)
    return After(min(says.values()), x, max(says.values()), tuple(says))


def _who(after: After) -> str:
    """Who says so, as a sentence names them: "the USDA's figures and the
    planting guides of Montana and Alberta"."""
    guides = _guides().get("sources") or {}
    places = [guides[k]["place"] for k in after.by if k in guides]
    said = ["the USDA's figures"] if "usda" in after.by else []
    if len(places) == 1:
        said.append(f"{places[0]}'s planting guide")
    elif places:
        said.append(f"the planting guides of {' and '.join(places)}")
    return " and ".join(said)


def after_figure(plant: Mapping) -> str:
    """"about 8 m (6 to 11 m)", or "about 6 m" where the sources agree."""
    after = after_twenty(plant)
    if after is None:
        return ""
    low, x, high = (int(v + 0.5) for v in after[:3])
    return f"about {x} m" + (f" ({low} to {high} m)" if low != high else "")


def after_words(plant: Mapping) -> str:
    """"Twenty years after planting it stands about 8 m tall (6 to 11 m), by
    the USDA's figures and the planting guides of Montana and Alberta." """
    after = after_twenty(plant)
    if after is None:
        return ""
    who = _who(after) or ("this catalogue's estimate: no outside source gives "
                          "its height")
    figure = after_figure(plant).replace(" m", " m tall", 1)
    return f"Twenty years after planting it stands {figure}, by {who}."


def years_words(plant: Mapping, years: float) -> str:
    """"in about 12 years", and past a hundred no figure: nobody knows one."""
    if _word(plant, "plant_type") == "tree" and years >= 100:
        return "in a hundred years or more"
    return f"in about {years:g} year{'' if years == 1 else 's'}"


# ── The curve ───────────────────────────────────────────────────────────────

class Pace(NamedTuple):
    start: float        # metres tall on planting day
    full: float         # metres tall when old
    k: float
    p: float
    wide0: float        # width over height, on planting day and when old
    wide1: float


def _solve(start: float, full: float, p: float, height: float,
           years: float) -> float:
    """The ``k`` that has it ``height`` tall ``years`` after planting."""
    share = min(0.995, max(0.01, (height - start) / max(1e-6, full - start)))
    return -math.log(1.0 - share ** (1.0 / p)) / max(0.5, float(years))


@functools.lru_cache(maxsize=4096)
def _pace(kind: str, start: float, full_h: float, full_w: float, curve: str,
          height: float, years: float) -> Pace:
    p = SHAPE.get(curve, SHAPE["steady"]) + (
        ROOTS_FIRST if kind in ("shrub", "low") else 0.0)
    return Pace(start, full_h, _solve(start, full_h, p, height, years), p,
                START_WIDE[kind], full_w / max(1e-6, full_h))


def pace(plant: Mapping, full_h: float, full_w: float, *,
         years: Optional[float] = None, after: Optional[float] = None) -> Pace:
    """How this tree or shrub grows. ``years`` and ``after`` stand in for the
    catalogue's years and the expected height, to draw another source's."""
    start = start_height(plant, full_h)
    curve = _word(plant, "growth_curve")
    if _word(plant, "plant_type") == "tree" and not plant.get("grown_years"):
        height = after or after_twenty(plant, full_h).expected
        return _pace(_kind(plant), start, full_h, full_w, curve, height, 20.0)
    years = years or plant.get("grown_years")
    from src.succession import years_to_maturity             # noqa: PLC0415
    return _pace(_kind(plant), start, full_h, full_w, curve, GROWN * full_h,
                 float(years or years_to_maturity(plant)))


def share(plant: Mapping, summers: Optional[int], full_h: float,
          full_w: float, *, years: Optional[float] = None,
          after: Optional[float] = None) -> tuple:
    """``(tall, wide)``: the shares of its full height and width it has in
    summer number ``summers`` of its life in the yard. 1 is the summer it is
    planted, as it came from the nursery; 0 or ``None`` is fully grown."""
    if summers is None or int(summers) <= 0:
        return 1.0, 1.0
    g = pace(plant, full_h, full_w, years=years, after=after)
    grown = (1.0 - math.exp(-g.k * (int(summers) - 1))) ** g.p
    tall = (g.start + (g.full - g.start) * grown) / g.full
    if tall >= _DONE:
        return 1.0, 1.0
    ratio = g.wide0 + (g.wide1 - g.wide0) * math.sqrt(grown)
    return tall, tall * ratio / max(1e-6, g.wide1)


def years_to_full(plant: Mapping, full_h: Optional[float] = None) -> int:
    """The years until it is full grown (:data:`GROWN`), as the catalogue
    gives them in ``years_to_maturity``. Past twenty to the nearest five: the
    sources do not know better."""
    from src.succession import years_to_maturity             # noqa: PLC0415
    full_h = float(full_h or plant.get("mature_height_meters")
                   or plant.get("mature_height_m") or 0)
    if not is_woody(plant) or full_h <= 0:
        return years_to_maturity(plant)
    if _word(plant, "plant_type") == "shrub":
        most = SHRUB_PACE_M.get(_word(plant, "growth_rate"),
                                SHRUB_PACE_M["moderate"])
        need = (GROWN * full_h - start_height(plant, full_h)) / most
        return max(years_to_maturity(plant), int(need + 0.5))
    g = pace(plant, full_h, full_h)
    left = (GROWN * full_h - g.start) / (g.full - g.start)
    years = -math.log(1.0 - left ** (1.0 / g.p)) / g.k
    return int(years + 0.5) if years < 20 else 5 * int(years / 5.0 + 0.5)
