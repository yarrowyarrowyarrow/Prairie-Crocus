"""
plan_cover.py — Plan My Yard fills to a cover, not to a count (PY-4, V3.28;
docs/homeowner/07-plan-my-yard.md §4.6).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

The generator's density setting changed how many plants it placed and not how
much of the bed they covered (31%, 32%, 34% at sparse, balanced and full on a
15 x 10 m yard), and restricting the ground to a drawn bed collapsed a plan to
four or five plants. After the main pass, the critic and the top-ups, this
adds plants until the planted area's mature cover, measured exactly as the
overview measures it (``yard_overview.cover``), reaches the target the person
chose: **70%** for *Fill it now*, **40%** for *Over two or three summers* (O3,
Y3); the advanced densities aim for 25%, 45% and 70%.

What it adds: the design's own low and middle plants and the best-ranked dry
plants of its pool, the widest first (since V3.29; most numerous first before,
which filled with 22 cm violets), so a fill reads as more of the same; each at
the open spot
``OpenGround`` finds for it. It stops at the target, at the plant ceiling, or
when the next plants find no open ground, and says which. A composed plan
(V3.88, ``src/bed_composition.py``) first grows its own drifts from their
edges, at their depth, then adds kinds as wide as the plants left need.

Qt-free.
"""

from __future__ import annotations

import math
from typing import Callable, NamedTuple, Optional, Union

#: The cover a plan aims for, by the answer given (O3, Y3; §4.7).
COVER_TARGETS = {"now": 0.70, "summers": 0.40,
                 "sparse": 0.25, "balanced": 0.45, "full": 0.70}
#: What the fill adds: the herbaceous layers only (V3.29: widest first, a fill
#: that could take shrubs filled a yard with 4.5 m chokecherries), and nothing
#: that needs standing water.
FILLER_TYPES = ("wildflower", "herb", "grass", "sedge", "rush", "fern",
                "groundcover")
#: How many kinds take turns in the fill.
FILLER_KINDS = 4
#: A plant spreading less than this once grown fills too little ground to
#: fill with while bigger ones are on offer (V3.29: 64 violets, 22 cm each,
#: added 2 m² to a 150 m² yard and sent a plan to the plant ceiling).
MIN_SPREAD_M = 0.4
#: How far down the ranked pool the fill looks for a filler, so it fills
#: with good plants and not with the widest anywhere in the catalogue.
POOL_FILLERS = 12
#: A spot that adds less new cover than this share of the plant's own spread
#: is not open ground: three in a row and the fill stops.
MIN_GAIN = 0.10
_MISSES = 4

STOP_TARGET, STOP_LIMIT, STOP_FULL = "target", "limit", "full"
#: The budget is spent (F466, V5.13).
STOP_MONEY = "money"
#: A plan this far under the cover it aims for is said to be, before it is
#: made and after (V5.05). "About 69%, not 70%" is nobody's shortfall.
SHORT_BY = 0.05

#: What the window says of a plan before it is made (F411, V5.05), read off
#: plans, and again in V5.25 off 1,104 of them, when the kinds that spread had
#: gone from them (F551): plain yards of 12 to 400 m², lots with a house, beds
#: of every shape beside houses, between them and under trees (F471), as the
#: window opens, for pets and children, and with *Food for people*. A plan
#: holds about ``10.8 x cover^1.1 x area^0.72`` plants, to the ceiling: a
#: bigger yard has room for wider ones, and a fuller one overlaps more.
PLANTS_PER_COVER, PLANTS_BY_COVER, PLANTS_BY_AREA = 10.8, 1.1, 0.72
#: The cover asked for is of all the ground, so a bed that loses some of it to
#: a spruce is planted the closer on what is left, to this much of it at most.
CLOSEST = 0.78
#: Narrow plants fill ground that loses more than this share of its light, and
#: ground under a leafy tree (F463): where all of it is such, a plan holds this
#: many more. A bed along a north wall was quoted 55 plants and held 100.
DEEP_SHADE, MORE_NARROW = 0.70, 0.8
#: How many spots the light is read at to say so, and the least between two.
LIGHT_SPOTS, LIGHT_STEP_M = 150, 0.5
#: Its low price is so much a plant, and the high is twice it. With *Food for
#: people* it is as many plants and this much dearer: berries grow on shrubs.
PRICE_A_PLANT, FOOD_COSTS = 9.05, 1.09
#: At the ceiling the plants chosen are wider, so the cover falls more slowly
#: than their share of the plants it would take, and stops falling at last.
CEILING_POWER, CEILING_FLOOR = 0.65, 0.46


