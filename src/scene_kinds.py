"""
src/scene_kinds.py — what a drawn kind adds in 3D at its outline (V3.73, F280's
third increment).

Design principle P1 (living systems self-organize from the bottom up: encode
generative rules, not fixed layouts) — see docs/DESIGN_PHILOSOPHY.md. A rock
garden's rocks are laid by rule, never placed one by one.

V3.72 drew the Yard palette's kinds plainly: a pond a blue sheet with a hard
edge, a rain garden a dark patch, a rock garden a grey texture with no rocks,
every fence posts and rails. This module decides, once, what each adds; the
viewer (``html/scene3d/02d-kinds.js``) only draws it
(``docs/plans/V3.73-drawn-kinds-in-3d.md``):

* :func:`dress`: a drawn area's extras on its surface row: a shore for water
  (``shore_m``); for wet ground that is not water a dip (``sunk_m`` deep in its
  middle, its sides ``bank_m`` wide) and its floor (``floor``, the outline
  inset); for dry ground a low mound (``mound_m``) and rocks (``rocks``, by
  rule); for a bed and for mulch the heap dug soil lies in, lower still; a
  deck's floor a step up (``lift_m``, with ``edge`` for its boards).
* :func:`fence_height`: a fence's height by its kind.

A kind is read by **its answers in the table** (``src/yard_kinds.py``: its
look, its ground), never by its name, so a new wet or dry kind is dressed the
same way. Every size here is a **stated estimate**: nothing in a design
records how wide a pond's shore is, how deep a rain garden's dip, how big a
rock or how tall a board fence (P9). Qt-free, DB-free, network-free; shapely
for the inset (with none, no floor is drawn).
"""

from __future__ import annotations

import math
import random
import zlib
from functools import lru_cache
from typing import Optional

from src import yard_kinds
from src.geometry import in_ring, signed_area

#: A pond's band of pebbles along its outline, half in the water.
POND_SHORE_M = 0.5
#: A rain garden's floor: its outline inset by this share of its width, and
#: at least this far, so the planted rim reads as a shallow dip.
FLOOR_SHARE = 0.2
FLOOR_MIN_M = 0.3
#: A swale's floor down its middle, as a share of its width.
SWALE_FLOOR_SHARE = 0.4
#: How deep a dip is in its middle, at most (a rain garden, a swale: "a shallow
#: dip", "a shallow ditch"), never more than this share of half its width, and
#: how far its sides run for each metre they fall (V5.12, F431).
DIP_M = 0.24
DIP_SHARE = 0.28
DIP_SIDE = 2.7
#: A swale's, at most: it is cut to carry water, where a rain garden is sunk to
#: hold a little (V5.21, F529).
SWALE_DIP_M = 0.3
#: How high a rock garden is heaped in its middle, at most, and as a share of
#: half its width: rocks are set in ground that drains.
MOUND_M = 0.26
MOUND_SHARE = 0.2
# Soil that was dug lies higher than the lawn it was cut from, and is raked up
# to its middle: by a hand's breadth at the most.
HEAP_M = 0.12
HEAP_SHARE = 0.13
HEAP_SIDE_M = 0.42
#: A deck's floor over the ground, one step up, where nobody said how high.
DECK_M = 0.17
#: But a deck drawn across a swale is its footbridge (``bridges``, V5.21): its
#: boards lie a finger over the ground at both ends, so that feet and wheels go
#: over. It is one while it reaches no farther than this past the swale's width,
#: both ends together, and is no wider than this for whoever walks over.
BRIDGE_M = 0.015
BRIDGE_PAST_M = 3.5
BRIDGE_WIDE_M = 4.0
#: A rock garden's rocks (V5.12, F431), as people set them: in groups, about one
#: to this many square metres and at most so many, each a big stone with a few
#: against it and cobbles about its foot; and cobbles strewn over the rest, this
#: many to a square metre. Sizes are radii. None nearer than this to the edge or
#: to a plant's middle, none smaller than the least, and at most so many in all.
ROCK_GROUP_M2 = 2.6
ROCK_GROUPS = 24
ROCK_BIG_M = (0.26, 0.45)
ROCK_MID_M = (0.12, 0.22)
ROCK_COBBLE_M = (0.045, 0.095)
ROCK_STREWN_M2 = 1.6
ROCK_EDGE_M = 0.05
ROCK_PLANT_M = 0.11
ROCK_LEAST_M = 0.04
ROCK_MAX = 220
#: An outline that soil, water or plants make is drawn as a curve through its
#: points (``soft``, V5.12, F431). A corner this near square, at the end of a side
#: at least this share of the outline's width, is meant, and stays: a round one
#: clicked by hand has a square corner by chance, between two short sides. The
#: curve cuts at most this share of the width off a corner, and never less nor
#: more than so far. What somebody lays or builds keeps every corner.
SQUARE_DEG = (78.0, 102.0)
SQUARE_SIDE = 0.4
SOFT_CUT = 0.05
SOFT_CUT_M = (0.18, 0.6)
HEAPED = ("bed", "mulch")          # what is dug, by its look
BUILT = ("patio", "deck", "driveway", "custom")
#: And a corner this near to something else drawn lies against it: the widest
#: gap that is the drawing's and not the yard's (``scene_seams.SEAM_M``).
BESIDE_M = 0.3
#: A fence's height by its kind: ``yard_kinds``'s since V3.74, so the shade
#: map casts a board fence at the height the 3D draws it.
FENCE_HEIGHT_M = yard_kinds.FENCE_HEIGHT_M


