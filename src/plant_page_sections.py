"""
plant_page_sections.py — what the plant page says (PR-4, V3.26; one page in
both modes since V3.56; docs/homeowner/05-plants-that-lead.md §7).

Design principle P6 — see docs/DESIGN_PHILOSOPHY.md.

The page was three to four screens of nineteen sections, the longest of them
citations (§7.1). V3.26 cut the simple app's to about a hundred words and kept
the long one for the advanced app; the owner, V3.56: still "overwhelming with
data and simply too much", and the details a design needs (when it flowers,
in what colour, how big, what soil) belong on the short page. So there is one
page: why to plant it (naming two or three of the animals, by the
Overview's rule), what to know, how to grow it, its season, how it looks,
buying it and whether it is native here. The animal list and where it grows
wild wait in two folds (``species_page``); the roles, the badges, the photo
numbers and the repeated sentences are gone.

Every word comes from structured fields and the ranking
(``src.plant_priority``); the free-text notes are never shown on the desktop,
in either mode (decision L8, P12). Qt-free: the page draws what this returns.
"""

from __future__ import annotations

import re
from typing import Mapping, Optional

from src.poison_words import edible_words

#: The section the season bar goes under: the colours and the form in words,
#: then the months drawn (the long page wrote the months out over the bar).
SEASON = "Looks like"
#: The rows of what it needs and how big it gets.
GROWING = "Growing it"
#: The ID line (WD-8, W3): with Advanced tools on, and in Help › About.
ID_LINE = "For choosing plants, not identifying them."

_SUN = {"full sun": "Full sun", "full_sun": "Full sun",
        "part shade": "part shade", "partial shade": "part shade",
        "partial_shade": "part shade", "part_shade": "part shade",
        "full shade": "shade", "full_shade": "shade", "shade": "shade"}
_WATER = {"low": "dry", "medium": "average", "high": "moist"}


def _tokens(value) -> list:
    return [t.strip() for t in str(value or "").replace(";", ",").split(",")
            if t.strip()]


def growing_words(entry: Mapping) -> str:
    """"Full sun to part shade. Dry to average soil." in words."""
    sun = []
    for t in _tokens(entry.get("sun")):
        w = _SUN.get(t.lower())
        if w and w not in sun:
            sun.append(w)
    water = []
    for t in _tokens(entry.get("water")):
        w = _WATER.get(t.lower())
        if w and w not in water:
            water.append(w)
    water.sort(key=["dry", "average", "moist"].index)
    out = []
    if sun:
        s = sun[0] if len(sun) == 1 else f"{sun[0]} to {sun[-1]}"
        out.append(s[:1].upper() + s[1:] + ".")
    if water:
        w = water[0] if len(water) == 1 else f"{water[0]} to {water[-1]}"
        out.append(w[:1].upper() + w[1:] + " soil.")
    return " ".join(out)


def _num(value) -> Optional[float]:
    try:
        v = float(str(value).strip().rstrip("?"))
    except (TypeError, ValueError):
        return None
    return v if v > 0 else None


def size_words(entry: Mapping) -> str:
    """"Grows to 5 m tall and 4.5 m wide in about 6 years. Plant 3 m apart."""
    h, w = _num(entry.get("mature_height_m")), _num(entry.get("mature_canopy_m"))
    years = _num(entry.get("years_to_maturity"))
    parts = []
    if h and w:
        parts.append(f"Grows to {h:g} m tall and {w:g} m wide")
    elif h:
        parts.append(f"Grows to {h:g} m tall")
    text = parts[0] if parts else ""
    if text and years:
        from src.woody_growth import years_words             # noqa: PLC0415
        text += " " + years_words(entry, years)
    if text:
        text += "."
    if text and years:
        # Where the growth rate comes from, and the range (V4.20, F326).
        from src.growth_sources import source_words          # noqa: PLC0415
        said = source_words(entry)
        text += (" " + said) if said else ""
    from src.planting_spacing import spacing_words           # noqa: PLC0415
    apart = spacing_words(entry.get("spacing_m"))    # one number (QF-9)
    if apart:
        text = (text + " " if text else "") + f"Plant {apart} apart."
    return text


def buying_words(entry: Mapping, place: str = "") -> str:
    from src import local_stock                              # noqa: PLC0415
    price = ((entry.get("sourcing") or {}).get("price") or "").strip()
    price = price.replace(" (estimate)", "").replace("per plant", "a plant")
    price = (price[:1].upper() + price[1:] + ".") if price else ""
    stock = local_stock.clause(entry.get("scientific_name") or "", place)
    return " ".join(p for p in (price, stock) if p)


