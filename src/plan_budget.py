"""
plan_budget.py — a plan keeps to the money it is given (F466, V5.13).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md. A price is a range and an
estimate (:mod:`src.sourcing`); a plan is held to the middle of it.

Plan My Yard's *Budget* box says "about how much to spend on plants". Until
V5.13 one plant of each kind was held to it and the drifts were then made
whatever they cost: $100 for a yard of 1,200 m² came back as 202 plants at
about $2,450. And a plan with a budget of any size was never filled, so $5,000
bought 28 plants for a bed that gets 55 when nobody names a price.

Now the plan is sized to the money and every step asks what is left:

* :class:`Purse`: the ground under trees already here, a rain garden and the
  open ground each get their share, by size.
* :func:`afford`: the open ground is planned to the largest share of the cover
  asked for whose plants the money buys: fewer kinds, each still in drifts,
  and not one of everything. A front yard's street edge takes
  :data:`EDGE_SHARE` of it at most, its drifts spread along the whole edge.
* :func:`keep_to`: what the last steps added past it (a plant for the food
  web, a goal, an animal) comes back out of the biggest drifts.
* :func:`room`: the fill plants while there is money, to the cover asked for.

A plan its budget covers is the plan without one, to the last plant
(``tests/test_plan_budget.py``).

Qt-free, no network.
"""

from __future__ import annotations

from collections import Counter
from typing import Callable, Iterable, Optional

from src import why_here

#: The most of the open ground's money a front yard's street edge takes.
EDGE_SHARE = 1.0 / 3.0
#: One plant costs this share of the budget at most, where a cheaper one does.
ONE_PLANT_SHARE = 0.2
#: A plan the money cuts short is mended with a plant for each so many it has.
PLANTS_A_REPAIR = 8
#: How many shares of the cover are tried for the largest the money buys, how
#: much one may fall to another, and what of the money is near enough.
TRIES, STEP, NEAR = 10, (0.2, 0.95), 0.93


def price(row: dict) -> float:
    """The middle of one plant's price range."""
    from src.sourcing import plant_price_range
    low, high = plant_price_range(row or {})
    return (low + high) / 2.0


def middle(items: Iterable, get_plant: Optional[Callable] = None) -> float:
    """The middle of what ``items`` cost (``sourcing.estimate_cost``)."""
    from src.sourcing import estimate_cost
    low, high = estimate_cost(items, get_plant)
    return (low + high) / 2.0


def whole(area_m2: float, cover: float, goals: Iterable = ()) -> float:
    """About what a plan for ``area_m2`` at ``cover`` costs, the middle of
    what the window says before one is made (``plan_cover.estimate``)."""
    from src.plan_cover import estimate
    est = estimate(area_m2, cover, "food_producing" in (goals or ()))
    return (est["low"] + est["high"]) / 2.0


def split(budget: Optional[float], *areas: float) -> tuple:
    """``budget`` over grounds of these ``areas``, each its share by size.
    ``None`` for each without a budget."""
    if not budget or budget <= 0:
        return tuple(None for _ in areas)
    whole = sum(max(0.0, a) for a in areas)
    return tuple(budget * max(0.0, a) / whole if whole > 0 else budget
                 for a in areas)


class Purse:
    """A ``budget`` over a plan's grounds, by their size: ``yard`` for the
    open ground and the ground under trees already here (``under``, a
    ``under_trees.Ground``), ``main`` of it for the open ground alone, and
    ``garden`` for the rain gardens. All ``None`` without a budget."""

    __slots__ = ("yard", "main", "garden")

    def __init__(self, budget: Optional[float], open_m2: float, under,
                 features):
        from src import rain_garden_planting
        self.yard, self.garden = split(
            budget, open_m2 + (under.area_m2 if under else 0.0),
            rain_garden_planting.area_m2(features) if budget else 0.0)
        self.main = (split(self.yard, under.open_m2, under.area_m2)[0]
                     if under else self.yard)


