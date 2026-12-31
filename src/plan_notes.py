"""
plan_notes.py — what a plan says about itself in the simple app (PY-8, V3.29;
docs/homeowner/07-plan-my-yard.md §4.5).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

The generator leaves its notes in two lists on the project's properties:
``generation_warnings``, the English the advanced Design notes and the command
line show, and ``generation_notes``, a code for each with what it needs
(``{"code": "vine_alone", "names": [...]}``). This module is the one table from
code to the simple app's words: a code in :data:`COULD_NOT` becomes a *What I
could not do* line, a code in :data:`ADVANCED_ONLY` stays in the Design notes.
A test reads every code the generator can leave and fails on one this table
does not know. :func:`leave` writes a note down, and the ``note_…`` functions
under it are the ones a plan ends with (in ``llm_design`` until V5.13).

:func:`summary` is *About this plan*: at most six lines and two *could not*
lines, in the Overview's voice, its numbers computed by the functions the
Overview uses (``yard_overview_items``), never restated. No "community",
"boundary", "species" or "existing feature".

Qt-free.
"""

from __future__ import annotations

from typing import Callable, Optional

from src import poison_words
from src.planting_rules import MAX_GENERATED_PLANTS

#: What heads the lines of :data:`COULD_NOT`. "What I could not do" until
#: V5.28: there is nobody in the app to say *I*.
FELL_SHORT = "Where it fell short"
#: Codes whose note becomes a *Where it fell short* line: ``code: words``, the
#: words formatted with the note's fields.
COULD_NOT = {
    "no_pond": "Plants that grow in standing water were left out: there is "
               "no pond.",
    "pond_full": "The pond had no room for every water plant.",
    "vine_alone": "Nothing in the plan is tall enough for {names} to climb "
                  "yet, so it lies on the ground.",
    "hard_to_find": "{names} is rarely sold. Ask a nursery before you count "
                    "on it.",
    "cover_short": "It will cover about {cover}% of the ground, not "
                   "{target}%. {reason}.",
    # F449 (V5.13).
    "soil_misfit": "{names} is recorded in more {side} soil than the app "
                   "estimates here (about pH {ph:g}). Test yours before you "
                   "buy.",
    "over_budget": "It is over your budget: plants about {cost}.",
    "no_goal_plant": "No plant does everything you asked at once, so it may "
                     "not do all of it.",
    # Until V5.13 "Nothing that grows here takes the shade of a building",
    # beside a line that named what the plan had put in it.
    "shade_left": "The shade of {what} is too deep for {names}, so it was "
                  "left out there.",
    # F169 (V3.79): junipers and the saskatoons and hawthorns their rust spots.
    "rust_left": "{names} was left out: junipers carry a rust that spots "
                 "saskatoon and hawthorn berries.",
    "rust_kept": "Your {names} are in one yard: junipers carry a rust that "
                 "spots saskatoon and hawthorn berries, and its spores travel "
                 "far.",
    # F281 (V3.83).
    "rain_garden_bare": "Nothing that grows here suits the rain garden, so "
                        "it was left for you to plant.",
}

#: Codes whose note is a line of what the plan did (V3.52, F264), in the
#: summary's own lines. Two at most, so in this order: what was asked for, what
#: a person has to do about it, then the reasons, which each plant's page has
#: too (F483, V5.13: a plan asked for berries spent its line on the ground
#: under a tree).
DID = {
    # F447 and F483 (V5.13).
    "berries": "Fruit or nuts to pick: {berries}. "
               + poison_words.CHECK_FIRST,
    "berries_and_bees": "Fruit or nuts to pick: {berries}. "
                        + poison_words.CHECK_FIRST + " Flowers fill the "
                        "ground between, for the bees that berries need: "
                        "{names}.",
    # F463 (V5.13).
    "under_tree": "Under {where} it planted {names}: low plants that take "
                  "{whose} shade. Set them between the roots, and add no "
                  "soil.",
    "rain_garden_planted": "It planted the rain garden with {names}: they "
                           "take a soaking after a storm and dry weeks after "
                           "it.",
    "shade_swap": "Where {what} shades the ground for much of the day, it "
                  "chose plants recorded for part shade or more: {names}.",
    "rust_swap": "It planted {names} instead of {old}: junipers carry a rust "
                 "that spots saskatoon and hawthorn berries.",
}

