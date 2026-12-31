"""
card_months.py — the months on a card in the 3D window, as rows a person can
open (V4.08, F322; planned in docs/plans/V4.05-the-list-and-the-month.md and
docs/plans/V4.08-a-month-you-can-open.md).

Design principle P4 (time is the most undervalued design variable: a month on
a card is a way into that month of the garden) — see
docs/DESIGN_PHILOSOPHY.md.

The owner, of the 3D view: "I'd like to be able to click a month and not only
see the visual but see a drop down of the plants in bloom and insects in
flights." Each row is twelve buttons in the page
(``html/scene3d/28c-months.js``); this module says which months a row holds,
in the words over it.

* **One reading of a month.** A plant's are ``what_it_feeds._months_of``,
  the reading *In this garden* lists it by (``garden_list``), so a month lit
  on its card is a month the drawer shows it in; fruit held on the plant
  counts, as the one rule counts it (YD19). An animal's are its own season,
  ``what_it_feeds.animal_seasons``: a bee's, butterfly's or moth's flight
  season, a bird's months (schema v111). The page parses no month text.
* **Nothing recorded draws nothing (P9).** No row without months: until
  V4.08 a flight season the catalogue records as "unknown" drew a *flying*
  row with no month lit, which says the moth never flies.
* **A drafted season says so.** A bird's season not yet read off records
  (``bird_seasons.verified``, V4.07) is said as a draft in its row's words.

Qt-free.
"""

from __future__ import annotations

from typing import Iterable

from src import what_it_feeds as feeds

#: A row's colour when the catalogue records none: the card's own since V2.29.
COLOURS = {"bloom": "#e8c454", "fruit": "#b5462e", "flying": "#9ad0e8",
           "here": "#9ad0e8"}

#: Said after a bird's months while its season is a draft (V4.06's drafts
#: that V4.07's records could not read yet).
DRAFT_WORDS = "a draft, not checked yet"


def _row(row: str, words: str, months: Iterable[int], *, colour: str = "",
         held: Iterable[int] = (), draft: bool = False) -> dict:
    out = {"row": row, "words": words,
           "months": sorted({int(m) for m in months if 1 <= int(m) <= 12}),
           "color": colour or COLOURS[row]}
    held = sorted({int(m) for m in held if 1 <= int(m) <= 12})
    if held:
        out["held"] = held
    if draft:
        out["draft"] = True
    return out


def plant_rows(plant: dict) -> list:
    """A plant's card: *in flower* and *fruit*, each only where its months
    are recorded; the fruit's row holds the months it hangs on after it
    ripens as well, said "held to Mar" as the drawer says it."""
    from src.garden_list import fruit_words                  # noqa: PLC0415
    months = feeds._months_of(plant or {})
    rows = []
    if months["bloom"]:
        rows.append(_row("bloom", "in flower · " + feeds.span(months["bloom"]),
                         months["bloom"],
                         colour=(plant or {}).get("flower_color") or ""))
    if months["fruit"]:
        rows.append(_row("fruit", "fruit · " + fruit_words(months["fruit"],
                                                           months["held"]),
                         months["fruit"], held=months["held"],
                         colour=(plant or {}).get("fruit_color") or ""))
    return rows


def animal_rows(fauna_id, taxon: str, seasons: dict,
                checked: Iterable[int] = ()) -> list:
    """An animal's card: *flying* for a bee, butterfly or moth with a flight
    season recorded, *here* for a bird, said as a draft until its season is
    read off records. ``seasons`` is ``what_it_feeds.animal_seasons()``,
    ``checked`` the birds ``db.fauna.bird_seasons_checked`` names; both read
    once for a whole card set, never once per animal."""
    months = sorted(seasons.get(fauna_id) or ())
    if not months:
        return []
    if taxon == "bird":
        words = ("here all year" if len(months) == 12
                 else "here · " + feeds.span(months))
        draft = fauna_id not in (checked or ())
        if draft:
            words += " · " + DRAFT_WORDS
        return [_row("here", words, months, draft=draft)]
    if taxon in ("bee", "lepidoptera"):
        return [_row("flying", "flying · " + feeds.span(months), months)]
    return []


def checked_birds() -> frozenset:
    """``db.fauna.bird_seasons_checked``, or nothing when the catalogue
    cannot be read (every bird's season then says it is a draft, which is
    the cautious reading)."""
    try:
        from src.db.fauna import bird_seasons_checked         # noqa: PLC0415
        return bird_seasons_checked()
    except Exception:                                          # noqa: BLE001
        return frozenset()
