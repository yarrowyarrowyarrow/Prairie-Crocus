"""
src/scene3d.py — shared placement/timeline state for the 2D map and a future
3D viewport (D1 foundation).

Both views need the same answer to "how big, and how present, is each placed
plant at year N?". This pure, Qt-free, DB-free module is the single source of
truth for that:

  * ``growth_shares`` — the fractions of its full height and width a plant has
    in a given summer, matching the 2D timeline exactly (the 2D controller calls
    this so the two can never drift): a tree's or a shrub's from
    :mod:`src.woody_growth`, anything else's from ``growth_scale_factor``;
  * ``plant_3d_state`` — a per-plant record a 3D scene can consume directly
    (lat/lng + height_m/canopy_m scaled to the year + scale_factor +
    presence_opacity from succession);
  * ``placed_plants_3d_state`` — the same for a whole design at a year.

Growth params and successional role come from the plant record + ``src.succession``.
"""

from __future__ import annotations

import math
from typing import Optional

from src import woody_growth
from src.succession import presence_role, presence_factor, years_to_maturity

# ── Per-plant age (V2.44) ────────────────────────────────────────────────────
#
# Design principle P4 (time is the most undervalued design variable) — see
# docs/DESIGN_PHILOSOPHY.md.
#
# Until V2.44 every plant in a design was the same age: one global timeline year
# drove all of them. Add a tree to a grown parkland and it appeared instantly
# full-size, indistinguishable from the ones that had been there twelve years.
# The author's report: *"I'd like it for a plant planted at any year to start as
# a young small plant not immediately at the same age as all the others."*
#
# **Nursery stock, not seed.** The other half of the same report: *"trees and
# shrubs should start as small versions … as noone will be planting these from
# seed."* Until V4.99 that was so many years' head start on a curve that ended
# at full size (5 years for a tree, 3 for a shrub), which put a poplar in at
# 14 m. It is a size now, the one a nursery sells (``woody_growth.START_M``),
# and a tree planted with the design starts there too.


def first_summer(record) -> Optional[int]:
    """The year of the timeline whose summer is this placed plant's first in
    the yard, or ``None`` for one that went in with the design (year 1).

    A plant put in by hand while the 3D stood at a year carries that year
    (``planted_year``). One whose place is planted in a year of the plan
    carries that year (``stage_year``) and, since V4.37, ``planted_year`` one
    less, which is not a second opinion: it went in ready for that summer."""
    stage = record.get("stage_year")
    if stage:
        return int(stage)
    planted = record.get("planted_year")
    return None if planted is None else int(planted)


def summers_standing(scene_year: int,
                     planted_year: Optional[int] = None) -> int:
    """Which summer of its life in the yard to *draw* this plant in when the
    timeline is at ``scene_year``: 1 is the one it is planted in, 0 is fully
    grown.

    Two escape hatches, and both are load-bearing:

    * **``planted_year is None`` → the scene's year.** Nothing in most designs
      carries a planting date: they went in together, and year 1 is their
      first summer.
    * **``scene_year <= 0`` → 0, for everyone.** Year 0 has meant "the design
      fully grown" since the growth timeline shipped, and that is the view a
      designer reaches for to see what they are aiming at. Per-plant ages
      apply from year 1 on, so the 0 position keeps its meaning.

    Never less than 1 from a planting date: looked at before it went in, a
    plant is as it came, and not "fully grown", which is what 0 says. (Until
    V4.99 a flower planted in the year on show was drawn full size for that
    one summer.)"""
    if scene_year is None or int(scene_year) <= 0:
        return 0
    if planted_year is None:
        return int(scene_year)
    return max(1, int(scene_year) - int(planted_year) + 1)


def growth_scale_factor(year: int, ytm: int, curve: str) -> float:
    """Fraction (clamped 0.1–1.0) of mature size at ``year`` for a flower, a
    grass, a vine or a groundcover whose years-to-maturity is ``ytm`` and growth
    curve is ``curve``. A tree or a shrub grows by :mod:`src.woody_growth`.

    Full size at year 0 (the mature-design reference) and at/after maturity; in
    between, ``fast_early`` = √ratio, ``slow_start`` = ratio^1.5, everything
    else linear."""
    ytm = max(1, int(ytm or 1))
    if year <= 0 or year >= ytm:
        factor = 1.0
    else:
        ratio = year / ytm
        if curve == "fast_early":
            factor = math.sqrt(ratio)
        elif curve == "slow_start":
            factor = ratio ** 1.5
        else:                       # steady / unknown
            factor = ratio
    return max(0.1, min(1.0, factor))


def mature_size(plant: dict) -> tuple:
    """``(height_m, canopy_m)`` fully grown, with the per-type defaults."""
    ptype = (plant.get("plant_type") or "").lower()
    return (float(plant.get("mature_height_meters")
                  or _DEFAULT_HEIGHT_M.get(ptype, 0.5)),
            float(plant.get("mature_canopy_m")
                  or _DEFAULT_CANOPY_M.get(ptype, 0.4)))


