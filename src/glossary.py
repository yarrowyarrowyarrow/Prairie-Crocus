"""
src/glossary.py — what the Site Info numbers actually mean (F122, V2.55).

Design principle P5 (perception is constructed, not received) — see
docs/DESIGN_PHILOSOPHY.md.

    Author's report: *"Site Info is overwhelming to most beginner users and even
    long time landscape designers."*

Twenty metrics were on that panel and **fifteen of them explained themselves
nowhere** — no tooltip, no caption note, nothing. Meanwhile
:func:`src.climate.zone_description` had been returning exactly the right
sentence about a hardiness zone since V1.x and was **called by nothing**, and
the best plain-English account of GDD₅ in the repository was a developer comment
in ``climate.py`` that no user could ever reach. The information existed; it was
just pointed at the wrong audience.

**Qt-free on purpose.** The companion (F85) is meant to read these out, the
same way the docent reads its beats. A glossary locked inside a widget can be
shown in exactly one place; this one can be shown anywhere, printed, or spoken.

**Two rules the entries follow**, both learned from the five tooltips that
already existed and were good:

* Say what it *is*, then what it *decides*, in about twenty words (V5.28, F566:
  the sixteen were 805 words, some over a hundred, in a box beside the mouse).
* **Say when a number is weaker than it looks** (P9). A regional soil figure is
  a provincial average and the entry says so, because a number that is presented
  identically to a measurement will be read as one.

**Scope, deliberately (P12).** This glossary is about *site physics* — cold,
warmth, water, wind, ground. It carries no plant-use content of any kind and
must not grow any. The ethnobotanical-vocabulary scans that guard the public
surfaces live in the plant-directory and site-facet tests; a glossary that ever
gains plant-use terms has to be added to them first.
"""

from __future__ import annotations

from typing import NamedTuple, Optional


class Entry(NamedTuple):
    """One metric: its key, the term as a reader would say it, the explanation."""
    key: str
    term: str
    text: str


# Metric keys. Named constants rather than bare strings so a typo at a call
# site is an AttributeError here rather than a silently missing tooltip there —
# which is the exact failure this module exists to end.
ZONE = "zone"
HARDINESS_SOURCE = "hardiness_source"
GDD = "gdd"
FROST_WINDOW = "frost_window"
ECOREGION = "ecoregion"
ELEVATION = "elevation"
ASPECT = "aspect"
PREVAILING_WIND = "prevailing_wind"
RAIN = "rain"
SNOW_COVER = "snow_cover"
THAW_STRESS = "thaw_stress"
SOIL_PH = "soil_ph"
SOIL_TEXTURE = "soil_texture"
SOIL_MIX = "soil_mix"
SOIL_DEPTH = "soil_depth"
SOIL_SOURCE = "soil_source"


_ENTRIES = (
    Entry(
        ZONE, "Hardiness zone",
        "How cold this site gets in winter, on Canada's 0 to 9 scale. A "
        "plant rated for zone 4 will usually die in zone 3."),
    Entry(
        HARDINESS_SOURCE, "Where the zone came from",
        "Which map or weather record the zone was read from. The nearer it "
        "was taken to your yard, the better."),
    Entry(
        GDD, "Growing-degree days",
        "How much warmth a summer adds up to, in degrees above 5 °C. Two "
        "places in the same zone can have very different summers."),
    Entry(
        FROST_WINDOW, "Frost window",
        "The average last and first frost of the past few years. Plant by "
        "the dates at the top of the page: they cover thirty."),
    Entry(
        ECOREGION, "Ecoregion",
        "The natural region your yard is in. The plant list starts with "
        "what grows wild there. You can change that."),
    Entry(
        ELEVATION, "Elevation",
        "Height above sea level at your pin. Air cools by about 0.6 °C for "
        "every 100 m you go up."),
    Entry(
        ASPECT, "Aspect",
        "Which way the ground faces. South slopes are warmer and drier and "
        "thaw first. North slopes stay cool and keep their snow."),
    Entry(
        PREVAILING_WIND, "Prevailing wind",
        "Where the wind mostly comes from. The strongest winds may come "
        "from another side."),
    Entry(
        RAIN, "Rain and snow",
        "The water an average month brings. 1 mm is a litre on every square "
        "metre. Snow is counted as the water it melts to."),
    Entry(
        SNOW_COVER, "Snow cover",
        "How reliably snow lies here. Under about 30 cm of it the ground "
        "stays near 0 °C, so tender plants can live through winter."),
    Entry(
        THAW_STRESS, "Thaw stress",
        "How often winter thaws and freezes again. That is harder on roots "
        "than steady cold."),
    Entry(
        SOIL_PH, "Soil pH",
        "How acid or alkaline the soil is. It decides which nutrients a "
        "plant can take up. Prairie soils are often alkaline."),
    Entry(
        SOIL_TEXTURE, "Texture class",
        "How much of the soil is sand, silt and clay. It decides how fast "
        "water drains and how well the soil holds nutrients."),
    Entry(
        SOIL_MIX, "Sand / silt / clay",
        "The percentages behind the texture. Two soils can both be called "
        "loam and still drain quite differently."),
    Entry(
        SOIL_DEPTH, "Reported depth",
        "How deep these figures go. They are for the top of the soil, and "
        "roots below may find something else."),
    Entry(
        SOIL_SOURCE, "Where the soil came from",
        "Where the soil figure came from. A regional figure is an average "
        "for a large area, so treat it as a guess until you test your soil."),
)