def target_for(density: str = "", cover: Optional[float] = None) -> float:
    """The cover a plan aims for: ``cover`` when given, else the density's."""
    if cover is not None:
        return max(0.0, min(0.95, float(cover)))
    return COVER_TARGETS.get((density or "balanced").lower(), 0.45)


class Ground(NamedTuple):
    """The ground a first figure is for (F471, V5.13): its ``m2`` as drawn, how
    much of it a plan finds open, and the share of that for narrow plants."""
    m2: float
    open_m2: float
    narrow: float = 0.0


def ground_for(proj, area, features) -> Ground:
    """The :class:`Ground` of ``area``, a shape in ``proj``'s metres: open where
    nothing stands and no conifer does, narrow where the light is short or a
    leafy tree is overhead. The figures had been for the ground as drawn."""
    from shapely.geometry import Point
    from shapely.prepared import prep
    from src import yard_kinds
    from src.exclusion import keepout_areas
    from src.plan_shade import Light
    stands = {"features": [f for f in features or []
                           if not yard_kinds.own_planting_of(f)]}
    clear, bare = area, area              # less a trunk, and less its crown
    for under in (True, False):
        keep = keepout_areas(stands, under=under).geometry(proj)
        if keep is not None:
            clear, bare = ((area.difference(keep), bare) if under else
                           (clear, area.difference(keep)))
    if clear.is_empty:
        return Ground(float(area.area), 0.0)
    light, inside, sky = Light(None, features), prep(clear), prep(bare)
    step = max(LIGHT_STEP_M, math.sqrt(clear.area / LIGHT_SPOTS))
    x0, y0, x1, y1 = clear.bounds
    spots = narrow = 0
    for i in range(int((x1 - x0) / step) + 1):
        for j in range(int((y1 - y0) / step) + 1):
            spot = Point(x0 + (i + 0.5) * step, y0 + (j + 0.5) * step)
            if inside.contains(spot):
                spots += 1
                narrow += not sky.contains(spot) or light.shade(
                    *proj.to_latlng(spot.x, spot.y)) > DEEP_SHADE
    return Ground(float(area.area), float(clear.area),
                  narrow / spots if spots else 0.0)


def estimate(ground: Union[Ground, float], target: float,
             food: bool = False) -> dict:
    """``{"plants", "low", "high", "cover"}``: about how many plants a plan for
    ``ground`` (a :class:`Ground`, or m² of plain ground) at ``target`` cover
    places, what they cost (``food``: with *Food for people*), and the cover
    they reach, before the plan is made (07 §4.3), so the dialog can say
    *about*.

    ``cover`` is ``target`` until the plant ceiling, less past it. Until V5.05
    there was no ceiling here and the count rose with the area itself: 400 m²
    was quoted 690 plants at $6,200 to $13,100, and planned with 300 at $2,700
    to $5,500. Rounded (P9)."""
    from src import sourcing
    from src.planting_rules import MAX_GENERATED_PLANTS as most
    m2, open_m2, narrow = (ground if isinstance(ground, Ground)
                           else Ground(ground, ground))
    if open_m2 <= 0 or target <= 0:
        return {"plants": 0, "low": 0, "high": 0, "cover": 0.0}
    closer = min(target * m2 / open_m2, max(target, CLOSEST))
    wanted = (PLANTS_PER_COVER * closer ** PLANTS_BY_COVER
              * open_m2 ** PLANTS_BY_AREA * (1.0 + MORE_NARROW * narrow))
    n = max(1, min(most, _round(wanted)))
    low = PRICE_A_PLANT * n * (FOOD_COSTS if food else 1.0)
    cover = target * (1.0 if wanted <= most else
                      max(CEILING_FLOOR, (most / wanted) ** CEILING_POWER))
    return {"plants": n, "low": sourcing.about(low),
            "high": sourcing.about(2 * low), "cover": cover}


