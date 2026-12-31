"""
plain_sources.py — where a figure came from, said for a reader (V5.28, F566).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

The fetches keep a source as they found it (*"Regional approximation — Aspen
parkland (central Alberta) (SoilGrids v2.0 unavailable; bundled prairie soil
atlas)"*), and other code goes by those words, so they stay in the data. A page
shows :func:`words`; the whole source is its pop-up. Qt-free.
"""

from __future__ import annotations

import re

_REGIONAL = "Regional approximation"

#: A compass point as it is said. The rose's own labels are letters.
POINTS = {
    "N": "north", "NNE": "north-northeast", "NE": "north-east",
    "ENE": "east-northeast", "E": "east", "ESE": "east-southeast",
    "SE": "south-east", "SSE": "south-southeast", "S": "south",
    "SSW": "south-southwest", "SW": "south-west", "WSW": "west-southwest",
    "W": "west", "WNW": "west-northwest", "NW": "north-west",
    "NNW": "north-northwest"}

#: Regions named by a common noun: "the foothills", not "the Foothills".
_COMMON = ("Boreal", "Mixed", "Moist", "Foothills")


def words(source: str) -> str:
    """"An average for the Aspen Parkland", or the source as it is when it is
    no regional average."""
    source = (source or "").strip()
    if not source.startswith(_REGIONAL):
        return source
    place = source[len(_REGIONAL):].strip(" —-")
    place = re.split(r"\s*[(/]", place, maxsplit=1)[0].strip()
    if not place or place == "prairie":
        return "An average for the prairies"
    if place.endswith("chernozem"):
        return f"An average for {place[0].lower()}{place[1:]} soil"
    if place.startswith(_COMMON):
        place = place[0].lower() + place[1:]
    return "An average for the " + place.replace("parkland", "Parkland")


def wind_words(rose: dict) -> str:
    """"Mostly from the west-northwest, about 14 km/h (regional)"."""
    annual = rose.get("annual") or {}
    label = annual.get("prevailing_label")
    if not label:
        return "From no one direction"
    mean = annual.get("mean_speed")
    return (f"Mostly from the {POINTS.get(label, label)}"
            + (f", about {mean:.0f} km/h" if mean is not None else "")
            + (" (regional)" if rose.get("approximate") else ""))
