"""
scene3d_stops.py — the 3D preview's named moments and viewpoints (V3.44, F261).

Design principle P4 (time is the most undervalued design variable) and P5
(perception is constructed) — see docs/DESIGN_PHILOSOPHY.md.

The V3.43 review's finding 13: sixteen controls in three rows, three of them
sliders with no words on them, and a window that opened on a yard *fully grown*
at one in the afternoon in June, a picture no yard is ever in. A homeowner
brings three questions to it (how will it look in a few years, in which season,
from where) and each has a short list of answers worth looking at.

This is that list, as data, for the toolbar (``scene3d_toolbar``), the window
(``scene3d_window``), the picture's own line (``html/scene3d/27-views.js``,
held equal by a test) and the contact sheets (``scripts/render_yard.py``).
Qt-free.

**A stop is a name for a value, never a rounding of one.** With the fine
sliders (Advanced tools) on year 7 the list reads "Seventh summer", which is
where the picture is, and not "Fifth summer", which is the nearest name.
"""

from __future__ import annotations

from src.time_track import YEAR_TRACK

#: How far the growth timeline runs (``scene3d_toolbar.MAX_YEAR``).
_MAX_YEAR = 25

_ORDINALS = (
    "First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh",
    "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth", "Thirteenth",
    "Fourteenth", "Fifteenth", "Sixteenth", "Seventeenth", "Eighteenth",
    "Nineteenth", "Twentieth", "Twenty-first", "Twenty-second",
    "Twenty-third", "Twenty-fourth", "Twenty-fifth",
)

_MONTHS = ("", "January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December")

#: Year 0 is the design fully grown (``scene3d.summers_standing``, on purpose):
#: every plant at its grown size, none lost. Said in those words everywhere.
FULLY_GROWN = "Fully grown"

#: The months a yard is not in its summer: the line over the picture says
#: "Fifth year · January", not "Fifth summer · January".
_COLD_MONTHS = (11, 12, 1, 2, 3)

#: ``(year, words)``: the years worth stopping at. Fully grown comes last
#: because it is where the design is headed, and it is year 0 in the model.
WHEN_STOPS = ((1, "First summer"), (3, "Third summer"), (5, "Fifth summer"),
              (10, "Tenth summer"), (20, "Twentieth summer"),
              (0, FULLY_GROWN))

#: ``(month, words)``: one month that shows each season on the prairies.
SEASON_STOPS = ((5, "Spring"), (7, "Summer"), (9, "Fall"), (1, "Winter"))

#: ``(hour, words)``, local solar time, as the sun and its shadows are placed.
DAY_STOPS = ((9, "Morning"), (12, "Midday"), (15, "Afternoon"),
             (19, "Evening"), (23, "Night"))

#: ``(key, words, what it shows)``: where to look from. The key is what
#: ``window.permaShowView`` takes.
VIEWS = (
    ("street", "From the street",
     "Stand where a neighbour would, on the street side, and look in."),
    ("house", "From the house",
     "Stand at the house wall nearest the planting and look out at it."),
    ("above", "From above",
     "Look straight down on the whole yard, north at the top."),
)

#: Said on *From the house* when the scene has no house: no building stands
#: inside the yard's outline or, with nothing outlined, under the yard's pin.
NO_HOUSE = ("No house is recorded in this yard. Scan this area, on the Yard "
            "tab's Already here, finds buildings; the house is the one "
            "inside your yard outline, or under your yard's pin.")

#: What the window opens on (decision D5 of the V3.43 plan): the fifth summer,
#: July, mid-afternoon, from the street.
OPENING = {"year": 5, "month": 7, "hour": 15, "view": "street"}


def when_words(year: int, month: int = 7) -> str:
    """"Fully grown", "Fifth summer", or "Fifth year" in a cold month."""
    year = int(year or 0)
    if year <= 0:
        return FULLY_GROWN
    unit = "year" if int(month or 7) in _COLD_MONTHS else "summer"
    if year <= len(_ORDINALS):
        return f"{_ORDINALS[year - 1]} {unit}"
    return f"Year {year}"


def moment_words(year: int, month: int = 7) -> str:
    """What a picture of that moment is called: "Fifth summer, July" (F485)."""
    month = min(12, max(1, int(month or 7)))
    return f"{when_words(year, month)}, {_MONTHS[month]}"


def month_words(month: int) -> str:
    """The season's name at a stop, the month's name anywhere else."""
    month = int(month or 0)
    for value, words in SEASON_STOPS:
        if value == month:
            return words
    return _MONTHS[month] if 1 <= month <= 12 else ""


def hour_words(hour: int) -> str:
    """"Afternoon" at a stop, "17:00" anywhere else."""
    hour = int(hour or 0)
    for value, words in DAY_STOPS:
        if value == hour:
            return words
    return f"{hour}:00"


def entries(stops: tuple, value: int, off_stop) -> list:
    """What a list shows for ``value``: ``[(value, words), ...]``, the stops in
    order, plus ``value`` itself in its own words when it is not one of them
    (so the list never names a stop the picture is not at)."""
    rows = [(int(v), words) for v, words in stops]
    if int(value) not in [v for v, _w in rows]:
        rows.append((int(value), off_stop(int(value))))
    return rows


