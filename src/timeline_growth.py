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
the catalogue's years toward the USDA's, so it is one ring, not two. **A tree's
ring is the size it has by the USDA's own height at twenty years** (V4.99,
``woody_growth.after_twenty``), where the marker is the mean of what the
sources say. A ring is sent only where the two sizes differ by more than
:data:`RING_MIN`; at planting and at full size they are the same and nothing is
drawn. No control turns it on (the owner's V4.16 rule): the summary says what
the rings are, the year they show.

A marker is a plant's width, and a young tree is narrow for its height: the
sizes are widths, and *at maturity* is told by height.

The curves are ``scene3d``'s and ``succession``'s, shared with the 3D view.
Qt-free; ``get_plant`` is passed in.
"""

from __future__ import annotations

from typing import Callable, NamedTuple, Optional

from src.woody_growth import GROWN, after_twenty, is_woody, share

#: The least difference in size (a fraction of mature) worth a ring.
RING_MIN = 0.05

class Year(NamedTuple):
    summary: str
    factors: dict       # plant_id -> width, a fraction of mature
    presence: dict      # plant_id -> 0..1, the succession fade
    spread: dict        # plant_id -> >= 1.0, a colony widening
    other: dict         # plant_id -> size if the other source's rate holds
    total: int = 0      # the plants counted
    grown: int = 0      # and of them, at full size
    least: int = 0      # by both sources' rates
    most: int = 0       # by either


class _Kind(NamedTuple):
    """One species, and what its other growth source makes of it."""
    plant: dict
    ytm: int
    ptype: str
    role: str
    habit: str
    other: Optional[Callable]    # year -> (tall, wide) by the other source

    def grown(self, tall: float) -> bool:
        """At full size, as a person would say it: a tree or a shrub at nine
        tenths of its height, which is what its years are to."""
        return tall >= (GROWN if is_woody(self.plant) else 0.95)


def _record(plant) -> _Kind:
    from src.growth_sources import band                      # noqa: PLC0415
    from src.scene3d import growth_scale_factor, mature_size  # noqa: PLC0415
    from src.succession import presence_role, years_to_maturity  # noqa
    plant = plant or {"plant_type": "herb"}
    other = None
    usda = after_twenty(plant, only="usda")
    if usda is not None:
        def other(year):
            return share(plant, year, *mature_size(plant), after=usda.expected)
    else:
        b = band(plant)
        alt = ((b.low if b.low < b.expected else b.high)
               if b is not None and b.spread else None)
        if alt and is_woody(plant):
            def other(year):
                return share(plant, year, *mature_size(plant), years=alt)
        elif alt:
            def other(year):
                f = growth_scale_factor(year, alt,
                                        plant.get("growth_curve") or "steady")
                return f, f
    return _Kind(plant, years_to_maturity(plant), plant.get("plant_type") or "herb",
                 presence_role(plant), plant.get("spread_habit") or "", other)


def full_widths() -> dict:
    """``{plant_id: metres across, full grown}`` of the whole catalogue, as
    the 3D draws them: the rings of the View row's *Canopy* (V5.13, F516)."""
    from src.db.plants import get_all_plants                     # noqa: PLC0415
    from src.scene3d import mature_size                          # noqa: PLC0415
    return {p["id"]: round(mature_size(p)[1], 2) for p in get_all_plants()}


def at_year(year: int, placed: list, get_plant: Callable) -> Year:
    """The timeline at ``year`` for the placed plants (``[{"plant_id"}…]``)."""
    from src.scene3d import growth_shares, spread_scale_factor       # noqa
    from src.succession import presence_factor, restoration_stage    # noqa

    kinds, sizes, by_other = {}, {}, {}
    for p in placed:
        pid = p["plant_id"]
        if pid not in kinds:
            kind = kinds[pid] = _record(get_plant(pid))
            sizes[pid] = growth_shares(kind.plant, year)
            by_other[pid] = kind.other(year) if kind.other else sizes[pid]

    mature = fading = emerging = spreading = 0
    by_both = by_either = 0          # grown by both sources' rates, or either
    tree_widths = []
    for p in placed:
        pid = p["plant_id"]
        kind = kinds[pid]
        pres = presence_factor(kind.role, year, kind.ytm)
        if kind.role == "pioneer" and pres < 0.9:
            fading += 1
        elif kind.role == "climax" and pres < 0.9:
            emerging += 1
        grown, other = kind.grown(sizes[pid][0]), kind.grown(by_other[pid][0])
        mature += grown
        by_both += grown and other
        by_either += grown or other
        if kind.ptype == "tree":
            tree_widths.append(sizes[pid][1])
        if spread_scale_factor(year, kind.habit, kind.ytm) > 1.01:
            spreading += 1

    factors, presence, spreads, others = {}, {}, {}, {}
    for pid, kind in kinds.items():
        factors[pid] = sizes[pid][1]
        presence[pid] = presence_factor(kind.role, year, kind.ytm)
        spreads[pid] = spread_scale_factor(year, kind.habit, kind.ytm)
        if year > 0 and abs(by_other[pid][1] - factors[pid]) > RING_MIN:
            others[pid] = by_other[pid][1]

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
            summary += (f"\n{fading} short-lived plant"
                        f"{'' if fading == 1 else 's'} dying out.")
        if emerging:
            summary += (f"\n{emerging} slow tree{'' if emerging == 1 else 's'} "
                        f"still coming up.")
        if spreading:
            summary += f"\n{spreading} spreading species filling in the gaps."
        if tree_widths:
            avg = sum(tree_widths) / len(tree_widths)
            summary += f"\nTrees: ~{int(avg * 100)}% of mature canopy."
        ringed = sum(1 for p in placed if p["plant_id"] in others)
        if ringed:
            summary += (f"\nDashed brown rings: {ringed} plant"
                        f"{'' if ringed == 1 else 's'} the size "
                        f"{'it' if ringed == 1 else 'they'} would be if the "
                        f"USDA's growth rate holds.")
    return Year(summary, factors, presence, spreads, others,
                total, mature, by_both, by_either)
