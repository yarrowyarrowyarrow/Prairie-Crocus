"""
yard_wind.py — how much of the strong wind reaches a yard, in words (V5.13,
F504; docs/plans/V5.13-a-use-test-and-the-rain.md).

Design principles P5 and P9 — see docs/DESIGN_PHILOSOPHY.md.

The Wind page draws the lee of everything that stands, for one wind at a time,
and between close houses that picture is one colour: a person learned nothing
from it. What is asked of a yard is which part of it the wind gets at. So:

* **every strong wind is read** (:func:`src.wind.strong_winds`), each for as
  much as it blows here. One direction alone said a tenth of a back yard was
  sheltered, and the next point of the compass said all of it;
* **front and back**, each past the house's own walls, as the Slope page has
  them (:mod:`src.yard_slope`); the yard whole where nobody knows which side the
  street is on;
* of each, **how much of that wind finds it in nobody's lee**, by
  :mod:`src.wind_shadow`'s calmer two bands (the outermost is counted as open),
  and which end is the windy one, where one is;
* **where a hedge would help**: the sides of the most open part that the strong
  winds come over, never the side the house stands on, and nothing at all where
  most of it is kept off already.

It is read of what is drawn, the plants fully grown. With no house on the map the
yard is read whole and *as drawn*, and no hedge is advised, since the house is
most of the answer (a park has none, and is read so for good); where a hedge is
and no house next door is on the map, that is said.

Qt-free; shapely and numpy. 5 to 60 ms for a yard and a fifth of a second for the
example park, so it is asked for while the page is looked at
(``src/wind_shadow_flow.py``) and not on every edit.
"""

from __future__ import annotations

import math
from typing import Optional

from src import wind, wind_shadow, yard_slope
from src.frontage import compass
from src.shadow_geometry import _HAVE_SHAPELY, _MetricOrigin

try:
    import numpy as np
    _HAVE_NUMPY = True
except ImportError:  # pragma: no cover
    _HAVE_NUMPY = False

if _HAVE_SHAPELY:
    import shapely
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

#: The yard is looked at every metre, and a big one at about this many places.
STEP_M, PLACES = 1.0, 600
#: The winds that are read: the commonest, until they make this much of the
#: strong hours; and only the first few where this many things stand.
ENOUGH, MANY, FEW = 0.9, 150, 4
#: In these bands of a lee a place is out of the wind.
LEE = ("strong", "moderate")
#: Less of a part than this is not read.
LEAST_M2 = 12.0
#: A part has a windy end where its windier and its calmer places are so much
#: apart in how much finds them, and in where they are (a share of its length).
APART, ASIDE = 0.4, 0.25
#: Open to more than this of the wind, a part is worth a hedge.
WORTH_IT = 0.4

#: Before there is a wind, and before there is a yard to read.
BEFORE = ("When your yard's wind is here, this says which part of the yard the "
          "strong winds reach.")
NO_OUTLINE = ("With your yard's outline and your house on the map, this says "
              "which part of the yard it reaches.")
NO_HOUSE = ("With a house on the map too, this says what it keeps the wind "
            "off, front and back.")
NO_NEIGHBOURS = ("The houses next door may keep off more: Scan this area (Yard "
                 "→ Already here) puts them on the map.")
WHY = ("Strong is 20 km/h and over: enough to dry plants out and carry snow "
       "away. Buildings, fences, hedges, trees and your plants fully grown all "
       "count as shelter. It is an estimate, so go and stand outside on a "
       "windy day.")


# ── The reading ──────────────────────────────────────────────────────────────

def _polygon(o, ring: list):
    p = Polygon([o.to_xy(q[0], q[1]) for q in ring])
    return p if p.is_valid else p.buffer(0)


