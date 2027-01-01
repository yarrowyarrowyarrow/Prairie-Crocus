"""
planting_places.py — each bed on its own, drawn to plant from (F415, V5.11;
docs/plans/V5.11-a-plan-to-read-outdoors.md).

Design principle P11 — see docs/DESIGN_PHILOSOPHY.md.

``planting_map`` numbers every kind and says where each plant stands. Drawn as
one picture of the whole lot, which is how the PDF drew it until V5.11, a bed is
a pile of overlapping numbers, and a bed drawn with no outline round the yard
had no edge at all to measure from. This cuts the same positions into the places
a person kneels in:

* **A plant belongs to the smallest drawn ground it stands in** (a ring of
  flowers inside a bed is a place of its own). What stands outside them all is
  *Elsewhere in the yard*, or the yard itself where nothing was drawn.
* **Pieces with one name that touch are one place**, drawn together.
* **A place is squared to the page** when it lies at an angle, so a tape laid
  along its edge follows the drawing's grid, and a long one lies along it.
  :attr:`Place.turn` is how far its north arrow turns with it.
* **It is measured from its own corner**: ``(0, 0)`` is the lower left of the
  square round it, in metres, and a part of a place cut in two goes on counting
  (:func:`cut`).
* **Every plant can be found by its number** (:func:`numbered`): at the plant
  where there is room, joined by a line to one of its own kind that has it, or
  beside it on a short line.

The numbers and the colours are ``planting_map``'s, so a number here, on the
shopping list and in the order file is one number.

Qt-free: metres and millimetres in, millimetres out; ``pdf_places`` draws it.
"""

from __future__ import annotations

import math
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass, field, replace
from typing import Callable, NamedTuple, Optional

from src import hollow
from src.geometry import in_ring, ring_box, ring_within, signed_area
from src.yard_kinds import LAID

#: Two drawn pieces of one name are one place when they are this near (m).
TOUCH_M = 1.5
#: A place lying nearer than this to square with north stays north-up (degrees).
SQUARE_DEG = 4.0
#: How much smaller the square round it must be before a place is turned.
WORTH_TURNING = 0.86
#: A bed more than this many times as tall as it is wide is laid on its side.
TALL = 1.9
#: The height of a reading-order row (m), as the keyed plan's (``plan_drawing``).
ROW_M = 12.0
#: What stands within this of a place is drawn round it (m).
ROUND_M = 4.0
ELSEWHERE, THE_YARD = "Elsewhere in the yard", "The yard"
#: A plant whose stem stands this near a bed's edge is planted from that bed:
#: two flowers a hand's width outside one had a drawing of the whole yard (m).
BESIDE_M = 0.6
#: The drawn kinds plants are not *in*: a tree on the lawn is in the yard.
_NOT_BEDS = ("lawn", "building") + LAID

# ── How large a number is on the paper (mm): 9-point type ───────────────────
#: One figure's width, and a number's height, with the air round it.
DIGIT_MM, NUMBER_MM = 1.78, 2.9
#: Plants of a kind this many spacings apart are one group, at least this far
#: (m), and never further on the paper than a line is worth following (mm).
REACH, LEAST_REACH_M, REACH_MM = 1.7, 0.45, 11.0
#: A line to a number beside its plant is no longer than this (mm).
LEADS_MM = (4.4, 5.6, 7.0, 8.6, 10.4)


@dataclass
class Spot:
    """One plant: where it stands (m from the place's corner, y up)."""
    number: int
    plant_id: int
    name: str
    x: float
    y: float
    r: float                 # half as wide as it grows
    colour: str
    spacing_m: float = 0.0   # how far apart its kind is planted
    inside: bool = True      # False: a neighbour, drawn faint over a cut

    @property
    def reach(self) -> float:
        """How near another of its kind is one group with it (m)."""
        return max(LEAST_REACH_M, REACH * self.spacing_m)


class Entry(NamedTuple):
    """A line of a place's key."""
    number: int
    name: str
    colour: str
    here: int                # how many of it stand in this place
    spacing_m: float


