"""
src/wild_ground.py — what the ground of a wild community is (V5.14, F482).

Design principle P2 (the best designs disappear into their context), P5
(perception is constructed) and P9 (uncertainty is a feature: never false
precision) — see docs/DESIGN_PHILOSOPHY.md.

Until V5.14 all seven walks (``src/reference_ecosystem.py``) stood on one
painted green that read as a mown lawn: the dry prairie, the spruce wood and the
marsh alike, under words that said "a near-treeless sea of grama and
needlegrass" or "standing-water habitat". This says, once, what the ground of
each is made of, and the viewer draws it (``html/scene3d/02v-wildsquares.js``
what each is built of, ``02w-wildwalk.js`` how it lies and stands):

* the **open ground**, which goes on to the horizon: the scene's ``ground``;
* the **floor under each tree and tall shrub**: leaves under a broadleaved one,
  needles under a conifer;
* and **what there is besides**, by the community's own words: bare soil
  between the bunches of the dry prairie, moss in the woods, water in the hollows
  of the wet meadow and along the streamside.

**It is a kind of ground and not a survey of one (P9).** A walk is an
illustration of a community, in no real place. How tall the grass stands and
what it is coloured are the viewer's stated estimates, read off photographs of
such places; it is of no species, nothing counts it, and nothing in it is one of
the community's plants, which stand in it as themselves.

**It goes by where the trees stand and how wide they are when grown**, never by
the year: nothing on the ground moves with the Year slider.

Qt-free, DB-free, network-free: plain arithmetic in scene metres (+x east,
+y north).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Optional

#: What lies under a crown (the viewer's ``SURFACE_LOOK``).
LEAF_FLOOR, NEEDLE_FLOOR = "leaf_floor", "needle_floor"
BARE_SOIL, MOSS, WATER = "bare_soil", "moss", "water"


@dataclass(frozen=True)
class Patches:
    """Some of what there is besides: ``count`` places of ``kind``, each between
    ``least`` and ``most`` metres across, out to :data:`REACH_M` from the middle
    and none nearer to it than ``clear``."""

    kind: str
    count: int
    least: float
    most: float
    clear: float = 0.0


@dataclass(frozen=True)
class Wild:
    """One community's ground."""

    ground: str
    patches: tuple = ()
    #: A stream past the north edge of the stand.
    stream: bool = False


#: The community (``reference_ecosystem.REFERENCE_COMMUNITIES``) → its ground.
WILD: dict = {
    "aspen_parkland": Wild("parkland"),
    "mixedgrass_prairie": Wild(
        "mixedgrass", (Patches(BARE_SOIL, 26, 0.7, 2.6),)),
    "fescue_foothills": Wild("foothills"),
    "boreal_mixedwood": Wild("forest", (Patches(MOSS, 30, 1.0, 3.6),)),
    "riparian": Wild("streamside", stream=True),
    "wet_meadow": Wild(
        "sedge_meadow", (Patches(WATER, 15, 1.0, 3.2, clear=3.4),)),
    "subalpine_montane": Wild(
        "mountain", (Patches(MOSS, 14, 0.8, 2.6),
                     Patches(BARE_SOIL, 10, 0.6, 1.8))),
}
_DEFAULT = "aspen_parkland"

#: Every kind of open ground a walk can have, and every kind of place on it: the
#: viewer has a look for each (tests/test_wild_ground.py).
GROUNDS = tuple(w.ground for w in WILD.values())
SURFACES = (LEAF_FLOOR, NEEDLE_FLOOR, BARE_SOIL, MOSS, WATER)

#: How far from the middle there are such places. The stand is 26 m across and
#: the haze begins at 35 m.
REACH_M = 32.0
#: A floor's radius beside its crown's when grown, and the least and most of it:
#: leaves come down under a crown and thin out past it.
FLOOR_SHARE = {"tree": 0.74, "shrub": 0.7}
FLOOR_M = {"tree": (1.7, 3.9), "shrub": (0.5, 1.6)}
#: A shrub narrower than this keeps its grass.
FLOOR_SHRUB_M = 1.2
#: Water and bare soil keep this far from a stem.
STEM_CLEAR_M = {"tree": 1.6, "shrub": 1.0}
HERB_CLEAR_M = 0.45
#: The stream: how wide it is, how far past the last plant its near side runs,
#: how much of it stones, and how far it is drawn either way: until the haze has
#: it (``STAGE_FADE_TO``, html/scene3d/02-plants.js).
STREAM_WIDE_M, STREAM_PAST_M, STREAM_SHORE_M = 5.2, 1.6, 1.0
STREAM_RUN_M = 128.0
#: Beside the stand it keeps to its place; from this far along it bends as it
#: likes, by as much as this.
STREAM_FREE_M, STREAM_BEND_M = (14.0, 46.0), 12.0


def wild_of(project: dict) -> Wild:
    """The ground of a walk's community; one nobody knows is the parkland, as
    its plants are (``reference_ecosystem.reference_community``)."""
    props = (project or {}).get("properties") or {}
    return WILD.get(props.get("reference_ecoregion") or "", WILD[_DEFAULT])


