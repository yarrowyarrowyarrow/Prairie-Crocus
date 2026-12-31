"""
address_book.py — the addresses a region pack carries (F453, V5.13).

The search box asked OpenStreetMap's address search and nothing else, and that
knows about half of Edmonton's houses by number: of forty house lots taken at
random it had 21, hardly one in the newer suburbs, and for the rest it
answered with other streets and never said that the house was missing. The
City publishes every address it has given out, so the pack carries them
(``data/regions/<key>/addresses.txt.gz``, written by
``scripts/build_address_list.py``; the manifest's ``address_search.addresses``
says whose they are). An address in it is found on this computer: at once,
with no connection, and **sent nowhere**.

* :func:`find` reads what a person typed: the house, or the nearest number on
  its street. ``[]`` for whatever it does not know whole (another town, a
  landmark, a street with no number), which the outside search is asked for,
  as before.
* :func:`marked` reads the outside search's answers the same way, and
  :func:`settle` says which of the two to offer.
* :func:`like` is the last resort: a street spelled nearly like the one typed.
* :func:`at` is the other way round: the address of the yard clicked on.

An answer is a dict: ``label``, ``lat``, ``lng``, ``house_number`` and
``match``, which says what may be done with it:

* ``house``: the house asked for, word for word. Alone, the pin goes there
  with no list to choose from.
* ``like``: a house that is not quite what was typed: offered, never assumed.
* ``near``: the place is a neighbour's or the street's, standing in for a
  house that nobody knows (P9). **No pin goes there**: the map does, and the
  person clicks their own yard, which keeps the ``address`` they typed.
* ``""``: a place the outside search found, as before.

Qt-free; no request leaves this module.
"""

from __future__ import annotations

import functools
import gzip
import json
import math
import os
import re
import unicodedata
from dataclasses import dataclass
from itertools import accumulate
from typing import Iterable, Optional

HOUSE, LIKE, NEAR = "house", "like", "near"

#: Coordinates are kept as whole hundred-thousandths of a degree: a metre.
_SCALE = 1e5
#: A click this far from every address is nobody's yard that the list knows.
AT_MOST_M = 60.0
#: A number this far from every other on its street is a slip or another
#: town's street (a block is a hundred numbers): the outside search is asked.
NEAR_NUMBERS = 100

#: What people type for a word of a street's name.
_SHORT = {
    "AV": "AVENUE", "AVE": "AVENUE", "BLVD": "BOULEVARD", "CENTER": "CENTRE",
    "CIR": "CIRCLE", "CL": "CLOSE", "CMN": "COMMON", "COMMONS": "COMMON",
    "CR": "CRESCENT", "CRES": "CRESCENT", "CRESENT": "CRESCENT",
    "CRS": "CRESCENT", "CRT": "COURT", "CT": "COURT", "CTR": "CENTRE",
    "CV": "COVE", "DR": "DRIVE", "E": "EAST", "GDNS": "GARDENS",
    "GR": "GREEN", "GRN": "GREEN", "GT": "GATE", "HWY": "HIGHWAY",
    "LANDNG": "LANDING", "LDG": "LANDING", "LK": "LINK", "LN": "LANE",
    "LNDG": "LANDING", "LP": "LOOP", "N": "NORTH", "PK": "PARK",
    "PL": "PLACE", "PT": "POINT", "RD": "ROAD", "S": "SOUTH", "SAINT": "ST",
    "SQ": "SQUARE", "ST": "STREET", "STR": "STREET", "TER": "TERRACE",
    "TERR": "TERRACE", "TR": "TRAIL", "TRL": "TRAIL", "VW": "VIEW",
    "W": "WEST", "WY": "WAY",
}
_QUARTERS = {"NW", "NE", "SW", "SE"}
_SIDES = {"EAST", "WEST", "NORTH", "SOUTH", "NORTHBOUND", "SOUTHBOUND"}
#: What may follow the street, beside its town.
_AFTER = {"ALBERTA", "SASKATCHEWAN", "AB", "ALTA", "SK", "SASK", "CANADA"}
_POSTAL = re.compile(r"^([A-Z]\d[A-Z])?(\d[A-Z]\d)?$")
_NUMBER = re.compile(r"^(\d{1,5})[A-Z]?$")
_ORDINAL = re.compile(r"^(\d+)(ST|ND|RD|TH)$")
#: ``53.5461, -113.4938``, which is no house 53 on a street called 5461.
_COORDINATES = re.compile(r"^\s*-?\d{1,3}\.\d+[,\s]+-?\d{1,3}(\.\d+)?\s*$")


