"""
src/design_critic.py — evaluate-and-repair intelligence for Generate Design
(V1.62).

Design principle P8 (repair is more sophisticated than creation) and P9
(uncertainty is a feature — evaluate and mend rather than assert a single
perfect answer) — see docs/DESIGN_PHILOSOPHY.md.

The planner's first pass produces a valid design; this module is what
makes the result *good*:

  1. :func:`evaluate_design` — score a generated project with the same
     Habitat Value Score the Analysis panel shows (species diversity,
     keystone/host/bird support, vertical layers, structures, bloom
     continuity).
  2. :func:`apply_repairs` — a deterministic critic that fixes the most
     impactful gaps directly from the catalogue: missing keystone → add
     one, missing host plant → add one, bloom-gap months → add natives
     flowering then.

(``critique_lines``, which turned the score into issue lines for the AI
planner's revision round, went with that planner in V3.92.)

Pure Python; the plant catalogue is reached through an injected
``query_plants`` and placement spots through an injected ``position_for``
callable (given the row it is placing, since V2.91: the generator answers
with :class:`src.open_ground.OpenGround`), so there are no import cycles with
:mod:`src.llm_design` and tests can drive it synthetically.
"""

from __future__ import annotations

from typing import Callable, Optional

_MONTH_NAMES = ["", "January", "February", "March", "April", "May", "June",
                "July", "August", "September", "October", "November",
                "December"]

# Most repairs to attempt per design — the critic should mend gaps, not
# take over the plant list.
_MAX_REPAIRS = 3


def evaluate_design(project) -> Optional[dict]:
    """Habitat-score breakdown for a :class:`~src.permadesign_api.Project`
    (the ``HabitatScore.as_dict()`` shape), or ``None`` when nothing is
    placed / the score can't be computed."""
    try:
        # The page's score, against the pin's ecoregion (V3.20, OV-4).
        from src.habitat_score import score_for_project, site_pin
        lat, lng = site_pin(project)
        hs = score_for_project(project.placed_plants, project.structures,
                               lat=lat, lng=lng)
    except Exception:  # noqa: BLE001 — evaluation is best-effort
        return None
    return hs.as_dict() if hs is not None else None


def _bloom_months_of(row: dict) -> set:
    try:
        from src.habitat_score import parse_month_range
        return set(parse_month_range(row.get("bloom_period") or ""))
    except Exception:  # noqa: BLE001
        return set()


def apply_repairs(project, query_plants: Callable,
                  position_for: Callable, *,
                  habitat: Optional[dict] = None,
                  max_additions: int = _MAX_REPAIRS) -> list[str]:
    """Deterministically mend the most impactful gaps in a generated
    design. Adds at most ``max_additions`` plants (one per gap, bloom
    gaps covered greedily) through ``project.place_plant`` at the spot
    ``position_for(row)`` gives for each. Returns the warning messages
    describing what was added (empty when the design needed nothing).

    **Never a plant that needs standing water (V2.91, F183).** Nobody asked
    for these additions, and nothing in the app knows whether a yard is wet:
    the host-plant search led with Buckbean, a bog plant, and added it to a
    dry yard. The next candidate is taken instead."""
    from src.zoning import needs_standing_water
    habitat = habitat if habitat is not None else evaluate_design(project)
    if not habitat:
        return []
    comp = habitat.get("components", {}) or {}
    placed_ids = {p.get("plant_id") for p in project.placed_plants}
    msgs: list[str] = []

    def _add(row, why) -> bool:
        if row["id"] in placed_ids:
            return False
        try:
            lat, lng = position_for(row)
            project.place_plant(row["id"], lat, lng, quantity=1)
        except Exception:  # noqa: BLE001 — a failed repair is not fatal
            return False
        # The page of the plant says why it was added (F19, V3.05).
        from src import why_here
        why_here.stamp(project, 1, [why_here.REVIEW.format(why=why)])
        placed_ids.add(row["id"])
        msgs.append(f"Added {row.get('common_name', 'a plant')} — {why}")
        return True

    def _candidates(**filters):
        try:
            rows = query_plants(native_only=True, **filters) or []
        except Exception:  # noqa: BLE001
            return []
        return [r for r in rows if not needs_standing_water(r)]

    budget = max(0, int(max_additions))

    if budget and (comp.get("keystone", {}).get("score") or 0) == 0:
        for row in _candidates(keystone_only=True):
            if _add(row, "a keystone species anchors the food web "
                         "(habitat score had none)"):
                budget -= 1
                break

    if budget and (comp.get("host", {}).get("score") or 0) == 0:
        for row in _candidates(host_plant_only=True):
            if _add(row, "a host plant so butterflies and moths can "
                         "actually breed here"):
                budget -= 1
                break

    gaps = list((comp.get("bloom", {}) or {}).get("gap_months") or [])
    if budget and gaps:
        # Greedy cover: prefer the pollinator plant whose bloom span fills
        # the most of the remaining gap months.
        pool = _candidates(pollinator_only=True)
        remaining = set(gaps)
        while budget and remaining and pool:
            best, best_cover = None, set()
            for row in pool:
                cover = _bloom_months_of(row) & remaining
                if len(cover) > len(best_cover):
                    best, best_cover = row, cover
            if best is None or not best_cover:
                break
            months = ", ".join(_MONTH_NAMES[m] for m in sorted(best_cover))
            if _add(best, f"covers the {months} bloom gap for pollinators"):
                budget -= 1
            remaining -= best_cover
            pool.remove(best)

    return msgs