class Round(NamedTuple):
    """Something drawn that a place lies beside: what it looks like, what it is
    called, its outline (or its line), and whether it lies on the place itself,
    as a path through a bed does."""
    look: str
    words: str
    points: tuple
    line: bool = False
    on_it: bool = False


@dataclass
class Place:
    name: str
    area_m2: float = 0.0
    rings: list = field(default_factory=list)     # its edges [(x, y)]
    around: list = field(default_factory=list)    # [Round]
    width_m: float = 0.0
    height_m: float = 0.0
    turn: float = 0.0        # degrees the drawing is turned, clockwise
    spots: list = field(default_factory=list)
    at: list = field(default_factory=list)        # its edges on the lot, for a
                                                  # small plan of the whole yard
    left_m: float = 0.0      # what the grid's figures start from
    foot_m: float = 0.0
    part: int = 1
    parts: int = 1
    outline: bool = False    # drawn round the whole yard, not a bed
    pieces: list = field(default_factory=list)    # which of the design's
                                                  # features it is drawn by
    corner: tuple = (0.0, 0.0, 0.0)   # its own on the lot, and the angle turned
    lot: list = field(default_factory=list)       # the yard's outline, if any

    @property
    def here(self) -> list:
        return [s for s in self.spots if s.inside]

    @property
    def key(self) -> list:
        """The kinds in it, by number."""
        counts = Counter(s.number for s in self.here)
        first = {}
        for s in self.here:
            first.setdefault(s.number, s)
        return [Entry(n, first[n].name, first[n].colour, counts[n],
                      first[n].spacing_m) for n in sorted(counts)]

    @property
    def on_the_lot(self) -> list:
        """Where it is on the lot: a part's own square, else its edges."""
        if self.parts < 2:
            return self.at
        x0, y0, angle = self.corner
        x0, y0 = x0 + self.left_m, y0 + self.foot_m
        x1, y1 = x0 + self.width_m, y0 + self.height_m
        return [_turned([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)],
                        -angle)]


# ── What is drawn on the lot ────────────────────────────────────────────────

class _Drawn(NamedTuple):
    look: str
    words: str
    named: str
    ring: tuple
    bed: bool
    area: float
    line: bool = False
    n: int = -1              # which of the design's features


def _drawn(project: dict, at: Callable, each: float = hollow.EACH_M) -> list:
    """Every drawn thing in the lot's metres (``height_map._look``'s looks),
    and the ticks of what is dug, ``each`` metres apart (``src/hollow.py``)."""
    from src import yard_kinds
    from src.height_map import _ABOVE, _look
    from src.project import kind_words
    out, hollows = [], []
    for n, f in enumerate((project or {}).get("features") or []):
        props = f.get("properties") or {}
        geom = f.get("geometry") or {}
        if (props.get("plant_id") or props.get("element_type")
                in ("property_boundary", "existing_tree")):
            continue
        kind = yard_kinds.kind_of(f)
        named = str(props.get("label") or props.get("name") or "").strip()
        words = named or (kind.words if kind is not None else "")
        if geom.get("type") == "LineString":
            pts = tuple(at(c[1], c[0]) for c in geom.get("coordinates") or []
                        if len(c) >= 2)
            if yard_kinds.is_dug(f):
                ring, marks = hollow.drawn(f, pts, each)
                if ring:
                    out.append(_Drawn("channel", words, named, tuple(ring), False,
                                      abs(signed_area(ring)), n=n))
                    hollows.append((ring, marks))
                continue
            look = ("hedge" if yard_kinds.hedge_kind(f) else "built"
                    if yard_kinds.line_height(f) else "line")
            if len(pts) >= 2:
                out.append(_Drawn(look, words, named, pts, False, 0.0, True))
            continue
        look = _look(f)
        if look == "building" and not named:
            words = kind_words(f)                # "House", "Garage" (V5.13)
        ring = yard_kinds.footprint_ring(f) if look else None
        if not ring or len(ring) < 4:
            continue
        xy = tuple(at(c[1], c[0]) for c in ring)
        out.append(_Drawn(look, words or ("House" if look == "building"
                                          else ""), named, xy, is_bed(f),
                          abs(signed_area(xy)), n=n))
        if look == "dug":
            hollows.append(hollow.drawn(f, xy, each))
    ground = [d.ring for d in out if not d.line and d.look not in _ABOVE]
    return out + [_Drawn("tick", "", "", t, False, 0.0, True)
                  for ring, marks in hollows
                  for t in hollow.in_sight(marks, ring, ground)]