# ── The main pass ──────────────────────────────────────────────────────────

def main_cost(chosen: list, aim: Optional[int], woody: dict,
              others: Iterable[dict] = (), most: float = float("inf")) -> float:
    """The middle price of a main pass (``llm_design._kinds_and_aim``): its
    trees and shrubs, and the rest of its ``aim``, at ``most`` so many plants
    in all, at the average of its other kinds, ``others`` (the meadow's and
    the communities') among them."""
    from src.plan_layers import layer_of
    trees = sum(price(r) * woody.get(r.get("id"), 0) for r in chosen)
    low = [price(r) for r in list(chosen) + list(others)
           if layer_of(r) != "woody"]
    n = max(0, min(int(aim or 0), most) - sum(woody.values()))
    return trees + (n * sum(low) / len(low) if low else 0.0)


def afford(sized: Callable[[float], tuple], money: Optional[float],
           edge: float = 0.0) -> tuple:
    """``(plan, edge)``: ``sized(share)`` at the largest share of the cover
    asked for whose plants ``money`` buys (its last item is what they cost),
    and what a front yard's street edge, ``edge`` dollars whole, may spend:
    :data:`EDGE_SHARE` of the money where the two together cost more. The
    whole of both without ``money``."""
    share, plan = 1.0, sized(1.0)
    if money is None or plan[-1] + edge <= money:
        return plan, edge
    edge = min(edge, EDGE_SHARE * money)
    money -= edge
    fits, low, high = None, 0.0, 1.0
    for _ in range(TRIES):
        if plan[-1] <= money:
            fits, low = plan, share
            if plan[-1] >= NEAR * money:
                break
        else:
            high = share
        # Down by what it is too dear, then between the two.
        share = ((low + high) / 2.0 if fits else
                 share * max(STEP[0], min(STEP[1], money / plan[-1])))
        plan = sized(share)
    return fits or plan, edge


def trim_spec(p_items, p_mixes, c_groups, c_mixes, budget, expected: Callable):
    """One plant of each kind, the meadow and the communities, held to the
    budget before anything is placed.

    The atomic communities are costed first (every repeat and every expected
    mix pocket), dropping community groups/mixes lowest-ranked-first when they
    alone blow the budget (only while plants remain to carry the design); then
    individual plants, the priciest first; then whole plant mixes (never one
    trimmed inside, which would skew its ratios) until the remainder fits.
    ``expected(members, total)`` counts a mix's members
    (``llm_design._expected_mix_counts``). Returns ``(p_items, p_mixes,
    c_groups, c_mixes, n_dropped)``."""
    if not budget or budget <= 0:
        return p_items, p_mixes, c_groups, c_mixes, 0
    from src.sourcing import polyculture_cost, trim_to_budget

    def _communities_mid_cost() -> float:
        expanded = [g["id"] for g in c_groups for _ in range(g["count"])]
        for mix in c_mixes:
            for cid, n in expected(mix["members"], mix["count"]).items():
                expanded.extend([cid] * n)
        lo, hi = polyculture_cost(expanded)
        return (lo + hi) / 2.0

    dropped = 0
    cmid = _communities_mid_cost()
    while cmid > budget and (p_items or p_mixes) and (c_groups or c_mixes):
        if c_mixes:
            c_mixes = c_mixes[:-1]      # drop lowest-priority first
        else:
            c_groups = c_groups[:-1]
        dropped += 1
        cmid = _communities_mid_cost()
    if cmid > budget and (p_items or p_mixes):
        c_groups, c_mixes = [], []
        cmid = 0.0

    p_items, n = trim_to_budget(p_items, max(budget - cmid, 0.0))
    dropped += n
    remaining = max(
        budget - cmid - middle([(pid, q) for pid, q, *_ in p_items]), 0.0)
    while p_mixes:
        if middle([(pid, n) for mix in p_mixes for pid, n in expected(
                mix["members"], mix["quantity"]).items()]) <= remaining:
            break
        p_mixes = p_mixes[:-1]          # drop whole mixes, newest first
        dropped += 1
    return p_items, p_mixes, c_groups, c_mixes, dropped