def plants_for(ground: Union[Ground, float], target: float,
               budget: Optional[float], food: bool = False) -> int:
    """About how many plants of :func:`estimate`'s ``budget`` buys, or 0 with
    none, or one that buys them all (F466, V5.13)."""
    est = estimate(ground, target, food)
    whole = (est["low"] + est["high"]) / 2.0
    if not budget or budget <= 0 or budget >= whole:
        return 0
    return max(1, _round(est["plants"] * budget / whole))


def area_for(budget: float, target: float, food: bool = False) -> float:
    """How much plain ground, m², ``budget`` fills to ``target``: the beds a
    plan lays are no bigger (F567, V5.29). :func:`estimate` the other way."""
    n = budget / (1.5 * PRICE_A_PLANT * (FOOD_COSTS if food else 1.0))
    return (n / (PLANTS_PER_COVER * target ** PLANTS_BY_COVER)) ** (
        1.0 / PLANTS_BY_AREA)


def _round(x: float) -> int:
    """To 1 under 20, 5 under 100, 10 under 1,000, else 50."""
    for top, step in ((20, 1), (100, 5), (1000, 10), (float("inf"), 50)):
        if x < top:
            return int(round(x / step) * step)
    return int(x)


def _fills(row: dict) -> bool:
    """Whether a plan may fill with ``row`` at all."""
    from src.plan_leaves_out import rated_high
    from src.zoning import needs_standing_water
    return ((row.get("plant_type") or "") in FILLER_TYPES
            and not rated_high(row) and not needs_standing_water(row))


def fillers(project, pool: list, get_plant: Callable, *,
            step: int = 0) -> list:
    """The rows the fill takes turns with: the design's own fillable plants,
    most numerous first, then the pool's, the widest :data:`FILLER_KINDS`.
    ``step`` (V3.80) is how many times the fill found no room: each takes the
    next :data:`FILLER_KINDS` narrower, so gaps too small for the widest are
    filled with smaller plants rather than left. ``[]`` past the narrowest."""
    counts: dict = {}
    for p in project.placed_plants:
        counts[p.get("plant_id")] = counts.get(p.get("plant_id"), 0) + 1
    out, seen = [], set()

    def take(row):
        if row and row.get("id") not in seen and _fills(row):
            seen.add(row["id"])
            out.append(row)

    for pid, _n in sorted(counts.items(), key=lambda kv: -kv[1]):
        take(get_plant(pid))
    for row in pool[:POOL_FILLERS]:
        take(row)
    # The widest first (V3.29): the same cover in fewer plants, and a
    # variant's fill no longer runs into the plant ceiling on small ones.
    from src.yard_overview import canopy_m
    wide = sorted((r for r in out if canopy_m(r) >= MIN_SPREAD_M),
                  key=lambda r: -canopy_m(r))
    rows = wide if len(wide) >= 2 else out
    return rows[step * FILLER_KINDS:(step + 1) * FILLER_KINDS]


def fill_spacing(fillers: list, widest: float) -> float:
    """How far apart the Overview's *Fill the gaps* plants ``fillers``: their
    own grown width, from :data:`MIN_SPREAD_M` to ``widest`` (V3.80). On a
    fixed 60 cm grid plants 45 cm across covered under half the bare ground,
    and the button's promise (O3: the item turns *Looks good*) held only for
    a design whose fillers were wider."""
    if not fillers:
        return widest
    from src.yard_overview import canopy_m                    # noqa: PLC0415
    return max(MIN_SPREAD_M, min(widest, min(canopy_m(r) for r in fillers)))