def _as_laid(drawn: list) -> list:
    """``drawn`` in the order it is painted: the ground largest first, as the
    map lays it (``height_map.largest_first``), and what is only a line."""
    from src.height_map import largest_first
    laid = largest_first([(d.look, d.ring, d) for d in drawn if not d.line])
    return [d for _look, _ring, d in laid] + [d for d in drawn if d.line]


def is_bed(f: dict) -> bool:
    """Whether a drawn thing is somewhere plants are *in*: a bed or a pond, not
    a lawn, a path or a house."""
    from src import yard_kinds
    from src.height_map import _look
    kind = yard_kinds.kind_of(f)
    return (kind is not None and kind.verb == yard_kinds.AREA
            and kind.key not in _NOT_BEDS and _look(f) != "building")


def _outline(project: dict, at: Callable) -> list:
    from src.height_map import _boundary
    return [at(la, ln) for la, ln in _boundary(project or {})]


# ── Which place a plant is in ───────────────────────────────────────────────

def _gap(a: tuple, b: tuple) -> float:
    """How far apart two rings are (m), from the corners of each to the other's
    sides; 0 where one lies in the other."""
    if in_ring(*a[0], b) or in_ring(*b[0], a):
        return 0.0
    best = math.inf
    for p, ring in [(p, b) for p in a] + [(p, a) for p in b]:
        for q, r in zip(ring, ring[1:]):
            dx, dy = r[0] - q[0], r[1] - q[1]
            size = dx * dx + dy * dy
            t = (0.0 if size <= 0 else max(0.0, min(1.0, (
                (p[0] - q[0]) * dx + (p[1] - q[1]) * dy) / size)))
            best = min(best, math.hypot(p[0] - q[0] - t * dx,
                                        p[1] - q[1] - t * dy))
    return best


def _together(beds: list) -> list:
    """``beds`` (indices and rings) of one name in groups that touch."""
    left, out = list(beds), []
    while left:
        group, todo = [], [left.pop(0)]
        while todo:
            one = todo.pop()
            group.append(one)
            near = [b for b in left if _gap(one[1], b[1]) <= TOUCH_M]
            for b in near:
                left.remove(b)
            todo += near
        out.append(sorted(i for i, _ring in group))
    return out


def homes(stems: list, rings: list) -> list:
    """For each ``(x, y)`` in ``stems`` the ring it is planted in, by its place
    in ``rings``: the smallest that holds it, else the nearest whose edge is
    within :data:`BESIDE_M`, else ``None``. The one answer to *which bed is this
    plant in* on paper: the keyed plan counts by it too."""
    order = sorted(range(len(rings)), key=lambda i: abs(signed_area(rings[i])))
    boxes = [ring_box(ring) for ring in rings]

    def home(x: float, y: float) -> Optional[int]:
        near = []
        for i in order:
            a, b, c, d = boxes[i]
            if not (a - BESIDE_M <= x <= c + BESIDE_M
                    and b - BESIDE_M <= y <= d + BESIDE_M):
                continue
            if in_ring(x, y, rings[i]):
                return i
            near.append((_off(x, y, rings[i]), i))
        off, i = min(near, default=(math.inf, None))
        return i if off <= BESIDE_M else None
    return [home(x, y) for x, y in stems]