# ── The steps after it ─────────────────────────────────────────────────────

def edge_plant(pool: Iterable[dict]) -> float:
    """What one plant of a front yard's street edge costs."""
    from src import street_band
    low = street_band.chosen(list(pool))
    return sum(price(r) for r in low) / len(low) if low else 0.0


def _plants_for(rows: Iterable[dict], money: float) -> int:
    """How many plants ``money`` buys of the plan's low kinds."""
    from src.plan_layers import layer_of
    low = [price(r) for r in rows if layer_of(r) != "woody"][:20]
    return int(money * len(low) / sum(low)) if sum(low) else 0


def few(rows: list, money: Optional[float], edge: float = 0.0
        ) -> Optional[tuple]:
    """What the smallest budgets buy, in :func:`afford`'s shape, or ``None``
    where ``money`` buys a drift for each of the fewest kinds a plan of layers
    holds (``plan_layers.MIN_KINDS``; about $250).

    Drifts of low flowers and a groundcover, picked for bloom from spring to
    fall: no shrub, no grass and no tall kind, of which so small a plan may
    hold one plant. In layers $100 came to five plants of five kinds."""
    from src.bed_composition import is_tall
    from src.plan_layers import MIN_DRIFT, MIN_KINDS, layer_of, pick
    if money is None or _plants_for(rows, money) >= MIN_KINDS * MIN_DRIFT:
        return None
    edge = min(edge, EDGE_SHARE * money)
    n = max(1, _plants_for(rows, money - edge))
    k = max(2, round(n / MIN_DRIFT))
    low = [r for r in rows if layer_of(r) in ("flowers", "ground")
           and not is_tall(r)]
    kinds = pick(low if len(low) >= k else rows, k)
    return ([], [], [], [], kinds, n, {}, main_cost(kinds, n, {})), edge


def not_too_tall(rows: list, money: float) -> list:
    """``rows`` without the tall kinds past those a plan of ``money`` makes
    drifts of, at ``plan_layers.TALL_SHARE`` of its plants: any more of them
    would each stand alone, and the money go on kinds nobody ranked."""
    from src.bed_composition import is_tall
    from src.plan_layers import MIN_DRIFT, TALL_SHARE
    left = max(1, round(TALL_SHARE * _plants_for(rows, money) / MIN_DRIFT))
    out = []
    for r in rows:
        if is_tall(r):
            left -= 1
        if left >= 0 or not is_tall(r):
            out.append(r)
    return out


def fewest(room: int) -> int:
    """The fewest kinds of a plan the money cuts short, with ``room`` plants
    for them: a drift each, two at least and the usual four at most. One
    hundred dollars had bought five plants of five kinds."""
    from src.plan_layers import MIN_DRIFT
    from src.planting_rules import FEWEST_KINDS
    return max(2, min(FEWEST_KINDS, round(room / MIN_DRIFT)))


