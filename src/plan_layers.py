"""
plan_layers.py — how many kinds a plan holds, and which, by layer (V3.80;
docs/plans/V3.80-more-kinds-fewer-plants.md).

Design principle P1 (living systems self-organize from the bottom up — encode
generative rules, not fixed layouts) — see docs/DESIGN_PHILOSOPHY.md.

Until V3.80 Plan My Yard's main pass planted the seven best-ranked kinds,
taken in turn from five habit buckets, whatever the size of the beds: every
plan held about a dozen kinds, five or six of them making most of the plants,
and raising the seven gave shrubs as many places as wildflowers. The owner
asked for the example "more varied", and chose to have every plan picked
this way rather than the example alone.

**The rule.** A plan holds one kind for about every :data:`M2_PER_KIND` of
the ground it plants, from :data:`MIN_KINDS` to :data:`MAX_KINDS`, and never
more kinds than its plants can make drifts of :data:`MIN_DRIFT` (a plan of 30
plants is not 20 kinds). Its seeded communities' kinds come on top, kept out
of the drifts. The trees and shrubs carry up to :data:`WOODY_COVER_SHARE` of
the cover the plan aims at (:func:`woody_counts`), the herbaceous drifts the
rest (:func:`plants_for_cover`). The kinds are shared out by layer: about
:data:`LAYER_SHARE` each to the woody plants, the groundcover and the grasses,
at least one of each the pool can offer, and the rest to the wildflowers.
Inside a layer the ranking decides (``llm_design._rank_offline_plants``:
native here, Impact, a local seller), with two nudges inside a short window
of the next candidates: a kind whose flowers add a month the plan has no
flower in comes first, and so does a genus the plan does not hold yet. The
nudges can lift a plant a few places, never past the window, so a plan is
still the best plants for the site, now spread over the year and over more
than three genera. Since V3.88 a third: a kind that looks like two the plan
holds already (the same flower colour and form: five yellow goldenrod plumes
across three genera, three purple asters) waits like a crowded genus, because
a look-alike adds a name to the list and nothing a person sees
(``bed_composition``'s plan, F301).

**Grasses are a minority in a pollinator plan** (the owner, V3.80, asked
about grasses in a pollinator plan: "Yes, a minority"): at most
:data:`GRASS_SHARE` of its plants (``llm_design`` passes the share only for
that goal; V4.42 found this said of every plan). They stand for structure,
winter cover and nest material, not food: the catalogue records almost no
caterpillar on any grass here, so nothing says they feed one (P9).

The numbers are judgements, written down here and measured in the plan; the
layer shares follow the proportions of a layered planting (Rainer & West,
*Planting in a Post-Wild World*, 2015: structural plants a minority, theme
flowers and a ground layer the rest), counted in kinds, not plants.

Qt-free.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Callable, Iterable, Optional

#: One kind for about this much planted ground, in m² (V3.80): a 50 m² front
#: bed holds about twenty, a 6 x 3 m bed seven. 3.5 was tried first and left
#: the example's back yard eight kinds (the plan says when).
M2_PER_KIND = 2.5
#: The fewest and the most kinds a plan's main pass holds. Seven was the
#: whole rule until V3.80, and stays the floor.
MIN_KINDS = 7
MAX_KINDS = 24
#: The smallest group a herbaceous kind is planted in: "flowers and grasses in
#: threes" (``community_layout``'s rule, V3.59). Limits the kinds a small plan
#: can hold.
MIN_DRIFT = 3

#: The layers, in the order they are filled, with the plant types each holds.
LAYERS = (
    ("woody", ("shrub", "tree")),
    ("ground", ("groundcover", "vine", "fern")),
    ("grass", ("grass", "sedge", "rush")),
    ("flowers", ("wildflower", "herb")),
)
#: The share of a plan's kinds each of the woody, ground and grass layers
#: takes (at least one each the pool can give); the flowers take the rest.
LAYER_SHARE = 0.15

#: The grasses, sedges and rushes a plan may hold, as a share of its plants.
GRASS_TYPES = frozenset({"grass", "sedge", "rush"})
GRASS_SHARE = 0.20
#: The tall plants (``bed_composition.is_tall``: not woody, 90 cm and up) a
#: composed plan may hold, as a share of its plants (V3.88, F301). The
#: sources put a planting's structure layer at about a tenth of its plants:
#: the German mixed plantings' structure plants (over 70 cm) at 1-10% or
#: 5-15% (two Julius Kühn-Institut papers, as quoted), a guide built on
#: Rainer & West's layers at 10-15%. Plans ranked for wildlife held a third
#: or more (V3.87's, 35-69%), more than a bed has a back for. A fifth, as for
#: the grasses, so a plan keeps its goldenrods.
TALL_SHARE = 0.20
#: The most of a plan's plants one kind may be: the owner's "more varied"
#: (V3.80), whose test holds a plan of 15 kinds or more to it. Nothing enforced
#: it while kinds were only chosen; V3.88's fill grows the drifts already
#: planted, which took one aster to 24 of 157 plants, so the fill keeps to it
#: (``kind_room``). A plan of fewer than 20 kinds may hold one at
#: ``KIND_FAIR`` times the average share, about what V3.80's own example
#: holds (13 of 95 plants among 21 kinds is 2.9 times). Held to 15%, a 6 x 3 m
#: bed of ten kinds stopped at 58% cover where 70% was asked; at twice the
#: average it reached 70% with 30% of its plants standing alone (21% with no
#: cap; 24% at three times), before the fill's runs started beside their kind
#: (22% since).
KIND_SHARE = 0.15
KIND_FAIR = 3.0

#: The most of a plan's plants its seeded communities take, and the most one
#: community's single pocket may be before it is not placed at all.
COMMUNITY_SHARE = 0.30
COMMUNITY_MAX_SHARE = 0.50

#: How far down a layer's ranked list a nudge may reach.
WINDOW = 6
#: A genus held this many times is passed over inside the window.
GENUS_MAX = 2
#: A look (flower colour and form) held this many times is passed over too.
LOOK_MAX = 2


def layer_of(row: dict) -> Optional[str]:
    """The layer ``row`` belongs to, or ``None`` (aquatic, unknown)."""
    ptype = (row.get("plant_type") or "").strip().lower()
    for name, types in LAYERS:
        if ptype in types:
            return name
    return None


def is_grass(row: dict) -> bool:
    return (row.get("plant_type") or "").strip().lower() in GRASS_TYPES


def kinds_for(area_m2: float, plants: Optional[int] = None) -> int:
    """How many kinds a plan of ``area_m2`` (and ``plants`` plants, when known)
    holds in its main pass."""
    k = MIN_KINDS
    if area_m2 and area_m2 > 0:
        k = int(round(area_m2 / M2_PER_KIND))
    k = max(MIN_KINDS, min(MAX_KINDS, k))
    if plants is not None and plants > 0:
        k = min(k, max(MIN_KINDS, plants // MIN_DRIFT))
    return k


def _months(row: dict) -> set:
    if is_grass(row):                       # wind-pollinated: no bloom month
        return set()
    from src.habitat_score import parse_month_range          # noqa: PLC0415
    return set(parse_month_range(row.get("bloom_period") or ""))


def _small(row: dict) -> bool:
    """A herbaceous plant spreading less than ``plan_cover.MIN_SPREAD_M``
    once grown: passed over inside the window unless it brings a month
    (V3.29's rule for the fill, in the pick since V3.80). A plan of small
    plants needs many more of them for the same cover."""
    if layer_of(row) == "woody":
        return False
    from src.plan_cover import MIN_SPREAD_M                   # noqa: PLC0415
    from src.yard_overview import canopy_m                    # noqa: PLC0415
    return canopy_m(row) < MIN_SPREAD_M


def _genus(row: dict) -> str:
    return ((row.get("scientific_name") or "").split() or [""])[0].lower()


def _look(row: dict) -> tuple:
    """What a wildflower looks like at a glance: its flower colour and form
    (V3.88). ``()`` for anything else, or no form recorded, which nothing
    counts as alike: a shrub is told by its size and shape before its petals
    (three white-clustered shrubs, saskatoon, chokecherry and raspberry, are
    three of the region's best), and a grass by its blades."""
    form = (row.get("flower_form") or "").strip().lower()
    if not form or form == "none" or layer_of(row) != "flowers":
        return ()
    from src.flower_colour import classify                    # noqa: PLC0415
    return (classify(row), form)


def allot(k: int, offered: dict, already: Optional[dict] = None) -> dict:
    """``{layer: kinds}`` for ``k`` kinds, given how many each layer can
    ``offer`` and how many it holds ``already`` (a meadow's grass and forbs)."""
    already = already or {}
    want = {}
    for name, _types in LAYERS[:-1]:
        share = max(1, int(math.floor(k * LAYER_SHARE + 0.5)))
        want[name] = max(0, min(offered.get(name, 0),
                                share - already.get(name, 0)))
    rest = k - sum(want.values()) - sum(already.values())
    want["flowers"] = max(0, min(offered.get("flowers", 0), rest))
    # What the flowers cannot take goes back to the other layers in order.
    short = k - sum(want.values()) - sum(already.values())
    for name, _types in LAYERS[:-1]:
        if short <= 0:
            break
        more = min(short, offered.get(name, 0) - want[name])
        if more > 0:
            want[name] += more
            short -= more
    return want


def _choose(rows: list, n: int, months: set, genera: dict) -> list:
    """``n`` of ``rows`` in ranked order, nudged as the module says.
    ``genera`` also counts looks, under the look's tuple."""
    rows, out = list(rows), []
    while rows and len(out) < n:
        window = rows[:WINDOW]

        def key(i_row):
            i, row = i_row
            new = bool(_months(row) - months)
            look = _look(row)
            crowded = (genera.get(_genus(row), 0) >= GENUS_MAX
                       or bool(look) and genera.get(look, 0) >= LOOK_MAX)
            seen = genera.get(_genus(row), 0) > 0
            return (crowded, not new, _small(row), seen, i)
        # (A kind held ``around`` the plan shares its own genus, so it is
        # "seen" and waits behind a new genus of the same rank.)
        _i, best = min(enumerate(window), key=key)
        rows.remove(best)
        out.append(best)
        months |= _months(best)
        for g in (_genus(best), _look(best)):
            if g:
                genera[g] = genera.get(g, 0) + 1
    return out


def pick(ranked: Iterable[dict], k: int, already: Iterable[dict] = (),
         around: Iterable[dict] = ()) -> list:
    """The ``k`` kinds a plan's main pass plants, from ``ranked`` (best
    first), by layer. ``already`` are kinds the plan holds otherwise (its
    meadow), counted against their layers and never picked again. ``around``
    are the kinds already growing in the yard (a plan made beside another):
    their months and genera count for the nudges, so the second plan reaches
    for what the first lacks, but they are neither counted nor refused.
    Returned in ``ranked``'s order, so whatever reads the list first reads
    the best plant first."""
    ranked = list(ranked)
    already = list(already)
    around = list(around)
    held = {r.get("id") for r in already}
    by_layer: dict = {name: [] for name, _t in LAYERS}
    other = []
    for row in ranked:
        if row.get("id") in held:
            continue
        layer = layer_of(row)
        (by_layer[layer] if layer else other).append(row)
    counts: dict = {}
    for row in already:
        layer = layer_of(row)
        if layer:
            counts[layer] = counts.get(layer, 0) + 1
    want = allot(k, {n: len(v) for n, v in by_layer.items()}, counts)
    months, genera = set(), {}
    for row in already + around:
        months |= _months(row)
        for g in (_genus(row), _look(row)):
            if g:
                genera[g] = genera.get(g, 0) + 1
    chosen: list = []
    for name, _types in LAYERS:
        chosen += _choose(by_layer[name], want.get(name, 0), months, genera)
    left = k - len(chosen) - len(already)
    chosen += other[:max(0, left)]
    order = {id(r): i for i, r in enumerate(ranked)}
    return sorted(chosen, key=lambda r: order.get(id(r), len(order)))


def grass_room(placed_rows: Iterable[dict],
               share: Optional[float] = GRASS_SHARE) -> Callable[[dict], bool]:
    """``row -> bool``: whether one more of ``row`` keeps the grasses within
    ``share`` of the plants (no limit with ``None``). Reads and updates its
    own count, so a loop can ask it once a plant and tell it with ``note``."""
    return share_room(placed_rows, share, is_grass)


def tall_room(placed_rows: Iterable[dict],
              share: Optional[float] = TALL_SHARE) -> Callable[[dict], bool]:
    """:func:`grass_room` for the tall plants (V3.88)."""
    from src.bed_composition import is_tall                  # noqa: PLC0415
    return share_room(placed_rows, share, is_tall)


def kind_room(placed_rows: Iterable[dict],
              share: Optional[float] = KIND_SHARE) -> Callable[[dict], bool]:
    """:func:`grass_room` for each kind on its own (V3.88): whether one more
    of ``row`` keeps its kind within ``share`` of the plants, or within
    ``KIND_FAIR`` times the average share in a plan of fewer kinds."""
    rows = list(placed_rows)
    state = {"all": len(rows), "each": Counter(r.get("id") for r in rows)}

    def ok(row: dict) -> bool:
        if share is None:
            return True
        each, pid = state["each"], row.get("id")
        kinds = len(each) + (pid not in each)
        cap = max(share, KIND_FAIR / kinds)
        return each[pid] + 1 <= cap * (state["all"] + 1)

    def note(row: dict) -> None:
        state["all"] += 1
        state["each"][row.get("id")] += 1

    ok.note = note                                  # type: ignore[attr-defined]
    return ok


def but_not(ids: Iterable[int]) -> Callable[[dict], bool]:
    """``row -> bool``: any kind but these (F463, V5.13: the fill does not
    grow what a plan put under a tree out into the bed's sun)."""
    ids = frozenset(ids)

    def ok(row: dict) -> bool:
        return row.get("id") not in ids
    ok.note = lambda row: None                      # type: ignore[attr-defined]
    return ok


def share_room(placed_rows: Iterable[dict], share: Optional[float],
               counts: Callable[[dict], bool]) -> Callable[[dict], bool]:
    """``row -> bool``: whether one more of ``row`` keeps the plants that
    ``counts`` within ``share`` of all of them (no limit with ``None``); tell
    it each plant added with ``note``."""
    rows = list(placed_rows)
    state = {"all": len(rows), "some": sum(1 for r in rows if counts(r))}

    def ok(row: dict) -> bool:
        if share is None or not counts(row):
            return True
        return state["some"] + 1 <= share * (state["all"] + 1)

    def note(row: dict) -> None:
        state["all"] += 1
        state["some"] += 1 if counts(row) else 0

    ok.note = note                                  # type: ignore[attr-defined]
    return ok


def both(*rooms: Callable[[dict], bool]) -> Callable[[dict], bool]:
    """One room made of ``rooms``: a row fits when it fits all of them."""
    def ok(row: dict) -> bool:
        return all(r(row) for r in rooms)

    def note(row: dict) -> None:
        for r in rooms:
            r.note(row)                             # type: ignore[attr-defined]

    ok.note = note                                  # type: ignore[attr-defined]
    return ok


def plants_for_cover(area_m2: float, target: float, rows: Iterable[dict],
                     weights: Optional[Iterable[float]] = None) -> int:
    """About how many of ``rows`` (in proportion to ``weights``) cover
    ``target`` of ``area_m2`` once grown, measured as the Overview measures it
    (each plant's grown spread, ``yard_overview.canopy_m``, as a disc). A
    drift is laid at a plant's spread (``llm_design._plant_spacing_m``), so
    its plants touch rather than overlap: the count is the target ground over
    the mean disc. Where drifts meet they overlap a little, and the fill tops
    that up."""
    rows = list(rows)
    if not rows or area_m2 <= 0 or target <= 0:
        return 0
    w = list(weights) if weights is not None else [1.0] * len(rows)
    total = sum(w) or 1.0
    each = sum(wi * _disc_m2(r) for wi, r in zip(w, rows)) / total
    if each <= 0:
        return 0
    return max(len(rows), int(math.ceil(target * area_m2 / each)))


#: The share of a plan's cover its trees and shrubs carry at most (V3.80),
#: the flowers, grasses and groundcover the rest. Until V3.80 the woody plants
#: grew to a footprint budget of 35% of the whole ground
#: (``llm_design._WOODY_SHARE``) whatever the plan's cover: at 40% on the
#: probe yard a Pin Cherry, a Chokecherry and a willow were 65% of the cover.
#: A third was tried first and, as the work stood then, needed 264 plants for
#: 70% on the probe yard where half needed 236, about what V3.79 placed.
WOODY_COVER_SHARE = 0.5


def _disc_m2(row: dict) -> float:
    from src.yard_overview import canopy_m                    # noqa: PLC0415
    return math.pi * (canopy_m(row) / 2.0) ** 2


def woody_counts(area_m2: float, target: float, rows: Iterable[dict]) -> dict:
    """``{plant id: count}`` for the woody kinds in ``rows``, best first: one
    each while the woody layer's grown spread stays within
    :data:`WOODY_COVER_SHARE` of the cover the plan aims at, then more in
    turn. A kind one plant of which would pass it is not planted (0), except
    the first: on a 60 m² bed one Pin Cherry and one Chokecherry covered more
    than the whole plan aimed at."""
    woody = [r for r in rows if layer_of(r) == "woody"]
    counts = {r.get("id"): 0 for r in woody}
    if not woody:
        return counts
    if area_m2 <= 0 or target <= 0:
        return {k: 1 for k in counts}
    budget = WOODY_COVER_SHARE * target * area_m2
    used = 0.0
    for i, r in enumerate(woody):
        if i == 0 or used + _disc_m2(r) <= budget:
            counts[r.get("id")] = 1
            used += _disc_m2(r)
    grew = True
    while grew:
        grew = False
        for r in woody:
            if counts[r.get("id")] and used + _disc_m2(r) <= budget:
                counts[r.get("id")] += 1
                used += _disc_m2(r)
                grew = True
    return counts


def woody_cover_m2(rows: Iterable[dict], counts: dict) -> float:
    """The grown spread of ``counts`` of the woody ``rows``, in m²."""
    return sum(_disc_m2(r) * counts.get(r.get("id"), 0) for r in rows
               if layer_of(r) == "woody")