#: Codes said in the summary's first line, not as a line of their own
#: (V3.88, F301: a composed plan's beds are graded; V5.13, F472: a plan for
#: anywhere leaves the way past a building open; F483: a light one is thin on
#: purpose, and its bare ground wants mulch, as the window said beforehand;
#: F567: one made for new beds laid them).
FIRST_LINE = {"graded": "taller ones behind",
              "way_past": "There is room left to walk past {names}.",
              "fills_in": "Room is left between the plants to fill in over "
                          "two or three summers: mulch it until then.",
              # F567 (V5.29).
              "beds_laid": "It laid {beds} for them, {size}."}

#: Codes that stay in the advanced Design notes, with why.
ADVANCED_ONLY = {
    "repair": "the design review's additions, said on each plant's page",
    "communities_skipped": "a count of plant communities, an advanced word",
    "companion": "companion spacing, an advanced tool",
    "for_animal": "the wildlife picker is an advanced tool",
    "water_only": "the wildlife picker is an advanced tool",
    "animal_left_out": "the wildlife picker is an advanced tool",     # F410
    "unbacked": "a goal no data backs is not offered",
    "caveat": "said beside the box in the dialog",
    "goal_added": "said on the plant's page",
    "goal_pond": "said on the plant's page",
    "goal_water_only": "the advanced goals only",
    "budget": "the cost line says it",
    # F295 (V3.86): which heights the wet and dry ground was read from.
    "heights_fine": "the ground's heights, shown by an advanced tool",
    "heights_level": "the ground's heights, shown by an advanced tool",
}

#: Words the simple summary never uses (§4.5).
BANNED = ("community", "communities", "boundary", "species",
          "existing feature")

MAX_LINES = 6

#: A structure in a sentence.
STRUCTURE_WORDS = {"brush_pile": "a brush pile", "bee_hotel": "a bee hotel"}
MAX_COULD_NOT = 2


def known_codes() -> set:
    return set(COULD_NOT) | set(DID) | set(FIRST_LINE) | set(ADVANCED_ONLY)


def _names(names) -> str:
    names = list(dict.fromkeys(n for n in (names or []) if n))
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def could_not(notes: list, table: Optional[dict] = None) -> list:
    """The *Where it fell short* lines for ``notes``, at most two, each once
    (``table`` another table of the same shape, :data:`DID`, whose own order
    says which two)."""
    out, notes = [], list(notes or [])
    if table is not None:
        place = {code: i for i, code in enumerate(table)}
        notes.sort(key=lambda n: place.get(n.get("code"), len(place)))
    for note in notes:
        words = (COULD_NOT if table is None else table).get(note.get("code"))
        if not words:
            continue
        fields = {k: v for k, v in note.items() if k != "code"}
        if "names" in fields:
            fields["names"] = _names(fields["names"])
            if len(set(note.get("names") or [])) > 1:
                words = words.replace("so it lies", "so they lie").replace(
                    "so it was left", "so they were left")
            if "{names} is" in words and len(set(note.get("names") or [])) > 1:
                words = words.replace("is rarely sold", "are rarely sold") \
                    .replace("on it", "on them")
            if "{names} was" in words and len(set(note.get("names") or [])) > 1:
                words = words.replace("{names} was", "{names} were")
            if ("{names} is recorded" in words
                    and len(set(note.get("names") or [])) > 1):
                words = words.replace("is recorded", "are recorded")
        for key in ("old", "berries"):
            if isinstance(fields.get(key), list):
                fields[key] = _names(fields[key])
        try:
            line = words.format(**fields)
        except (KeyError, IndexError):
            continue
        if line not in out:
            out.append(line)
    return out[:MAX_COULD_NOT]


def plan_features(project: dict, plan_run: str = "") -> list:
    """The features a plan placed: those stamped ``plan_run`` (the last plan
    when none is named), or every plant when nothing is stamped."""
    feats = list((project or {}).get("features") or [])
    runs = [(f.get("properties") or {}).get("plan_run") for f in feats]
    run = plan_run or next((r for r in reversed(runs) if r), "")
    if not run:
        return feats
    return [f for f in feats
            if (f.get("properties") or {}).get("plan_run") == run]