# ── the file ─────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Street:
    """One line of the list, its numbers not yet read."""
    name: str           # as the City writes it: "81 AVENUE NW"
    first: tuple        # the words that must be typed: ("81",)
    rest: tuple         # the words that may be left out: ("AVENUE", "NW")
    line: str

    def houses(self) -> dict:
        """``{number: (lat, lng)}``."""
        numbers, lats, lngs = (accumulate(map(int, part.split()))
                               for part in self.line.split("\t")[1:4])
        return {n: (a / _SCALE, b / _SCALE)
                for n, a, b in zip(numbers, lats, lngs)}


@dataclass(frozen=True)
class Book:
    town: str
    province: str
    streets: tuple

    def label(self, number, street: str) -> str:
        return f"{number} {proper(street)}, {self.town}, {self.province}"


def packed(header: dict, streets: dict) -> str:
    """The file's text: ``header`` as one line of JSON, then a street a line,
    its name, numbers, latitudes and longitudes. Each figure is its
    difference from the one before, one side of the street after the other,
    which is what packs 350,000 addresses into three quarters of a megabyte."""
    out = [json.dumps(header, ensure_ascii=False)]
    for name in sorted(streets):
        houses = streets[name]
        order = sorted(houses, key=lambda n: (n % 2 == 0, n))
        columns = ([n for n in order],
                   [round(houses[n][0] * _SCALE) for n in order],
                   [round(houses[n][1] * _SCALE) for n in order])
        out.append("\t".join([name] + [
            " ".join(str(b - a) for a, b in zip([0] + col, col))
            for col in columns]))
    return "\n".join(out) + "\n"


def _street(line: str) -> Street:
    name = line.split("\t", 1)[0]
    words = _words(name)
    end = len(words)
    while end > 1 and (words[end - 1] in _QUARTERS or words[end - 1] in _SIDES):
        end -= 1
    first = max(1, end - 1)              # the street's kind may be left out
    return Street(name, tuple(words[:first]), tuple(words[first:]), line)


@functools.lru_cache(maxsize=4)
def _read(path: str) -> Optional[Book]:
    """The list at ``path``, or ``None``: a missing or damaged list is a
    search that asks outside, never an error on the screen."""
    try:
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            header = json.loads(fh.readline())
            lines = fh.read().splitlines()
        return Book(header["town"], header["province"],
                    tuple(_street(line) for line in lines if line))
    except (OSError, ValueError, KeyError, EOFError) as exc:
        from src.log import get_logger                       # noqa: PLC0415
        get_logger(__name__).warning("the address list could not be read: %s",
                                     exc)
        return None


def book_for(pack) -> Optional[Book]:
    """The pack's own list, or ``None`` when it carries none."""
    from src import region                                   # noqa: PLC0415
    block = (pack.address_search.get("addresses") or {}) if pack else {}
    if not block.get("file"):
        return None
    path = region.addresses_path(pack.key, block["file"])
    return _read(path) if os.path.exists(path) else None


def _books(near, words=()) -> list:
    """The lists to look in: the one for where the map is, or, on a map that
    is somewhere else, one whose town was typed."""
    from src import region                                   # noqa: PLC0415
    here = region.default() if near is None else region.at(*near)
    out = []
    for pack in region.regions().values():
        book = book_for(pack)
        if book is not None and (
                pack is here or set(_words(book.town)) <= set(words)):
            out.append(book)
    return out


