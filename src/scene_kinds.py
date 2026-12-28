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
  rule); a deck's floor a step up (``lift_m``, with ``edge`` for its boards).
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
#: How high a rock garden is heaped in its middle, at most, and as a share of
#: half its width: rocks are set in ground that drains.
MOUND_M = 0.26
MOUND_SHARE = 0.2
#: A deck's floor over the ground, one step up, where nobody said how high.
DECK_M = 0.17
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


def dip(width: float) -> tuple:
    """How deep a dip this wide is in its middle, and how wide its sides are."""
    half = width / 2
    deep = min(DIP_M, DIP_SHARE * half)
    return round(deep, 2), round(min(0.9 * half, DIP_SIDE * deep), 2)


def dress(row: dict, feature: dict, ring: list, plants_xy=()) -> dict:
    """Add a drawn area's extras to its surface ``row`` (in place, and
    returned): by its kind's answers, a shore for water; for wet ground a dip
    and its floor; for dry ground a mound and rocks; for a deck its floor one
    step up."""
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
    elif k.look == "deck" and not row.get("lift_m"):
        row["lift_m"], row["edge"] = DECK_M, "boards"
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
