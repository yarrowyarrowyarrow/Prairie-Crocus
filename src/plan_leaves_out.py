"""
plan_leaves_out.py — what a plan never plants, said once for every step that
chooses a plant (F410, V5.05;
docs/plans/V5.05-four-fixes-before-it-is-shared.md).

Two things leave a plant out of *Plan my yard*:

* **the plan's own rule**: nothing rated highly poisonous to people
  (:data:`OWN_RULE`). A person who wants one plants it: by hand, by a community
  that holds it, or by choosing an animal whose young eat nothing else here
  (:func:`needed`), as the Monarch's eat only milkweed;
* **a ticked box** that says *leave out* (:data:`BOXES`), and the region's own
  list. Nothing lifts these.

Both are filters of the catalogue search, and :func:`refusals` folds them into
the plan's ``site_filters`` once, because that dict already reaches every step:
the pool and the wider searches after it, the communities, the review's
repairs, the top-ups for goals and animals, the rain gardens; and the fill,
the shade's trade and the street's edge choose among what those brought. Until
V5.05 only the province and the local list travelled that way. A community was
never checked against the boxes, so *Leave out plants known to be poisonous to
people* planted Golden Bean, and the fill grew more of what a community
brought.

**A blank is not a promise (P9).** Most plants have no record of poison either
way, and pass: the rule leaves out what is known, and the words beside it say
no more than that (``src/poison_words.py`` names what a plan does hold).

Qt-free.
"""

from __future__ import annotations

from typing import Callable, Optional

from src.planting_rules import MAX_LEFT_OUT

#: The plan's own rule, as the catalogue search's filter: the rating, not a
#: list of names. Eleven of the 424 plants, four of them Edmonton's.
OWN_RULE = {"not_highly_poisonous": True}

#: The goals whose box leaves plants out (``design_goals``). A box that asks
#: for something, berries or pollinators' flowers, is not one: a community
#: with one plant that is neither still answers it.
BOXES = ("well_behaved", "low_cost", "pet_friendly", "kid_friendly")


def rated_high(row: Optional[dict]) -> bool:
    """:data:`OWN_RULE` for a plant in hand: rated highly poisonous to people.
    What the app picks from rows and not by a search asks this: the fill, the
    Overview's *Fill the gaps* and *Swap*."""
    return (row or {}).get("toxicity_humans") == "high"


def refusals(goals, site_config=None) -> dict:
    """The filters that leave plants out of a plan for ``goals``: its own
    rule, each ticked box's, and the local list when its goal is ticked (F220:
    the pin's pack's, and none for a pin outside every pack)."""
    from src.design_goals import LOCAL_KEY, filters_for_goals, normalize
    keys = [k for k in normalize(goals) if k in BOXES + (LOCAL_KEY,)]
    return {**OWN_RULE, **filters_for_goals(keys, site_config)}


def _refusal_keys() -> set:
    from src.design_goals import GOALS, LOCAL_KEY
    return set(OWN_RULE) | {k for g in GOALS if g.key in BOXES + (LOCAL_KEY,)
                            for k in g.filters}


def only(site_filters: Optional[dict]) -> dict:
    """What ``site_filters`` leaves out, alone: for the last searches, which
    drop the yard's other filters. Widening must not undo the person's own
    choice (F220), nor the plan's rule."""
    keys = _refusal_keys()
    return {k: v for k, v in (site_filters or {}).items() if k in keys}


def _here(site_filters: Optional[dict]) -> dict:
    return {k: v for k, v in (site_filters or {}).items()
            if k in ("native_near", "native_province")}


#: What an animal needs, as the search's filters: what its young eat, then
#: anything recorded for it.
_NEEDS = ("host_for_fauna_id", "supports_fauna_id")


def needed(query_plants: Callable, fauna_ids,
           site_filters: Optional[dict]) -> dict:
    """``{fauna_id: [plant…]}``: the plants the plan's own rule would leave
    out that an animal the person chose cannot do without, being all that its
    young eat here, or all that is recorded for it here. Edmonton's Monarch
    drinks from 32 other plants and lays its eggs on one, a milkweed: a plan
    for it without the milkweed is not one. What a box leaves out stays out
    (:func:`went_without` says so)."""
    kept = {**only(site_filters), **_here(site_filters)}
    lifted = {k: v for k, v in kept.items() if k not in OWN_RULE}
    out: dict = {}
    for fid in {int(f) for f in fauna_ids or ()}:
        rows = {}
        for need in _NEEDS:
            if not query_plants(**{need: fid}, **kept):
                rows.update({r["id"]: r for r in
                             query_plants(**{need: fid}, **lifted)})
        if rows:
            out[fid] = list(rows.values())
    return out


