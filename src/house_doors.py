"""
src/house_doors.py — where a house's garage door and its front door are, by rule
(V5.36, F580; ``docs/plans/V5.36-a-garage-a-porch-and-a-front-door.md``).

Design principle P9 (uncertainty is a feature: never false precision) — see
docs/DESIGN_PHILOSOPHY.md. Like the windows (``src/scene_house.py``, YD4) these
are drawn by rule and never from a record: nothing here says "this is your
door", and where the street is not known there is none. A door a person placed
always wins.

**What a low part of a house is** (``src/low_roofs.py`` sees only that it is
low): a *garage* where a car comes to it from the street; a *porch* where it is
no more than :data:`PORCH_M` deep and looks on the street; else a *room*.

**A garage door** (tried over satellite pictures of eight Edmonton blocks, where
the driveways can be seen), in this order:

0. where a driveway that the person drew ends against a wall (V5.37, F581): it
   is one of the few things here that somebody said. It is how a garage flush
   with the front of its house has a door, and a house that was drawn by hand;
1. none on a house with a garage of its own beside it or behind it;
2. in a low part, the side away from the house that looks out on a street: on
   any street, for the *nearest* was wrong on corner lots. Where a lane runs
   behind a house of less than :data:`WITH_GARAGE_M2`, only one :data:`DEEP_M`
   deep: there the rest were porches, and the cars behind;
3. else in the end of a wing (:data:`WING_M` wide, :data:`STANDS_OUT_M` or more
   before the wall beside it). Narrower or shallower was a bay or an entry;
4. a narrow wing that stands :data:`FROM_SIDE` out is driven into from its side,
   off the court beside it: all eight that did were, and none of the others;
5. a building that is a garage (drawn as one, or as small as one): its side
   toward the lane, else toward the street.

**A front door**: in the house's own wall on the street's side, never the
garage's: where a path the person drew comes to it, behind the porch, in an
entry that stands out of the front, beside the garage, else to one side of the
middle. Never behind a bed or a pond they drew: whoever plants the ground before
a wall knows that nobody comes in there.

Everything is in scene metres (+x east, +y north), and nothing here reads a
design: ``src/scene_parts.py`` does, and keeps what this works out. Qt-free,
DB-free and network-free.
"""

from __future__ import annotations

import math
from typing import NamedTuple, Optional

from src import scene_house, scene_roofs, yard_kinds
from src.geometry import in_ring, signed_area
from src.scene_house import Wall, beside_doors, stretches, walls

#: How far off a street is a house's own, metres, from its wall to the street's
#: middle; a lane a garage's; and how far behind a house its lane may run.
STREET_M, LANE_M, LANE_BEHIND_M = 30.0, 14.0, 36.0
#: Round the end of a road there is so much of it on either side, metres.
BULB_M = 6.0
#: A wall looks out straight and this far to either side, radians.
_LOOKS = (-0.35, 0.0, 0.35)
#: Two walls face one way within this (the cosine of 45 degrees and a little).
_SAME_WAY = 0.7
#: The least wall a garage door is in, metres; the wall two cars' door wants; and
#: two doors, where the garage is a part of its own, and in a wing, which may
#: have a room beside it.
GARAGE_M, DOUBLE_WALL_M, TRIPLE_M, TRIPLE_WING_M = 3.2, 5.6, 8.5, 10.5
#: A garage is read as a squared shape and its door hangs on the wall as drawn: how
#: far that may be from the squared one, and what in a tenth is a step in it, metres.
DRAWN_M, STEP_M = 1.3, 0.06
#: How wide each door is, metres, how far from the other, and how high.
SINGLE_W, DOUBLE_W, BESIDE_W, BETWEEN_M, GARAGE_H = 2.7, 4.9, 2.45, 0.4, 2.1
#: With a lane behind, a low part is a garage from this deep, metres, or at the
#: front of a house with so much ground as one with its garage built on, m².
DEEP_M, WITH_GARAGE_M2 = 3.0, 130.0
#: A wing with a garage in it: how wide (past the third it is taken last), how
#: far it stands out, and how much of the house there is beside it, metres.
WING_M, STANDS_OUT_M, BESIDE_M = (5.5, 13.5, 11.5), 3.0, 1.3
#: One that is driven into from its side: it stands out so far, its end is no
#: wider, and its doors are in so much of the side.
FROM_SIDE, SIDE_M = (9.0, 8.4), 8.0
#: A porch is no deeper than this, metres, and no narrower than that.
PORCH_M, PORCH_LEAST_M = 3.05, 1.2
#: A building is as small as a garage from so many m² on and from this height
#: (``scene_house`` says up to where). A house: its least ground and its most,
#: m², and its most height, metres.
SMALL_FROM_M2, SMALL_FROM_M = 18.0, 2.6
HOUSE_M2, HOUSE_HIGH_M = (45.0, 440.0), 13.0
#: And a building that stands in the outline beside the lot's own house is a
#: garage up to this size, m²: nobody has two front doors.
SECOND_M2 = 130.0
#: A house's garage stands this near its middle, where no outline says whose
#: it is, metres.
NEAR_M = 22.0
#: A front door: its width and height, the least wall it is in, how far it
#: stands from what is beside it, metres, and where along an open wall.
FRONT_W, FRONT_H, FRONT_WALL_M, FRONT_CLEAR_M = 0.95, 2.05, 1.6, 0.75
FRONT_ALONG, _BESIDE_GARAGE_M = 0.38, 1.05
#: How good a place for it is (:func:`_place`) where the house itself shows it.
SHOWN = 2
#: An entry that stands out of the front: its most width, and how far out.
ENTRY_M, ENTRY_OUT_M = 4.2, (0.6, 3.0)
#: A path comes to a wall where its edge is this near it, metres; and a bed lies
#: before one where it is so far out from it.
PATH_TO_WALL_M, BED_BEFORE_M = 1.5, (0.25, 0.8)

