"""
src/plan_food.py: what stands round the berries (F447, V5.13).

Design principle P3 (relationships matter more than components) — see
docs/DESIGN_PHILOSOPHY.md.

*Food for people: berries and fruit* chooses a plan's plants from those with
fruit to pick. Few of them are low enough to fill a bed with: on a lot in a new
suburb, with the other boxes ticked too, one, the wild strawberry. The plan
laid 68 of it, left a third of the bed bare, and said there was "no open
ground left".

The berries stay as they were chosen. The ground they leave open goes to what
else suits the yard and passes the boxes: flowers, for the most part, which
feed the bees that a berry needs to set fruit. Somebody will be picking there,
perhaps a child, so nothing recorded as poisonous to people is put among them,
whether that box is ticked or not.

Qt-free.
"""

from __future__ import annotations

from typing import Callable, Optional

#: The search filter the box sets (``design_goals``).
FRUIT = "fruit_to_pick"
#: What is kept from among berries: the filter of the people's box.
PICKED_AMONG = "kid_safe_only"


def company(query_plants: Callable, filters: Optional[dict],
            ranked: Callable) -> list:
    """The plants that may fill round a berry plan's own, ``ranked`` as its
    are; ``[]`` for a plan nobody asked berries of."""
    if not (filters or {}).get(FRUIT):
        return []
    rest = {k: v for k, v in filters.items() if k != FRUIT}
    rest[PICKED_AMONG] = True
    try:
        return ranked(query_plants(**rest), rest)
    except Exception:  # noqa: BLE001 (a search that fails leaves the plan be)
        return []


def _planted(project, among: list) -> list:
    """The names of the plan's plants that are ``among`` these, the most
    planted first."""
    rows = {r.get("id"): r for r in among}
    counts: dict = {}
    for p in project.placed_plants:
        pid = p.get("plant_id")
        if pid in rows:
            counts[pid] = counts.get(pid, 0) + 1
    return [rows[pid].get("common_name") or "" for pid, _n in
            sorted(counts.items(), key=lambda kv: -kv[1])]


def flowers(project, pool: list, round_them: list, most: int = 3) -> list:
    """The names of the bee plants a berry plan was filled with, the most
    planted first: those of ``round_them`` that were not in its own ``pool``."""
    own = {r.get("id") for r in pool}
    return _planted(project, [
        r for r in round_them if r.get("id") not in own
        and "pollinator" in (r.get("permaculture_uses") or "")])[:most]


def said(project, pool: list, round_them: list) -> tuple:
    """``(berries, flowers)`` by name, for *About this plan*: what a berry
    plan planted to pick, and what stands round it. Whoever ticked the box
    wants to know which of thirty kinds those are (F483, V5.13). Two empty
    lists for a plan nobody asked berries of."""
    if not round_them:
        return [], []
    return _planted(project, pool), flowers(project, pool, round_them)