def went_without(query_plants: Callable, fauna_ids,
                 site_filters: Optional[dict], names: Callable) -> list:
    """What a ticked box cost each animal the person chose, a sentence each:
    nothing at all for it, or nothing for its young (P9)."""
    here = _here(site_filters)
    kept = {k: v for k, v in {**only(site_filters), **here}.items()
            if k not in OWN_RULE}
    out = []
    for fid in dict.fromkeys(int(f) for f in fauna_ids or ()):
        lost = [need for need in _NEEDS
                if not query_plants(**{need: fid}, **kept)
                and query_plants(**{need: fid}, **here)]
        if lost:
            name = (names([fid]) or ["one of your chosen animals"])[0]
            out.append(
                (f"Nothing was planted for {name}: what would feed it"
                 if "supports_fauna_id" in lost else
                 f"{name} has flowers here but nothing its young eat: that")
                + " is among the plants you asked to leave out.")
    return out


def left_out_ids(site_filters: Optional[dict]) -> frozenset:
    """The ids of the plants the rule and the boxes leave out, for what holds
    a plant already and is not a search: a community's members. Nativity is not
    among them: a community with one plant from elsewhere is not offered."""
    from src.db.plants import search_plants
    filters = {k: v for k, v in only(site_filters).items()
               if k != "native_near"}
    if not filters:
        return frozenset()
    kept = {r["id"] for r in search_plants(**filters)}
    return frozenset(r["id"] for r in search_plants() if r["id"] not in kept)


def still_itself(community: dict, left_out) -> bool:
    """Whether a community planted without ``left_out`` is still that
    community: its centre plant stays, and no more than ``MAX_LEFT_OUT`` of
    its plants go. Two other answers were measured (V5.05). Refusing one for
    any member cost the default plan both its flower borders, over three
    Blanketflowers, and put a berry hedge in their place; planting one however
    much it lost gave a *Peavine & Aster Thicket* with no peavine in it."""
    members = [m.get("plant_id") for m in community.get("members") or []]
    if community.get("center_plant_id") in left_out:
        return False
    gone = sum(1 for pid in members if pid in left_out)
    return gone <= MAX_LEFT_OUT * len(members)


def communities_for_site(communities: list, site_filters: dict,
                         area_m2: float, left_out=frozenset()) -> list:
    """Seeded communities this site can take (V2.85, F154).

    A community is a bundle of plants, so it passes what a single plant
    passes. Every member is native to the yard's province (V2.85: the third
    pick for an Edmonton yard was the "Bur Oak Community", Saskatchewan's oak)
    and on the local list when that goal is ticked (F220, V3.12: an empty
    answer stays empty, because the person asked for exactly this). Its centre
    plant fits the ground. And it is still itself without the plants this plan
    leaves out, ``left_out`` (:func:`still_itself`, V5.05), which the plan
    then does not place.

    With none of those to ask, the list comes back as it went in.
    """
    from src.db.plants import get_plant
    from src.db.polycultures import get_polyculture_by_id
    from src.llm_design import _too_big_for
    from src.nativity import provinces as province_codes
    prov = (site_filters or {}).get("native_province")
    near = (site_filters or {}).get("native_near")
    if not prov and not area_m2 and not near and not left_out:
        return communities
    local = None
    if near:
        from src.native_here import native_names
        local = native_names(near)

    offered, kept = [], []
    for c in communities or []:
        try:
            full = get_polyculture_by_id(int(c.get("id"))) or {}
        except Exception:  # noqa: BLE001
            offered.append(c)
            kept.append(c)
            continue
        if not still_itself(full, left_out):
            continue
        offered.append(c)
        rows = [r for r in (get_plant(m.get("plant_id"))
                            for m in full.get("members") or []) if r]
        if prov and any(prov not in province_codes(r.get("native_provinces"))
                        for r in rows):
            continue
        if local is not None and any(
                (r.get("scientific_name") or "").strip() not in local
                for r in rows):
            continue
        centre = get_plant(full.get("center_plant_id")) or {}
        if centre and _too_big_for(centre, area_m2):
            continue
        kept.append(c)
    return kept if (kept or local is not None) else offered