# ── words ────────────────────────────────────────────────────────────────────

def _words(text) -> list:
    """``text`` as the list's words are compared: capitals, no accents or
    apostrophes, everything else that is no letter or digit a gap."""
    plain = "".join(c for c in unicodedata.normalize("NFKD", str(text or ""))
                    if not unicodedata.combining(c)).upper()
    plain = re.sub(r"['’`]", "", plain)
    out = []
    for word in re.sub(r"[^A-Z0-9]+", " ", plain).split():
        m = _ORDINAL.match(word)                 # "81st" is street 81
        out.append(m.group(1) if m else word)
    return out


def _joined(words: list) -> list:
    """``95 A STREET`` as ``95A STREET``."""
    out = []
    for word in words:
        if out and out[-1].isdigit() and len(word) == 1 and word in "ABCDEF":
            out[-1] += word
        else:
            out.append(word)
    return out


def _same(typed: str, word: str) -> bool:
    return typed == word or _SHORT.get(typed) == word


def proper(name: str) -> str:
    """A street's name as a sign has it: ``81A AVENUE NW`` is *81A Avenue NW*,
    ``MCCONACHIE WAY`` *McConachie Way*, ``O'BRIEN`` *O'Brien*."""
    def cap(m):
        word = m.group(0)
        low = word[0] + word[1:].lower()
        for start in ("Mc", "Mac"):
            if low.startswith(start) and len(low) > len(start) + 2:
                return start + low[len(start):].capitalize()
        return re.sub(r"^([A-Z])(['’])([a-z])",
                      lambda k: k.group(1) + k.group(2) + k.group(3).upper(),
                      low) if len(low) > 3 else low

    out = []
    for i, word in enumerate(str(name).split()):
        if word in _QUARTERS or word == "LRT" or any(
                c.isdigit() for c in word):
            out.append(word)
        elif i and word in ("ON", "THE", "OF", "AND"):
            out.append(word.lower())
        else:
            out.append(re.sub(r"[^\W\d_]+(?:['’][^\W\d_]+)?", cap, word))
    return " ".join(out)


# ── what was typed ───────────────────────────────────────────────────────────

def _readings(text) -> Iterable[tuple]:
    """``(number, the words after it)``, each way what was typed can be read:
    a unit before the house's number (``12, 10423 81 Avenue``) is tried as the
    number first, and no street begins with the words after it."""
    if _COORDINATES.match(str(text or "")):
        return
    words = _words(text)
    joined = _joined(words)
    for version in ([words] if joined == words else [words, joined]):
        for i, word in enumerate(version[:-1]):
            m = _NUMBER.match(word)
            if m:
                yield int(m.group(1)), version[i + 1:]


#: What a street in another quarter than the one typed costs.
_ELSEWHERE = 3


def _fits(asked: list, street: Street, town: set) -> Optional[int]:
    """How much of the street's name was left out of ``asked`` (0: none that
    matters), or ``None`` when it is another street, or in another town."""
    first = street.first
    if len(asked) < len(first) or not all(map(_same, asked, first)):
        return None
    cost, at = 0, 0
    for word in asked[len(first):]:
        hit = next((k for k in range(at, len(street.rest))
                    if _same(word, street.rest[k])), None)
        if hit is not None:
            cost += sum(w not in _QUARTERS for w in street.rest[at:hit])
            at = hit + 1
        elif word in _QUARTERS:
            cost += _ELSEWHERE                   # the other half of the city
        elif not (word in town or word in _AFTER or _POSTAL.match(word)):
            return None
    return cost + sum(w not in _QUARTERS for w in street.rest[at:])


def _hit(book: Book, street: Street, number: int, place: tuple, match: str
         ) -> dict:
    label = book.label(number, street.name)
    return {"label": label, "lat": place[0], "lng": place[1],
            "house_number": str(number), "match": match,
            "address": label if match == NEAR else ""}