def fence_height(fence_kind: str, default: float) -> float:
    return FENCE_HEIGHT_M.get(fence_kind or "", default)


# ── geometry (scene metres, open rings) ─────────────────────────────────────

def _edge_distance(x: float, y: float, ring: list) -> float:
    best = math.inf
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        dx, dy = x1 - x0, y1 - y0
        t = ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy or 1e-12)
        t = max(0.0, min(1.0, t))
        best = min(best, math.hypot(x - x0 - t * dx, y - y0 - t * dy))
    return best


def inset(ring: list, by_m: float) -> Optional[list]:
    """``ring`` moved inward by ``by_m``, or ``None`` where nothing is left
    (or there is no shapely). The largest piece of a shape that splits."""
    try:
        from shapely.geometry import Polygon
    except ImportError:                                     # pragma: no cover
        return None
    shape = Polygon(ring).buffer(-by_m)
    if shape.is_empty:
        return None
    if shape.geom_type == "MultiPolygon":
        shape = max(shape.geoms, key=lambda g: g.area)
    out = [[round(x, 2), round(y, 2)] for x, y in shape.exterior.coords[:-1]]
    return out if len(out) >= 3 else None


def _width(ring: list) -> float:
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    return min(max(xs) - min(xs), max(ys) - min(ys))


