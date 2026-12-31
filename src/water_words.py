"""
water_words.py — what Design › Water says and the table behind it (F408,
V5.03; docs/plans/V5.03-the-design-tab-in-pictures.md). Qt-free.

Every figure is ``water_budget``'s; this puts them into the page's few words
and into *The numbers*, which is the page as it was until V5.03: a row for
every type, what falls and what is caught, and where the roof's water goes.
**Never a balance** (R38): a season can total more rain than the plants use
and still hold the two dry weeks that kill a new planting.
"""

from __future__ import annotations

import html
from typing import NamedTuple

from src import picture_style as ps
from src import result_tables as rt
from src import water_budget as wb

#: Behind the first card's ⓘ.
WEEK = ("What the plants need in their first summer, when everything is "
        "watered in, and from year 3, when a native plant needs a fifth as "
        "much and only in a drought. A new bed is lost in a dry week, not in "
        "a dry season, so the rule is a week's.")
REACH = ("Straight lines from the nearest spigot: going round the house takes "
         "more hose. The hoses are the two sold most: 15 m is 50 ft, and "
         "23 m is 75 ft.")
NO_TAP = "Put a spigot on the map to see how far a hose reaches."
SUMMER = ("May", "Jun", "Jul", "Aug", "Sep")

#: The colour of what becomes of the roof's water (``wb.FATES``).
FATE_INK = {"caught": ps.WATER, "stays": "#9cc4ea",
            "against": ps.STATUS["look"], "runs on": "#a2a46c",
            "leaves": ps.FAR, "unknown": ps.WELL}


class Given(NamedTuple):
    """The page's five boxes, as a person or the design set them."""
    garden_m2: float = 0.0
    roof_m2: float = 0.0
    barrels: int = 0
    swales: int = 0
    ponds: int = 0
    #: How many roofs of the yard's own ``roof_m2`` is, 0 for the box's own.
    roofs: int = 0


def litres_words(litres: float) -> str:
    """Litres as an estimate says them; next to none is said as that, and
    none as none (``round_litres`` says no less than 5)."""
    if litres <= 0:
        return "0 L"
    return f"{wb.round_litres(litres)} L" if litres >= 5 else "under 5 L"


def weekly(demand: dict) -> tuple:
    """Litres a week, ``(the first summer, from year 3)``."""
    return tuple(sum(slot[k] for slot in demand.values()) / wb.GROWING_WEEKS
                 for k in ("y1", "y3"))


def reach_words(reach: dict) -> str:
    """How far the farthest plant is from a spigot, and what gets there."""
    metres = (reach or {}).get("metres") or []
    if not metres:
        return ""
    far = max(metres)
    for hose in wb.HOSE_M:
        if far <= hose:
            return f"A {hose:.0f} m hose reaches every plant."
    return f"The farthest plant is {far:.0f} m from a spigot."


def reach_key(reach: dict, inks: tuple) -> list:
    """The drawing's key, with how many plants each colour is."""
    short, long_ = wb.HOSE_M
    words = (f"within a {short:.0f} m hose", f"within {long_:.0f} m",
             "farther")
    return [(ink, f"{n:,} {w}") for ink, n, w
            in zip(inks, wb.hose_counts(reach), words) if n]


def roof_litres(roof: dict, given: Given, season_mm: float) -> float:
    """What the roof sheds May–Sep: the downspouts' own roof, or the box's."""
    from src.runoff import ROOF_SHED
    if roof["downspouts"]:
        return roof["litres"]
    return given.roof_m2 * season_mm * ROOF_SHED


def roof_line(roof: dict, given: Given, season_mm: float) -> str:
    """What the roof sheds. Until a downspout says which roof is meant it is
    the yard's own, all of it (V5.13); with none drawn the box's, 80 m² to
    begin with, and said as that: a park with no house in it was told what
    "the roof" sheds."""
    litres = roof_litres(roof, given, season_mm)
    whose = ("The roof sheds" if roof["downspouts"] else
             f"{_roofs(given)} shed" if given.roofs > 1 else
             f"{_roofs(given)} sheds")
    return (f"{whose} about {wb.round_litres(litres)} L of it."
            if litres > 0 else "")


def _roofs(given: Given) -> str:
    """Whose roof the number is of, as a sentence begins with it."""
    area = f"{given.roof_m2:,.0f} m²"
    if given.roofs > 1:
        return f"Your {given.roofs} roofs, {area} together,"
    return f"Your roof, {area}," if given.roofs else f"A roof of {area}"