def summary(project: dict, notes: list, *, where: str = "",
            setting: str = "", plan_run: str = "",
            get_plant: Optional[Callable] = None) -> dict:
    """*About this plan*: ``{"heading", "lines", "could_not"}``.

    ``where`` is "beds" or "yard"; ``setting`` "front", "back" or "". The
    numbers are the plan's own plants', by the Overview's functions."""
    from src import yard_overview_items as items
    sub = dict(project or {})
    sub["features"] = plan_features(project, plan_run)
    d = items._gather(sub, get_plant)
    n, kinds = len(d.placed), len(d.ids)
    heading = (f"Your plan: {n} plant{'s' if n != 1 else ''} of "
               f"{kinds} kind{'s' if kinds != 1 else ''}")
    lines = []
    said = {(n or {}).get("code"): n for n in notes or []}
    first = []
    if "beds_laid" in said:
        first.append(FIRST_LINE["beds_laid"].format(**said["beds_laid"]))
    if setting == "front" or "graded" in said:
        low = ("Short plants along the street" if setting == "front"
               else "Low plants in front")
        first.append(low + (f", {FIRST_LINE['graded']}" if "graded" in said
                            else "") + ".")
    if setting == "back":
        made = _names([STRUCTURE_WORDS.get(s.get("id"), "")
                       or "a " + (s.get("name") or "").lower()
                       for s in d.structures if s.get("id") or s.get("name")])
        if made:
            first.append(f"It has {made}.")
    if "way_past" in said:
        past = said["way_past"].get("names") or []
        first.append(FIRST_LINE["way_past"].format(
            names=past[0] if len(past) == 1 else "the buildings"))
    if n and "fills_in" in said:
        first.append(FIRST_LINE["fills_in"])
    if first:
        lines.append(" ".join(first))
    if n:
        lines.append(items.item_flowers(d).lines[0])
        lines.append(items.item_food(d).lines[0])
        lines.append(_cost_line(d))
        # What a person must be told comes before what the plan did, so the
        # limit of lines never cuts it (V5.05, F410).
        lines += [said for said in [poison_words.line(d.ids, d.get_plant)]
                  if said]
        lines += could_not(notes, DID)
    return {"heading": heading, "lines": lines[:MAX_LINES],
            "could_not": could_not(notes)}


def _cost_line(d) -> str:
    from src import region, sourcing
    pack = region.for_site(d.site) or region.default()
    note = ((pack.overview or {}).get("price_note") or "").strip()
    lo, hi = sourcing.estimate_cost(d.placed, get_plant=d.get_plant)
    return (f"About {sourcing.about_cost(lo, hi)}"
            + (f" {note}." if note else "."))


def as_text(s: dict) -> str:
    out = [s["heading"], ""] + list(s["lines"])
    if s["could_not"]:
        out += ["", FELL_SHORT] + [f"• {c}" for c in s["could_not"]]
    return "\n".join(out)


# ── Leaving a note ──────────────────────────────────────────────────────────

def leave(project, message: str, code: str = "", **fields) -> None:
    """Append a one-off message to ``properties.generation_warnings``, and its
    ``code`` with the fields its simple words need to ``generation_notes``
    (V3.29, PY-8)."""
    props = project.as_dict().setdefault("properties", {})
    props.setdefault("generation_warnings", []).append(message)
    props.setdefault("generation_notes", []).append(
        dict(fields, code=code or "note"))


def note_heights(project, elev, zones, boundary) -> None:
    """Say in the Design notes which heights the wet and dry ground was read
    from, when they were the fine ones (V3.86, F295)."""
    if not elev or not elev.get("fine"):
        return
    from src import site_heights, zoning
    if elev.get("flat") or elev.get("source") == site_heights.FLAT_SOURCE:
        leave(project, f"The ground's heights ({elev.get('source')}) put this "
              "yard within half a metre of level, so no spot was planted as "
              "wet or dry by its height.", "heights_level")
        return
    pos = zoning.zone_positions(elev, zones or {}, boundary)
    wet, dry = len(pos.get(zoning.WET) or []), len(pos.get(zoning.DRY) or [])
    res = elev.get("resolution_m")
    leave(
        project, f"Wet and dry ground read from {elev.get('source')}"
        + (f" every {res:g} m" if res else "") + f": {wet} spots where "
        f"water stands or gathers, {dry} on a steep high slope.",
        "heights_fine", wet=wet, dry=dry)