def _blob(x: float, y: float, radius: float, rng: random.Random,
          points: int = 16, longer: float = 0.0, rough: float = 1.0) -> list:
    """A ring round (x, y) that nobody drew: no circle, and no corner."""
    a, b, c, turn = (rng.random() * math.tau for _ in range(4))
    out = []
    for k in range(points):
        t = k / points * math.tau
        r = radius * (1.0 + rough * (0.15 * math.sin(2 * t + a)
                                     + 0.1 * math.sin(3 * t + b)
                                     + 0.05 * math.sin(5 * t + c)))
        px, py = r * (1.0 + longer) * math.cos(t), r * math.sin(t)
        out.append([round(x + px * math.cos(turn) - py * math.sin(turn), 2),
                    round(y + px * math.sin(turn) + py * math.cos(turn), 2)])
    return out


def _woody(plants: list) -> list:
    """What drops leaves or needles: ``(x, y, kind of plant, crown when grown,
    whether a conifer)``. Not the seedlings that come with the years."""
    out = []
    for p in plants or ():
        kind = p.get("plant_type")
        if kind not in FLOOR_M or p.get("recruit"):
            continue
        crown = float(p.get("mature_canopy_m") or p.get("canopy_m") or 0.0)
        out.append((float(p["x"]), float(p["y"]), kind, crown,
                    p.get("leaf_shape") in ("needle", "scale")))
    return out


def floors(plants: list) -> list:
    """The floor under each tree and each shrub tall enough to have one."""
    out = []
    for x, y, kind, crown, conifer in _woody(plants):
        if kind == "shrub" and crown < FLOOR_SHRUB_M:
            continue
        low, high = FLOOR_M[kind]
        radius = min(high, max(low, crown / 2.0 * FLOOR_SHARE[kind]))
        out.append({"kind": NEEDLE_FLOOR if conifer else LEAF_FLOOR,
                    "ring": _blob(x, y, radius,
                                  random.Random(f"floor|{x:.1f}|{y:.1f}"))})
    return out


def patches(wild: Wild, plants: list) -> list:
    """The places of ``wild``: each clear of the stems, and water and bare soil
    of everything that grows."""
    stems = [(x, y, STEM_CLEAR_M[kind])
             for x, y, kind, _crown, _conifer in _woody(plants)]
    herbs = [(float(p["x"]), float(p["y"]), HERB_CLEAR_M)
             for p in plants or () if p.get("plant_type") not in FLOOR_M]
    out = []
    for row in wild.patches:
        rng = random.Random(f"{wild.ground}|{row.kind}")
        away = stems + ([] if row.kind == MOSS else herbs)
        placed: list = []
        for _try in range(row.count * 40):
            if len(placed) == row.count:
                break
            radius = (row.least + (row.most - row.least)
                      * rng.random() ** 1.6) / 2.0
            # As many near as far, so that there are some where a person stands.
            far = REACH_M * rng.random() ** 0.72
            turn = rng.random() * math.tau
            x, y = far * math.cos(turn), far * math.sin(turn)
            if (far - radius * 1.5 < row.clear
                    or any(math.hypot(x - a, y - b) < radius * 1.3 + r
                           for a, b, r in away)
                    or any(math.hypot(x - a, y - b) < (radius + r) * 1.5
                           for a, b, r in placed)):
                continue
            placed.append((x, y, radius))
            out.append({"kind": row.kind,
                        "ring": _blob(x, y, radius, rng, 30, 0.35,
                                      1.0 if row.kind == WATER else 2.1)})
    return out


def stream(plants: list) -> dict:
    """The stream past the stand's north edge, in no straight line."""
    north = max((float(p["y"]) + float(p.get("mature_canopy_m") or 0.4) * 0.25
                 for p in plants or ()), default=8.0)
    half, swing = STREAM_WIDE_M / 2.0, 1.9
    middle = north + STREAM_PAST_M + STREAM_SHORE_M + half + swing

    def at(x: float) -> tuple:
        t = min(1.0, max(0.0, (abs(x) - STREAM_FREE_M[0])
                         / (STREAM_FREE_M[1] - STREAM_FREE_M[0])))
        y = middle + swing * (0.68 * math.sin(x / 10.5 + 0.7)
                              + 0.32 * math.sin(x / 4.3 + 2.1))
        y += STREAM_BEND_M * t * t * (3 - 2 * t) * math.sin(x / 27.0 + 0.9)
        wide = half * (1.0 + 0.24 * math.sin(x / 6.7 + 1.3)
                       + 0.12 * math.sin(x / 2.6 + 0.4))
        return y - wide, y + wide

    steps, x = [], -STREAM_RUN_M
    while x <= STREAM_RUN_M:
        steps.append(round(x, 2))
        x += 2.0 if abs(x) < 34.0 else 4.0
    near = [[x, round(at(x)[0], 2)] for x in steps]
    far = [[x, round(at(x)[1], 2)] for x in reversed(steps)]
    return {"kind": WATER, "ring": near + far, "shore_m": STREAM_SHORE_M}


def surfaces(project: dict, plants: Optional[list]) -> list:
    """Everything that lies on a walk's ground, bottom first."""
    wild = wild_of(project)
    out = patches(wild, plants or [])
    soft = [s for s in out if s["kind"] != WATER]
    wet = [s for s in out if s["kind"] == WATER]
    if wild.stream:
        wet.append(stream(plants or []))
    return soft + floors(plants or []) + wet
