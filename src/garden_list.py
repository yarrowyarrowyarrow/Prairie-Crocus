"""
garden_list.py — the 3D window's *In this garden* (V4.06, F321; planned in
docs/plans/V4.05-the-list-and-the-month.md): what the garden on screen holds
in the month shown, for the drawer at the picture's right.

Design principle P5 (perception is constructed: the plants in flower and the
animals eating them, named where the picture shows them) and P4 (time is a
design variable: the year in twelve bars over the list) — see
docs/DESIGN_PHILOSOPHY.md.

The owner, of the 3D view (docs/feedback/2026-12-12-owner-3d-notes.txt):
what is in the garden belongs to the moment, which every door shares, so the
list is one button in row 1 and a drawer in every door (YD16). This module is
its content, as data; ``html/scene3d/28b-garden.js`` draws it, lights a kind's
plants when its row is hovered, and rings a creature.

* **The plants** are the ones standing in the year shown
  (``scene_contract.standing_plants``), so a plant the years have shaded out
  is not listed, grouped by the month: in flower now (forage, most plants
  first), the grasses in flower in one line, in fruit (held fruit included),
  flowering later this year, done for this year, and those with no flowering
  recorded, said as such (P9). The months are the catalogue's
  (``what_it_feeds.plant_months``), never the scene's summer fallback for
  drawing a flower with no record.
* **The bars** are the year: each month as tall as the kinds in flower for
  pollinators here then, a growing-season month with none marked as the
  Design tab marks it (``through_the_year``'s *gap*).
* **The animals recorded eating these plants this month** are the Design
  tab's rule (``through_the_year.candidates``) over the plants standing: one
  species with an English name, recorded near the yard inside a region pack,
  out by the one rule (``what_it_feeds.out_in``, YD19). "In flight" is said
  only of a bee, butterfly or moth whose flight season is recorded; a
  caterpillar is said as one; nothing else is claimed beyond the record (YD18).

The animals the picture draws are the viewer's own (``WILDLIFE``), listed by
the page itself: they change with the hour, the list's plants do not.

What changes with the month is cheap; what depends on what stands is built
once per set of standing plants and kept in ``memo``, so a slider's tick does
not pay for it again (since V4.38 the last ten sets, so a year shown a moment
ago does not either).

Qt-free.
"""

from __future__ import annotations

from typing import Callable, Optional

from src import through_the_year as year
from src import what_it_feeds as feeds
from src.forage_calendar import WIND_POLLINATED_TYPES, is_pollinator_forage

#: The month letters under the bars.
LETTERS = "JFMAMJJASOND"

#: How many sets of standing plants ``memo`` keeps (V4.38, F340).
KEPT = 10

#: What the list rests on, said under the animals recorded eating the plants.
NEAR_WORDS = year.NEAR_WORDS
FAR_WORDS = year.FAR_WORDS


def build(scene: dict, *, records=None, memo: Optional[dict] = None,
          connect: Optional[Callable] = None, reads=None) -> dict:
    """The drawer's content for ``scene`` in its month: ``{month, name,
    bars, kinds, plants, flowering, grasses, fruit, later, done, unknown,
    recorded, near, about}``. ``records`` is the yard's
    (``what_it_feeds.yard_records``; ``None`` outside every pack). Empty
    lists, never an error, for a yard with nothing standing. ``reads`` is
    the window's ``catalogue_reads.Reads`` (V4.45, F383): the catalogue's
    answers for the kinds standing, so a year whose counts changed but not
    its kinds asks the catalogue nothing again."""
    from src.scene_contract import standing_plants
    stand = [p for p in standing_plants(scene) if p.get("plant_id") is not None]
    month = int(scene.get("month") or 0)
    if not 1 <= month <= 12:
        month = 7
    origin = scene.get("origin") or {}
    key = (tuple(sorted(_counts(stand).items())),
           origin.get("lat"), origin.get("lng"), records is not None)
    base = memo.pop(key, None) if memo is not None else None
    if base is None:
        base = _base(stand, records, connect, reads)
    if memo is not None:
        # The last few sets, the newest last (V4.38, F340): going back to a
        # year shown a moment ago builds nothing again.
        memo[key] = base
        while len(memo) > KEPT:
            memo.pop(next(iter(memo)))
    return _for_month(base, month)


def _counts(stand) -> dict:
    counts: dict = {}
    for p in stand:
        try:
            pid = int(p["plant_id"])
        except (TypeError, ValueError):
            continue
        counts[pid] = counts.get(pid, 0) + 1
    return counts


