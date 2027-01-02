"""
src/wet_ground.py: a community that wants wet ground, only where the ground is
wet (F422, V5.48).

Design principle P9 (uncertainty is a feature) — see docs/DESIGN_PHILOSOPHY.md.

Plan My Yard chooses its communities by the words in their names and
descriptions, and never asked what ground they want. With plants known to spread
and to poison pets left out, the first plan of a 200 m² yard held the Wet Meadow
Asters, fifteen plants recorded for wet ground, in the middle of a lawn nobody
had called wet; with *Easy to buy* alone the second *Try another* held the Easy
Rain Garden. In a yard with a pond they stood six metres from it.

**What a community wants is its own plants' records, never its name**
(:func:`ground_of`): three quarters of them or more recorded for wet ground and
not for dry (``planting_rules.WET_COMMUNITY``). The seeded ones part there: a
marsh's, a wet meadow's, a stream bank's, a bog's and a rain garden's have 83%
and more, and each says so in its own description; the next, at 70%, is for the
shady side of a yard.

**What is wet is what somebody drew or the heights say** (:func:`of`): a pond, a
rain garden or a swale (``yard_kinds``), and the spots where water stands or
gathers on the fine heights, the ones the plan's notes count. The coarse model's
"wet" is only the lowest quarter of its grid, which says nothing of water. Where
nothing is known to be wet, nothing is taken to be (P9).

**Asked where a pocket is placed, not when the communities are chosen**
(:func:`settle`). A pocket planned for such a community goes beside the wet
ground, or into the hollow. With none there, or no room, it is left out, and its
place is planted with the rest of the yard. Two other ways were tried on 468
plans. Chosen without them, a plan took the next community in the ranking: one
for shade, on open lawn, in 35. Given to another community of the same plan, the
spot was often a third berry thicket's: trees and shrubs went from 62% of the
grown crowns to 68, in one plan from 56 to 83. A community that grows in
standing water waits for a pond, as before (``pond_planting``).

Qt-free and network-free.
"""

from __future__ import annotations

from typing import Callable, Iterable, Optional

from src.planting_rules import WET_COMMUNITY, WET_REACH_M

WET, POND = "wet ground", "standing water"


def wants_wet(row: dict) -> bool:
    """Whether a plant is recorded for wet ground and not for dry. A blank
    record wants nothing (P9)."""
    from src.zoning import condition_tokens
    needs = condition_tokens((row or {}).get("water_needs"))
    return "high" in needs and "low" not in needs


def ground_of(community_id) -> str:
    """The ground a community's own plants want: ``POND`` for one that grows in
    standing water, ``WET``, or ``""``."""
    from src.db.plants import get_plant
    from src.db.polycultures import get_polyculture_by_id
    from src.pond_planting import is_pond_community
    try:
        members = (get_polyculture_by_id(int(community_id)) or {}).get("members")
        rows = [r for r in (get_plant(m.get("plant_id"))
                            for m in members or []) if r]
    except Exception:  # noqa: BLE001 (one that cannot be read is as before)
        return ""
    if is_pond_community(rows):
        return POND
    wet = sum(1 for r in rows if wants_wet(r))
    return WET if rows and wet >= WET_COMMUNITY * len(rows) else ""


class WetGround:
    """A yard's wet ground: ``rings`` drawn, ``[lng, lat]``, and the ``spots``,
    ``(lat, lng)``, where its water gathers."""

    def __init__(self, rings: Iterable = (), spots: Iterable = ()):
        from src.exclusion import KeepOut, _Shape
        self._drawn = KeepOut(shapes=[_Shape(r) for r in rings])
        self._gathers = KeepOut(circles=[(la, ln, 0.0) for la, ln in spots])

    def at(self, cell: tuple, radius: float) -> bool:
        """Whether a community ``radius`` from its middle to its farthest plant
        stands at the wet ground with its middle in ``cell``: its edge within
        ``WET_REACH_M`` of what is drawn, which a plan keeps out of, or its
        middle within it of a spot where water gathers."""
        from src.exclusion import is_clear
        return not (is_clear(*cell, self._drawn, radius + WET_REACH_M)
                    and is_clear(*cell, self._gathers, WET_REACH_M))


def of(features, elev, zones, boundary, site_config=None
       ) -> Optional[WetGround]:
    """The yard's wet ground as far as the planner knows it, or ``None`` where
    the whole place was said to be wet (the command line's ``riparian`` and
    ``wet_meadow``) and there is nothing to ask."""
    from src import yard_kinds, zoning
    from src.ecoregion import is_moisture_niche
    if is_moisture_niche((site_config or {}).get("ecoregion_key")):
        return None
    rings = []
    for f in features or []:
        kind = yard_kinds.kind_of(f)
        if (kind is not None and kind.ground == yard_kinds.WET
                and kind.verb != yard_kinds.OBJECT):    # not a rain barrel
            rings += [r for r in yard_kinds.footprint_rings(f) if len(r) >= 3]
    fine = (elev or {}).get("fine")
    return WetGround(rings, zoning.zone_positions(elev, zones, boundary)
                     [zoning.WET] if fine else ())


def settle(pockets: list, wet: Optional[WetGround], radius_of: Callable,
           stands: Callable, best: Callable) -> list:
    """``pockets``, each ``(community id, (lat, lng))``, with every one that
    wants wet ground at it. One that would stand elsewhere (``stands(id,
    spot)``) goes to the ``best(id, may)`` free spot that ``may(spot)`` allows:
    at the wet ground and clear of the other pockets, and with none it is left
    out. The rest stay as they are."""
    if wet is None:
        return pockets
    from src.projection import Projector
    out = list(pockets)
    for i, (cid, spot) in enumerate(pockets):
        r = radius_of(cid)
        if (ground_of(cid) != WET or wet.at(spot, r) or not stands(cid, spot)):
            continue
        taken = [(p[1], r + radius_of(p[0]))
                 for j, p in enumerate(out) if p and j != i]

        def may(cell, r=r, taken=taken) -> bool:
            return wet.at(cell, r) and all(
                Projector(*cell).distance_m(*cell, *at) >= apart
                for at, apart in taken)
        there = best(cid, may)
        out[i] = (cid, there) if there is not None else None
    return [p for p in out if p]
