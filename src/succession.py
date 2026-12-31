"""
src/succession.py — ecological-succession helpers for the growth timeline (N5).

Pure, Qt-free and DB-free so the timeline panel, the map controller and the
tests all share one definition of:

  * restoration **stages** along the timeline (pioneer → forb-grass → shrub →
    climax) and the slider label for a given year;
  * a plant's **successional role** (pioneer / mid / climax), read from the
    ``permaculture_uses`` blob (``early_successional`` / ``climax`` tags) with a
    maturity heuristic so long-lived canopy species read as climax even when
    untagged — the feature works on today's data, and an explicit ``climax`` tag
    (added later by the dataset workflow) is honoured the moment it appears;
  * the **presence factor** (0..1 opacity) that fades the short-lived pioneers
    *out* and climax species *in* as the design matures;
  * the dynamic **time horizon** — the slider extends to the longest
    ``years_to_maturity`` in the design so slow trees actually reach full size.

Design principle P4 (time is the most undervalued design variable) — see
docs/DESIGN_PHILOSOPHY.md.
"""

from __future__ import annotations

# Slider horizon clamps: never shorter than this, never longer than this.
TIMELINE_FLOOR_YEARS = 20
TIMELINE_CAP_YEARS = 60

# Plant-type → fallback years-to-maturity when a record doesn't carry one
# (kept in step with the controller's own default so estimates don't drift).
_DEFAULT_YTM = {"tree": 15, "shrub": 5, "herb": 2, "groundcover": 1,
                "vine": 2, "root": 2}


#: An untagged tree that takes this long to grow, and does not grow fast, is one
#: of those a woodland ends as.
_CLIMAX_YEARS = 15
#: A climax species has come up through the others by this summer at the latest,
#: however long it then goes on growing (V4.99: a spruce's hundred years, taken
#: for this, left it a ghost on the map for all of its first twenty).
_CLIMAX_UP_BY = 20


def years_to_maturity(plant: dict) -> int:
    """A plant's years-to-maturity, falling back to a per-type default."""
    ytm = plant.get("years_to_maturity")
    if ytm:
        return int(ytm)
    return _DEFAULT_YTM.get((plant.get("plant_type") or "").lower(), 2)


def restoration_stage(year: int) -> str:
    """Restoration stage name for a timeline year."""
    if year <= 0:
        return "Planting"
    if year <= 2:
        # Not "Pioneer forbs": a person reads this on the slider, in the plan
        # and in the PDF, and "pioneer" is a word the app does not use
        # (V3.19, WD-6; docs/homeowner/09-words.md).
        return "First wildflowers"
    if year <= 4:
        # Was "Forb–grass matrix", and the last "Climax / canopy", until the
        # owner asked for plainer names (V5.04). Not "Full grown": Over time
        # draws the trees at year ten well short of an outline it calls that.
        return "Flowers and grasses fill in"
    if year <= 9:
        return "Shrubs establishing"
    return "Grown in"


def year_label(year: int) -> str:
    """Slider read-out: the year plus its restoration stage."""
    if year <= 0:
        return "Year 0 (Planting)"
    return f"Year {year} · {restoration_stage(year)}"


def successional_role(plant: dict) -> str:
    """Return ``'pioneer'`` / ``'climax'`` / ``'mid'`` for a plant record.

    Reads the ``permaculture_uses`` comma-blob first (``early_successional`` /
    ``pioneer`` → pioneer, ``climax`` → climax). Untagged slow trees fall back
    to climax so the timeline does something sensible on today's (mostly
    untagged) data. A fast one is neither (V4.99: with trees at their real pace
    every tree takes long, and a cottonwood is no climax species for it)."""
    uses = (plant.get("permaculture_uses") or "").lower()
    tags = {t.strip() for t in uses.split(",") if t.strip()}
    if "early_successional" in tags or "pioneer" in tags:
        return "pioneer"
    if "climax" in tags:
        return "climax"
    ptype = (plant.get("plant_type") or "").lower()
    fast = (plant.get("growth_rate") or "").strip().lower() == "fast"
    if (ptype == "tree" and not fast
            and years_to_maturity(plant) >= _CLIMAX_YEARS):
        return "climax"
    return "mid"


def lives_briefly(plant: dict) -> bool:
    """Whether the plant's own record says it lives a year or two.

    The record's word and nothing else: the USDA's "short" is one herb beside
    another and has no years to it (Pearly Everlasting has it, and spreads)."""
    return ((plant.get("perennial_or_annual") or "").strip().lower()
            in ("annual", "biennial"))


def presence_role(plant: dict) -> str:
    """The role :func:`presence_factor` is asked with.

    :func:`successional_role`, but **a pioneer fades only where it lives
    briefly** (V5.13, F492). A fireweed, a goldenrod, a silverberry comes up
    first and then stays: its roots go on for decades, and what ends it is
    shade, which the shade model says by itself. Until then the fifth summer
    told people that their Fireweed had "lived out its years"."""
    role = successional_role(plant)
    if role == "pioneer" and not lives_briefly(plant):
        return "mid"
    return role


def presence_factor(role: str, year: int, ytm: int) -> float:
    """Opacity 0..1 expressing how *present* a species is at ``year``
    (``role`` as :func:`presence_role` gives it).

    ``pioneer`` species hold full presence through their early window then fade
    to a faint remnant; ``climax`` species start faint and rise toward full by
    maturity; ``mid`` (and everything at year 0, the mature-design reference)
    stay fully present. Never returns 0 — faded plants stay dimly visible."""
    if year <= 0:
        return 1.0
    if role == "pioneer":
        # An annual or a biennial (presence_role) seeds itself while there is
        # open ground, and there is less of it as the others fill in: whole
        # through the first four summers, a remnant by the eighth.
        m = max(1, int(ytm or 2))
        hold = max(4, 2 * m)   # full presence through ~2× maturity
        tail = max(8, 4 * m)   # faded to a remnant by ~4× maturity
        if year <= hold:
            return 1.0
        if year >= tail:
            return 0.2
        return 1.0 - 0.8 * (year - hold) / (tail - hold)
    if role == "climax":
        m = max(1, min(_CLIMAX_UP_BY, int(ytm or 15)))
        return max(0.2, min(1.0, year / m))
    return 1.0


def timeline_max_years(plants, get_plant=None,
                       floor: int = TIMELINE_FLOOR_YEARS,
                       cap: int = TIMELINE_CAP_YEARS) -> int:
    """Longest ``years_to_maturity`` among the placed ``plants``, clamped to
    ``[floor, cap]`` — so the slider reaches the slowest tree's maturity without
    running off to absurd lengths. ``plants`` are placed-plant dicts (carrying
    ``plant_id``) or bare ids; ``get_plant`` is injectable for tests."""
    if get_plant is None:
        from src.db.plants import get_plant as _gp
        get_plant = _gp
    longest = 0
    cache: dict = {}
    for p in plants or []:
        pid = p.get("plant_id") if isinstance(p, dict) else p
        if pid is None:
            continue
        rec = cache.get(pid)
        if rec is None:
            rec = get_plant(pid) or {}
            cache[pid] = rec
        longest = max(longest, years_to_maturity(rec))
    return max(floor, min(cap, longest or floor))
