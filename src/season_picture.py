"""
season_picture.py — what the Design tab's chart of the year shows: each month's
kinds in flower, by the colour they flower (F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

A design's June is not sixty names; it is mostly white and yellow with some
blue. ``what_it_feeds.month_by_month`` has said which kinds flower in a month
since V3.08, and ``flower_colour`` what colour a plant is since V2.47. This
puts the two together, so a month's column can be made of its own flowers.

* **The counts are the page's own** (one number, one source): a column is as
  tall as the names in that month's list, and every name is one of them.
* **A plant is counted once, in its first colour** (``flower_colour.colours``,
  the flora's own order), so the colours add up to the count.
* **A plant with no colour recorded is drawn grey and said so** (P9).

Qt-free.
"""

from __future__ import annotations

from typing import Iterable, NamedTuple

from src import flower_colour
from src.what_it_feeds import GROWING_SEASON_MONTHS

#: From the foot of a column up: the deep colours carry the pale ones.
ORDER = ("", "brown", "green", "blue", "purple", "pink", "red", "orange",
         "yellow", "cream", "straw", "white")
#: What each is drawn in: the filter's own swatches, but for the brown, which
#: is too near the card's dark green to be seen on it.
SWATCHES = dict(flower_colour.COLOUR_SWATCHES, brown="#a5774c")
SWATCHES[""] = "#7f9484"
#: What each is called in a sentence.
WORDS = {key: key for key in flower_colour.COLOUR_KEYS}
WORDS[""] = "colour not recorded"

MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")


class Month(NamedTuple):
    """One month as the chart draws it."""
    month: int
    colours: tuple              # ((colour key, kinds), …) from the foot up
    flowers: int
    fruit: int = 0
    harvest: int = 0
    gap: bool = False           # nothing in flower in the growing season

    @property
    def name(self) -> str:
        return MONTHS[self.month - 1]


def _named(rows: Iterable[dict]) -> dict:
    return {r.get("common_name") or "": r for r in rows}


def by_colour(names: Iterable[str], rows: dict) -> tuple:
    """``((colour key, how many), …)`` of ``names``, in :data:`ORDER`."""
    counts: dict = {}
    for name in names:
        found = flower_colour.colours(rows.get(name) or {})
        key = found[0] if found and found[0] in SWATCHES else ""
        counts[key] = counts.get(key, 0) + 1
    return tuple((key, counts[key]) for key in ORDER if counts.get(key))


def season(months: list, plants: Iterable[dict]) -> list:
    """:class:`Month` for each of ``months``, which is
    ``what_it_feeds.month_by_month``'s or ``through_the_year.year``'s twelve;
    ``plants`` are the catalogue rows of what is planted."""
    rows = _named(plants)
    out = []
    for slot in months:
        m = slot["month"]
        flowers = slot.get("flowering", slot.get("pollinators")) or []
        fruit = slot.get("fruit", slot.get("birds")) or []
        people = slot.get("harvest", slot.get("people")) or []
        out.append(Month(m, by_colour(flowers, rows), len(flowers),
                         len(fruit), len(people),
                         bool(rows) and not flowers
                         and m in GROWING_SEASON_MONTHS))
    return out


def month_words(month: Month) -> str:
    """'June: 60 kinds in flower (18 white, 15 yellow), 4 in fruit, 5 to
    harvest.' What the chart says of a month, and a screen reader hears."""
    if month.flowers:
        shades = ", ".join(f"{n} {WORDS[key]}"
                           for key, n in reversed(month.colours))
        said = [f"{month.flowers} kind{'' if month.flowers == 1 else 's'} in "
                f"flower ({shades})"]
    elif month.gap:
        said = ["nothing in flower"]
    else:
        said = ["resting"] if not (month.fruit or month.harvest) else []
    if month.fruit:
        said.append(f"{month.fruit} in fruit")
    if month.harvest:
        said.append(f"{month.harvest} to harvest")
    return f"{month.name}: {', '.join(said)}."


def words(months: list) -> str:
    """The whole chart in a sentence."""
    said = [f"{m.name} {m.flowers}" for m in months if m.flowers]
    return ("Kinds in flower each month: " + ", ".join(said) + "." if said
            else "No flowering time is recorded for these plants.")