def note_cover(project, done: Optional[dict], target: float) -> None:
    """A plan that stopped short of its cover says so, and why: by as much as
    the window would have said (V5.05), never by a point. ``done`` is
    ``plan_cover.fill_to_cover``'s answer, ``None`` for a plan never filled. One
    that aims for what *Over two or three summers* asks for is said to have room
    in it on purpose (F483): the window hands on the share, not its words.

    The reason was "no open ground left for the plants it uses" whatever had
    stopped it (V5.13, F448). On a pie lot it was a spruce: nothing is planted
    under one, a quarter of the beds were, and the rest was as full as asked."""
    from src import plan_cover
    if done and abs(target - plan_cover.COVER_TARGETS["summers"]) < 1e-6:
        leave(project, f"Planted to about {target:.0%} cover, to fill in over "
                       "two or three summers; mulch the ground between until "
                       "then.", "fills_in")
    if (not done or done["stopped"] == plan_cover.STOP_TARGET
            or target - done["cover"] < plan_cover.SHORT_BY):
        return
    under = done.get("under") or 0.0
    if done["stopped"] == plan_cover.STOP_LIMIT:
        reason = f"A plan holds {MAX_GENERATED_PLANTS} plants at most"
    elif done["stopped"] == plan_cover.STOP_MONEY:
        reason = "That is what your budget buys"
    elif done["cover"] >= (target - plan_cover.SHORT_BY) * (1.0 - under):
        reason = (f"About {max(5, 5 * round(under * 20))}% of it is under a "
                  "tree already here, where nothing was planted")
    else:
        reason = "No plant that does what you asked fits what is left"
    cover, aim = round(done["cover"] * 100), round(target * 100)
    leave(project, COULD_NOT["cover_short"].format(
        cover=cover, target=aim, reason=reason), "cover_short", cover=cover, target=aim,
          reason=reason)


def note_beds(project, beds: list) -> None:
    """The beds this plan laid for itself (F567, V5.29), if it laid any."""
    if not beds:
        return
    from src.yard_kinds import footprint_ring, ring_area_m2
    from src.yard_overview import about_m2
    n = f"{len(beds)} beds" if len(beds) > 1 else "a bed"
    size = about_m2(sum(ring_area_m2(footprint_ring(b)) for b in beds))
    leave(project, f"Laid {n} for its plants, {size}.", "beds_laid",
          beds=n, size=size)


def note_budget(project, budget: Optional[float], dropped: int = 0) -> None:
    """What the whole design costs beside the ``budget`` given, its communities
    and its fill included, and how many plants the trim took out. Nothing
    without a budget."""
    if not budget or budget <= 0:
        return
    from src.sourcing import estimate_cost, format_cost
    low, high = estimate_cost(project.placed_plants)
    over, cost = (low + high) / 2.0 > budget, format_cost(low, high)
    said = (f"Estimated plant cost {cost} CAD (Alberta retail estimate), "
            f"{'above' if over else 'within'} your ${budget:.0f} budget")
    if dropped:
        said += (f"; trimmed {dropped} plant" + ("s" if dropped != 1 else "")
                 + " to reduce cost")
    if over:
        leave(project, said, "over_budget", cost=cost)
    else:
        leave(project, said, "budget")


def note_berries(project, berries: list, names: list) -> None:
    """What a plan asked for berries planted to pick (at most six by name),
    and what fills the ground they leave (F447, :func:`src.plan_food.said`)."""
    if not berries:
        return
    if len(berries) > 6:
        berries = berries[:5] + [f"{len(berries) - 5} more kinds"]
    told = "Fruit or nuts to pick: " + ", ".join(berries) + "."
    if names:
        leave(project, told + " The ground they leave was filled with plants "
                       "that feed the bees berries need: " + ", ".join(names)
              + ".", "berries_and_bees", berries=berries, names=names)
    else:
        leave(project, told, "berries", berries=berries)