def _off(x: float, y: float, ring) -> float:
    """How far ``(x, y)`` is from the nearest edge of ``ring``."""
    best = math.inf
    for (ax, ay), (bx, by) in zip(ring, list(ring[1:]) + [ring[0]]):
        dx, dy = bx - ax, by - ay
        long = dx * dx + dy * dy
        t = 0.0 if not long else max(0.0, min(1.0, (
            (x - ax) * dx + (y - ay) * dy) / long))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def places(project: dict, pmap, placed_plants: list, *,
           get_plant: Optional[Callable] = None) -> list:
    """The places ``placed_plants`` stand in, in the order the keyed plan counts
    them (north-west first), what is outside every bed last. ``pmap`` is
    ``planting_map.build_planting_map``'s: its numbers, colours and spacings."""
    from src.projection import Projector
    from src.yard_overview import canopy_m
    if get_plant is None:
        from src.db.plants import get_plant                 # noqa: PLC0415
    plants = [p for p in placed_plants or []
              if p.get("lat") is not None and p.get("lng") is not None
              and p.get("plant_id") is not None]
    if not plants:
        return []
    proj = Projector.for_positions(
        [(float(p["lat"]), float(p["lng"])) for p in plants])

    def at(lat, lng):
        return proj.to_xy(float(lat), float(lng))

    drawn = _drawn(project, at)
    beds = [i for i, d in enumerate(drawn) if d.bed]
    where = homes([at(p["lat"], p["lng"]) for p in plants],
                  [drawn[i].ring for i in beds])
    entry = {e.plant_id: e for e in pmap.key}
    rows: dict = {}
    held: dict = {}
    for p, n in zip(plants, where):
        pid = int(p["plant_id"])
        if pid not in rows:
            rows[pid] = get_plant(pid) or {}
        e = entry.get(pid)
        x, y = at(p["lat"], p["lng"])
        spot = Spot(e.number if e else 0, pid,
                    (e.common_name if e else p.get("common_name")) or "?",
                    x, y, max(0.06, canopy_m(rows[pid]) / 2.0),
                    (e.color if e else "") or "#66bb6a",
                    e.spacing_m if e else 0.0)
        held.setdefault(None if n is None else beds[n], []).append(spot)

    out = _grounds(drawn, beds, held)
    lot = _outline(project, at)
    if None in held:
        out.append(_rest(held[None], lot, bool(out)))
    laid = _as_laid(drawn)
    for place in out:
        _square(place, laid, lot)
    return out


def names(project: dict, placed_plants: list) -> dict:
    """``{which of the design's features: name}``: what :func:`places` calls
    each bed something is planted in, and in its order, for the keyed plan to
    do the same."""
    from src.projection import Projector
    stems = [(float(p["lat"]), float(p["lng"])) for p in placed_plants or []
             if p.get("lat") is not None and p.get("lng") is not None]
    if not stems:
        return {}
    proj = Projector.for_positions(stems)
    drawn = _drawn(project, proj.to_xy)
    beds = [i for i, d in enumerate(drawn) if d.bed]
    where = homes([proj.to_xy(*s) for s in stems],
                  [drawn[i].ring for i in beds])
    held = {beds[n]: [] for n in where if n is not None}
    return {n: place.name for place in _grounds(drawn, beds, held)
            for n in place.pieces}


def _grounds(drawn: list, beds: list, held: dict) -> list:
    """The beds something is planted in, as places: the pieces of one name that
    touch together, in reading order and told apart by name."""
    out: list = []
    by_name: dict = {}
    for i in sorted(beds, key=lambda i: drawn[i].area):
        if i in held:
            by_name.setdefault(drawn[i].named or f"\0{i}", []).append(
                (i, drawn[i].ring))
    for group in by_name.values():
        for members in _together(group):
            out.append(_place(drawn, members, held))
    _call(out)
    return out


def _place(drawn: list, members: list, held: dict) -> Place:
    first = drawn[max(members, key=lambda i: drawn[i].area)]
    return Place(first.words, sum(drawn[i].area for i in members),
                 [list(drawn[i].ring) for i in members],
                 spots=[s for i in members for s in held[i]],
                 pieces=[drawn[i].n for i in members])