def _places(ground) -> tuple:
    """``(x, y)``, the places a piece of ground is looked at."""
    west, south, east, north = ground.bounds
    step = max(STEP_M, math.sqrt(ground.area / PLACES))
    x, y = np.meshgrid(np.arange(west + step / 2.0, east, step),
                       np.arange(south + step / 2.0, north, step))
    x, y = x.ravel(), y.ravel()
    inside = shapely.contains_xy(ground, x, y)
    return x[inside], y[inside]


def _winds(winds: list, things: int) -> list:
    out, so_far = [], 0.0
    for deg, share in winds[:FEW if things > MANY else None]:
        if so_far >= ENOUGH:
            break
        out.append((deg, share))
        so_far += share
    return out


def _open(x, y, o, casters: list, winds: list):
    """How much of the strong wind finds each place in nobody's lee, 0 to 1."""
    out, total = np.zeros(len(x)), 0.0
    for deg, share in _winds(winds, len(casters)):
        lee = np.zeros(len(x), dtype=bool)
        for c, belt in zip(casters, wind_shadow.belts(casters, deg)):
            cx, cy = o.to_xy(c["lng"], c["lat"])
            away = max(x.min() - cx, cx - x.max(), y.min() - cy, cy - y.max())
            if away > wind_shadow.reach_of(c, belt) + c["half_width_m"]:
                continue
            for strength, poly in wind_shadow.bands_of(c, deg, belt):
                if strength in LEE:
                    lee |= shapely.contains_xy(poly, x - cx, y - cy)
        out += share * ~lee
        total += share
    return out / total


def _windy_end(x, y, reached) -> Optional[str]:
    """Which end of a part the wind gets at, where the other is out of it."""
    if (np.percentile(reached, 90) - np.percentile(reached, 10)) < APART:
        return None
    windy = reached >= np.percentile(reached, 75)
    calm = reached <= np.percentile(reached, 25)
    if reached[windy].mean() < 0.5:
        return None
    dx, dy = (float(v[windy].mean() - v[calm].mean()) for v in (x, y))
    if math.hypot(dx, dy) < ASIDE * max(np.ptp(x), np.ptp(y)):
        return None
    return compass(math.degrees(math.atan2(dx, dy)) % 360.0)


def _sides(winds: list, house: Optional[float]) -> list:
    """The sides the strong winds come over, the most of them first, but the one
    the house is on (a bearing)."""
    over = {}
    for faces in (0.0, 90.0, 180.0, 270.0):
        if house is None or abs((faces - house + 180.0) % 360.0 - 180.0) >= 45.0:
            over[faces] = sum(
                share * max(0.0, math.cos(math.radians(deg - faces)))
                for deg, share in winds)
    most = max(over.values(), default=0.0)
    return [compass(f) for f, v in sorted(over.items(), key=lambda t: -t[1])
            if v >= most / 2.0 and v > 0.0]


def read(project: dict, winds: list,
         casters: Optional[list] = None) -> Optional[dict]:
    """How much of ``winds`` (:func:`src.wind.strong_winds`) reaches the yard in
    ``project``: ``{"parts": [{"name", "m2", "open", "end"?}, …], "hedge":
    {"part", "sides"} | None, "house": bool, "neighbours": bool}``, or ``None``
    with no outline to read."""
    if not (_HAVE_SHAPELY and _HAVE_NUMPY and winds):
        return None
    place = yard_slope.place_of(project)
    ring = place["ring"]
    if len(ring) < 3:
        return None
    if casters is None:
        casters = wind_shadow.casters_from_project(project)
    o = _MetricOrigin(sum(p[1] for p in ring) / len(ring),
                      sum(p[0] for p in ring) / len(ring))
    yard = _polygon(o, ring)
    out = {"parts": [], "hedge": None, "house": len(place["house"]) >= 3,
           "neighbours": any(
               c.get("building") and not yard.contains(
                   shapely.Point(o.to_xy(c["lng"], c["lat"])))
               for c in casters)}
    ground = yard.difference(unary_union(
        [_polygon(o, r) for r in place["built"]]))
    x, y = _places(ground) if ground.area >= LEAST_M2 else ((), ())
    if not len(x):
        return out
    reached = _open(x, y, o, casters, winds)
    each, street = ground.area / len(x), place["street"]
    split = [("yard", np.ones(len(x), dtype=bool))]
    if street is not None and out["house"]:
        split = yard_slope.front_and_back(
            x, y, [o.to_xy(p[0], p[1]) for p in place["house"]], street)
    for name, m in split:
        if m.sum() * each < LEAST_M2:
            continue
        part = {"name": name, "m2": round(float(m.sum() * each), 1),
                "open": round(float(reached[m].mean()), 2)}
        end = _windy_end(x[m], y[m], reached[m])
        if end:
            part["end"] = end
        out["parts"].append(part)
    worst = max(out["parts"], key=lambda p: p["open"], default=None)
    if worst and worst["open"] > WORTH_IT and out["house"]:
        house = {"front": street + 180.0, "back": street}.get(
            worst["name"]) if street is not None else None
        sides = _sides(winds, house)
        if sides:
            out["hedge"] = {"part": worst["name"], "sides": sides}
    return out