def _base(stand: list, records, connect, reads=None) -> dict:
    """What does not change with the month: each kind and its months, and
    who may be named eating them."""
    if reads is None:
        from src.catalogue_reads import FRESH as reads
    counts = _counts(stand)
    colour: dict = {}
    for p in stand:
        pid = int(p["plant_id"])
        if pid not in colour:
            colour[pid] = p.get("flower_color") or p.get("color") or ""
    try:
        rows = reads.plant_rows(sorted(counts), connect)
    except Exception:                                      # noqa: BLE001
        rows = {}
    kinds = []
    for pid, n in counts.items():
        r = rows.get(pid) or {}
        months = feeds._months_of(r)
        kinds.append({
            "plant_id": pid,
            "name": r.get("common_name") or _name_in(stand, pid),
            "color": colour.get(pid, ""),
            "count": n,
            "bloom": months["bloom"], "fruit": months["fruit"],
            "held": months["held"],
            "grass": (r.get("plant_type") or "").strip().lower()
                     in WIND_POLLINATED_TYPES,
            "forage": bool(r) and is_pollinator_forage(r),
        })
    kinds.sort(key=lambda k: (-k["count"], k["name"].lower()))
    try:
        cands = year.candidates([{"plant_id": pid} for pid in counts
                                 for _ in range(counts[pid])],
                                records=records, connect=connect,
                                reads=reads)
    except Exception:                                      # noqa: BLE001
        cands = []
    seasons = reads.animal_seasons()
    return {"kinds": kinds, "plants": sum(counts.values()), "cands": cands,
            "seasons": seasons, "near": records is not None}


def _name_in(stand, pid) -> str:
    return next((p.get("common_name") or "" for p in stand
                 if p.get("plant_id") == pid), "")


def _row(k: dict, months: str) -> dict:
    return {"plant_id": k["plant_id"], "name": k["name"], "color": k["color"],
            "count": k["count"], "months": months}


def fruit_words(fruit, held) -> str:
    """'Aug–Oct, held to Mar': when a plant's fruit is there to eat."""
    words = feeds.span(fruit)
    if held:
        # The held months run on from the fruit's end, across the new year:
        # the last of them is the one before the fruit comes round again.
        ordered = sorted(held, key=lambda m: (m - max(fruit)) % 12)
        last = ordered[-1]
        words += f", held to {feeds.MONTH_ABBR[last - 1]}"
    return words


def _for_month(base: dict, month: int) -> dict:
    kinds = base["kinds"]
    growing = set(feeds.GROWING_SEASON_MONTHS)
    bars = []
    for m in range(1, 13):
        n = sum(1 for k in kinds if k["forage"] and m in k["bloom"])
        bars.append({"m": m, "letter": LETTERS[m - 1],
                     "name": year.MONTHS[m - 1], "kinds": n,
                     "gap": bool(kinds) and m in growing and n == 0})
    flowering, grasses, fruit, later, done, unknown = [], [], [], [], [], []
    for k in kinds:
        bloom = k["bloom"]
        if month in bloom:
            (grasses if k["grass"] else flowering).append(
                _row(k, feeds.span(bloom)))
        elif not bloom:
            unknown.append(_row(k, ""))
        elif any(b > month for b in bloom):
            later.append(_row(k, feeds.span(bloom)))
        else:
            done.append(_row(k, feeds.span(bloom)))
        if month in k["fruit"] or month in k["held"]:
            fruit.append(_row(k, fruit_words(k["fruit"], k["held"])))
    later.sort(key=lambda r: (min(_bloom_of(kinds, r["plant_id"])),
                              r["name"].lower()))
    return {
        "month": month, "name": year.MONTHS[month - 1],
        "bars": bars, "kinds": len(kinds), "plants": base["plants"],
        "flowering": flowering, "grasses": grasses, "fruit": fruit,
        "later": later, "done": done, "unknown": unknown,
        "recorded": _recorded(base, month),
        "near": base["near"],
        "about": NEAR_WORDS if base["near"] else FAR_WORDS,
    }


def _bloom_of(kinds, pid) -> list:
    return next((k["bloom"] for k in kinds if k["plant_id"] == pid), [13])


def _recorded(base: dict, month: int) -> list:
    """Everyone recorded eating these plants in ``month`` (the Design tab's
    rule), each with what it eats where, and "in flight" only where a flight
    season is recorded (YD18)."""
    try:
        rows = year.eating(base["cands"], month)
    except Exception:                                      # noqa: BLE001
        return []
    seasons = base["seasons"]
    out, named = [], set()
    for r in rows:
        # Each animal once, by the name a person reads: until V4.07 the
        # catalogue held the Aphrodite Fritillary under two genera (F333,
        # scripts/rename_animal.py merged them), and two rows one name
        # would show again; the better-ranked row speaks for it.
        if r["name"] in named:
            continue
        named.add(r["name"])
        caterpillar = r["kind"] == "larval_host" and r["taxon"] != "bee"
        line = r["line"]
        what = line[len(r["name"]) + 2:] if line.startswith(r["name"] + ": ") \
            else line
        out.append({
            "name": r["name"], "taxon": r["taxon"], "what": what,
            "fauna_id": r["fauna_id"],
            "in_flight": (r["taxon"] in ("bee", "lepidoptera")
                          and not caterpillar
                          and r["fauna_id"] in seasons),
        })
    return out