#: Every metric, keyed. The panel looks entries up by key.
GLOSSARY: dict[str, Entry] = {e.key: e for e in _ENTRIES}

#: The full key set — what ``tests/test_glossary.py`` checks the panel against,
#: so a Site Info row cannot be added without an explanation.
METRIC_KEYS = frozenset(GLOSSARY)


def term(key: str) -> str:
    """The metric's name as a reader would say it, or ``""`` if unknown."""
    entry = GLOSSARY.get(key)
    return entry.term if entry else ""


#: Characters per line in a tooltip. A tooltip is read in one glance, and a
#: 180-character single line makes the eye travel the whole screen and lose the
#: line it was on — the V2.58 report. Roughly 58 characters is a comfortable
#: measure, and it keeps the box narrow enough to sit beside what it describes.
WRAP_COLS = 58


def tooltip_html(key: str, *, zone: Optional[int] = None,
                 more: str = "") -> str:
    """The explanation as a narrow, titled, readable tooltip.

    Rich text on purpose, for two reasons that are both bugs otherwise:

    * **Width.** Plain text with no newlines renders as one enormous line.
      Wrapping is done here rather than left to Qt because Qt's own tooltip
      wrapping only kicks in past a width that is already too wide to scan.
    * **Colour.** The value labels on the Site panel set ``color:`` in their
      stylesheet, and that cascades into the tooltip — which is why hovering a
      *value* produced pale green text on a pale background while hovering the
      *caption* was perfectly legible. Stating the colours explicitly here stops
      the cascade reaching the text.

    ``more`` is a last paragraph for what a fetch knows, such as the whole name
    of a source the page says shortly.
    """
    import html
    import textwrap

    entry = GLOSSARY.get(key)
    if entry is None:
        return ""
    body = "\n\n".join(filter(None, (explain(key, zone=zone), more)))
    paras = [p.strip() for p in body.split("\n\n") if p.strip()]
    wrapped = "<br><br>".join(
        "<br>".join(textwrap.wrap(html.escape(p), WRAP_COLS)) for p in paras)
    return (
        f"<div style='color:#10200f;'>"
        f"<b style='color:#10200f;'>{entry.term}</b><br>{wrapped}</div>")


def explain(key: str, *, zone: Optional[int] = None) -> str:
    """The explanation for ``key``, or ``""`` for an unknown key.

    ``zone`` is the one piece of *measured* context the glossary takes. The
    hardiness entry is the only one whose useful second half depends on the
    value on screen, and :func:`src.climate.zone_description` has been returning
    exactly that sentence — with the temperature band and the nearest familiar
    city — since long before anything called it.

    Returning ``""`` rather than raising is deliberate: a missing tooltip is a
    gap, and a traceback while building a panel is an outage. The test suite is
    where an unknown key is supposed to be caught, not the user's screen.
    """
    entry = GLOSSARY.get(key)
    if entry is None:
        return ""
    if key == ZONE and zone is not None:
        from src.climate import zone_description
        return f"{entry.text}\n\n{zone_description(zone)}"
    return entry.text