# ── The words ────────────────────────────────────────────────────────────────

_YOUR = {"front": "Your front yard", "back": "Your back yard",
         "yard": "Your yard"}
_SHARE = ((0.2, "is well sheltered"),
          (0.4, "is mostly sheltered"),
          (0.6, "is open to about half of it"),
          (0.8, "is open to most of it"),
          (1.0, "is open to nearly all of it"))


def _part_words(part: dict) -> str:
    share = float(part["open"])
    out = f"{_YOUR[part['name']]} " + next(
        (words for upto, words in _SHARE if share <= upto), _SHARE[-1][1])
    if part.get("end") and share <= WORTH_IT:
        out += f", except the {part['end']} end"
    elif part.get("end"):
        out += f", most of all its {part['end']} end"
    return out + "."


def sentences(said: Optional[dict]) -> list:
    """What :func:`read` found, a sentence each."""
    if not said:
        return []
    parts = said["parts"]
    out = [_part_words(p) for p in parts]
    tails = {line.split(" is ", 1)[1] for line in out}
    if len(out) > len(tails):                 # one line for the same of both
        out = [f"Your yard is {tails.pop()}"]
    elif len(parts) > 1 and all(p["open"] <= WORTH_IT for p in parts):
        ends = " and ".join(f"the {p['end']} end of the {p['name']}"
                            for p in parts if p.get("end"))
        out = ["Your yard is well sheltered"
               + (f", except {ends}." if ends else ".")]
    if not said["house"]:
        return [f"As drawn, {line[0].lower()}{line[1:]}"
                for line in out] + [NO_HOUSE]
    hedge = said["hedge"]
    if hedge:
        whose = _YOUR[hedge["part"]].lower()
        sides = " and ".join(hedge["sides"])
        out.append(f"A hedge or a row of shrubs along {whose}'s {sides} "
                   f"{'sides' if len(hedge['sides']) > 1 else 'side'} would "
                   "keep off much of it.")
        if not said["neighbours"]:
            out.append(NO_NEIGHBOURS)
    elif out:
        out.append("A hedge or fence would add little.")
    return out


def lines(project: dict, rose: Optional[dict],
          casters: Optional[list] = None) -> list:
    """The Wind page's sentences for a design and its rose
    (:func:`src.wind.get_wind_summary`): where the strong wind is from, what of
    the yard it reaches, and what would keep it off."""
    block = (rose or {}).get("annual")
    strong = wind.strong_from(block)
    if strong is None:
        return []
    if not (_HAVE_SHAPELY and _HAVE_NUMPY):
        return [wind.coming(strong)]
    said = read(project, wind.strong_winds(block), casters)
    return [wind.coming(strong)] + (
        [NO_OUTLINE] if said is None else sentences(said))