def _rest(spots: list, lot: list, beds: bool) -> Place:
    """The plants in no bed: on the whole yard when it has an outline."""
    return Place(ELSEWHERE if beds else THE_YARD,
                 0.0, [list(lot)] if lot else [], spots=spots, outline=True)


def _call(out: list) -> None:
    """Put the places in reading order, and tell apart those with one name:
    three beds nobody named are *Bed 1*, *Bed 2* and *Bed 3*."""
    def middle(place):
        pts = [p for ring in place.rings for p in ring]
        return (sum(p[0] for p in pts) / len(pts),
                sum(p[1] for p in pts) / len(pts))
    if not out:
        return
    top = max(middle(p)[1] for p in out)
    out.sort(key=lambda p: (math.floor((top - middle(p)[1]) / ROW_M),
                            middle(p)[0]))
    counts = Counter(p.name for p in out)
    nth: Counter = Counter()
    for p in out:
        if counts[p.name] > 1:
            nth[p.name] += 1
            p.name = f"{p.name} {nth[p.name]}"


def yard(project: dict, placed_plants: list, *,
         get_plant: Optional[Callable] = None) -> Optional[Place]:
    """The whole yard with north at the top, for a picture of it: its outline,
    what is drawn on it, the trees already standing (``canopy``) and every
    plant, in the heights page's own metres. ``None`` with nothing drawn."""
    from src.height_map import build_height_map
    from src.projection import Projector
    from src.yard_overview import canopy_m
    if get_plant is None:
        from src.db.plants import get_plant                 # noqa: PLC0415
    under = build_height_map(project or {}, get_plant=get_plant)
    if not (under.areas or under.lines or under.discs or under.boundary):
        return None
    lat0, lng0, x0, y0 = under.frame
    proj = Projector(lat0, lng0)

    def at(lat, lng) -> tuple:
        x, y = proj.to_xy(float(lat), float(lng))
        return x - x0, y - y0

    lot = [tuple(q) for q in under.boundary]
    place = Place(THE_YARD, rings=[lot] if lot else [], outline=True,
                  width_m=under.width_m, height_m=under.height_m)
    place.around = [Round(d.look, d.words, d.ring, d.line) for d in
                    _as_laid(_drawn(project, at, hollow.every(under.width_m)))]
    place.around += [Round("canopy", "", tuple(ring))
                     for look, ring in under.areas if look == "canopy"]
    rows: dict = {}
    for p in placed_plants or []:
        if p.get("lat") is None or p.get("plant_id") is None:
            continue
        pid = int(p["plant_id"])
        if pid not in rows:
            rows[pid] = get_plant(pid) or {}
        x, y = at(p["lat"], p["lng"])
        place.spots.append(Spot(0, pid, p.get("common_name") or "", x, y,
                                max(0.06, canopy_m(rows[pid]) / 2.0), ""))
    return place


# ── Squared to the page ─────────────────────────────────────────────────────

def _box(points: list) -> tuple:
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def _turned(points, angle: float) -> list:
    c, s = math.cos(angle), math.sin(angle)
    return [(x * c - y * s, x * s + y * c) for x, y in points]


def angle_of(points: list) -> float:
    """How far to turn ``points`` (radians, anticlockwise) for the square round
    them to be the smallest: 0 when north-up is as good, or near enough."""
    def size(angle):
        a, b, c, d = _box(_turned(points, angle))
        return max(c - a, 0.05) * max(d - b, 0.05)
    best, least = 0.0, size(0.0)
    if len(points) < 3 or least <= 0.01:
        return 0.0
    limit = least * WORTH_TURNING
    for p, q in zip(points, points[1:]):
        if math.dist(p, q) < 0.3:
            continue
        side = math.atan2(q[1] - p[1], q[0] - p[0])
        turn = -(side - math.radians(90) * round(side / math.radians(90)))
        got = size(turn)
        if got < least and got <= limit:
            best, least = turn, got
    return 0.0 if abs(math.degrees(best)) < SQUARE_DEG else best