def growth_shares(plant: dict, summers: int) -> tuple:
    """``(tall, wide)``: the fractions of its full height and width ``plant``
    has in summer number ``summers`` of its life in the yard (0: fully grown).
    The one answer the map's timeline, the 3D, the shade and the wind draw
    from. A colony's spreading is apart: :func:`spread_scale_factor`."""
    if woody_growth.is_woody(plant):
        return woody_growth.share(plant, summers, *mature_size(plant))
    f = growth_scale_factor(summers, years_to_maturity(plant),
                            plant.get("growth_curve") or "steady")
    return f, f


def spread_scale_factor(year: int, spread_habit: str, ytm: int) -> float:
    """Horizontal-footprint expansion (≥1.0) of a self-spreading plant at ``year``.

    Where :func:`growth_scale_factor` scales a plant toward its mature size,
    spread is the *colony* widening over time (F35): clonal / rhizomatous / self-
    seeding species creep outward and fill the gaps they were planted into. The
    asymptote is the planting engine's ``SPREAD_FACTOR`` (so a species spaced 2×
    wide because it's aggressive ends up filling that 2× footprint here). It is
    reached linearly from the second summer on, in as many summers as the plant
    takes to grow, and held after: runners and seedlings come up the year after
    (F559, V5.25; a Wild Mint put in this spring had been drawn twice as wide as
    a grown one). Clumpers / unassessed stay at 1.0."""
    from src.planting_spacing import SPREAD_FACTOR
    final = SPREAD_FACTOR.get((spread_habit or "").strip().lower(), 1.0)
    if final <= 1.0 or year <= 1:
        return 1.0
    ytm = max(1, int(ytm or 1))
    ratio = min(1.0, (year - 1) / ytm)
    return 1.0 + (final - 1.0) * ratio


def spread_aggressiveness(spread_habit: str) -> float:
    """How aggressively a habit colonises, as a 0–1 rate independent of year.

    Derived from the planting engine's ``SPREAD_FACTOR`` asymptote
    (``final − 1``): 0.0 clumping/unassessed, 0.3 slow_spreader, 0.6
    self_seeding, 1.0 aggressive_rhizomatous. The 3D viewer multiplies this by
    the timeline year to keep a colony creeping outward continuously, rather
    than freezing once ``spread_scale_factor`` plateaus at maturity."""
    from src.planting_spacing import SPREAD_FACTOR
    final = SPREAD_FACTOR.get((spread_habit or "").strip().lower(), 1.0)
    return max(0.0, final - 1.0)


#: What climbs or grows in water makes no patch on the ground of a bed, and a
#: tree or a shrub is not drawn as a colony (the note in ``plant_3d_state``).
_NO_PATCH = frozenset(("tree", "shrub", "vine", "aquatic"))


def patch_share(plant: dict, summers: int) -> float:
    """How much of its own patch ``plant`` has filled in summer number
    ``summers`` of its life in the yard (0: fully grown), 0 to 1.

    A strawberry roots wherever a runner touches the ground, a goldenrod comes
    up again from its own roots, a Blanketflower's seedlings stand beside it,
    and a ground cover is a mat. The plan counts the whole of such a plant's
    circle as covered, and the 3D drew the one plant that was put in, in the
    middle of it (F572, V5.32): a bed of them called 70 % covered looked half
    bare. This is how far that circle has filled with shoots of the plant's own.
    It goes with :func:`spread_scale_factor`: none in the first summer, and all
    in as many more as the plant takes to grow.

    0 for a plant nobody has recorded as spreading and that is no ground cover:
    it stays the one plant it is (P9). How many shoots a full patch has is the
    viewer's, which knows how much of the ground its models hide
    (``html/scene3d/15ie-patch.js``)."""
    ptype = (plant.get("plant_type") or "").lower()
    if ptype in _NO_PATCH or woody_growth.is_woody(plant):
        return 0.0
    if ptype != "groundcover" and not spread_aggressiveness(
            plant.get("spread_habit") or ""):
        return 0.0
    if summers <= 0:
        return 1.0
    return max(0.0, min(1.0, (summers - 1) / years_to_maturity(plant)))


# Fallback mature dimensions (metres) when a record lacks them — keeps a 3D
# scene sane for sparsely-populated rows.
_DEFAULT_HEIGHT_M = {"tree": 8.0, "shrub": 2.0, "herb": 0.5,
                     "groundcover": 0.2, "vine": 2.0, "root": 0.4}
_DEFAULT_CANOPY_M = {"tree": 5.0, "shrub": 1.5, "herb": 0.4,
                     "groundcover": 0.5, "vine": 1.0, "root": 0.3}


