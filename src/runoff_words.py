"""
runoff_words.py — what is said of a downspout's water (split out of
``runoff.py`` in V5.13, as it was going past the file limit).

Three surfaces say it: the Yard tab under *Downspout* and *Rain garden*
(:func:`short`, a line or two, with :func:`words`, how it was worked out, behind
the ⓘ), the 3D's rain (``src/scene_water.py``: :func:`brief`, a few words over a
picture) and the panel's foot. Every number is ``src/runoff.py``'s.

**The short thing first (V5.13).** The panel was every sentence for every
downspout: two on one house were cut off at the foot of a laptop's window, and
a house has four.

Qt-free, DB-free and network-free.
"""

from __future__ import annotations

import math

from src import runoff_ground as _ground
from src.runoff import (AGAINST, BARREL_L, CAUGHT, DISCHARGE_M, FLAT, LEAVES,
                        MAX_PATH_M, MIN_GARDEN_M2, POOLS, RUNS_ON, SETBACK_M,
                        SIZE_SHARE, STORM_MM, UNKNOWN, Runoff, _DIRS, _mm,
                        _xy, barrel_mm)


def _direction(path: list) -> str:
    if len(path) < 2:
        return ""
    to_xy, _ = _xy(*path[0])
    x, y = to_xy(*path[-1])
    b = math.degrees(math.atan2(x, y)) % 360.0
    return _DIRS[int((b + 22.5) // 45) % 8]


def _m(x: float) -> str:
    """"6 m", "1.2 m"."""
    return f"{x:.0f} m" if abs(x - round(x)) < 0.05 else f"{x:.1f} m"


#: Said in place of the downspouts: with none, with their water still being
#: followed (a real yard's ground can be seconds in coming; F533), and when it
#: could not be.
PLACE_ONE = ("Place a downspout on the house's wall and this says where "
             "its water runs, and where a rain garden would catch it.")
WORKING = "Working out where the water runs…"
FAILED = "Where the water runs could not be worked out."

#: Where it leaves the yard, after "leaves the yard" (V3.87).
_EXITS = {_ground.TO_STREET: " toward the street",
          _ground.OUT_BACK: " out the back"}
#: What to do about water by a wall, after where it was met (V3.87).
ADVICE = ("Watch it in the next rain, and lead the water further out (a "
          "longer extension, or a swale) if it does.")
#: Said once when the water leaves across a side lot line.
NEIGHBOUR = ("The City asks that a downspout's water not be sent onto a "
             "neighbour's property: lead it toward the street or out the "
             "back instead.")


def _exit_words(code: str) -> str:
    if not code:
        return ""
    return _EXITS.get(code, f" onto the neighbour's yard to the {code}")


def _ending(ends: str, caught: str, against: str, exit_: str) -> str:
    """How a run ends, after "Its water runs about 6 m east"."""
    return {
        LEAVES: f" and leaves the yard{_exit_words(exit_)}",
        POOLS: " and pools in a low spot",
        AGAINST: f" and stands against {against}",
        CAUGHT: f" into the {caught}",
        RUNS_ON: f", and on past {MAX_PATH_M:.0f} m",
    }.get(ends, "")


def _run_line(path: list, length_m: float, subject: str, ends: str,
              caught: str, against: str, exit_: str) -> str:
    """"Its water runs about 6 m east into the rain garden.", or with no run
    worth measuring "Its water runs into the rain garden."."""
    end = _ending(ends, caught, against, exit_)
    where = _direction(path)
    if length_m >= 1 and where:
        return f"{subject} runs about {length_m:.0f} m {where}{end}."
    if end.startswith(" and "):
        return f"{subject}{end[4:]}."
    return f"{subject} runs{end}."


def route(r: Runoff) -> str:
    """Where one downspout's water goes, in one sentence."""
    if r.ends == FLAT:
        return ("The ground round it is too flat for the map's heights to "
                "say which way its water runs.")
    if r.ends == UNKNOWN:
        return UNKNOWN_WORDS.get(r.why_unknown, UNKNOWN_WORDS["coarse"])
    return _run_line(r.path, r.length_m, "Its water", r.ends, r.caught_by,
                     r.against, r.exit)


def brief(r: Runoff) -> str:
    """Where it goes in a few words, for the line over the 3D's shower
    (V5.13, F470): "8 m south, to the street". The sentences of four
    downspouts had covered the house whose water it was."""
    if r.ends == FLAT:
        return "too flat to say"
    if r.ends == UNKNOWN:
        return ("not known, the ground's heights did not come"
                if r.why_unknown == "unreachable" else
                "not known, the map has no fine heights here")
    end = {
        LEAVES: {_ground.TO_STREET: "to the street",
                 _ground.OUT_BACK: "out the back",
                 "": "out of the yard"}.get(r.exit or "",
                                            "onto the neighbour's yard"),
        POOLS: "to a low spot, where it pools",
        AGAINST: f"to {r.against}, where it stands",
        CAUGHT: f"into the {r.caught_by}",
        RUNS_ON: f"and on past {MAX_PATH_M:.0f} m",
    }.get(r.ends, "")
    where = _direction(r.path)
    return (f"{r.length_m:.0f} m {where}, {end}"
            if r.length_m >= 1 and where else end)


#: Why nobody can say where it runs, by ``site_heights``' reason.
UNKNOWN_WORDS = {
    "unreachable": "The ground's heights could not be fetched just now, so "
                   "where its water runs is not known.",
    "coarse": "The map has no heights fine enough here to say where its "
              "water runs.",
}
#: What a person can do then.
WATCH = "Watch where it goes in the next rain."


def _onto_neighbour(r: Runoff) -> bool:
    """Whether it, or what its rain garden spills, leaves over a side lot
    line."""
    over = r.overflow
    exits = [r.exit] + ([over["exit"]] if r.ends == CAUGHT and over else [])
    return any(e and e not in _EXITS for e in exits)


def litres_words(r: Runoff) -> str:
    """"1,410 litres in a 25 mm rain", ``""`` with no roof drawn."""
    return (f"{round(r.roof_m2 * STORM_MM, -1):,.0f} litres in a "
            f"{STORM_MM:.0f} mm rain" if r.roof_m2 else "")


def short(r: Runoff) -> list:
    """What the Yard tab shows of one downspout before anybody asks (V5.13):
    where its water goes, unless nobody can say (said once for them all,
    :func:`unknown_line`), and what to do about it. :func:`words` is how that
    was worked out, behind the ⓘ."""
    out = [] if r.ends == UNKNOWN else [route(r)]
    if r.barrels:
        out.insert(0, "The rain barrel at its foot takes the first "
                   f"{BARREL_L:,.0f} litres." if r.barrels == 1 else
                   f"The {r.barrels} rain barrels at its foot take the first "
                   f"{r.barrels * BARREL_L:,.0f} litres.")
    if r.lead_stop:
        out.append(_lead_words(r))
    elif r.ends == AGAINST or r.along:
        out.append("Lead it further out: a longer extension, or a swale.")
    if _onto_neighbour(r):
        # What was led into a rain garden is no longer sent next door: what
        # the garden spills is, and the City's sentence alone did not say so.
        out.append(NEIGHBOUR if r.ends != CAUGHT else
                   "When it fills in a heavy rain, the overflow leaves onto "
                   f"the neighbour's yard to the {r.overflow['exit']}: lead "
                   "that toward the street or out the back.")
    elif r.ends == CAUGHT and r.overflow and r.overflow["ends"] == AGAINST:
        out.append("When it fills in a heavy rain, the overflow stands "
                   f"against {r.overflow['against']}: lead that away from "
                   "it, with a swale.")                         # F478
    if r.reach_m is not None:
        out.append(_reach_words(r))
    elif r.ends != CAUGHT and r.no_room:
        out.append(f"There is no room for a rain garden {SETBACK_M:.0f} m "
                   "from the house.")
    return out


def unknown_line(results: list) -> str:
    """Said once over them all when nobody can say where the water runs."""
    why = next((r.why_unknown for r in results if r.ends == UNKNOWN), None)
    if why is None:
        return ""
    said = UNKNOWN_WORDS.get(why, UNKNOWN_WORDS["coarse"])
    return f"{said.replace('its water', 'the water')} {WATCH}"


def _lead_words(r: Runoff) -> str:
    """How far out it can be led when something stands in the way."""
    if r.lead_m < 0.1:
        return f"There is no room to lead it out: {r.lead_stop} is in the way."
    return (f"There is room to lead it only {_m(r.lead_m)} out, before "
            f"{r.lead_stop}.")


def _reach_words(r: Runoff) -> str:
    return (f"An extension of about {_m(r.reach_m)} would lead it into the "
            "rain garden there.")


def words(r: Runoff) -> list:
    """The Yard tab's sentences for one downspout's water."""
    lines = []
    if r.roof_m2:
        litres = r.roof_m2 * STORM_MM
        lines.append(f"It drains about {r.roof_m2:.0f} m² of roof: a "
                     f"{STORM_MM:.0f} mm rain sends about "
                     f"{round(litres, -1):,.0f} litres down it.")
    if r.barrels:
        held = r.barrels * BARREL_L
        mm = barrel_mm(r.roof_m2, r.barrels)
        lines.append(
            (f"The rain barrel at its foot holds {held:,.0f} litres"
             if r.barrels == 1 else
             f"The {r.barrels} rain barrels at its foot hold {held:,.0f} "
             "litres")
            + (f", full after about {_mm(mm)} mm of rain on this roof; the "
               "rest overflows." if mm is not None else "."))
    # How far out it is led (V3.87).
    if r.lead_stop:
        lines.append(_lead_words(r))
    elif r.spout is not None and abs(r.asked_m - DISCHARGE_M) > 0.05 \
            and r.lead_m > 0:
        lines.append(f"An extension leads it {_m(r.lead_m)} out.")
    if r.ends in (FLAT, UNKNOWN):
        lines.append(f"{route(r)} {WATCH}")
    else:
        lines.append(route(r))
        for swale, metres in r.carried:
            lines.append(f"The {swale} carries it about {_m(metres)} to its "
                         "lower end.")
        for thing, metres in r.along[:1]:
            lines.append(f"It runs along {thing} for about "
                         f"{_m(math.floor(metres + 0.5))} of that, within a "
                         "metre of it.")
        if r.ends == AGAINST:
            lines.append("On the map's heights the ground there falls "
                         "toward it. " + ADVICE)
        elif r.along:
            lines.append(ADVICE)
        if r.crosses:
            lines.append(f"On the way it runs over {_and(r.crosses)}, where "
                         "it can freeze in a thaw.")
        over = r.overflow
        if r.ends == CAUGHT and over and len(over.get("path") or []) > 1:
            lines.append(_run_line(
                over["path"], over["length_m"],
                "When it fills in a heavy rain, the overflow", over["ends"],
                over["caught_by"], over["against"], over["exit"]))
        elif r.spill_unknown:
            lines.append("Which way it spills when it fills in a heavy rain "
                         "is not known: watch it in the next one.")
        if _onto_neighbour(r):
            lines.append(NEIGHBOUR)
    if r.ends == CAUGHT:
        return lines
    if r.reach_m is not None:
        return lines + [_reach_words(r)]
    lo = round(max(MIN_GARDEN_M2, SIZE_SHARE[0] * (r.roof_m2 or 0)))
    hi = round(max(MIN_GARDEN_M2, SIZE_SHARE[1] * (r.roof_m2 or 0)))
    span = ("" if not r.roof_m2 else f"{lo:.0f} m²" if lo == hi
            else f"{lo:.0f} to {hi:.0f} m²")
    if r.small:
        size = (f"about {r.area_m2:.0f} m² (the guides ask {span} for this "
                "roof, so it will overflow in a heavy rain)")
    elif r.roof_m2:
        size = f"about {r.area_m2:.0f} m² (5 to 10% of the roof, {span})"
    else:
        size = f"about {r.area_m2:.0f} m²"
    if r.no_room:
        size = (f"even {MIN_GARDEN_M2:.0f} m²" if not r.roof_m2 else
                f"{span} (5 to 10% of the roof)" if lo <= MIN_GARDEN_M2 else
                f"{span} (5 to 10% of the roof), or even {MIN_GARDEN_M2:.0f} m²")
    if r.spot is not None and r.straight_out:
        lines.append(f"A rain garden of {size} straight out from the "
                     f"downspout, at least {SETBACK_M:.0f} m from the house "
                     "and inside the lot line, could take it with an "
                     "extension leading the water there: the dashed circle "
                     "on the map. Adding it sets the extension.")
    elif r.spot is not None:
        lines.append(f"A rain garden of {size} where its water runs would "
                     f"catch it, at least {SETBACK_M:.0f} m from the house "
                     "and inside the lot line: the dashed circle on the map.")
    else:
        lines.append(f"There is no room for a rain garden of {size} at least "
                     f"{SETBACK_M:.0f} m from the house inside the lot line.")
    return lines


def _and(items: list) -> str:
    """"a", "a and b", "a, b and c"."""
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


#: What the Yard tab says under the offer, once: the guidance it rests on.
GUIDANCE = (f"Rain garden guides keep one at least {SETBACK_M:.0f} m from a "
            "house and size it at 5 to 10% of the roof that drains to it. "
            f"Send a downspout's water at least {DISCHARGE_M:.0f} m from the "
            "house, never onto a neighbour's yard. Have buried lines marked "
            "before you dig.")


def barrel_words(r: Runoff) -> str:
    """The Yard tab's offer of a rain barrel for one downspout, ``""`` when
    one is there already or there is no room for one."""
    if r.barrels or r.barrel_spot is None:
        return ""
    mm = barrel_mm(r.roof_m2)
    fills = (f": on this roof it fills in about the first {_mm(mm)} mm of a "
             "rain, so most of a storm still runs on" if mm is not None
             else "")
    return (f"A rain barrel at its foot would keep {BARREL_L:,.0f} litres "
            f"for watering in a dry week{fills}. Keep its lid on, or "
            "mosquitoes breed in it.")