def _rounds(project, pool: list, get_plant: Callable, comp, fits: Callable,
            need: float, wide: list, first: list):
    """``(rows, growing)``, the kinds the fill takes turns with, one list
    after another as each finds no more room. A composed plan's drifts first,
    then its ``wide`` kinds (V3.88); then the widest fillers and narrower ones
    (V3.80); and last what comes after them in the ranked ``pool``, a dozen at
    a time (V5.13). A plan of berries had one low plant and five tall ones to
    fill with, all six at their share, and stopped at 64% of a bed with sixty
    good flowers farther down its list."""
    from src.yard_overview import canopy_m
    rows, step = first, 0
    while rows:
        yield rows, True
        step += 1
        rows = comp.growing(project, get_plant, need, FILLER_TYPES, step,
                            fits, wide, MIN_SPREAD_M)
    rows, step = fillers(project, pool, get_plant), 0
    while rows:
        yield rows, False
        step += 1
        rows = fillers(project, pool, get_plant, step=step)
    for i in range(POOL_FILLERS, len(pool), POOL_FILLERS):
        rows = sorted((r for r in pool[i:i + POOL_FILLERS]
                       if _fills(r) and fits(r)
                       and canopy_m(r) >= MIN_SPREAD_M),
                      key=lambda r: -canopy_m(r))
        for j in range(0, len(rows), FILLER_KINDS):
            yield rows[j:j + FILLER_KINDS], False


def fill_to_cover(project, existing_features, ground, pool: list, target: float,
                  *, limit: int, get_plant: Optional[Callable] = None,
                  refuse: Optional[Callable] = None,
                  grass_share: Optional[float] = None,
                  tall_share: Optional[float] = None,
                  leave=frozenset(), budget: Optional[float] = None) -> dict:
    """Add plants to ``project`` until its cover reaches ``target``, none of
    the kinds ``leave`` names, while a ``budget`` buys them (F466, V5.13).

    ``ground`` is the design's ``OpenGround``; ``pool`` the ranked catalogue
    rows the plan chose from; ``refuse(lat, lng, row)`` turns a spot down (a
    front yard's street band, for a plant too tall for it). Of several beds
    (``ground.shares``, F477) those short of the cover are filled first, and
    each of them, though another be so full that the whole has enough. Returns
    ``{"added", "cover", "stopped", "beds"}`` (how full each bed is) and,
    where it stopped with ground left, ``"under"``: the share of the ground
    under trees already here with nothing planted under them."""
    from shapely.geometry import Point
    from src import yard_overview
    if get_plant is None:
        from src.db.plants import get_plant                   # noqa: PLC0415
    whole = {"features": yard_overview.for_a_plan(
        list(project.as_dict().get("features") or [])
        + list(existing_features or []))}
    proj, area = yard_overview.local_area(whole)
    if area is None or area.area <= 0:
        return {"added": 0, "cover": 0.0, "stopped": STOP_FULL, "beds": []}
    total = area.area
    covered = yard_overview._discs(proj, whole, get_plant)
    covered = covered.intersection(area) if covered is not None else None

    def share():
        return (covered.area / total) if covered is not None else 0.0

    # Grasses stay a minority in a pollinator plan (V3.80, ``grass_share``,
    # src/plan_layers.py): the widest fillers are often grasses, and a fill of
    # them made half a plan grass. So do tall plants, and each kind (V3.88);
    # and a plant rated highly poisonous, in a plan only for an animal the
    # person chose, is never what a plan fills with (V5.05, F410).
    from src import plan_budget
    from src.plan_layers import (both, but_not, grass_room, kind_room,
                                 share_room, tall_room)
    from src.plan_leaves_out import rated_high
    rows_now = [get_plant(p.get("plant_id")) or {}
                for p in project.placed_plants]
    purse = plan_budget.room(rows_now, budget, filter(_fills, pool))
    room = both(grass_room(rows_now, grass_share),
                tall_room(rows_now, tall_share), kind_room(rows_now),
                share_room(rows_now, 0.0, rated_high), but_not(leave), purse)
    comp = getattr(ground, "composer", None)
    need, wide, rows = (comp.filling(
        project, pool, get_plant, target - share(), total,
        limit - len(project.placed_plants), MIN_SPREAD_M, FILLER_TYPES, room)
        if comp else (MIN_SPREAD_M, [], []))
    beds, kinds = getattr(ground, "shares", None), (comp, room, need, wide, rows)
    if beds is not None:
        beds.begin()
    rounds = _rounds(project, pool, get_plant, *kinds)
    rows, growing = next(rounds, ([], False))
    added, misses, turn, streak = 0, 0, 0, 0
    stopped, before = STOP_FULL, len(rows_now)
    while rows:
        if share() >= target and not (beds is not None
                                      and beds.hungry(SHORT_BY)):
            stopped = STOP_TARGET
            break
        if before + added >= limit:
            stopped = STOP_LIMIT
            break
        if purse.out():
            stopped = STOP_MONEY
            break
        row = rows[turn % len(rows)]
        # A composed plan's drifts grow from their edges (V3.88).
        spot = ((ground.grow_spot(row) if growing else ground.fill_spot(row))
                if room(row) else None)
        if spot is not None:
            lat, lng = spot
            x, y = proj.to_xy(lat, lng)
            disc = Point(x, y).buffer(yard_overview.canopy_m(row) / 2.0, 24)
            new = disc.intersection(area)
            gain = (new.difference(covered).area if covered is not None
                    else new.area)
            if (gain < MIN_GAIN * disc.area
                    or (refuse and refuse(lat, lng, row))
                    or (comp is not None and comp.misplaced(row, lat, lng))):
                spot = None
        if spot is None:
            misses, turn, streak = misses + 1, turn + 1, 0
            # A drift that cannot grow cannot until another does: one round.
            if misses >= (1 if growing else _MISSES) * len(rows):
                (rows, growing), misses = next(rounds, ([], False)), 0
                if not rows and beds is not None and beds.settle():
                    # What is short takes no more: round again in the rest.
                    rounds = _rounds(project, pool, get_plant, *kinds)
                    rows, growing = next(rounds, ([], False))
            continue
        misses = 0
        project.place_plant(row["id"], lat, lng, quantity=1)
        room.note(row)
        if beds is not None:
            beds.count()
        covered = new if covered is None else covered.union(new)
        added += 1
        # A composed plan adds a few of one kind in a row (V3.88): a clump.
        streak += 1
        if comp is None or streak >= comp.run(row):
            turn, streak = turn + 1, 0
    return {"added": added, "cover": share(), "stopped": stopped,
            "beds": beds.full if beds is not None else [],
            "under": (_under_trees(proj, area, existing_features,
                                   project.placed_plants)
                      if stopped == STOP_FULL else 0.0)}


