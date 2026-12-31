"""
site_summary.py — Site Info in four plain lines (WD-2, V3.30;
docs/homeowner/09-words.md §3.2, decision W5).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

    Where: 10423 81 Avenue NW, Edmonton, in the Edmonton region.
    Cold:  Zone 3b. Frost-free about May 12 to September 20.
    Rain:  About 470 mm a year, most in June and July.
    Soil:  Loam, slightly alkaline (pH 7.4).
    Typical for the Edmonton region, not measured in your yard.

The last line says which figures are not this yard's own, once (V5.28, F566: it
stood in three of the four), and **no line is shown for a value the
app does not have** (P9): a blank is the app knowing it does not know. The
growing-degree days, the snow, the soil percentages and every source wait
under *Details*, which is the page as it was.

Qt-free: the panel hands over what its fetches returned.
"""

from __future__ import annotations

from typing import Optional

MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")

#: ``(key, label)`` in the order the page shows them.
LINES = (("where", "Where"), ("cold", "Cold"), ("rain", "Rain"),
         ("soil", "Soil"), ("typical", ""))


def _pack(lat, lng):
    from src import region_climate
    if lat is None or lng is None:
        return None
    return region_climate.pack_for({"latitude": lat, "longitude": lng})


def typical_line(which: list, shown: int, lat, lng) -> str:
    """What is the region's and not the yard's: ``which`` of the ``shown``
    figures, named only when some of them are the yard's own."""
    pack = _pack(lat, lng)
    if pack is None or not which:
        return ""
    if len(which) == shown:
        return f"Typical for the {pack.name}, not measured in your yard."
    said = " and ".join(filter(None, (", ".join(which[:-1]), which[-1])))
    verb = "is" if which == ["rain"] or which == ["soil"] else "are"
    return (f"{said[0].upper()}{said[1:]} {verb} typical for the {pack.name}, "
            "not measured in your yard.")


def where_line(label: str, lat, lng) -> str:
    """The pin's place and the region it is in, or ``""`` with no pin."""
    if lat is None or lng is None:
        return ""
    from src import region
    from src.site_fit import province_at
    parts = [p.strip() for p in (label or "").split(",") if p.strip()]
    place = ", ".join(parts[:2]) or "Your yard"
    pack = region.at(lat, lng)
    if pack is not None:
        return f"{place}, in the {pack.name}."
    prov = {"AB": "Alberta", "SK": "Saskatchewan"}.get(
        province_at(lat, lng), "")
    return f"{place}, in {prov}." if prov else f"{place}."


def _date(doy: int) -> str:
    import datetime as dt
    d = dt.date(2025, 1, 1) + dt.timedelta(days=int(doy) - 1)
    return f"{MONTHS[d.month - 1]} {d.day}"


def _own_frost(frost: Optional[tuple], lat, lng) -> bool:
    """Whether the dates shown are the yard's and not the region's."""
    from src import region
    return bool(frost and None not in frost and region.at(lat, lng) is None)


def cold_line(zone, frost: Optional[tuple], lat, lng) -> str:
    """The zone, then the frost-free window: the region's station normal, said
    as typical (:func:`typical_line`), which is also what the plan, the tasks, the lessons and the 3D
    go by (the owner's E7). Only a yard outside every region is given its own
    (``frost``, ``(last spring, first fall)`` as days of the year): that is
    three recent years averaged, and until V5.13 it took the station's place
    here as soon as it came, so one yard was "frost-free from about May 15" and,
    a minute later, from April 30."""
    out = []
    if zone not in (None, ""):
        out.append(f"Zone {zone}.")
    if _own_frost(frost, lat, lng):
        out.append(f"Frost-free about {_date(frost[0])} to "
                   f"{_date(frost[1])}.")
    else:
        from src import region_climate
        f = region_climate.frost_dates({"latitude": lat, "longitude": lng})
        if f:
            last = f"{MONTHS[f['last'][0] - 1]} {f['last'][1]}"
            first = f"{MONTHS[f['first'][0] - 1]} {f['first'][1]}"
            out.append(f"Frost-free about {last} to {first}.")
    return " ".join(out)


def _wettest(monthly) -> str:
    """"June and July": the two wettest months, in calendar order."""
    top = sorted(sorted(range(12), key=lambda i: -monthly[i])[:2])
    return " and ".join(MONTHS[i] for i in top)


def rain_line(rain: Optional[dict], lat, lng) -> str:
    """The year's rain and when most of it falls."""
    monthly = list((rain or {}).get("monthly_mm") or [])
    annual = (rain or {}).get("annual_mm")
    if not monthly or annual is None:
        from src import region_climate
        monthly, _label = region_climate.rainfall(
            {"latitude": lat, "longitude": lng})
        monthly = list(monthly)
        annual = sum(monthly) if monthly else None
    if annual is None or len(monthly) != 12:
        return ""
    return (f"About {int(round(annual / 10.0) * 10)} mm a year, most in "
            f"{_wettest(monthly)}.")


def _rain_is_typical(rain: Optional[dict]) -> bool:
    """A station's normal is typical for the region, not this yard's own; no
    fetch reads the pack's."""
    rain = rain or {}
    return (not rain.get("monthly_mm") or rain.get("annual_mm") is None
            or "normal" in (rain.get("source") or "").lower())


def ph_words(ph: float) -> str:
    if ph < 5.5:
        return "acidic"
    if ph < 6.5:
        return "slightly acidic"
    if ph <= 7.3:
        return "neutral"
    if ph <= 7.8:
        return "slightly alkaline"
    return "alkaline"


def soil_line(soil: Optional[dict], lat, lng) -> str:
    """The texture and pH; ``""`` with neither."""
    if not soil:
        return ""
    from src.site_prep import texture_class
    s = soil.get("summary") or {}
    texture = texture_class(s.get("texture_class"))
    ph = s.get("ph_top")
    parts = [texture] if texture else []
    if ph is not None:
        parts.append(f"{ph_words(float(ph))} (pH {float(ph):.1f})")
    if not parts:
        return ""
    text = ", ".join(parts)
    return text[0].upper() + text[1:] + (
        "." if soil.get("fallback") else ", as mapped near your yard.")


def lines(facts: dict) -> list:
    """``[(label, text)]``, only the lines the app has something for.

    ``facts``: ``label``, ``lat``, ``lng``, ``zone``, ``frost`` (the yard's
    own, ``(last, first)`` days of the year), ``rain`` and ``soil`` (the
    fetches' dicts)."""
    lat, lng = facts.get("lat"), facts.get("lng")
    if lat is None or lng is None:
        return []
    texts = {
        "where": where_line(facts.get("label", ""), lat, lng),
        "cold": cold_line(facts.get("zone"), facts.get("frost"), lat, lng),
        "rain": rain_line(facts.get("rain"), lat, lng),
        "soil": soil_line(facts.get("soil"), lat, lng),
    }
    figures = [w for w, there in (("frost dates", "Frost" in texts["cold"]),
                                  ("rain", texts["rain"]),
                                  ("soil", texts["soil"])) if there]
    own = {"frost dates": _own_frost(facts.get("frost"), lat, lng),
           "rain": not _rain_is_typical(facts.get("rain")),
           "soil": not (facts.get("soil") or {}).get("fallback")}
    texts["typical"] = typical_line([w for w in figures if not own[w]],
                                    len(figures), lat, lng)
    return [(label, texts[key]) for key, label in LINES if texts[key]]