def soft(points: list, closed: bool = True, kept=None) -> list:
    """``points`` with a curve at each corner nobody would have built (V5.12).

    A person says where a pond or a bed goes round in half a dozen clicks, and
    what they mean is the curve through them: in the picture the straight sides
    of such an outline were the first thing that said *drawing*. So a corner is
    rounded, from no more than half way along the side before it to no more than
    half way along the one after. **A square corner at the end of a long side is
    meant** and stays (:data:`SQUARE_DEG`), and so does a line that hardly turns,
    and a corner that ``kept`` says lies against something. The curve keeps inside what was
    drawn by :data:`SOFT_CUT` of its width at the most.

    For the picture alone: every sum in the app is of the outline as drawn."""
    n = len(points)
    if n < 3:
        return points
    wide, out = _width(points), []
    cut = max(SOFT_CUT_M[0], min(SOFT_CUT_M[1], SOFT_CUT * wide))
    for i, (x, y) in enumerate(points):
        if not closed and i in (0, n - 1):
            out.append([x, y])
            continue
        (px, py), (qx, qy) = points[i - 1], points[(i + 1) % n]
        before, after = math.hypot(x - px, y - py), math.hypot(qx - x, qy - y)
        if min(before, after) < 1e-6:
            continue
        ax, ay = (x - px) / before, (y - py) / before
        bx, by = (qx - x) / after, (qy - y) / after
        turn = abs(math.degrees(math.atan2(ax * by - ay * bx, ax * bx + ay * by)))
        reach = min(before / 2, after / 2,
                    2 * cut / max(1e-6, math.sin(math.radians(turn / 2))))
        if (turn < 4.0 or (SQUARE_DEG[0] <= turn <= SQUARE_DEG[1]
                           and max(before, after) >= SQUARE_SIDE * wide)
                or (kept and kept((x - reach * ax, y - reach * ay), (x, y),
                                  (x + reach * bx, y + reach * by)))):
            out.append([x, y])
            continue
        steps = max(2, min(9, math.ceil(turn / 9.0)))
        for k in range(steps + 1):
            t = k / steps
            back, on = reach * (1 - t) ** 2, reach * t ** 2
            p = [round(x - back * ax + on * bx, 3),
                 round(y - back * ay + on * by, 3)]
            if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 0.004:
                out.append(p)
    if closed and len(out) > 1 and math.hypot(out[0][0] - out[-1][0],
                                              out[0][1] - out[-1][1]) <= 0.004:
        out.pop()
    return out if len(out) >= 3 else points


def _apart(a, b, c, d) -> float:
    """How far the length ``a`` to ``b`` is from ``c`` to ``d``."""
    side = lambda p, q, r: ((q[0] - p[0]) * (r[1] - p[1])            # noqa: E731
                            - (q[1] - p[1]) * (r[0] - p[0]))
    if (side(a, b, c) > 0) != (side(a, b, d) > 0) and (
            (side(c, d, a) > 0) != (side(c, d, b) > 0)):
        return 0.0
    return min(_edge_distance(*p, [q, r]) for p, q, r in (
        (a, c, d), (b, c, d), (c, a, b), (d, a, b)))


def against(things, wide: float = 0.0):
    """:func:`soft`'s ``kept``: does the corner it would take off lie within
    :data:`BESIDE_M` of any of ``things``, ``(points, half its width)`` each?
    ``wide`` is half the width of what the corner is the middle of."""
    boxed = [(min(p[0] for p in ps), min(p[1] for p in ps),
              max(p[0] for p in ps), max(p[1] for p in ps), ps, half)
             for ps, half in things if len(ps) > 1]

    def kept(back, at, on) -> bool:
        x0, x1 = min(back[0], at[0], on[0]), max(back[0], at[0], on[0])
        y0, y1 = min(back[1], at[1], on[1]), max(back[1], at[1], on[1])
        for a0, b0, a1, b1, points, half in boxed:
            far = BESIDE_M + wide + half
            if a0 > x1 + far or a1 < x0 - far or b0 > y1 + far or b1 < y0 - far:
                continue
            for c, d in zip(points, points[1:]):
                if (min(c[0], d[0]) > x1 + far or max(c[0], d[0]) < x0 - far
                        or min(c[1], d[1]) > y1 + far or max(c[1], d[1]) < y0 - far):
                    continue
                if min(_apart(back, at, c, d), _apart(at, on, c, d)) < far:
                    return True
        return False
    return kept