def _square(place: Place, drawn: list, lot: list) -> None:
    """Turn a place square, lay a long one along the page, and measure it from
    its own corner."""
    edges = [p for ring in place.rings for p in ring]
    stems = [(s.x, s.y) for s in place.spots]
    angle = angle_of(edges or stems)
    x0, y0, x1, y1 = _box(_turned(edges + stems, angle))
    if not place.outline and y1 - y0 > TALL * (x1 - x0):
        angle += math.radians(90 if angle < 0 else -90)
    x0, y0, x1, y1 = _box(_turned(edges + stems, angle))
    if edges:                                 # measured from its own corner,
        own = _box(_turned(edges, angle))     # with a plant beside it or not
    else:                                     # no edge: room round the stems
        x0, y0, x1, y1 = x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5
        own = (x0, y0)

    def here(points) -> list:
        return [(x - x0, y - y0) for x, y in _turned(points, angle)]

    place.at, place.lot = place.rings, lot
    place.rings = [here(ring) for ring in place.rings]
    for s, (x, y) in zip(place.spots, here(stems)):
        s.x, s.y = x, y
    place.width_m, place.height_m = x1 - x0, y1 - y0
    place.turn, place.corner = -math.degrees(angle), (own[0], own[1], angle)
    place.left_m, place.foot_m = x0 - own[0], y0 - own[1]
    least = min((abs(signed_area(r)) for r in place.rings), default=0.0)
    for d in drawn:
        points = here(d.ring)
        a, b, c, e = _box(points)
        if (c > -ROUND_M and a < place.width_m + ROUND_M
                and e > -ROUND_M and b < place.height_m + ROUND_M):
            place.around.append(Round(
                d.look, d.words, tuple(points), d.line,
                not d.line and d.n not in place.pieces and d.area < least))
    if lot and not place.outline:
        place.around.append(Round("lot", "", tuple(here(lot + lot[:1])), True))


# ── Cut to the paper ────────────────────────────────────────────────────────