def when_entries(year: int) -> list:
    return entries(WHEN_STOPS, year, when_words)


def season_entries(month: int) -> list:
    return entries(SEASON_STOPS, month, month_words)


def day_entries(hour: int) -> list:
    return entries(DAY_STOPS, hour, hour_words)


def every_word(key: str) -> list:
    """Everything the ``"year"``, ``"month"`` or ``"hour"`` list can come to
    say, stops and the values between them, for sizing it."""
    if key == "year":
        return [when_words(y) for y in range(0, _MAX_YEAR + 1)]
    if key == "month":
        return [month_words(m) for m in range(1, 13)]
    return [hour_words(h) for h in range(0, 24)]


def ordinals() -> tuple:
    """The year words, for the test that holds the page's copy to them."""
    return _ORDINALS


#: The last year the Year slider has: the Flyover's seasons, shower and night.
GROWN = max(YEAR_TRACK)

#: The Flyover's shower (V4.16): after the seasons turn, a June afternoon's
#: rain over the grown yard and the roof's water down its downspouts, as the
#: Water page traces it (``scene3d_rain_flow``). The owner, after V4.15's
#: 🌧 button: *"I need less options not more"*: rain is a beat of the tour,
#: not a button, and only on a design with a downspout to show.
RAIN_BEAT = (GROWN, 6, 15, "A summer shower", "where the roof's water goes")
#: The shower's length and its fade, s: the viewer's own (``RAIN`` in
#: html/scene3d/28e-rain.js), held to these by tests/test_scene3d_stops.py.
RAIN_SECONDS = 15
RAIN_FADE_S = 2.4
#: How long the Flyover holds on it, ms: the shower, its fade and a moment
#: over (V4.23). Held for the 15 s alone, the next beat's scene stopped the
#: rain (a new scene ends it, 28e-rain.js) the moment it began to fade: cut.
RAIN_HOLD_MS = round((RAIN_SECONDS + RAIN_FADE_S) * 1000) + 300


#: What a list of moments offers under its stops (V5.43, F284): to go through
#: them one after another, in whatever view one has. ``(words, what it shows)``.
PLAYS = {
    "year": ("▶ Play the years",
             "Watch the yard grow, from its first summer to its twentieth"),
    "month": ("▶ Play the seasons",
              "Watch the yard go once round the year, month by month"),
}


def play_steps(key: str, year: int, month: int) -> list:
    """The ``(year, month)`` that a play of ``key`` goes through, from a
    picture of ``year`` and ``month``: the years the Year slider has, from the
    first summer on (*Fully grown* is a picture with no year, and comes after
    them all), or the months once round, to the one it began with."""
    if key == "year":
        return [(y, int(month)) for y in sorted(y for y in YEAR_TRACK if y)]
    return [(int(year), (int(month) - 1 + i) % 12 + 1) for i in range(13)]


def flyover_storyboard(rain: bool = False) -> list:
    """The Flyover's minute, three acts, as ``(year, month, hour, big, sub)``
    keyframes: the design grows at peak-summer midday, the seasons turn at
    maturity, and night falls (V2.13; here since V3.44, with the other named
    moments).

    **The years are the Year slider's own** (F482, V5.13): it shows those and no
    others since V4.11, and the tour had gone on saying "Year 9" and "Year 12"
    over the tenth summer, and 18, 22 and 25 over the twentieth.

    No frame is year 0 (V3.43). It opened on "Year 0: the lawn, today", and
    year 0 is the design fully grown, so the tour began on the finished yard
    and then shrank it. It starts in the first summer; and it does not end on
    year 0 either, which would stand every plant the timeline has lost back
    up.

    ``rain``: the design has a downspout, so the seasons are followed by
    :data:`RAIN_BEAT` (V4.16)."""
    frames = []
    # Act 1 — growth (the first summer to the last there is), July midday.
    for y in sorted(y for y in YEAR_TRACK if y):
        sub = ("the first summer" if y == 1 else
               "settling in" if y <= 2 else
               "filling in" if y <= 9 else
               "a young habitat" if y <= 18 else "grown, not designed")
        frames.append((y, 7, 13, f"Year {y}", sub))
    # Act 2 — the seasons turn, at maturity.
    # April, not March (V3.46): the scene draws the region's own seasons now,
    # and on 21 March the yard is under snow, which "spring green" was said over.
    season = {4: "the first green", 5: "first blooms", 7: "high summer",
              9: "autumn colour, seed & fruit", 11: "bare stems, standing seed"}
    for m in (4, 5, 7, 9, 11):
        frames.append((GROWN, m, 13, _MONTHS[m], season[m]))
    if rain:
        frames.append(RAIN_BEAT)
    # Act 3 — into the night (moths, bats, glowing blooms).
    frames.append((GROWN, 7, 18, "Evening", "the day shift clocks off"))
    frames.append((GROWN, 7, 21, "Dusk", "hawkmoths on the wing"))
    frames.append((GROWN, 7, 23, "Night", "moths, bats & moonlit blooms"))
    return frames