def note_soil(project, ph) -> None:
    """The plan's plants whose recorded pH range does not reach the yard's
    (F449, V5.13). They come last in every list and are never left out (F201),
    so one can still be planted: eight blueberries of peat soil, in clay the
    app puts at pH 6.5, and nobody said so. Both figures are estimates (P9),
    and a soil test is the person's to make (P11)."""
    if not isinstance(ph, (int, float)):
        return
    from src.db.plants import get_plant
    from src.site_fit import soil_fits
    sides: dict = {}
    try:
        for pid in dict.fromkeys(p.get("plant_id") for p in
                                 project.placed_plants):
            row = get_plant(pid) or {}
            if row and not soil_fits(row, ph):
                sour = float(row.get("soil_ph_max") or 14.0) < float(ph)
                sides.setdefault("acidic" if sour else "alkaline", []).append(
                    row.get("common_name") or "")
    except Exception:  # noqa: BLE001 — a note must never break a design
        return
    for side, names in sides.items():
        leave(project, f"Recorded in more {side} soil than the estimate here "
                       f"(about pH {ph:g}): " + ", ".join(names) + ".",
              "soil_misfit", names=names, side=side, ph=round(float(ph), 1))


def note_shade(project, *done) -> None:
    """One note for every ``plan_shade.fit`` of a plan."""
    from src import plan_shade
    fields = plan_shade.note_fields(plan_shade.merged(*done))
    if fields["names"]:
        leave(project,
              f"Where {fields['what']} shades the ground for much of the day, "
              "plants recorded for part shade or more were chosen instead: "
              + ", ".join(fields["names"]) + ".",
              "shade_swap", what=fields["what"], names=fields["names"])
    if fields["left"]:
        leave(project,
              f"Left out where {fields['what']} shades the ground: "
              + ", ".join(fields["left"]) + " (nothing of the same layer "
              "takes that much shade in its place).",
              "shade_left", what=fields["what"], names=fields["left"])


def note_rust(project, *parts) -> None:
    """The notes for every ``rust_hosts.part`` of a plan, said once."""
    from src.rust_hosts import RISK
    done = {"swapped": {}, "dropped": [], "kept": []}
    for part in filter(None, parts):
        done["swapped"].update(part.get("swapped") or {})
        for key in ("dropped", "kept"):
            done[key] += [n for n in part.get(key) or [] if n not in done[key]]
    if done.get("swapped"):
        old, new = list(done["swapped"]), sorted(set(done["swapped"].values()))
        leave(project, f"{RISK}: {', '.join(new)} planted instead of "
              f"{', '.join(old)}.", "rust_swap", names=new, old=old)
    if done.get("dropped"):
        leave(project, f"{RISK}: {', '.join(done['dropped'])} left out "
              "(nothing of the same size took its place).", "rust_left",
              names=done["dropped"])
    if done.get("kept"):
        leave(project, f"{' and '.join(done['kept'])}, both yours, are in one "
              f"yard. {RISK}.", "rust_kept", names=done["kept"])


def note_ways(project, features) -> None:
    """Say which ways past a building a plan for anywhere left open (F472)."""
    names = list(dict.fromkeys(
        n for f in features or []
        for n in (f.get("properties") or {}).get("past") or []))
    if names:
        leave(project, f"Left open to walk through: the way past "
              f"{_names(names)}.", "way_past", names=names)


def note_vines(project, existing_features=None) -> None:
    """The owner's option (c) for F181 (V2.90): a vine with nothing to climb is
    placed anyway and the design notes say so. Runs last, after every step that
    can add a plant, and asks the 3D scene rather than re-deriving the rule."""
    try:
        from src.vine_seating import climb_note, vines_with_nothing_to_climb
        names = vines_with_nothing_to_climb(project.as_dict(),
                                            existing_features or [])
    except Exception:  # noqa: BLE001 — a note must never break a design
        return
    if names:
        leave(project, climb_note(names), "vine_alone", names=names)


def note_hard_to_find(project) -> None:
    """Name the plants in the design that are rarely sold at all (V3.14). The
    generator ranks them last, but one can still arrive with a community the
    site matched, and a plan with a plant nobody sells should say so."""
    try:
        from src.db.plants import get_plant
        from src.sourcing import hard_to_find
        names = sorted({p.get("common_name") or "" for p in
                        project.placed_plants
                        if hard_to_find(get_plant(p.get("plant_id")) or {})})
    except Exception:  # noqa: BLE001 — a note must never break a design
        return
    if names:
        leave(project, "Rarely sold, even by native nurseries: "
              + ", ".join(names) + ". Ask a nursery before you count on "
              + ("it." if len(names) == 1 else "them."),
              "hard_to_find", names=names)