def nearest(place: Place) -> float:
    """How far a plant here is from the next one (m), at the middle of them
    all; 0 with fewer than two."""
    spots = sorted(((s.x, s.y) for s in place.here))
    if len(spots) < 2:
        return 0.0
    xs = [x for x, _y in spots]
    gaps = []
    for i, (x, y) in enumerate(spots):
        best = math.inf
        for step in (-1, 1):
            j = i + step
            while 0 <= j < len(spots) and abs(xs[j] - x) < best:
                best = min(best, math.dist((x, y), spots[j]))
                j += step
        gaps.append(best)
    gaps.sort()
    return max(0.02, gaps[bisect_left(range(len(gaps)), len(gaps) // 2)])


def _held(place: Place, box: tuple, spots: list) -> tuple:
    """The whole metres of a part (``box`` on the place, its ``spots`` measured
    from its corner) that hold anything: its plants, and as much of the bed as
    falls in it. A part of the example park was a page of empty squares with
    three plants in one corner."""
    x0, y0, x1, y1 = box
    wide, tall = x1 - x0, y1 - y0
    points = [(s.x, s.y) for s in spots if s.inside]
    points += [(x + side, y + up) for x, y in points
               for side in (-1, 1) for up in (-1, 1)]
    if not place.outline:
        for ring in place.rings:
            points += ring_within([(x - x0, y - y0) for x, y in ring],
                                  wide, tall)
    a, b, c, d = _box(points)
    # A metre of the place's own grid, wherever this part's corner fell on it.
    at_x, at_y = place.left_m + x0, place.foot_m + y0
    return (max(0.0, math.floor(a + at_x) - at_x),
            max(0.0, math.floor(b + at_y) - at_y),
            min(wide, math.ceil(c + at_x) - at_x),
            min(tall, math.ceil(d + at_y) - at_y))


def cut(place: Place, across: int, down: int) -> list:
    """``place`` in ``across`` by ``down`` parts, west to east from the top.
    Each is whole metres wide, keeps the plants just over its edge as neighbours,
    is left out when nothing is planted in it, and is trimmed to the metres that
    hold its plants and the bed (:func:`_held`)."""
    if across * down <= 1:
        return [place]

    def step(whole, n):
        size = whole / n
        return float(math.ceil(size)) if size > 3 else size

    wide, tall = step(place.width_m, across), step(place.height_m, down)
    out = []
    for row in range(down - 1, -1, -1):
        for col in range(across):
            x0, y0 = col * wide, row * tall
            x1 = min(place.width_m, x0 + wide)
            y1 = min(place.height_m, y0 + tall)
            if x1 - x0 < 0.05 or y1 - y0 < 0.05:
                continue
            last_x, last_y = col == across - 1, row == down - 1
            spots = []
            for s in place.spots:
                mine = ((x0 <= s.x < x1 or (last_x and s.x >= x1)
                         or (col == 0 and s.x < x0))
                        and (y0 <= s.y < y1 or (last_y and s.y >= y1)
                             or (row == 0 and s.y < y0)))
                near = (x0 - 1.2 <= s.x <= x1 + 1.2
                        and y0 - 1.2 <= s.y <= y1 + 1.2)
                if s.inside and (mine or near):
                    spots.append(replace(s, x=s.x - x0, y=s.y - y0,
                                         inside=mine))
            if not any(s.inside for s in spots):
                continue
            left, foot, right, top = _held(place, (x0, y0, x1, y1), spots)
            for s in spots:
                s.x, s.y = s.x - left, s.y - foot
            x0, y0, x1, y1 = x0 + left, y0 + foot, x0 + right, y0 + top

            def moved(points, x0=x0, y0=y0):
                return [(x - x0, y - y0) for x, y in points]
            out.append(replace(
                place, spots=spots, rings=[moved(r) for r in place.rings],
                around=[r._replace(points=tuple(moved(r.points)))
                        for r in place.around],
                width_m=x1 - x0, height_m=y1 - y0,
                left_m=place.left_m + x0, foot_m=place.foot_m + y0))
    for n, one in enumerate(out, 1):
        one.part, one.parts = n, len(out)
    return out


# ── Every plant by its number ───────────────────────────────────────────────

class Mark(NamedTuple):
    """A number on the paper: its middle (mm from the drawing's lower left),
    whose it is, and whether a line leads to it."""
    x: float
    y: float
    spot: int
    lead: bool


class Taken:
    """Boxes already on the paper, found by the square they are in."""

    CELL = 6.0

    def __init__(self):
        self._at: dict = {}

    def _cells(self, box):
        c = self.CELL
        for i in range(math.floor(box[0] / c), math.floor(box[2] / c) + 1):
            for j in range(math.floor(box[1] / c), math.floor(box[3] / c) + 1):
                yield i, j

    def free(self, box) -> bool:
        return not any(box[0] < o[2] and o[0] < box[2]
                       and box[1] < o[3] and o[1] < box[3]
                       for cell in self._cells(box)
                       for o in self._at.get(cell, ()))

    def take(self, box) -> None:
        for cell in self._cells(box):
            self._at.setdefault(cell, []).append(box)


def number_box(x: float, y: float, number: int) -> tuple:
    w = len(str(number)) * DIGIT_MM / 2 + 0.25
    return (x - w, y - NUMBER_MM / 2, x + w, y + NUMBER_MM / 2)


def groups(spots: list, k: float) -> list:
    """The indices of ``spots`` in groups: plants of one kind each within reach
    of the next, on the yard and at ``k`` mm to the metre on the paper."""
    by: dict = {}
    for i, s in enumerate(spots):
        by.setdefault(s.number, []).append(i)
    out = []
    for members in by.values():
        left = set(members)
        while left:
            todo, group = [left.pop()], []
            while todo:
                i = todo.pop()
                group.append(i)
                a = spots[i]
                near = [j for j in left if math.dist(
                    (a.x, a.y), (spots[j].x, spots[j].y))
                    <= min(a.reach, REACH_MM / k)]
                left.difference_update(near)
                todo += near
            out.append(sorted(group))
    return sorted(out)


def _crowds(where: dict) -> dict:
    """How many others stand within a number's width of each plant."""
    row = sorted(where, key=lambda i: where[i])
    xs = [where[i][0] for i in row]
    out = {}
    for i in row:
        x, y = where[i]
        out[i] = sum(abs(where[j][1] - y) < 4 for j in row[
            bisect_right(xs, x - 5):bisect_left(xs, x + 5)]) - 1
    return out


def _own(spots: list, k: float) -> tuple:
    """``(where, clusters, lost, taken, marks)``: the numbers that stand at their
    own plants at ``k`` mm to the metre, and the groups that have none."""
    mine = [i for i, s in enumerate(spots) if s.inside]
    where = {i: (spots[i].x * k, spots[i].y * k) for i in mine}
    clusters = [[mine[i] for i in g]
                for g in groups([spots[i] for i in mine], k)]
    taken = Taken()
    marks: dict = {}

    def put(i) -> bool:
        box = number_box(*where[i], spots[i].number)
        if not taken.free(box):
            return False
        taken.take(box)
        marks[i] = Mark(*where[i], i, False)
        return True

    crowds = _crowds(where)
    lost = [g for g in sorted(clusters, key=len)
            if not any(put(i) for i in sorted(g, key=lambda i: crowds[i]))]
    for i in sorted(mine, key=lambda i: crowds[i]):
        if i not in marks:
            put(i)
    return where, clusters, lost, taken, marks


def numbered(spots: list, k: float, frame: Optional[tuple] = None) -> tuple:
    """``([Mark], [(i, j)])``: the numbers, and the lines that join a plant with
    none to one of its own group that has one, at ``k`` mm to the metre.

    Every group has its number first, at the plant of it with the most room;
    then every plant that still has room for its own. A group with no room at
    any of its plants has its number beside one, on a short line, and inside the
    ``frame`` it is drawn in (mm): what is outside that is cut away."""
    where, clusters, lost, taken, marks = _own(spots, k)
    dots = Taken()
    for x, y in where.values():
        dots.take((x - 0.7, y - 0.7, x + 0.7, y + 0.7))
    for g in lost:
        mark = _beside(g, where, spots, taken, dots, frame)
        if mark is not None:
            taken.take(number_box(mark.x, mark.y, spots[mark.spot].number))
            marks[mark.spot] = mark
    ties = [t for g in clusters for t in _ties(g, marks, where)]
    return [marks[i] for i in sorted(marks)], ties


def clear(place: Place, k: float) -> float:
    """The share of a place's plants that have a number of their own at ``k`` mm
    to the metre: how easily the drawing is read. Asked of every size and every
    way of cutting a bed that is tried, so it finds no place for the others."""
    return len(_own(place.spots, k)[4]) / len(place.here) if place.here else 1.0


def _beside(group, where, spots, taken, dots, frame) -> Optional[Mark]:
    """A free place near one of ``group`` for its number: clear of the other
    numbers, and of the plants too where it can be."""
    for clear in (True, False):
        for far in LEADS_MM:
            for i in group:
                x, y = where[i]
                for n in range(16):
                    a = n / 16 * math.tau
                    mx, my = x + far * math.cos(a), y + far * math.sin(a)
                    box = number_box(mx, my, spots[i].number)
                    if frame and not (frame[0] <= box[0] and frame[1] <= box[1]
                                      and box[2] <= frame[2]
                                      and box[3] <= frame[3]):
                        continue
                    if taken.free(box) and (not clear or dots.free(box)):
                        return Mark(mx, my, i, True)
    return None


def _ties(group, marks, where) -> list:
    """The shortest lines that join each plant of ``group`` without a number to
    the ones that have one."""
    have = [i for i in group if i in marks]
    lack = [i for i in group if i not in marks]
    out = []
    while have and lack:
        _d, i, j = min((math.dist(where[a], where[b]), a, b)
                       for a in lack for b in have)
        out.append((i, j))
        lack.remove(i)
        have.append(i)
    return out