def falls_short(project, existing_features, reached: float, beds=None,
                had: list = ()) -> bool:
    """Whether the plan now covers less than the ``reached`` share by
    :data:`SHORT_BY` or more, measured as the overview does; or one of its
    ``beds`` less than it ``had`` by as much (F477)."""
    from src import yard_overview
    if beds and beds.lost(had, SHORT_BY):
        return True
    now = yard_overview.cover({"features": yard_overview.for_a_plan(
        list(project.as_dict().get("features") or [])
        + list(existing_features or []))})
    return bool(now) and reached - now["share"] >= SHORT_BY


def _under_trees(proj, area, existing_features, placed=()) -> float:
    """The share of ``area`` under the trees already here that the plan put
    nothing under: a conifer, or a crown too low (``src.exclusion``)."""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    from src.succession_engine import static_casters_from_project
    stand = [Point(*proj.to_xy(p["lat"], p["lng"])) for p in placed]
    crowns = [Point(*proj.to_xy(c["lat"], c["lng"])).buffer(c["radius_m"], 24)
              for c in static_casters_from_project(
                  {"features": list(existing_features or [])})
              if c.get("kind") == "tree" and c.get("radius_m")]
    crowns = [c for c in crowns if not any(c.contains(p) for p in stand)]
    return (unary_union(crowns).intersection(area).area / area.area
            if crowns else 0.0)