def _beside(book: Book, street: Street, number: int) -> list:
    """The street's nearest number, standing in for one that it has not."""
    houses = street.houses()
    nearest = min(houses, key=lambda n: (abs(n - number), (n - number) % 2))
    if abs(nearest - number) > NEAR_NUMBERS:
        return []
    return [_hit(book, street, number, houses[nearest], NEAR)]


def find(text, near=None, limit: int = 6) -> list:
    """What the pack's list has for ``text``: the house asked for, or those it
    can mean (``82`` with neither *Avenue* nor *Street*), or the nearest number
    on its street, or ``[]``."""
    out: list = []
    for book in _books(near, _words(text)):
        town = set(_words(book.town))
        for number, asked in _readings(text):
            fits = sorted(((cost, k, s) for k, s in enumerate(book.streets)
                           if (cost := _fits(asked, s, town)) is not None))
            if not fits:
                continue
            best = fits[0][0]
            houses = [(cost, s, s.houses().get(number)) for cost, _, s in fits]
            found = [_hit(book, s, number, place, LIKE if cost else HOUSE)
                     for cost, s, place in houses if place]
            if found and not houses[0][0] and houses[0][2]:
                return [h for h in found if h["match"] == HOUSE][:limit]
            if best < _ELSEWHERE:
                for cost, s, place in houses:
                    if cost == best and not place:
                        out += _beside(book, s, number)
            out = found + out
            if found:
                return out[:limit]
    return out[:limit]


def like(text, near=None, limit: int = 5) -> list:
    """The number typed, on a street spelled nearly like the one typed: ``629
    Canter Landing`` for Cantor Landing."""
    import difflib                                           # noqa: PLC0415
    for book in _books(near, _words(text)):
        town = set(_words(book.town)) | _AFTER | _QUARTERS
        names: dict = {}
        for street in book.streets:
            names.setdefault(" ".join(
                w for w in street.first + street.rest
                if w not in _QUARTERS), []).append(street)
        for number, asked in _readings(text):
            typed = " ".join(_SHORT.get(w, w) for w in asked
                             if w not in town and not _POSTAL.match(w))
            streets = [s for name in difflib.get_close_matches(
                typed, names, n=limit, cutoff=0.8) for s in names[name]]
            out = [_hit(book, s, number, place, LIKE) for s in streets
                   if (place := s.houses().get(number))]
            out = out or [h for s in streets for h in _beside(book, s, number)]
            if out:
                return out[:limit]
    return []


# ── the outside search's answers ─────────────────────────────────────────────

#: OpenStreetMap ranks a place by its size: a street is 26, a house 30, and
#: a town or a neighbourhood less than either.
_A_STREET, _A_HOUSE = 26, 28


def short(label) -> str:
    """The outside search's label without what nobody needs twice: ``10423, 81
    Avenue NW, Strathcona, Edmonton, Alberta, T6E 1X6, Canada`` is *10423 81
    Avenue NW, Strathcona, Edmonton, Alberta*. The list cut its end off."""
    parts = [p.strip() for p in str(label or "").split(",") if p.strip()]
    parts = [p for i, p in enumerate(parts) if not i or not (
        p == "Canada" or re.match(r"^[A-Z]\d[A-Z]( ?\d[A-Z]\d)?$", p))]
    if len(parts) > 1 and _NUMBER.match(parts[0].upper()):
        parts[:2] = [f"{parts[0]} {parts[1]}"]
    return ", ".join(parts)


def _numbers(text) -> set:
    return {str(n) for n, _rest in _readings(text)}


def _box(row: dict) -> tuple:
    """South, north, west and east of a row, as the search gives them (in
    words); of its point, if it gives none."""
    try:
        south, north, west, east = (float(v) for v in row.get("box") or ())
    except (TypeError, ValueError):
        south = north = float(row["lat"])
        west = east = float(row["lng"])
    return south, north, west, east