def simple(entry: Mapping, row: Optional[Mapping] = None, *,
           place: str = "") -> list:
    """``[(heading, body), …]`` for the page; the page draws the season bar
    under :data:`SEASON`. ``row`` is the catalogue row (read when not given);
    ``place`` the region (the edition's when empty)."""
    from src import native_here, plant_priority, region     # noqa: PLC0415
    if row is None:
        from src.db.plants import get_plant                  # noqa: PLC0415
        row = get_plant(int(entry.get("id") or 0)) or {}
    home = region.regions().get(place) if place else region.default()
    home = home or region.default()
    # Its counts are of the animals recorded near the place, or too thinly
    # recorded to tell (F190, V3.79), as the Overview's.
    a = plant_priority.assess(row, plant_priority.records_near(home.key),
                              place=home.key)
    good = list(a.cautions) + _safety(row)
    eat = edible_words(entry)           # never without *check first* (F425)
    if eat:
        good.append("Edible parts: " + eat)
    # No band line since V3.58 (the owner: a grade implies the rest are not
    # good). A pond plant's need is the first caution; an off-list plant's
    # band is said by the last line.
    sections = [("Why this plant", why_words(a, home.key)),
                ("Good to know", _sentences(good)),
                (GROWING, "\n".join(f"{k}: {v}" for k, v in
                                    growing_rows(entry, row))),
                (SEASON, " ".join(p for p in (season_words(entry, row),
                                              looks_words(entry, row)) if p)),
                ("Buying it", buying_words(entry, home.key))]
    try:
        native = native_here.native_around(row, home.key)
    except ValueError:
        native = None
    if native is not None:
        sections.append((f"Native around {home.short}." if native else
                         f"Not native around {home.short}.", ""))
    # A heading with nothing under it is dropped, except the band and the
    # native line, which are whole sentences on their own, and the season,
    # whose bar may be all it has.
    lone = {f"Native around {home.short}.",
            f"Not native around {home.short}."}
    bar = bool(entry.get("bloom_months") or entry.get("fruit_months"))
    return [(h, b) for h, b in sections
            if h and (b or h in lone or (h == SEASON and bar))]


#: How many animals the page names, in all (the owner, V3.56: "2–3").
NAMED = 3

#: The ranking's reasons that are a list of who eats, and what each eats. The
#: rest are sentences already.
_EATERS = (
    (re.compile(r"Caterpillar food for (.+)"), "caterpillars"),
    (re.compile(r"(?:Berries|Seed|Berries or seed) for (.+)"), None),
    (re.compile(r"Nectar for (hummingbirds)"), "nectar"),
    (re.compile(r"Visited by (.+)"), ""),
)
#: Names whose plural is not an *s* or an *es*.
_PLURALS = {"Monarch": "Monarchs", "Goose": "Geese"}


def _plural(name: str) -> str:
    head, _, last = name.rpartition(" ")
    if last in _PLURALS:
        last = _PLURALS[last]
    elif last == "Grouse":
        pass
    elif re.search(r"(s|x|z|ch|sh)$", last):
        last += "es"
    elif re.search(r"[^aeiou]y$", last):
        last = last[:-1] + "ies"
    else:
        last += "s"
    return f"{head} {last}".strip()


def _listed(items: list) -> str:
    return (items[0] if len(items) == 1 else
            ", ".join(items[:-1]) + " and " + items[-1]) if items else ""


def why_words(a, place: str = "", *, names_fn=None) -> str:
    """The ranking's reasons as a person would say them (V5.28, F566): "Feeds
    American Goldfinches (seed), Ruby-throated Hummingbirds (nectar) and 38
    kinds of native bee." Two or three animals are named, by the Overview's
    rule (``through_the_year``): one species with an English name, recorded
    near the place inside a pack, familiar first. A few of a kind are named
    where they are counted; out of a crowd, one of each after it."""
    if names_fn is None:
        from src.through_the_year import names_for         # noqa: PLC0415
        names_fn = lambda ids: names_for(ids, place)       # noqa: E731
    feeds, crowds, rest, said = [], [], [], 0
    for reason in a.reasons:
        found = next(((m, eats) for rx, eats in _EATERS
                      if (m := rx.fullmatch(reason))), None)
        if found is None:
            rest.append(reason)
            continue
        m, eats = found
        if eats is None:
            eats = reason.split(" for ", 1)[0].lower()
        ids = (getattr(a, "who", None) or {}).get(reason) or set()
        names = names_fn(ids) if ids else []
        if ids and len(names) == len(ids) <= min(2, NAMED - said):
            who = _listed([_plural(n) for n in names])
            said += len(names)
        else:
            who = m.group(1)
            if names:
                crowds.append(names)
        feeds.append(who + (f" ({eats})" if eats else ""))
    out = ["Feeds " + _listed(feeds)] if feeds else []
    more = [n for names in crowds for n in names[:1]][:NAMED - said]
    if crowds and not said and len(more) < 2:
        more = crowds[0][:2]
    if more and said < 2:
        out.append("Among them: " + _listed(more))
    return _sentences(out + [_as_said(r) for r in rest])