def fates(roof: dict) -> list:
    """``[(words, litres, colour)]``, where the roof's water goes; none of
    it known draws nothing."""
    out: dict = {}
    if all(fate == "unknown" for fate in roof["fates"]):
        return []
    for (words, litres), fate in zip(roof["rows"], roof["fates"]):
        words = "Not known yet" if fate == "unknown" else words
        ink = FATE_INK[fate]
        out[words] = (out.get(words, (0.0, ink))[0] + litres, ink)
    return [(words, litres, ink) for words, (litres, ink) in out.items()]


def barrel_line(barrels: int) -> str:
    from src.runoff import BARREL_L
    if not barrels:
        return ""
    held = f"{barrels * BARREL_L:,.0f} L at a time."
    return (f"The rain barrel holds {held}" if barrels == 1
            else f"The {barrels} rain barrels hold {held}")


def _safe(words: str) -> str:
    """Words inside a label's markup; an apostrophe stays one."""
    return html.escape(words, quote=False)


def answer_html(plants, reach: dict) -> str:
    """The weekly rule, and what a hose reaches, in full."""
    said = [wb.weekly_rule(plants), wb.tap_words(reach, plants)]
    return "".join(f"<p style='margin:0 0 6px 0;'>{_safe(w)}</p>"
                   for w in said if w)


def numbers_html(demand: dict, given: Given, rain: tuple, roof: dict) -> str:
    """The tables: what the plants drink, what falls and is caught, and the
    roof's water. ``rain`` is ``wb.rainfall``'s."""
    from src.runoff import BARREL_L
    y1, y3 = weekly(demand)
    need = rt.table(
        rt.head("Type", "Plants", "First summer", "From year 3"),
        *(rt.row(rt.plural(t), rt.counted(s), f"{s['y1']:,.0f} L",
                 f"{s['y3']:,.0f} L") for t, s in demand.items()),
        rt.row("A season", "", f"{y1 * wb.GROWING_WEEKS:,.0f} L",
               f"{y3 * wb.GROWING_WEEKS:,.0f} L", strong=True),
        rt.row("A week, May–Sep", "", f"{y1:,.0f} L", f"{y3:,.0f} L"))

    months, source = rain
    season_mm = sum(months[4:9])
    # The source on its own line: inside the row's brackets it read
    # "(…, Edmonton (Aspen Parkland — central)))" (V3.55).
    supply = [(f"Rain on the garden: {given.garden_m2:,.0f} m², "
               f"{season_mm:.0f} mm May–Sep<br><span style='color:{ps.MUTED};'>"
               f"{_safe(source)}</span>", season_mm * given.garden_m2)]
    if given.barrels:
        # What the barrels hold at a time: until V3.86 this was the lesser of
        # it and the season's roof water, as if a barrel filled once a summer.
        supply.append((f"Rain barrels ({given.barrels} × {BARREL_L:.0f} L), "
                       "held at a time", given.barrels * BARREL_L))
    if given.swales:
        supply.append((f"Swales ({given.swales})", given.swales * 2000))
    if given.ponds:
        supply.append((f"Ponds ({given.ponds})", given.ponds * 5000))
    falls = rt.table(
        rt.head("What falls and what you catch, May–Sep", ""),
        *(rt.row(label, f"{litres:,.0f} L") for label, litres in supply))

    # The roof's water by where each downspout sends it (V3.86, F281): from
    # the design's downspouts when there are any, else the roof entered in
    # the box, said as such.
    if roof["downspouts"]:
        rows, said = roof["rows"], wb.roof_words(roof)
    else:
        area = f"{given.roof_m2:,.0f} m²"
        rows = [(f"Off your {given.roofs} roofs, {area}" if given.roofs > 1
                 else f"Off your roof, {area}" if given.roofs
                 else f"Off a roof of {area} (the box above)",
                 roof_litres(roof, given, season_mm))]
        said = ("Put the downspouts on the house's walls (Placement › Yard › "
                "Water › Downspout) and this "
                + ("" if given.roofs else "counts your roof's water and ")
                + "says where it goes.")
    sheds = rt.table(
        rt.head("The roof's water, May–Sep", ""),
        rt.note(_safe(said), 2) if said else "",
        *(rt.row(_safe(label), f"{wb.round_litres(litres)} L")
          for label, litres in rows))
    return "<br>".join((need, falls, sheds))