def _whole(pieces: list) -> dict:
    """One row for a street that the map holds in ``pieces``, however far
    apart they lie, since rows of the same words cannot be told apart: the
    piece nearest the middle, and the ``box`` that holds them all."""
    south, north, west, east = zip(*(_box(piece) for piece in pieces))
    box = min(south), max(north), min(west), max(east)
    lat, lng = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2
    return dict(min(pieces, key=lambda p: (float(p["lat"]) - lat) ** 2
                    + (float(p["lng"]) - lng) ** 2), box=box)


#: How near the map goes, in its own steps, to look for a yard: next door to
#: a number that is known, as near as to a pin; to all of a street, or of a
#: town, but no further off than there is something to see and to click.
_NEXT_DOOR, _TO_A_STREET, _TO_A_TOWN = 19, (16, 18), (12, 16)
#: The map's own scale (the whole world is 256 pixels round at 0, and twice as
#: many at each step), and what of it is in sight in a small window.
_WORLD_PX, _SEEN_PX = 256, 600


def view_of(hit: dict) -> tuple:
    """``(lat, lng, zoom)``: what the map shows of a row that is somewhere to
    go and look. It stayed as near as it was, and somebody who had a yard open
    was shown four metres of road with no name to it."""
    lat, lng = float(hit["lat"]), float(hit["lng"])
    if hit.get("house_number"):
        return lat, lng, _NEXT_DOOR
    far, near = (_TO_A_STREET if (hit.get("rank") or 0) >= _A_STREET
                 else _TO_A_TOWN)
    south, north, west, east = _box(hit)
    narrower = math.cos(math.radians(lat))
    across = max((north - south) / narrower, east - west, 1e-5)
    fits = math.log2(360 / across * _SEEN_PX / _WORLD_PX)
    return lat, lng, int(min(near, max(far, fits)))


def marked(text, hits: Iterable[dict]) -> list:
    """The outside search's ``hits``, each with its ``match``: a street or a
    town is somewhere to go and look (``near``), never where the yard is."""
    numbers = _numbers(text)
    rows: dict = {}
    for hit in hits or []:
        row = dict(hit, label=short(hit.get("label")), match="", address="")
        rank = hit.get("rank")
        if isinstance(rank, (int, float)) and rank < _A_HOUSE and not hit.get(
                "house_number"):
            row["match"] = NEAR
            if rank >= _A_STREET and len(numbers) == 1:
                row["label"] = f"{next(iter(numbers))} {row['label']}"
                row["address"] = row["label"]
        where = () if row["match"] else (round(float(hit["lat"]), 2),
                                         round(float(hit["lng"]), 2))
        rows.setdefault((row["label"], where), []).append(row)
    return [_whole(same) if same[0]["match"] else same[0]
            for same in rows.values()]


def settle(text, own: list, outside: Optional[list], near=None
           ) -> Optional[list]:
    """What to offer, of the pack's ``own`` rows and the ``outside`` search's
    (``None``: it could not be asked): the house itself wherever it was found,
    else its street from the pack, else what the outside search has, else a
    street of nearly that name. ``None`` when nobody could be asked."""
    rows = marked(text, outside)
    numbers = _numbers(text)
    houses = [h for h in rows if h.get("house_number") in numbers]
    found = houses or own or rows or like(text, near)
    return found or (None if outside is None else [])


# ── a click ──────────────────────────────────────────────────────────────────

def at(lat, lng) -> str:
    """The address of the yard at a point: the nearest the list has, within
    :data:`AT_MOST_M`, or ``""``. A lot's address stands in its middle, so the
    nearest one is the lot's own."""
    from src import region                                   # noqa: PLC0415
    from src.projection import M_PER_DEG_LAT                 # noqa: PLC0415
    try:
        lat, lng = float(lat), float(lng)
    except (TypeError, ValueError):
        return ""
    book = book_for(region.at(lat, lng))
    if book is None:
        return ""
    east = math.cos(math.radians(lat))
    best, label = (AT_MOST_M / M_PER_DEG_LAT) ** 2, ""
    for street in book.streets:
        for number, (a, b) in street.houses().items():
            far = (a - lat) ** 2 + ((b - lng) * east) ** 2
            if far < best:
                best, label = far, book.label(number, street.name)
    return label