#: A driveway comes to a wall where it ends this near it, metres, and is a car's
#: width there; it runs out from it so much of that width at least, and past the
#: wall's ends no farther than that: one that lies along a wall does not end there.
DRIVE_TO_M, DRIVE_LEAST_M, DRIVE_OUT, DRIVE_PAST_M = 0.8, 2.2, 0.6, 1.0
#: Two cars come in beside each other from this width of a drive up: one car's is
#: 2.5 to 3.7 m here and two cars' 4.9 or more, and this is between them.
TWO_CARS_M = 4.3

_OPP = {"u0": "u1", "u1": "u0", "v0": "v1", "v1": "v0"}


class House(NamedTuple):
    """One building as the rule reads it. ``mains`` and ``lows`` are
    ``house_parts.apart``'s (a building with no low part is one main); ``top``
    is how high the walls of its main body stand; ``use`` what a person said it
    is (``yard_kinds.BUILDINGS``), or ""; ``second`` whether it is in the yard's
    outline and another is the lot's own house."""
    ring: tuple
    mains: tuple
    lows: tuple
    height: float
    top: float
    use: str
    own: Optional[bool]
    second: bool = False


class Ways(NamedTuple):
    """The streets and the lanes, each a run of ``(x, y)``; ``front``: the way
    the yard's own street side faces, where that is known."""
    streets: tuple = ()
    lanes: tuple = ()
    front: Optional[tuple] = None


class Door(NamedTuple):
    """A door: on the house's main body (``part`` is ``None``) or on its
    ``part``-th low one; ``x``, ``y`` its middle on the wall, ``n`` out.
    ``shown``: a path, a porch or an entry shows where a front door is, and it is
    not only where such houses mostly have one (``src/front_walk.py``)."""
    kind: str
    part: Optional[int]
    x: float
    y: float
    nx: float
    ny: float
    width: float
    height: float
    shown: bool = False


class Garage(NamedTuple):
    """The garage of a house, or that is a building: its ``doors``; the low
    ``part`` it is, or ``None``; the ``way`` its wing stands out, toward the
    street; and the ``walls`` of that wing, where no front door goes, unless it
    is ``flush``: then the wall goes on beside it."""
    doors: tuple = ()
    part: Optional[int] = None
    way: Optional[tuple] = None
    walls: tuple = ()
    flush: bool = False


# ── walls, and what they look out on ─────────────────────────────────────────

def _hits(px, py, dx, dy, lines, reach: float) -> Optional[float]:
    """How far a ray goes to the nearest of ``lines``, within ``reach``."""
    best = None
    for line in lines:
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            ex, ey = bx - ax, by - ay
            den = dx * ey - dy * ex
            if abs(den) < 1e-9:
                continue
            t = ((ax - px) * ey - (ay - py) * ex) / den
            k = ((ax - px) * dy - (ay - py) * dx) / den
            if 0.0 < t <= reach and 0.0 <= k <= 1.0 \
                    and (best is None or t < best):
                best = t
    return best


def looks_on(wall: Wall, lines, reach: float, rays=_LOOKS) -> Optional[float]:
    """How far off the nearest of ``lines`` is that a wall looks out on from
    its middle, or ``None`` where there is none within ``reach``. A road that
    ends before a house, in a bulb to turn round in, is looked out on too."""
    x, y = wall.at(wall.long / 2)
    got = [_hits(x, y, wall.nx * math.cos(a) - wall.ny * math.sin(a),
                 wall.nx * math.sin(a) + wall.ny * math.cos(a), lines, reach)
           for a in rays]
    if len(rays) > 1:
        for line in lines:
            for ex, ey in (line[0], line[-1]):
                t, off = wall.along(ex, ey)
                far = math.hypot(t - wall.long / 2, off)
                if 0 < off and far <= reach and abs(t - wall.long / 2) <= \
                        0.35 * off + BULB_M:
                    got.append(far)
    return min((t for t in got if t is not None), default=None)