def outlines(areas: list, proj, beside=()) -> list:
    """The outline each drawn area has in the picture, for ``areas`` as
    ``(feature, ring)``: as it was drawn where somebody built it (:data:`BUILT`,
    a raised bed), else :func:`soft`. A path drawn as a line (V3.82) is its
    middle made a curve, at its width.

    **What was drawn to meet goes on meeting**: a corner that lies
    :func:`against` another of the areas, or anything in ``beside`` (a house, a
    fence, the yard's own outline), is kept as it is. Rounded off, the example
    park's beds were notched with lawn again where they lie side by side (V4.94,
    ``src/scene_seams.py``)."""
    rows = []
    for f, ring in areas:
        k, props = yard_kinds.kind_of(f), f.get("properties") or {}
        middle, width = props.get("centre_line") or (), props.get("width_m")
        built = k is None or k.key in BUILT or bool(props.get("raised_cm"))
        line = (tuple(tuple(proj.to_xy(la, ln)) for la, ln in middle)
                if width and len(middle) > 2 and not built else ())
        rows.append(("built" if built else k.look, tuple(map(tuple, ring)), line,
                     float(width) / 2 if line else 0.0))
    return [[list(p) for p in ring] for ring in _outlines(
        tuple(rows), tuple((tuple(map(tuple, ps)), half) for ps, half in beside))]


@lru_cache(maxsize=8)
def _outlines(rows: tuple, beside: tuple) -> tuple:
    """:func:`outlines`, once for a design: no month and no year changes any.
    (A lawn is no neighbour: what is left between it and a bed is lawn.)"""
    lies = [(i, (ring + ring[:1], 0.0)) for i, (look, ring, _line, _half)
            in enumerate(rows) if look != "lawn"]
    out = []
    for i, (look, ring, line, half) in enumerate(rows):
        if look == "built":
            out.append(ring)
            continue
        near = [thing for j, thing in lies if j != i] + list(beside)
        made = line and _strip(soft([list(p) for p in line], False,
                                    against(near, half)), 2 * half)
        out.append(tuple(map(tuple, made or soft([list(p) for p in ring], True,
                                                 against(near)))))
    return tuple(out)


def _strip(line: list, width: float) -> Optional[list]:
    """The outline of a path ``width`` wide along ``line``, or ``None``."""
    try:
        from shapely.geometry import LineString
    except ImportError:                                     # pragma: no cover
        return None
    shape = LineString(line).buffer(width / 2, cap_style="flat",
                                    join_style="mitre")
    if shape.geom_type != "Polygon" or shape.interiors:
        return None
    return [[round(x, 3), round(y, 3)] for x, y in shape.exterior.coords[:-1]]


# ── the rules ───────────────────────────────────────────────────────────────