def _as_said(reason: str) -> str:
    """The reasons that are not a list of who eats, in the page's words."""
    if reason == "Seed or berries for birds":
        return "Its seed or berries feed birds"
    m = re.fullmatch(r"Food that (.+) (depends?) on", reason)
    if m:
        return f"{m[1][0].upper()}{m[1][1:]} {m[2]} on it"
    return reason


def _safety(row: Mapping) -> list:
    """What is recorded about poison and thorns, once (the long page said it
    twice, in two wordings). A high risk is the ranking's caution."""
    low = [who for field, who in (("toxicity_pets", "pets"),
                                  ("toxicity_humans", "people"))
           if (row.get(field) or "").strip() == "low"]
    said = ["Low poison risk to " + " and ".join(low)] if low else []
    if row.get("has_thorns"):
        said.append("Has thorns or prickles")
    if not (row.get("toxicity_pets") or row.get("toxicity_humans")):
        said.append("Not checked for poison")
    return said


def growing_rows(entry: Mapping, row: Mapping) -> list:
    """``[("Sun", "full to part shade"), …]``: a row a fact, since people scan
    this for one of them (V5.28; it was a paragraph of eight sentences). Where
    the size's years come from is :func:`growth_source`'s, behind an ⓘ."""
    from src.growth_sources import years_text                # noqa: PLC0415
    from src.month_tasks import page_line                    # noqa: PLC0415
    from src.plant_directory import _number                  # noqa: PLC0415
    from src.planting_spacing import spacing_words           # noqa: PLC0415
    from src.woody_growth import after_figure, years_words   # noqa: PLC0415
    rows = []
    for sentence in growing_words(entry).split(". "):
        words = sentence.rstrip(".")
        if words.endswith(" soil"):
            rows.append(("Soil", words[:-len(" soil")].lower()))
        elif words:
            rows.append(("Sun", words.lower().replace("full sun", "full")))
    h, w = _num(entry.get("mature_height_m")), _num(entry.get("mature_canopy_m"))
    years = _num(entry.get("years_to_maturity"))
    if h:
        size = [f"{h:g} m tall"] + ([f"{w:g} m wide"] if w else [])
        if years:
            when, spread = years_words(entry, years), years_text(entry)
            size.append(f"in about {spread} years" if " to " in spread
                        else when)
        rows.append(("Size", ", ".join(size)))
    if (entry.get("plant_type") or row.get("plant_type")) == "tree":
        tall = after_figure(dict(row, **{k: v for k, v in entry.items() if v}))
        if tall:
            rows.append(("In 20 years", tall.replace(" m", " m tall", 1)))
    apart = spacing_words(entry.get("spacing_m"))    # one number (QF-9)
    if apart:
        rows.append(("Spacing", apart))
    zone = _number(row.get("hardiness_zone_min"))
    if zone:
        rows.append(("Hardy to", f"zone {zone}"))
    tasks = page_line(entry.get("calendar") or [],
                      edible=bool(entry.get("edible_parts")))
    for task in filter(None, tasks.split(" · ")):
        job, _, months = task.partition(" in ")
        rows.append((job, months))
    return rows


def growth_source(entry: Mapping) -> str:
    """Whose the size's years are: the ⓘ beside *Growing it*."""
    from src.growth_sources import source_words              # noqa: PLC0415
    return source_words(entry)


def season_words(entry: Mapping, row: Mapping) -> str:
    """The colours the season bar cannot show: "White flowers, then purple
    fruit." The months are the bar's."""
    from src.confidence import mark                          # noqa: PLC0415
    bits = []
    label = (entry.get("bloom_colour_label") or "").strip()
    if label:
        flowers = (label if entry.get("bloom_colour") == "straw"
                   else f"{label} flowers")
        if mark(row.get("flower_colour_source")).inferred:
            flowers += " (a guess from its genus)"
        bits.append(flowers[:1].upper() + flowers[1:].lower())
    fruit = (entry.get("fruit_color") or "").strip()
    if fruit and not fruit.startswith("#"):
        bits.append(f"{fruit.lower()} fruit")
    text = ", then ".join(bits)
    return text + "." if text else ""


def looks_words(entry: Mapping, row: Mapping) -> str:
    from src.confidence import mark                          # noqa: PLC0415
    parts = list(entry.get("morphology") or [])
    if not parts:
        return ""
    text = "; ".join(parts)
    if mark(row.get("leaf_data_source")).inferred:
        text += " (a guess from its genus)"
    return text[:1].upper() + text[1:] + "."


def _sentences(items) -> str:
    return " ".join(i.rstrip(".") + "." for i in items if i)


def word_count(sections) -> int:
    return sum(len(f"{h} {b}".split()) for h, b in sections)