def plant_3d_state(plant: dict, lat: float, lng: float, year: int, *,
                   planted_year: Optional[int] = None,
                   stood: int = 0) -> dict:
    """Per-plant 3D state at ``year``: position + scaled height/canopy + the
    growth scale factor + the succession presence opacity.

    ``planted_year`` (V2.44) makes the age *this plant's own* rather than the
    design's: the year whose summer is its first (:func:`first_summer` reads it
    off a placed plant; :func:`summers_standing` says what it does).
    ``stood`` is how many summers the trees and shrubs with no year of their
    own had behind them when the timeline began: a wild landscape's
    (``reference_ecosystem.stood``). It is their size alone. What comes up,
    thins and spreads there is told from year 1, as in a yard.
    """
    ptype = (plant.get("plant_type") or "").lower()
    ytm = years_to_maturity(plant)
    role = presence_role(plant)
    # One age, used for all three time-varying properties below. Growth, colony
    # spread and successional presence are all answers to "how long has this
    # plant been here", so feeding two of them the design's age and one the
    # plant's would put a young plant in an old plant's succession arc.
    year = summers_standing(year, planted_year)
    if stood and year and planted_year is None and woody_growth.is_woody(plant):
        factor, wide = growth_shares(plant, year + int(stood))
    else:
        factor, wide = growth_shares(plant, year)
    # Woody plants (trees & shrubs) don't scatter a visible clonal colony in the
    # scene: a "spreading" tree or shrub reads as the yard filling with
    # duplicates, which isn't how a canopy grows or how the user wants it drawn.
    # Only herbaceous layers colonise the ground here. (Clonal-shrub *spacing*
    # still widens via planting_spacing.spread_factor — this gate is the scene's
    # visual colony only.)
    woody = ptype in ("tree", "shrub")
    spread = (1.0 if woody
              else spread_scale_factor(year, plant.get("spread_habit") or "", ytm))
    rate = 0.0 if woody else spread_aggressiveness(plant.get("spread_habit") or "")
    mature_h, mature_c = mature_size(plant)
    return {
        "lat": lat,
        "lng": lng,
        "plant_type": ptype,
        "foliage_type": (plant.get("deciduous_evergreen") or "herbaceous").lower(),
        "scale_factor": round(factor, 4),
        "spread_factor": round(spread, 4),
        # Year-independent aggressiveness (0 none … 1 aggressive) so the 3D
        # viewer can grow a colony continuously over the timeline rather than
        # plateauing with spread_factor at maturity.
        "spread_rate": round(rate, 4),
        # 0–1 (V5.32): how much of its patch has come up. The viewer draws that
        # share of the patch's shoots, and none for a plant that makes none.
        "patch": round(patch_share(plant, year), 4),
        # Growth scales the whole plant (a young tree narrower for its height
        # than an old one, V4.99); spread additionally widens the ground
        # footprint (canopy) as the colony fills in — height is unaffected.
        "height_m": round(mature_h * factor, 3),
        # The species' mature stature, resolved defaults included, so consumers
        # can express a character as a fraction of it without re-deriving the
        # fallbacks: leaf size relative to mature height is what picks a plant's
        # baked leaf archetype, and it must not change as the plant grows.
        "mature_height_m": round(mature_h, 3),
        # The species' RECORDED mature spread — deliberately without the
        # per-type default `mature_c` applies below. Height ÷ this is what picks
        # a herb's baked aspect unit (V2.34), and the asset generator reads the
        # same figure straight off the catalogue; a default invented on one side
        # only would put the two classifiers in different classes for exactly
        # the species that have no data. Absent means absent, and both ends then
        # land on the neutral middle class.
        #
        # NOT rounded (V2.88). The generator divides by 1.5 x spacing exactly as
        # computed, 0.6000000000000001 for a 0.4 m spacing; rounding it here to
        # 0.6 put five species whose height / canopy is exactly 1.0 or 1.5 in
        # the class above the one baked for them, and the lookup then fell back
        # to an unrelated unit. Unrounded, both sides divide the same doubles.
        "mature_canopy_m": float(plant.get("mature_canopy_m") or 0),
        "canopy_m": round(mature_c * wide * spread, 3),
        "presence_opacity": round(presence_factor(role, year, ytm), 3),
        # Which of presence_factor's two meanings that number has (V3.43): the
        # 3D scene draws a climax species whole and a pioneer as fewer plants.
        # A pioneer that lives long is "mid" here (V5.13, presence_role).
        "successional_role": role,
    }


def placed_plants_3d_state(placed_plants, year: int, get_plant=None) -> list:
    """3D state for every placed plant at ``year``. Each input dict needs
    ``plant_id`` / ``lat`` / ``lng``; ``get_plant`` is injectable for tests.
    Returns a list of records (each the ``plant_3d_state`` dict + ``plant_id``)."""
    if get_plant is None:
        from src.db.plants import get_plant as _gp
        get_plant = _gp
    cache: dict = {}
    out: list = []
    for p in placed_plants or []:
        pid = p.get("plant_id")
        if pid is None or p.get("lat") is None or p.get("lng") is None:
            continue
        rec = cache.get(pid)
        if rec is None:
            rec = get_plant(pid) or {}
            cache[pid] = rec
        st = plant_3d_state(rec, p["lat"], p["lng"], year,
                            planted_year=first_summer(p))
        st["plant_id"] = pid
        out.append(st)
    return out
