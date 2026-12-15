"""
timeline_growth.py — what the map's growth timeline shows at a year: each
placed plant's size, presence and spread, the band its growth sources leave,
and the summary under the slider (V4.21, F29; docs/plans/V4.21-ranges-on-the-timeline.md).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md: where the sources
disagree about how fast a plant grows, the timeline shows both ends, not one.

Moved out of ``controllers/map_events._on_timeline_year_changed`` (held at its
line limit) unchanged, and F29 added to it: **where a plant's growth sources
leave a band** (``growth_sources.band``, V4.20), the map draws, beside the
marker at the catalogue's size, a faint dashed ring at **the size the plant
would have if the other source's rate holds** (the USDA's faster rate: a ring
outside the marker; its slower one: a ring inside). The band is one-sided, from
the catalogue's years toward the USDA's, so it is one ring, not two. A ring is
sent only where the two sizes differ by more than :data:`RING_MIN`; at
planting and at maturity they are the same and nothing is drawn. No control
turns it on (the owner's V4.16 rule): the summary says what the rings are,
the year they show.

The curves are ``scene3d``'s and ``succession``'s, shared with the 3D view.
Qt-free; ``get_plant`` is passed in.
"""

from __future__ import annotations

from typing import Callable, NamedTuple

#: The least difference in size (a fraction of mature) worth a ring.
RING_MIN = 0.05

_DEFAULT_YTM = {"tree": 15, "shrub": 5, "herb": 2, "groundcover": 1,
                "vine": 2, "root": 2}


class Year(NamedTuple):
    summary: str
    factors: dict       # plant_id -> size, a fraction of mature
    presence: dict      # plant_id -> 0..1, the succession fade
    spread: dict        # plant_id -> >= 1.0, a colony widening
    other: dict         # plant_id -> size if the other source's rate holds


def _record(plant) -> tuple:
    from src.growth_sources import band                      # noqa: PLC0415
    from src.succession import successional_role             # noqa: PLC0415
    if not plant:
        return 2, "steady", "herb", "mid", "", None
    ytm = plant.get("years_to_maturity") or _DEFAULT_YTM.get(
        plant.get("plant_type", "herb"), 2)
    b = band(plant)
    alt = None
    if b is not None and b.spread:
        alt = b.low if b.low < b.expected else b.high
    return (ytm, plant.get("growth_curve") or "steady",
            plant.get("plant_type", "herb"), successional_role(plant),
            plant.get("spread_habit") or "", alt)


def at_year(year: int, placed: list, get_plant: Callable) -> Year:
    """The timeline at ``year`` for the placed plants (``[{"plant_id"}…]``)."""
    from src.scene3d import growth_scale_factor, spread_scale_factor  # noqa
    from src.succession import presence_factor, restoration_stage   # noqa

    cache = {}
    for p in placed:
        pid = p["plant_id"]
        if pid not in cache:
            cache[pid] = _record(get_plant(pid))

    trees = mature = fading = emerging = spreading = 0
    by_both = by_either = 0          # grown by both sources' rates, or either
    for p in placed:
        ytm, curve, ptype, role, spread, alt = cache[p["plant_id"]]
        pres = presence_factor(role, year, ytm)
        if role == "pioneer" and pres < 0.9:
            fading += 1
        elif role == "climax" and pres < 0.9:
            emerging += 1
        factor = growth_scale_factor(year, ytm, curve)
        if ptype == "tree":
            trees += 1
        if factor >= 0.95:
            mature += 1
        other = growth_scale_factor(year, alt, curve) if alt else factor
        by_both += factor >= 0.95 and other >= 0.95
        by_either += factor >= 0.95 or other >= 0.95
        if spread_scale_factor(year, spread, ytm) > 1.01:
            spreading += 1

    factors, presence, spreads, others = {}, {}, {}, {}
    for pid, (ytm, curve, ptype, role, spread, alt) in cache.items():
        factors[pid] = growth_scale_factor(year, ytm, curve)
        presence[pid] = presence_factor(role, year, ytm)
        spreads[pid] = spread_scale_factor(year, spread, ytm)
        if alt and year > 0:
            o = growth_scale_factor(year, alt, curve)
            if abs(o - factors[pid]) > RING_MIN:
                others[pid] = o

    total = len(placed)
    if year == 0:
        summary = "Planting day — all plants at initial size."
    else:
        pct = int(mature / max(1, total) * 100)
        summary = (f"Year {year} — {restoration_stage(year)}: "
                   f"{mature}/{total} plants at maturity ({pct}%).")
        if by_both != by_either:
            # Not two counts, which can agree while naming other plants (a
            # chokecherry grown by one rate, an alder by the other).
            summary += (f" Between {by_both} and {by_either}, by what the "
                        f"growth sources say.")
        if fading:                      # not "pioneer" (V3.19, WD-6)
            summary += (f"\n{fading} early plants giving way as the canopy "
                        f"fills in.")
        if emerging:
            summary += f"\n{emerging} climax species still coming up."
        if spreading:
            summary += f"\n{spreading} spreading species filling in the gaps."
        if trees > 0:
            # Average tree growth — same curve as the markers (scene3d).
            scales = [growth_scale_factor(year, *cache[p["plant_id"]][:2])
                      for p in placed if cache[p["plant_id"]][2] == "tree"]
            avg = sum(scales) / len(scales) if scales else 0
            summary += f"\nTrees: ~{int(avg * 100)}% of mature canopy."
        ringed = sum(1 for p in placed if p["plant_id"] in others)
        if ringed:
            summary += (f"\nDashed rings: {ringed} plant"
                        f"{'' if ringed == 1 else 's'} the size "
                        f"{'it' if ringed == 1 else 'they'} would be if the "
                        f"USDA's growth rate holds.")
    return Year(summary, factors, presence, spreads, others)