def _wished_rocks(ring: list, rng: random.Random) -> list:
    """Where rocks would lie if nothing grew there, ``[(x, y, r), …]``, the big
    ones first. It knows nothing of the plants, so planting one moves no rock
    but the one it stands on."""
    area = abs(signed_area(ring))
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    most = 0.2 * _width(ring)

    def anywhere() -> Optional[tuple]:
        for _ in range(60):
            x, y = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
            if in_ring(x, y, ring):
                return x, y
        return None

    groups = max(1, min(ROCK_GROUPS, round(area / ROCK_GROUP_M2)))
    middles, big, mid, small = [], [], [], []
    for _ in range(groups):
        # Of a few places, the one farthest from the edge and from the others.
        may = [p for p in (anywhere() for _ in range(14)) if p]
        if not may:
            return []
        middles.append(max(may, key=lambda p: min(
            [2.0 * _edge_distance(p[0], p[1], ring)]
            + [math.hypot(p[0] - x, p[1] - y) for x, y in middles])))
    for x, y in middles:
        r = min(most, rng.uniform(*ROCK_BIG_M))
        big.append((x, y, r))
        turn = rng.uniform(0, 2 * math.pi)
        for k in range(rng.choice((2, 2, 3))):
            q = min(0.6 * r, rng.uniform(*ROCK_MID_M))
            a = turn + 1.9 * k + rng.uniform(-0.4, 0.4)
            far = r + q * rng.uniform(0.75, 1.3)
            mid.append((x + far * math.cos(a), y + far * math.sin(a), q))
        for _ in range(rng.randint(4, 7)):
            a, far = rng.uniform(0, 2 * math.pi), r + rng.uniform(0.08, 0.6)
            small.append((x + far * math.cos(a), y + far * math.sin(a),
                          rng.uniform(*ROCK_COBBLE_M)))
    for _ in range(min(ROCK_MAX // 3, round(area * ROCK_STREWN_M2))):
        at = anywhere()
        if at:
            small.append((*at, rng.uniform(*ROCK_COBBLE_M)))
    return big + mid + small


def rocks(ring: list, seed: str, plants_xy=()) -> list:
    """A rock garden's rocks, ``[[x, y, r], …]``, big ones first, laid by a seed
    from the area's id: the same design draws the same rocks.

    What stands in the way of one moves it a little, or it is a smaller one, and
    it is left out only where there is no room at all (F432: until V5.12 a rock
    kept 0.6 m clear of every plant, so that a small rock garden lost every rock
    it had once it was planted)."""
    if len(ring) < 3 or abs(signed_area(ring)) < 0.3:
        return []
    rng = random.Random(zlib.crc32(str(seed).encode("utf-8")))
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    near = [(x, y) for x, y in plants_xy
            if min(xs) - 1 < x < max(xs) + 1 and min(ys) - 1 < y < max(ys) + 1]
    out: list = []

    def room(x: float, y: float) -> float:
        """How big a rock may lie at a place."""
        if not in_ring(x, y, ring):
            return 0.0
        free = _edge_distance(x, y, ring) - ROCK_EDGE_M
        for px, py in near:
            free = min(free, math.hypot(x - px, y - py) - ROCK_PLANT_M)
        for ox, oy, r in out:                 # (they lean on one another)
            free = min(free, (math.hypot(x - ox, y - oy) - 0.82 * r) / 0.82)
        return free

    for x, y, r in _wished_rocks(ring, rng):
        if len(out) >= ROCK_MAX:
            break
        best = (0.0, x, y)
        for far in (0.0, 0.12, 0.25, 0.4, 0.55):
            for k in range(8 if far else 1):
                a = 2 * math.pi * k / 8
                q = (x + far * math.cos(a), y + far * math.sin(a))
                best = max(best, (min(r, room(*q)) - 0.05 * far, *q))
            if best[0] >= 0.9 * r:
                break
        size = min(r, room(best[1], best[2]))
        if size >= max(ROCK_LEAST_M, 0.3 * r):
            out.append([round(best[1], 2), round(best[2], 2),
                        math.floor(size * 100) / 100])
    return out


def dip(width: float, most: float = DIP_M) -> tuple:
    """How deep a dip this wide is in its middle, and how wide its sides are."""
    half = width / 2
    deep = min(most, DIP_SHARE * half)
    return round(deep, 2), round(min(0.9 * half, DIP_SIDE * deep), 2)


def _runs_under(ring: list, points: list) -> Optional[tuple]:
    """Which way a line runs where it goes in under ``ring`` and out again, as
    ``(east, north)``; None where it ends there, or misses it."""
    if in_ring(*points[0], ring) or in_ring(*points[-1], ring):
        return None
    east = north = under = 0.0
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        far = math.hypot(bx - ax, by - ay)
        for k in range(steps := max(1, math.ceil(far / 0.1))):
            t = (k + 0.5) / steps
            if in_ring(ax + (bx - ax) * t, ay + (by - ay) * t, ring):
                east += (bx - ax) / steps
                north += (by - ay) / steps
                under += far / steps
    size = math.hypot(east, north)
    return (east / size, north / size) if under >= 0.4 and size > 0.1 else None


def bridges(surfaces: list, lines: list) -> None:
    """Make each deck that a swale runs under its footbridge, in place: level
    with the ground either side (:data:`BRIDGE_M`), straight from end to end, and
    its boards lying along the water, for one walks across them. ``spans`` says
    so to the viewer: that way, ``(east, north)``, and how deep what it goes over
    is (V5.21, F529). A house's deck with a swale under it is a deck."""
    dug = [ln for ln in lines if ln.get("sunk_m")]              # (a swale)
    for row in surfaces:
        ring = row.get("ring") or []
        if row.get("edge") != "boards" or len(ring) < 3:
            continue
        for ln in dug:
            way = _runs_under(ring, ln["points"])
            if way is None:
                continue
            # The side of it that lies nearest that way: boards are laid square.
            sides = []
            for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
                size = math.hypot(bx - ax, by - ay) or 1e-9
                along = ((bx - ax) * way[0] + (by - ay) * way[1]) / size
                turn = 1 if along >= 0 else -1
                sides.append((abs(along), min(size, 1.0),
                              turn * (bx - ax) / size, turn * (by - ay) / size))
            _near, _size, ux, uy = max(sides)
            wide = [x * ux + y * uy for x, y in ring]
            across = [y * ux - x * uy for x, y in ring]
            if (max(across) - min(across) > ln["width_m"] + BRIDGE_PAST_M
                    or max(wide) - min(wide) > BRIDGE_WIDE_M):
                continue
            row["lift_m"] = BRIDGE_M
            row.pop("level", None)
            row["spans"] = [round(ux, 4), round(uy, 4), ln["sunk_m"]]
            break


def dress(row: dict, feature: dict, ring: list, plants_xy=()) -> dict:
    """Add a drawn area's extras to its surface ``row`` (in place, and
    returned): by its kind's answers, a shore for water; for wet ground a dip
    and its floor; for dry ground a mound and rocks; for a bed or mulch the
    slight heap of what was dug; for a deck its floor one step up; and of a
    driveway that it is one."""
    k = yard_kinds.kind_of(feature)
    if k is None or len(ring) < 3:
        return row
    if k.look == "water":
        row["shore_m"] = POND_SHORE_M
    elif k.ground == yard_kinds.WET:
        floor = inset(ring, max(FLOOR_MIN_M, FLOOR_SHARE * _width(ring)))
        if floor:
            row["floor"] = floor
        if not row.get("lift_m"):
            row["sunk_m"], row["bank_m"] = dip(_width(ring))
    elif k.ground == yard_kinds.DRY:
        props = feature.get("properties") or {}
        seed = props.get("shape_id") or ",".join(
            f"{x:.1f}:{y:.1f}" for x, y in ring)
        row["rocks"] = rocks(ring, seed, plants_xy)
        half = _width(ring) / 2
        if not row.get("lift_m"):
            row["mound_m"] = round(min(MOUND_M, MOUND_SHARE * half), 2)
            row["bank_m"] = round(0.95 * half, 2)
    elif k.look in HEAPED and not row.get("lift_m"):
        half = _width(ring) / 2
        row["mound_m"] = round(min(HEAP_M, HEAP_SHARE * half), 3)
        row["bank_m"] = round(min(HEAP_SIDE_M, 0.75 * half), 2)
    elif k.look == "deck" and not row.get("lift_m"):
        row["lift_m"], row["edge"] = DECK_M, "boards"
        from src import decks
        if decks.is_built(feature):      # it stands, and is level (V5.42)
            row["level"] = True
            row["lift_m"] = decks.height_cm(feature.get("properties")) / 100.0
    elif k.key == "driveway":
        row["driven"] = True             # it reaches the road, and is ploughed (V5.37)
    return row


def plants_xy(project: dict, proj) -> list:
    """Where the design's plants stand, in scene metres."""
    out = []
    for f in (project or {}).get("features", []) or []:
        props = f.get("properties") or {}
        geom = f.get("geometry") or {}
        if (props.get("element_type") == "plant"
                and geom.get("type") == "Point"):
            lng, lat = geom["coordinates"][:2]
            out.append(proj.to_xy(lat, lng))
    return out
