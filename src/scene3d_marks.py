"""
scene3d_marks.py — what the 3D preview's fine sliders say under them (V3.99, F315).

Design principle P4 (time is the most undervalued design variable) — see
docs/DESIGN_PHILOSOPHY.md.

The Year, Time of year and Time of day sliders (Advanced tools) were three bare
grooves: nothing said where the fifth summer was, where summer was, or whether
the hour you dragged to was day or night until the picture went dark. Under
each one now runs a line of marks, and over the handle, while it is dragged,
the moment in words (``scene3d_slider_marks`` paints both; this is what they
say, Qt-free).

- *Year*: the named years of ``scene3d_stops.WHEN_STOPS``, as numbers.
- *Time of year*: the four seasons, at the months ``SEASON_STOPS`` names.
- *Time of day*: **when the sun is up in this yard in the month shown**, by
  the scene's own rule (``scene_contract._is_night``: the sun's altitude at
  local solar time), so the band moves with the month and ends where the
  picture goes dark. Its ends are said to the quarter hour: the sun model is
  an approximation, and a minute would claim more than it knows (P9).

**Which labels fit is decided here too** (``fit_labels``): a tick for every
mark, words only where they do not run into each other or off the strip, in
the order each list puts first. A narrow window keeps every tick and drops
words, never the other way round.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from src import scene3d_stops as stops

#: Each list's marks in the order their words are kept when room runs out.
#: Year: the opening moment, then "grown" at the right end (year 0 is the
#: design fully grown, the one place the track does not count up, so it is
#: the word most worth keeping; at the left since V4.11, F324), then the rest.
_YEAR_ORDER = (5, 0, 20, 10, 1, 3)
_SEASON_ORDER = (7, 1, 5, 9)

#: A mark's words on the strip: a number for a year (the slider is "Year:"),
#: and "grown" for year 0, the design fully grown.
_YEAR_SHORT = {0: "grown"}


def year_marks() -> list:
    """``[(year, text), ...]`` in the order their words are kept."""
    named = {int(v) for v, _w in stops.WHEN_STOPS}
    return [(y, _YEAR_SHORT.get(y, str(y))) for y in _YEAR_ORDER if y in named]


def season_marks() -> list:
    """``[(month, season), ...]`` in the order their words are kept."""
    words = dict(stops.SEASON_STOPS)
    return [(m, words[m]) for m in _SEASON_ORDER if m in words]


def _dark(lat: float, lng: float, month: int, minutes: float) -> bool:
    from src.scene_contract import _is_night
    when = datetime(2025, int(month), 21) + timedelta(minutes=minutes)
    return _is_night(lat, lng, when)


def _edge(lat, lng, month, lo, hi, dark_at_lo: bool) -> float:
    """The minute between ``lo`` and ``hi`` where night turns to day (or day
    to night), by halving: the scene's own rule, to within a minute."""
    while hi - lo > 1.0:
        mid = (lo + hi) / 2.0
        if _dark(lat, lng, month, mid) == dark_at_lo:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def daylight(lat, lng, month: int):
    """``(sunrise, sunset)`` in local solar hours on the 21st of ``month``,
    the day the scene draws; ``None`` with no place; ``(0, 24)`` when the sun
    never sets and ``(12, 12)`` when it never rises (the high Arctic)."""
    if lat is None or lng is None:
        return None
    lat, lng = float(lat), float(lng)
    if _dark(lat, lng, month, 720):
        return (12.0, 12.0)
    if not _dark(lat, lng, month, 0):
        return (0.0, 24.0)
    rise = _edge(lat, lng, month, 0.0, 720.0, True)
    sett = _edge(lat, lng, month, 720.0, 1440.0, False)
    return (rise / 60.0, sett / 60.0)


def clock(hours: float) -> str:
    """``4.27`` → ``"4:15"``: to the quarter hour (P9), as ``hour_words``
    writes an hour."""
    q = int(round(float(hours) * 4))
    h, m = divmod(q * 15, 60)
    return f"{h % 24}:{m:02d}"


def day_marks(lat, lng, month: int) -> list:
    """``[(hour, text), ...]``: sunrise and sunset said as clock times, and
    noon; nothing but noon where the sun does not rise and set that day."""
    span = daylight(lat, lng, month)
    if span is None or span[1] - span[0] in (0.0, 24.0):
        return [(12.0, "noon")]
    rise, sett = span
    return [(rise, clock(rise)), (sett, clock(sett)), (12.0, "noon")]


def readout(key: str, value: int, month: int = 7, daylight_span=None) -> str:
    """The words over the handle while it is dragged: the list's own words,
    and for an hour whether the sun is up."""
    value = int(value)
    if key == "year":
        return stops.when_words(value, month)
    if key == "month":
        name = stops.month_words(value)
        full = stops._MONTHS[value] if 1 <= value <= 12 else ""
        return full if name == full else f"{full} · {name}"
    words = stops.hour_words(value)
    text = f"{value}:00" if words == f"{value}:00" else f"{value}:00 · {words}"
    if daylight_span and words == f"{value}:00":
        rise, sett = daylight_span
        if value < rise:
            text += " · before sunrise"
        elif value >= sett:
            text += " · after sunset"
    return text


def describe(key: str, month: int = 7, daylight_span=None) -> str:
    """The marks in one sentence, for a screen reader (the slider's
    accessible description)."""
    if key == "year":
        return "Marked: " + ", ".join(w for _y, w in stops.WHEN_STOPS) + "."
    if key == "month":
        return "Marked: " + ", ".join(
            f"{w} ({stops._MONTHS[m]})" for m, w in stops.SEASON_STOPS) + "."
    if not daylight_span:
        return ""
    rise, sett = daylight_span
    if sett - rise >= 24.0:
        return "The sun does not set this month."
    if sett - rise <= 0.0:
        return "The sun does not rise this month."
    return (f"The sun is up from {clock(rise)} to {clock(sett)} "
            f"in {stops._MONTHS[int(month)]}.")


def fit_labels(xs: list, widths: list, span: float, gap: float = 6.0) -> list:
    """Where each mark's words go, or ``None`` where they do not fit.

    ``xs[i]`` is the mark's centre and ``widths[i]`` its words' width, in the
    order the words are kept. A label is centred on its mark, slid inside
    ``[0, span]`` at the ends, and dropped if it would come within ``gap`` of
    one already kept. Returns each label's left edge (or ``None``)."""
    kept: list = []
    out: list = []
    for x, w in zip(xs, widths):
        left = min(max(0.0, x - w / 2.0), max(0.0, span - w))
        if w > span or any(left < r + gap and left + w + gap > l
                           for l, r in kept):
            out.append(None)
            continue
        kept.append((left, left + w))
        out.append(left)
    return out