def repairs(project) -> dict:
    """How far the plan's own review may mend a plan the money cuts short
    (``design_critic.apply_repairs``'s ``max_additions``)."""
    from src.design_critic import _MAX_REPAIRS
    return {"max_additions": min(
        _MAX_REPAIRS, len(project.placed_plants) // PLANTS_A_REPAIR)}


def cheap_only(rows: Iterable[dict], budget: Optional[float]) -> list:
    """``rows`` without those :func:`cheap_first` puts last, unless that is
    all of them: what a plan chooses its kinds from. A chokecherry and a vine
    were $63 of the $100 a plan was given."""
    rows = list(rows or [])
    if not budget:
        return rows
    return ([r for r in rows if price(r) <= ONE_PLANT_SHARE * budget]
            or rows)


def cheap_first(rows: Iterable[dict], budget: Optional[float]) -> list:
    """``rows`` in their order, those that would take more than
    :data:`ONE_PLANT_SHARE` of the budget on their own at the end."""
    rows = list(rows or [])
    if not budget:
        return rows
    most = ONE_PLANT_SHARE * budget
    return ([r for r in rows if price(r) <= most]
            + [r for r in rows if price(r) > most])


def room(placed_rows: Iterable[dict], budget: Optional[float],
         pool: Iterable[dict] = ()) -> Callable[[dict], bool]:
    """``row -> bool``: whether the money buys one more of ``row``; tell it
    each plant added with ``note`` (the shape of ``plan_layers.share_room``).
    ``out()`` says whether it buys none of ``pool`` nor of what is placed."""
    rows = list(placed_rows)
    state = {"left": (float("inf") if not budget else
                      budget - sum(price(r) for r in rows))}
    least = min([price(r) for r in rows + list(pool)] or [0.0])

    def ok(row: dict) -> bool:
        return price(row) <= state["left"] + 0.005

    def note(row: dict) -> None:
        state["left"] -= price(row)
    ok.note = note                                  # type: ignore[attr-defined]
    ok.out = lambda: state["left"] + 0.005 < least  # type: ignore[attr-defined]
    return ok


def _asked_for(props: dict) -> bool:
    """Whether a placed plant was added for something said by name: a goal, an
    animal, a gap the plan's own review found."""
    starts = tuple(w.split("{")[0] for w in (
        why_here.FOR_GOAL, why_here.FOR_ANIMAL, why_here.REVIEW))
    return any(str(w).startswith(starts) for w in props.get("why_here") or [])


def keep_to(project, budget: Optional[float],
            get_plant: Optional[Callable] = None) -> int:
    """Take plants out of ``project`` until the middle of their price is within
    ``budget``, and return how many came out.

    Out of the drifts larger than a drift need be (``plan_layers.MIN_DRIFT``)
    first, the kind the most is spent on; then out of any kind but those asked
    for by name; the last planted of a kind each time, and never the plan's
    last plant. One plant that is enough goes before several, and before a
    dearer one."""
    if not budget or budget <= 0:
        return 0
    from src.plan_layers import MIN_DRIFT
    from src.project_store import ProjectStore
    if get_plant is None:
        from src.db.plants import get_plant                   # noqa: PLC0415
    plants = [f for f in project.as_dict().get("features") or []
              if (f.get("properties") or {}).get("element_type") == "plant"]
    each, kinds, asked, whole = {}, {}, set(), set()
    for f in plants:
        props = f["properties"]
        pid = props.get("plant_id")
        each.setdefault(pid, price(get_plant(pid) or {}))
        kinds.setdefault(pid, []).append(f)
        if _asked_for(props):
            asked.add(pid)
        if props.get("polyculture_name"):
            whole.add(pid)                  # a community is planted whole
    count = Counter({pid: len(fs) for pid, fs in kinds.items()})
    over = sum(each[pid] * n for pid, n in count.items()) - budget
    out: list = []
    while over > 0.005 and sum(count.values()) > 1:
        left = [pid for pid, n in count.items() if n]
        among = ([p for p in left if count[p] > MIN_DRIFT and p not in whole]
                 or [p for p in left if p not in asked and p not in whole]
                 or [p for p in left if p not in asked] or left)
        enough = [p for p in among if each[p] >= over]
        pid = (max(enough, key=lambda p: (count[p], -each[p])) if enough
               else max(among, key=lambda p: (count[p] * each[p], each[p])))
        count[pid] -= 1
        lng, lat = kinds[pid].pop()["geometry"]["coordinates"][:2]
        out.append((pid, lat, lng))
        over -= each[pid]
    if out:
        ProjectStore(project.as_dict()).remove_plants_batch(out)
    return len(out)