def _faces(wall: Wall, way: Optional[tuple]) -> bool:
    return bool(way) and wall.nx * way[0] + wall.ny * way[1] >= _SAME_WAY


def _low_walls(low: dict) -> dict:
    """A low part's four sides in metres, by their names."""
    c, s = math.cos(low["turn"]), math.sin(low["turn"])
    u0, v0, u1, v1 = low["box"]
    p = [(u * c - v * s, u * s + v * c)
         for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    return dict(zip(("v0", "u1", "v1", "u0"), walls(p)))


def _away(low: dict) -> list:
    """The sides of a low part that look out across from the wall it shares
    with the house: ``[(wall, how deep the part is behind it), …]``."""
    sides = _low_walls(low)
    return [(sides[s], sides["u0" if s[0] == "v" else "v0"].long)
            for s in low["free"] if _OPP[s] not in low["free"]]


# ── what a building is ───────────────────────────────────────────────────────

def _area(ring) -> float:
    return abs(signed_area([tuple(p) for p in ring]))


def _middle(ring) -> tuple:
    return (sum(p[0] for p in ring) / len(ring),
            sum(p[1] for p in ring) / len(ring))


def is_garage(house: House) -> bool:
    """Whether a building is a garage by itself: said to be one, or said to be
    nothing and as small as one (``scene_house``'s outbuilding)."""
    if house.use:
        return house.use == yard_kinds.GARAGE
    most = SECOND_M2 if house.second else scene_house.OUTBUILDING_M2
    return (SMALL_FROM_M2 <= _area(house.ring) < most
            and house.top < scene_house.OUTBUILDING_WALL_M
            and house.height >= SMALL_FROM_M)


def is_house(house: House) -> bool:
    return ((house.use == yard_kinds.HOUSE
             or not house.use and not house.second) and not is_garage(house)
            and HOUSE_M2[0] <= _area(house.ring) <= HOUSE_M2[1]
            and house.height <= HOUSE_HIGH_M)


def _has_garage(house: House, houses: list) -> bool:
    """Whether a garage of its own stands in a house's yard."""
    x, y = _middle(house.ring)
    for other in houses:
        if other is house or not is_garage(other):
            continue
        if house.own and other.own:
            return True
        ox, oy = _middle(other.ring)
        if not house.own and not other.own \
                and math.hypot(ox - x, oy - y) <= NEAR_M:
            return True
    return False


# ── the garage door ──────────────────────────────────────────────────────────

def _line(wall: Wall, rings) -> list:
    """How the drawn outlines run along ``wall``, which is squared: ``[(t, off),
    …]`` to a tenth, ``off`` how far before it they are or ``None``."""
    runs = [list(ring) + [ring[0]] for ring in rings]
    n = max(2, round(wall.long / 0.1))
    out = []
    for i in range(n):
        t = wall.long * (i + 0.5) / n
        x, y = wall.at(t)
        far = _hits(x + wall.nx * DRAWN_M, y + wall.ny * DRAWN_M, -wall.nx,
                    -wall.ny, runs, 2 * DRAWN_M)
        out.append((t, None if far is None else DRAWN_M - far))
    return out


def _even(line: list) -> list:
    """What of a line has no step in it: ``[(from, to), …]``, metres."""
    half, out, start = line[0][0], [], None
    for k, (t, off) in enumerate(line):
        if off is not None and (start is None or abs(
                off - line[k - 1][1]) > STEP_M):
            if start is not None:
                out.append((start, t - half))
            start = t - half
        elif off is None and start is not None:
            out.append((start, t - half))
            start = None
    return out + [(start, line[-1][0] + half)] if start is not None else out


def _hung(door: Door, wall: Wall, line: list) -> Door:
    """A door of a squared wall, on the drawn one: against it at both its sides,
    and out as far as the wall comes out between them."""
    at, _off = wall.along(door.x, door.y)
    on = [(*wall.at(t), off) for t, off in line
          if off is not None and abs(t - at) <= door.width / 2]
    if len(on) < 2:
        return door
    pts = [(x + wall.nx * off, y + wall.ny * off) for x, y, off in on]
    (ax, ay), (bx, by) = pts[0], pts[-1]
    long = math.dist(pts[0], pts[-1])
    nx, ny = (by - ay) / long, -(bx - ax) / long
    if nx * wall.nx + ny * wall.ny < 0:
        nx, ny = -nx, -ny
    out = max((x - ax) * nx + (y - ay) * ny for x, y in pts)
    return door._replace(x=(ax + bx) / 2 + nx * out, y=(ay + by) / 2 + ny * out,
                         nx=nx, ny=ny)


def _garage_doors(part: Optional[int], wall: Wall, top: float, pick: int,
                  placed: list, rings, triple: float = TRIPLE_WING_M) -> tuple:
    """The doors of a garage's ``wall``, hung on ``rings``, the outlines it is a
    wall of: one or two, and where its front has a step one on each side of it
    that has the room."""
    line, out = _line(wall, rings), []
    for a, b in [s for s in _even(line) if s[1] - s[0] >= GARAGE_M] or [
            (0.0, wall.long)]:
        (ax, ay), (bx, by) = wall.at(a), wall.at(b)
        out += [_hung(d, wall, line) for d in _in_wall(
            part, wall._replace(ax=ax, ay=ay, bx=bx, by=by, long=b - a), top,
            pick, placed, triple)]
    return tuple(out)


def _in_wall(part: Optional[int], wall: Wall, top: float, pick: int,
             placed: list, triple: float) -> tuple:
    """The door, or the two, of a garage's wall, clear of a door that a person
    put in it."""
    free = beside_doors(wall, [(0.0, wall.long)], placed)
    if not free:
        return ()
    a, b = max(free, key=lambda f: f[1] - f[0])[:2]
    room = b - a + 0.01                 # (what has just the room has it)
    if room >= triple:
        whole = DOUBLE_W + BETWEEN_M + BESIDE_W
        two = [(DOUBLE_W / 2, DOUBLE_W), (whole - BESIDE_W / 2, BESIDE_W)]
        if pick % 2:
            two = [(whole - t, w) for t, w in two]
        two = [((a + b - whole) / 2 + t, w) for t, w in two]
    elif room >= GARAGE_M:
        two = [((a + b) / 2, DOUBLE_W if room >= DOUBLE_WALL_M
                else min(SINGLE_W, b - a - 0.7))]
    else:
        return ()
    high = min(GARAGE_H, max(1.9, top - 0.2))
    return tuple(Door("garage", part, *wall.at(t), wall.nx, wall.ny, w, high)
                 for t, w in two)


class _Wing(NamedTuple):
    """The ``end`` of a wing, how far it ``stands`` before the wall beside it,
    how much of the house is ``beside`` it there, and its ``side`` on that
    court, from the end back."""
    end: Wall
    stands: float
    beside: float
    side: Wall


def _squared_walls(ring) -> list:
    got = scene_roofs.squared(list(ring))
    if got is None:
        return []
    c, s = math.cos(got[0]), math.sin(got[0])
    return walls([(u * c - v * s, u * s + v * c) for u, v in got[1]])


def _wings(ring) -> list:
    """The wings of an outline."""
    sides = _squared_walls(ring)
    n, out = len(sides), []
    for i, end in enumerate(sides):
        best = None
        for k in (-1, 1):
            # Back along the house from its end, over small steps, to the first
            # wall that faces as it does with so much of the house there.
            side, stands, beside = sides[(i + k) % n], 0.0, 0.0
            for j in range(2, n - 1, 2):
                past = sides[(i + j * k) % n]
                back = -end.along(past.ax, past.ay)[1]
                if past.nx * end.nx + past.ny * end.ny < _SAME_WAY \
                        or back < stands + 0.3:
                    break
                stands = back
                beside = max(side.along(past.ax, past.ay)[1],
                             side.along(past.bx, past.by)[1])
                if beside >= BESIDE_M:
                    break
            if stands and (best is None or (beside >= BESIDE_M, stands) > (
                    best.beside >= BESIDE_M, best.stands)):
                best = _Wing(end, stands, beside,
                             side if k > 0 else _turned(side))
        if best:
            out.append(best)
    return out


def _turned(wall: Wall) -> Wall:
    """The same wall, told from its other end."""
    return Wall(wall.bx, wall.by, wall.ax, wall.ay, wall.nx, wall.ny, wall.long)


def _same(a: Wall, b: Wall) -> bool:
    """Whether ``a`` is a wall of ``b``, or a stretch of it."""
    t, off = b.along(*a.at(a.long / 2))
    return (a.nx * b.nx + a.ny * b.ny > _SAME_WAY and abs(off) < 0.6
            and -0.5 <= t <= b.long + 0.5)


def _lane_behind(wall: Wall, house: House, lanes) -> bool:
    x, y = _middle(house.ring)
    behind = Wall(x, y, x + 0.01, y, -wall.nx, -wall.ny, 0.01)
    return looks_on(behind, lanes, LANE_BEHIND_M) is not None


def _driven(wall: Wall, drives, out: float = DRIVE_OUT) -> Optional[Wall]:
    """The stretch of a wall that one of ``drives`` ends against, or ``None``;
    ``out``: how much of its width it runs out from the wall at least."""
    best, h = None, DRIVE_TO_M + 0.05
    for ring in drives:
        cuts = []                                    # of a line along the wall
        for p, q in zip(ring, list(ring[1:]) + [ring[0]]):
            (t0, off0), (t1, off1) = wall.along(*p), wall.along(*q)
            if (off0 > h) != (off1 > h):
                cuts.append(t0 + (t1 - t0) * (h - off0) / (off1 - off0))
        cuts.sort()
        for a, b in zip(cuts[::2], cuts[1::2]):
            lo, hi = max(a, 0.0), min(b, wall.long)
            if (hi - lo < DRIVE_LEAST_M or a < -DRIVE_PAST_M
                    or b > wall.long + DRIVE_PAST_M):
                continue
            x, y = wall.at((lo + hi) / 2)
            far = _hits(x + wall.nx * h, y + wall.ny * h, wall.nx, wall.ny,
                        [list(ring) + [ring[0]]], 200.0) or 0.0
            if far + h >= max(1.0, out * (hi - lo)) and (
                    best is None or hi - lo > best[1] - best[0]):
                best = (lo, hi)
    if best is None:
        return None
    # As wide as the drive and the jambs, and as one car needs, or two where two
    # come in beside each other; inside the wall.
    across = best[1] - best[0]
    wide = min(wall.long, max(
        DOUBLE_WALL_M if across >= TWO_CARS_M else GARAGE_M, across + 0.3))
    a = min(max(0.0, (best[0] + best[1] - wide) / 2), wall.long - wide)
    (ax, ay), (bx, by) = wall.at(a), wall.at(a + wide)
    return wall._replace(ax=ax, ay=ay, bx=bx, by=by, long=wide)


def _opens_on(doors, drives) -> bool:
    """Whether every one of ``doors`` opens on to a driveway, from side to side."""
    h = DRIVE_TO_M + 0.05
    return bool(doors) and all(any(in_ring(
        d.x + d.nx * h - d.ny * t, d.y + d.ny * h + d.nx * t, ring)
        for ring in drives)
        for d in doors for t in (0.2 - d.width / 2, 0.0, d.width / 2 - 0.2))


def _driven_to(house: House, houses: list, drives, placed: list,
               pick: int) -> Optional[Garage]:
    """The garage of a house by the driveway that ends against a wall of it."""
    if not drives:
        return None
    # One that leads to a garage of the yard is that one's.
    drives = [ring for ring in drives if not any(
        _driven(w, [ring], 0.0) for other in houses
        if other is not house and is_garage(other)
        for w in _squared_walls(other.ring) or walls(other.ring))]
    rows = []
    for k, low in enumerate(house.lows):
        rows += [(k, w, _driven(w, drives)) for s, w in _low_walls(low).items()
                 if s in low["free"]]
    rows += [(None, w, _driven(w, drives))
             for ring in house.mains for w in walls(ring)]
    rows = [row for row in rows if row[2] is not None]
    if not rows:
        return None
    part, wall, on = max(rows, key=lambda r: (r[2].long, r[0] is not None))
    if part is None:
        return Garage(_garage_doors(None, on, house.top, pick, placed,
                                    house.mains, TRIPLE_M), None,
                      (on.nx, on.ny), (on,), True)
    low = house.lows[part]
    return Garage(_garage_doors(part, on, low["eave_m"], pick, placed,
                                (low["ring"],), TRIPLE_M), part,
                  (on.nx, on.ny), (wall,))


def garage_of_house(house: House, houses: list, ways: Ways, placed: list,
                    pick: int = 0, drives=()) -> Garage:
    """The garage that is built on to a house: as the rule has it, or where the
    design's own driveway ends. One that comes to the rule's doors, as the one
    that a scan offers does (``driveway.py``), moves none of them."""
    own = _garage_by_rule(house, houses, ways, placed, pick)
    if _opens_on(own.doors, drives):
        return own
    return _driven_to(house, houses, drives, placed, pick) or own


def _garage_by_rule(house: House, houses: list, ways: Ways, placed: list,
                    pick: int) -> Garage:
    if _has_garage(house, houses):
        return Garage()
    wings, rows = _wings(house.ring), []
    for w in wings:
        x, y = w.end.at(w.end.long / 2)
        off = looks_on(w.end, ways.streets, STREET_M)
        if (off is None or not WING_M[0] <= w.end.long <= WING_M[1]
                or w.stands < STANDS_OUT_M or w.beside < BESIDE_M
                or not any(in_ring(x - w.end.nx * 0.5, y - w.end.ny * 0.5, m)
                           for m in house.mains)):
            continue
        rows.append(((1, w.end.long <= WING_M[2], -off), None, w.end, w))
    ends = [row[2] for row in rows]
    laned = _area(house.ring) < WITH_GARAGE_M2
    for k, low in enumerate(house.lows):
        for end, deep in _away(low):
            if (end.long < GARAGE_M
                    or looks_on(end, ways.streets, STREET_M) is None
                    or deep < DEEP_M and (laned or end.long < WING_M[0])
                    and _lane_behind(end, house, ways.lanes)):
                continue
            # A garage before any wing of the house: a narrow one is not, nor a
            # shallow one that a wing stands out beside, to the same street.
            best = end.long >= WING_M[0] and (deep >= DEEP_M or not any(
                _faces(w, (end.nx, end.ny))
                and end.along(w.ax, w.ay)[1] > 0.5 for w in ends))
            rows.append(((2 if best else 0, end.long * deep), k, end, next(
                (w for w in wings if _same(end, w.end)), None)))
    if not rows:
        return Garage()
    _rank, part, end, wing = max(rows, key=lambda r: r[0])
    low = None if part is None else house.lows[part]
    top, triple = (house.top, TRIPLE_WING_M) if low is None else (
        low["eave_m"], TRIPLE_M)
    way = end.nx, end.ny
    rings = house.mains if low is None else (low["ring"],)
    if (wing is None or wing.stands < FROM_SIDE[0]
            or end.long > FROM_SIDE[1]):
        return Garage(_garage_doors(part, end, top, pick, placed, rings,
                                    triple), part, way, (end,))
    if low is None:
        b = min(SIDE_M, wing.side.long)
        side = wing.side._replace(
            bx=wing.side.at(b)[0], by=wing.side.at(b)[1], long=b)
    else:
        side = next((w for s, w in _low_walls(low).items() if s in low["free"]
                     and w.nx * wing.side.nx + w.ny * wing.side.ny
                     > _SAME_WAY), None)
    return Garage(() if side is None else _garage_doors(
        part, side, top, pick, placed, rings, triple), part, way,
        (end, wing.side))


def garage_by_itself(house: House, ways: Ways, placed: list,
                     pick: int = 0, drives=()) -> Garage:
    """A garage that stands by itself: its door to the lane or the street, or to
    the driveway that ends at it."""
    sides = [w for w in _squared_walls(house.ring) or walls(house.ring)
             if w.long >= GARAGE_M]
    own = _alone_by_rule(house, ways, placed, pick, sides)
    said = [on for on in (_driven(w, drives, 0.0) for w in sides) if on]
    if not said or _opens_on(own.doors, drives):
        return own
    on = max(said, key=lambda w: w.long)
    return Garage(_garage_doors(None, on, house.top, pick, placed,
                                (house.ring,), TRIPLE_M), None,
                  (on.nx, on.ny), (on,))


def _alone_by_rule(house: House, ways: Ways, placed: list, pick: int,
                   sides: list) -> Garage:
    best = None
    for lines, reach in ((ways.lanes, LANE_M), (ways.streets, STREET_M)):
        seen = [(looks_on(w, lines, reach, (0.0,)), -w.long, w) for w in sides]
        seen = [row for row in seen if row[0] is not None]
        if seen:
            best = min(seen)[2]
            break
    else:
        # Your own, out of reach of both: the drive comes from the street's side.
        mine = [w for w in sides if house.own and _faces(w, ways.front)]
        best = max(mine, key=lambda w: w.long, default=None)
    if best is None:
        return Garage()
    return Garage(_garage_doors(None, best, house.top, pick, placed,
                                (house.ring,)), None, (best.nx, best.ny),
                  (best,))


# ── what the other low parts are ─────────────────────────────────────────────

def uses(house: House, garage: Garage, ways: Ways, placed=()) -> tuple:
    """``"garage"``, ``"porch"`` or ``"room"`` for each of a house's low
    parts. One that a person put a door on is a room: a door is in a wall."""
    out = []
    for k, low in enumerate(house.lows):
        if garage.part == k:
            out.append("garage")
            continue
        porch = any(
            PORCH_LEAST_M <= deep <= PORCH_M and (
                _faces(wall, ways.front) if house.own and ways.front
                else looks_on(wall, ways.streets, STREET_M) is not None)
            for wall, deep in _away(low))
        has_door = any(wall.holds(x, y) for wall in _low_walls(low).values()
                       for x, y, _w in placed)
        out.append("porch" if porch and not has_door else "room")
    return tuple(out)


# ── the front door ───────────────────────────────────────────────────────────

def _front_way(house: House, garage: Garage, ways: Ways) -> Optional[tuple]:
    """The way a house's front door looks."""
    if house.own or garage.way:
        return ways.front if house.own else garage.way
    best = None
    sides = walls(house.mains[0])
    for wall in sides:
        off = looks_on(wall, ways.streets, STREET_M)
        if off is None:
            continue
        # Of two sides a street runs past, over the narrower one
        # (``frontage.NARROW``).
        wide = sum(w.long for w in sides if _faces(w, (wall.nx, wall.ny)))
        if best is None or off + 0.3 * wide < best[0]:
            best = (off + 0.3 * wide, (wall.nx, wall.ny))
    return best[1] if best else None


def front_door(house: House, garage: Garage, used: tuple, ways: Ways,
               placed: list, paths=(), beds=(), pick: int = 0
               ) -> Optional[Door]:
    """A house's front door, or ``None``. It stays where it is while the yard is
    planted, unless a bed comes to lie before it: then it has another place."""
    def put(beds):
        return _front(house, garage, used, ways, placed, paths, beds, pick)
    door = put(())
    hidden = door is not None and any(
        in_ring(door.x - door.ny * t + door.nx * off,
                door.y + door.nx * t + door.ny * off, ring)
        for ring in beds for off in BED_BEFORE_M
        for t in (-door.width / 2, 0.0, door.width / 2))
    return put(beds) if hidden else door


def _front(house: House, garage: Garage, used: tuple, ways: Ways,
           placed: list, paths, beds, pick: int) -> Optional[Door]:
    way = _front_way(house, garage, ways)
    if way is None or house.top < FRONT_H + 0.15:
        return None
    rings = [walls(ring) for ring in house.mains]
    sides = [w for ring in rings for w in ring if _faces(w, way)]
    for wall in sides + [w for low in house.lows
                         for w in _low_walls(low).values() if _faces(w, way)]:
        if any(wall.holds(x, y) for x, y, _w in placed):
            return None                                  # the person's own
    closed = [low["ring"] for low, use in zip(house.lows, used)
              if use != "porch"]
    porches = [low["ring"] for low, use in zip(house.lows, used)
               if use == "porch"]
    entries = [w for ring in rings for w in _entries(ring)]
    mine = [w.at(w.long / 2) for w in garage.walls[:1]]
    best = None
    for wall in sides:
        free = stretches(wall, closed)
        if garage.flush:
            free = _beside(wall, free, garage.doors)
        elif any(_same(wall, w) for w in garage.walls):
            continue
        free = _unplanted(wall, free, beds)
        # One that looks at the house's own garage is seen from no street, and
        # is taken only where there is none that is.
        for seen, spans in ((1, _in_sight(wall, free, (
                *house.mains, *closed))), (0, free)):
            for a, b in spans:
                if b - a < FRONT_WALL_M:
                    continue
                how, t = _place(wall, a, b, porches, mine, house, paths, pick,
                                wall in entries)
                if best is None or (seen, *how) > best[0]:
                    best = ((seen, *how), wall, t)
    if best is None:
        return None
    (_seen, how, _long), wall, t = best
    return Door("front", None, *wall.at(t), wall.nx, wall.ny, FRONT_W, FRONT_H,
                how >= SHOWN)


def _beside(wall: Wall, spans: list, doors) -> list:
    """What of ``spans`` of a wall is beside the garage's ``doors`` in it."""
    for door in doors:
        t, off = wall.along(door.x, door.y)
        if abs(off) > 0.6 or wall.nx * door.nx + wall.ny * door.ny < _SAME_WAY:
            continue
        lo, hi = t - door.width / 2 - 0.3, t + door.width / 2 + 0.3
        spans = [(a, b) for s, e in spans
                 for a, b in ((s, min(e, lo)), (max(s, hi), e)) if b > a]
    return spans


def _in_sight(wall: Wall, spans: list, rings) -> list:
    """What of ``spans`` of a wall looks straight out past the rest of its own
    house: the ``rings`` of all of it that has walls."""
    for p, q in ((p, q) for ring in rings
                 for p, q in zip(ring, list(ring[1:]) + [ring[0]])):
        (t0, off0), (t1, off1) = wall.along(*p), wall.along(*q)
        if max(off0, off1) <= 0.3:
            continue
        if min(off0, off1) < 0.3:               # only as much as is before it
            t = t0 + (t1 - t0) * (0.3 - off0) / (off1 - off0)
            t0, t1 = (t, t1) if off0 < 0.3 else (t0, t)
        lo, hi = min(t0, t1), max(t0, t1)
        if hi - lo > 0.05:
            spans = [(a, b) for s, e in spans
                     for a, b in ((s, min(e, lo)), (max(s, hi), e)) if b > a]
    return spans


def _unplanted(wall: Wall, spans: list, beds) -> list:
    """What of ``spans`` of a wall has none of ``beds`` before it."""
    for off in BED_BEFORE_M if beds else ():
        # The same wall, and only so far before it as that.
        out = wall._replace(ax=wall.ax + wall.nx * (off - 0.25),
                            ay=wall.ay + wall.ny * (off - 0.25),
                            bx=wall.bx + wall.nx * (off - 0.25),
                            by=wall.by + wall.ny * (off - 0.25))
        clear = stretches(out, beds)
        spans = [(max(a, c), min(b, d)) for a, b in spans for c, d in clear
                 if min(b, d) > max(a, c)]
    return spans


def _entries(sides: list) -> list:
    """The walls of an outline that an entry ends in: narrow, and a little
    before the wall on either side."""
    n, out = len(sides), []
    for i, wall in enumerate(sides):
        if not FRONT_WALL_M <= wall.long <= ENTRY_M:
            continue
        if all(ENTRY_OUT_M[0] <= sides[(i + k) % n].long <= ENTRY_OUT_M[1]
               and _faces(sides[(i + 2 * k) % n], (wall.nx, wall.ny))
               and wall.along(sides[(i + 2 * k) % n].ax,
                              sides[(i + 2 * k) % n].ay)[1] < -0.3
               for k in (-1, 1)):
            out.append(wall)
    return out


def _place(wall: Wall, a: float, b: float, porches, garages, house, paths,
           pick: int, entry: bool) -> tuple:
    """``(how good, t)``: a front door's place on a wall from ``a`` to ``b``.
    From :data:`SHOWN` up the place itself says so."""
    def held(t):
        return min(max(t, a + FRONT_CLEAR_M), b - FRONT_CLEAR_M)

    # Which end is the garage's: a door stands near that one.
    from_a = pick % 2 == 0
    near = False
    if garages:
        gx, gy = garages[0]
        ends = [math.dist(wall.at(t), (gx, gy)) for t in (a, b)]
        from_a = ends[0] <= ends[1]
        x, y = wall.at(a if from_a else b)
        near = any(_off_ring(x, y, r) < 0.4 for r in
                   [low["ring"] for low in house.lows]) or any(
            math.dist(p, (x, y)) < 0.4 for p in house.mains[0])
    path = _path_end(wall, a, b, paths)
    if path is None and paths:           # or to the edge of the porch before it
        path = next((t for ring in porches for w in walls(ring)
                     if _faces(w, (wall.nx, wall.ny))
                     for end in [_path_end(w, 0.0, w.long, paths)]
                     if end is not None
                     for t in [wall.along(*w.at(end))[0]] if a <= t <= b), None)
    if path is not None:
        return (4, b - a), held(path)
    for ring in porches:
        cover = [t for t in (a + 0.1 * i for i in range(int((b - a) / 0.1)))
                 if _under(wall, t, ring)]
        if len(cover) >= 12:
            lo, hi = cover[0], cover[-1]
            t = (lo + hi) / 2 if hi - lo < 3.2 else (
                lo + _BESIDE_GARAGE_M + 0.3 if from_a
                else hi - _BESIDE_GARAGE_M - 0.3)
            return (3, b - a), held(t)
    if entry:
        return (SHOWN, b - a), (a + b) / 2
    if garages and b - a >= 2.4:
        t = a + _BESIDE_GARAGE_M if from_a else b - _BESIDE_GARAGE_M
        return (1 if near else 0, b - a), held(t)
    along = FRONT_ALONG if b - a >= 3.0 else 0.5
    return (0, b - a), held(a + (b - a) * (along if from_a else 1 - along))


def _under(wall: Wall, t: float, ring) -> bool:
    x, y = wall.at(t)
    return in_ring(x + wall.nx * 0.25, y + wall.ny * 0.25, ring)


def _off_ring(x: float, y: float, ring) -> float:
    return min(_off_line(x, y, p, q)
               for p, q in zip(ring, list(ring[1:]) + [ring[0]]))


def _off_line(x, y, p, q) -> float:
    dx, dy = q[0] - p[0], q[1] - p[1]
    long = dx * dx + dy * dy
    k = 0.0 if long < 1e-12 else min(1.0, max(
        0.0, ((x - p[0]) * dx + (y - p[1]) * dy) / long))
    return math.hypot(x - p[0] - k * dx, y - p[1] - k * dy)


def _path_end(wall: Wall, a: float, b: float, paths) -> Optional[float]:
    """Where a path that a person drew comes to a wall, or ``None``."""
    best = None
    for ring in paths:
        near = []
        for p, q in zip(ring, list(ring[1:]) + [ring[0]]):
            steps = max(1, int(math.dist(p, q) / 0.25))
            for i in range(steps):
                t, off = wall.along(p[0] + (q[0] - p[0]) * i / steps,
                                    p[1] + (q[1] - p[1]) * i / steps)
                if -0.3 <= off <= PATH_TO_WALL_M and a <= t <= b:
                    near.append(t)
        # One that only runs past the wall comes to no door.
        if near and max(near) - min(near) <= 4.0:
            mid = (min(near) + max(near)) / 2
            if best is None or abs(mid - (a + b) / 2) < abs(
                    best - (a + b) / 2):
                best = mid
    return best
