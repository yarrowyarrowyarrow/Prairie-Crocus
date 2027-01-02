"""
src/decks.py — a deck at the height a person gave it: where its stairs go down,
which of its edges are open, and the door the house has out to it (V5.42, F344;
``docs/plans/V5.42-a-deck-at-its-own-height.md``).

Design principle P13 (a native planting has to be loved to survive) — see
docs/DESIGN_PHILOSOPHY.md. A deck is where most people sit and look at what they
planted, and it was a mat on the lawn, whatever it is in the yard.

A person answers one question, *How high*, by the steps up to it
(``yard_kinds.DECK_CM``). One step, which is every deck from before V5.42, lies
with the ground as it did, and nothing here is asked of it. One of two steps or
more is built: :func:`stand` gives its row among the scene's ``surfaces``

* ``level``: its floor is level, ``lift_m`` over the middle of the ground under
  it. The viewer knows that ground, so the rest of it is worked out there
  (``html/scene3d/02ya-deck.js``): its posts, its railing, how many steps;
* ``open``: ``[[ax, ay, bx, by], …]``, its edges where nothing is built against
  it, without the gap of its stairs. A railing goes on those with a drop;
* ``stairs``: ``[x, y, nx, ny, width]``, the middle of their top on its edge and
  the way down; absent where all the ground round it is taken.

**By rule, and nobody told**: the stairs and the door. So the stairs go where
something a person walks on was drawn to meet the deck (a path, a patio, a lower
deck, a driveway), and only where nothing was at one end of the side away from
the house; never into a bed, a pond, a fence, a plant or past the lot line. And
:func:`garden_doors` gives the house none where a door was placed, or the front
door is, in the wall behind the deck.

Where the figures are from, read on 2 January 2027: a railing 0.9 m high at least
where a deck is more than 0.6 m up (Strathcona County and St. Albert, beside
Edmonton; the City's own figure was not found), a handrail on more than three
steps (Lethbridge). They make a picture that looks like a deck here. **The app
says nothing of what may be built**, and is not to.

Qt-free, DB-free and network-free; kept for a design, as ``build_scene`` runs at
every step of a slider.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import NamedTuple, Optional

from src import yard_kinds
from src.geometry import in_ring, ring_bbox, signed_area
from src.scene_house import Wall, walls

#: One step up and the next, and how deep a step is, metres.
RISER_M, TREAD_M = 0.19, 0.3
#: How wide its stairs are, and the least, where its edge is short, metres; and
#: what is kept clear before their foot, to step off on to.
STAIR_W, LEAST_STAIR_W, STEP_OFF_M = 1.2, 0.9, 0.6
#: Its edge runs along a wall that is this near it, metres: drawn by hand over a
#: picture taken from the air, it is that far off at most, and in 3D it is built
#: up to the wall.
TO_WALL_M = 0.6
#: And it faces the wall within this of square, as the cosine.
_FACES = math.cos(math.radians(20.0))
#: Something laid that comes this near its edge comes to it, metres.
COMES_M = (0.3, 0.6, 0.9)
#: What its stairs keep off: a plant, and a tree's trunk, metres from its middle.
PLANT_M, TRUNK_M = 0.3, 0.5
#: What meets a deck first has its stairs.
_MEETS = {"path": 0, "patio": 1, "deck": 2, "driveway": 3}
#: How far round a deck anything matters to it, metres.
ROUND_M = 5.0

#: The door out to it: two panes wide, or one where less of the wall is free than
#: :data:`WIDE_RUN_M`; how high, and the least under low eaves; and what of the
#: wall has to be there over it, metres.
GARDEN_W, NARROW_W, GARDEN_H, LEAST_H = 1.8, 0.9, 2.05, 1.85
WIDE_RUN_M, LEAST_RUN_M, OVER_M = 2.4, 1.2, 0.1
#: One who stands on a deck to look at the garden stands this far in from its
#: edge, metres, and no farther than that from the door.
AT_RAIL_M, FROM_DOOR_M = 1.0, 5.0


def height_cm(props: Optional[dict]) -> int:
    """How high a deck stands, in whole centimetres: what it was answered, or
    one step. A design file is anybody's: a number that is none, or past the
    list's ends, is the nearest the list has."""
    least, most = yard_kinds.DECK_CM[0][0], yard_kinds.DECK_CM[-1][0]
    try:
        cm = float((props or {}).get("deck_cm") or least)
    except (TypeError, ValueError):
        return least
    return int(round(min(max(cm, least), most))) if cm == cm else least


def is_built(feature: dict) -> bool:
    """Whether a drawn area is a deck of two steps or more."""
    k = yard_kinds.kind_of(feature)
    return (k is not None and k.key == "deck" and height_cm(
        feature.get("properties")) > yard_kinds.DECK_CM[0][0])


def steps(lift_m: float) -> int:
    """How many steps go up to a floor ``lift_m`` high on level ground."""
    return max(1, int(round(lift_m / RISER_M)))


def run_m(lift_m: float) -> float:
    """How far out from it its stairs come down, metres."""
    return (steps(lift_m) - 1) * TREAD_M


# ── what is round it ─────────────────────────────────────────────────────────

class Round(NamedTuple):
    """What lies round a deck, in scene metres: ``built``, the buildings; ``shut``,
    what nobody steps down into (a bed, a pond, a deck as high); ``laid``, what
    one walks on, ``(which, ring)``; ``spots``, ``(x, y, how near)``; ``lines``,
    ``(points, how near)``; ``edge``, the yard's outline, and its ``middle``."""
    built: tuple = ()
    shut: tuple = ()
    laid: tuple = ()
    spots: tuple = ()
    lines: tuple = ()
    edge: tuple = ()
    middle: Optional[tuple] = None


def _flat(ring) -> tuple:
    return tuple((round(float(p[0]), 2), round(float(p[1]), 2)) for p in ring)


def _near(ring, other) -> bool:
    """Whether two outlines come near each other, by their boxes."""
    for k in (0, 1):
        a, b = [p[k] for p in ring], [p[k] for p in other]
        if min(a) > max(b) + ROUND_M or max(a) < min(b) - ROUND_M:
            return False
    return True


def _all_round(project: dict, proj, buildings: list, runs: list) -> list:
    """Every thing of a design a deck's stairs go by: ``[(what, its outline or
    place, which or how near), …]``."""
    from src.scene_site import _flat_areas
    from src.sun_shade import is_tree
    from src.wall_objects import is_wall_object
    out = [("built", _flat(b["ring"]), 0) for b in buildings
           if b.get("kind") != "canopy" and len(b.get("ring") or ()) >= 3]
    for f, ring in _flat_areas(project, proj):
        k = yard_kinds.kind_of(f)
        if k is None:
            continue
        if k.key == "deck":
            out.append(("deck", _flat(ring), height_cm(f.get("properties"))))
        elif k.key in _MEETS:
            out.append(("laid", _flat(ring), _MEETS[k.key]))
        elif yard_kinds.bed_edge(f) != "front" and (
                k.planting == yard_kinds.FILL or k.look == "water"
                or k.ground == yard_kinds.WET):
            out.append(("shut", _flat(ring), 0))
    for f in (project or {}).get("features") or []:
        props, geom = f.get("properties") or {}, f.get("geometry") or {}
        if geom.get("type") != "Point":
            continue
        near = None
        if is_tree(props):
            near = TRUNK_M
        elif props.get("element_type") == "plant":
            near = PLANT_M
        elif props.get("element_type") == "structure":
            k, sd = yard_kinds.kind_of(f), props.get("struct_def") or {}
            if (not is_wall_object(sd) and (k is None or k.verb != yard_kinds.LINE)
                    and not yard_kinds.is_door(yard_kinds.struct_id_of(props))):
                near = 0.1 + max(float(sd.get("size_m") or 0.6),
                                 float(sd.get("width_m") or 0.0)) / 2
        if near is not None:
            lng, lat = geom["coordinates"][:2]
            x, y = proj.to_xy(lat, lng)
            out.append(("spot", ((round(x, 2), round(y, 2)),), round(near, 2)))
    for ln in runs:
        if ln.get("kind") != "frame":                      # (its bed is shut)
            out.append(("line", _flat(ln["points"]), round(max(
                0.2, float(ln.get("width_m") or 0.0) / 2 + 0.1), 2)))
    return out


def _round(ring: tuple, cm: int, things: list, edge: tuple) -> Round:
    """What of ``things`` lies round one deck."""
    got: dict = {}
    for what, place, more in things:
        if not _near(place, ring) or (what == "deck" and place == ring):
            continue
        if what == "deck":
            # Down on to a lower one, and not into one that is as high.
            what, more = (("laid", _MEETS["deck"]) if more < cm
                          else ("shut", 0))
        elif what == "spot" and in_ring(*place[0], ring):
            continue                                       # (it stands on it)
        got.setdefault(what, []).append((place, more))
    middle = None
    if edge:
        middle = (round(sum(p[0] for p in edge) / len(edge), 1),
                  round(sum(p[1] for p in edge) / len(edge), 1))
    return Round(tuple(p for p, _m in got.get("built", ())),
                 tuple(p for p, _m in got.get("shut", ())),
                 tuple((m, p) for p, m in got.get("laid", ())),
                 tuple((*p[0], m) for p, m in got.get("spot", ())),
                 tuple(got.get("line", ())), edge, middle)


# ── its edges and its stairs ─────────────────────────────────────────────────

def stand(areas: list, project: dict, proj, boundary_xy: Optional[list],
          buildings: list, runs: Optional[list] = None) -> None:
    """Give each deck among the scene's ``areas`` that stands at a height
    (``level``, ``scene_kinds.dress``) its edges and its stairs, in place, and
    bring it up to the wall it was drawn along. ``project`` is the whole design,
    in whatever year: its stairs are where they are from the first. ``runs``: its
    fences and hedges (``scene_site.lines``), where somebody has them already."""
    up = [row for row in areas if row.get("level")]
    if not up:
        return
    if runs is None:
        from src.scene_site import lines
        runs = lines(project, proj)
    things = _all_round(project, proj, buildings, runs)
    edge = _flat(boundary_xy) if boundary_xy and len(boundary_xy) > 2 else ()
    for row in up:
        ring = _flat(row["ring"])
        ring, edges, stairs = _stood(ring, row["lift_m"], _round(
            ring, int(round(row["lift_m"] * 100)), things, edge))
        row["ring"] = [list(p) for p in ring]
        row["open"] = [list(e) for e in edges]
        if stairs:
            row["stairs"] = list(stairs)


@lru_cache(maxsize=32)
def _stood(ring: tuple, lift_m: float, round_it: Round) -> tuple:
    """``(its outline up to the wall, its open edges, its stairs or None)``."""
    ring = _up_to_walls(ring, round_it.built)
    rows = [(side, a, b) for side in walls(ring)
            for a, b in _open(side, round_it.built)]
    got = _stairs(rows, ring, lift_m, round_it)
    edges = []
    for side, a, b in rows:
        cut = [(a, b)]
        if got is not None and got[0] is side and a <= got[1] <= b:
            _side, t, half = got
            cut = [(a, t - half), (t + half, b)]
        edges += [(*(round(v, 2) for v in side.at(p)),
                   *(round(v, 2) for v in side.at(q)))
                  for p, q in cut if q - p > 0.05]
    stairs = None
    if got is not None:
        side, t, half = got
        x, y = side.at(t)
        stairs = (round(x, 2), round(y, 2), round(side.nx, 4),
                  round(side.ny, 4), round(2 * half, 2))
    return ring, tuple(edges), stairs


def _up_to_walls(ring: tuple, built) -> tuple:
    """The outline, where a side of it runs along a wall and stops short of it by
    no more than a hand's slip, brought up to that wall."""
    pts, n = [tuple(p) for p in ring], len(ring)
    way = 1.0 if signed_area(ring) >= 0 else -1.0
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        long = math.dist(p, q)
        if long < 0.5:
            continue
        nx, ny = way * (q[1] - p[1]) / long, -way * (q[0] - p[0]) / long
        best = None
        for wall in (w for b in built for w in walls(b)):
            if nx * wall.nx + ny * wall.ny > -_FACES:
                continue
            (t0, off0), (t1, off1) = wall.along(*p), wall.along(*q)
            over = min(max(t0, t1), wall.long) - max(min(t0, t1), 0.0)
            far = max(off0, off1)
            if over >= 0.5 and 0.01 < far <= TO_WALL_M and (
                    best is None or far > best[0]):
                best = (far, wall, off0, off1)
        if best is not None:
            _far, wall, off0, off1 = best
            for k, off in ((i, off0), ((i + 1) % n, off1)):
                if off > 0.0:
                    x, y = pts[k]
                    pts[k] = (round(x - wall.nx * off, 2),
                              round(y - wall.ny * off, 2))
    return tuple(pts)


def _open(side: Wall, built) -> list:
    """What of a side has nothing built against it: ``[(from, to), …]``, metres
    along it, to a tenth."""
    n, out, start = max(1, int(round(side.long / 0.1))), [], None
    for i in range(n + 1):
        x, y = side.at(side.long * min(i + 0.5, n - 0.01) / n)
        free = i < n and not any(
            in_ring(x + side.nx * o, y + side.ny * o, b) for b in built
            for o in (-0.05, 0.1, 0.25, 0.4, TO_WALL_M - 0.05))
        if free and start is None:
            start = i
        elif not free and start is not None:
            if i - start >= 3:
                out.append((side.long * start / n, side.long * i / n))
            start = None
    return out


def _stairs(rows: list, ring: tuple, lift_m: float,
            round_it: Round) -> Optional[tuple]:
    """``(its side, how far along it, half their width)``, or ``None``."""
    far = run_m(lift_m) + STEP_OFF_M

    def half_of(a, b):
        return min(STAIR_W, b - a) / 2 if b - a >= LEAST_STAIR_W else None

    def first(side, a, b, places):
        half = half_of(a, b)
        if half is None:
            return None
        for t in places:
            t = min(max(t, a + half), b - half)
            if _is_free(side, t, half, far, round_it):
                return side, t, half
        return None

    # Where something one walks on comes to it.
    meets = []
    for which, place in round_it.laid:
        for side, a, b in rows:
            for p, q in _meets(side, a, b, place, far - STEP_OFF_M / 2):
                meets.append((which, p - q, side, a, b, (p + q) / 2, (q - p) / 2))
    for _which, _long, side, a, b, t, half in sorted(
            meets, key=lambda m: (m[0], round(m[1], 1))):
        got = first(side, a, b, [t + k * 0.2 * s for k in range(
            int(half / 0.2) + 3) for s in (1, -1)])
        if got is not None:
            return got

    # Else at an end of the side away from the house, or of another.
    away = _away(rows, ring, round_it)
    for side, a, b in sorted(rows, key=lambda r: (
            -round(r[0].nx * away[0] + r[0].ny * away[1], 1), r[1] - r[2])):
        half = half_of(a, b)
        if half is None:
            continue
        ends = sorted((a + half, b - half), key=lambda t: _end(
            side.at(t), round_it))
        n = int((b - a - 2 * half) / 0.25)
        step = 0.25 if ends[0] < ends[1] else -0.25
        got = first(side, a, b, [ends[0] + step * k for k in range(n + 1)]
                    + [ends[1]])
        if got is not None:
            return got
    return None


def _end(at: tuple, round_it: Round) -> tuple:
    """Of two ends of a side, the one farther from the house is the better, and
    then the one nearer the yard's middle."""
    off = min((_off_ring(*at, b) for b in round_it.built), default=9.0)
    return (-round(min(off, 9.0)), math.dist(at, round_it.middle)
            if round_it.middle else 0.0)


def _away(rows: list, ring: tuple, round_it: Round) -> tuple:
    """The way out from the house: from what of its edge is shut, or, standing
    by itself, toward whatever building is near, for one comes to it from
    there."""
    x = y = 0.0
    for side in walls(ring):
        shut = side.long - sum(b - a for s, a, b in rows if s == side)
        x, y = x - side.nx * shut, y - side.ny * shut
    size = math.hypot(x, y)
    if size > 0.5:
        return x / size, y / size
    mid = (sum(p[0] for p in ring) / len(ring),
           sum(p[1] for p in ring) / len(ring))
    near = min(round_it.built, key=lambda b: _off_ring(*mid, b), default=None)
    if near is None:
        return 0.0, 0.0
    dx = sum(p[0] for p in near) / len(near) - mid[0]
    dy = sum(p[1] for p in near) / len(near) - mid[1]
    size = math.hypot(dx, dy) or 1.0
    return dx / size, dy / size


def _meets(side: Wall, a: float, b: float, place: tuple, foot: float) -> list:
    """Where along an edge something laid comes to it: ``[(from, to), …]``."""
    n, out, start = max(1, int(round((b - a) / 0.1))), [], None
    for i in range(n + 1):
        t = a + (b - a) * min(i + 0.5, n - 0.01) / n
        x, y = side.at(t)
        here = i < n and any(in_ring(x + side.nx * o, y + side.ny * o, place)
                             for o in (*COMES_M, foot))
        if here and start is None:
            start = t
        elif not here and start is not None:
            if t - start >= 0.4:
                out.append((start, t))
            start = None
    return out


def _is_free(side: Wall, t: float, half: float, far: float,
             round_it: Round) -> bool:
    """Whether stairs at ``t`` along a side, ``half`` a width to each hand, come
    down ``far`` metres out on ground that is free."""
    across = [half * k / 2 for k in range(-2, 3)]
    outs = [min(0.1 + 0.3 * k, far) for k in range(int(far / 0.3) + 2)]
    for k in across:
        x0, y0 = side.at(t + k)
        for o in outs:
            x, y = x0 + side.nx * o, y0 + side.ny * o
            if round_it.edge and not in_ring(x, y, round_it.edge):
                return False
            if any(in_ring(x, y, r) for r in round_it.built + round_it.shut):
                return False
            if any(math.hypot(x - px, y - py) < near
                   for px, py, near in round_it.spots):
                return False
            if any(_off_line(x, y, p, q) < near for pts, near in round_it.lines
                   for p, q in zip(pts, pts[1:])):
                return False
    return True


def _off_line(x, y, p, q) -> float:
    dx, dy = q[0] - p[0], q[1] - p[1]
    size = dx * dx + dy * dy
    k = 0.0 if size < 1e-12 else min(1.0, max(0.0, (
        (x - p[0]) * dx + (y - p[1]) * dy) / size))
    return math.hypot(x - p[0] - dx * k, y - p[1] - dy * k)


def _off_ring(x, y, ring) -> float:
    return min(_off_line(x, y, p, q)
               for p, q in zip(ring, ring[1:] + ring[:1]))


# ── the door out to it ───────────────────────────────────────────────────────

def built_up(site: dict) -> tuple:
    """The decks of a scene that stand at a height, ``((ring, lift_m), …)``."""
    return tuple((_flat(s["ring"]), s["lift_m"])
                 for s in site.get("surfaces") or () if s.get("level"))


def before(x: float, y: float, nx: float, ny: float, decks) -> Optional[tuple]:
    """Of ``decks`` the one that lies before a place in a wall, or ``None``."""
    return next((d for d in decks if in_ring(x + nx * 0.3, y + ny * 0.3, d[0])),
                None)


def garden_doors(rows: list, doors: list, decks) -> list:
    """Where a house has a door out to each of ``decks``, by rule:
    ``[(part, x, y, nx, ny, width, height), …]``.

    ``rows``: its walls, ``(part, wall, how high it is, what stands before
    it)``. ``doors``: those it has already, ``(x, y, width, is it the way for a
    person)``: a deck with one of those on it needs no other, and a garage's is
    only kept clear of."""
    out = []
    for ring, lift in decks:
        runs, has = [], False
        for part, wall, top, bodies in rows:
            for a, b in _lies_before(wall, ring, bodies):
                here = [(wall.along(x, y)[0], w, person)
                        for x, y, w, person in doors if wall.holds(x, y)]
                here = [(t, w, p) for t, w, p in here
                        if a - w / 2 <= t <= b + w / 2]
                has = has or any(p for _t, _w, p in here)
                if (not here and b - a >= LEAST_RUN_M
                        and top >= lift + LEAST_H + OVER_M):
                    runs.append((round(b - a, 1), part is None, a, b, part,
                                 wall, top))
        if has or not runs:
            continue
        *_best, a, b, part, wall, top = max(runs, key=lambda r: r[:2])
        x, y = wall.at((a + b) / 2)
        out.append((part, x, y, wall.nx, wall.ny,
                    GARDEN_W if b - a >= WIDE_RUN_M else NARROW_W,
                    min(GARDEN_H, top - lift - OVER_M)))
    return out


def _lies_before(wall: Wall, ring: tuple, bodies) -> list:
    """What of a wall has a deck before it and nothing that is built on."""
    n, out, start = max(1, int(round(wall.long / 0.1))), [], None
    for i in range(n + 1):
        x, y = wall.at(wall.long * min(i + 0.5, n - 0.01) / n)
        x, y = x + wall.nx * 0.3, y + wall.ny * 0.3
        here = i < n and in_ring(x, y, ring) and not any(
            in_ring(x, y, b) for b in bodies)
        if here and start is None:
            start = i
        elif not here and start is not None:
            out.append((wall.long * start / n, wall.long * i / n))
            start = None
    return out


def floors(ring, windows: list, doors: list, bodies, decks,
           ground_m: float) -> list:
    """Where the floor of a house is as high as a deck before its wall, and which
    of a body's ``windows`` are up with it: ``[[x, y, nx, ny, [which, by number]],
    …]``, each a place in the wall that has the deck before it. They are those of
    the ground floor (their sills under ``ground_m``), and all of that wall's, for
    one floor lies behind it; but where a door is down on the ground in it
    (``doors``, ``(x, y, width)`` each), only those with the deck before them."""
    out = []
    for wall in walls(ring):
        lie = sorted((round(a - b, 2), a, b) for deck, _lift in decks
                     for a, b in _lies_before(wall, deck, bodies) if b - a > 0.45)
        if not lie:
            continue
        alone = all(any(a <= wall.along(x, y)[0] <= b for _l, a, b in lie)
                    for x, y, _w in doors if wall.holds(x, y))
        mine: dict = {}
        for i, (x, y, nx, ny, _wide, sill, _head) in enumerate(windows):
            t, off = wall.along(x, y)
            if (sill < ground_m and abs(off) < 0.05 and 0.0 <= t <= wall.long
                    and nx * wall.nx + ny * wall.ny > 0.99):
                at = next((r for r in lie if r[1] <= t <= r[2]),
                          lie[0] if alone else None)
                if at is not None:
                    mine.setdefault(at, []).append(i)
        for (_long, a, b), which in mine.items():
            x, y = wall.at((a + b) / 2)
            out.append([round(x, 2), round(y, 2), round(wall.nx, 4),
                        round(wall.ny, 4), which])
    return out


def looks_out(at: list, decks) -> float:
    """How far out of a door at a deck one stands to look at the garden, metres:
    near its edge, where the railing is."""
    x, y, nx, ny = at[:4]
    deck = before(x, y, nx, ny, decks)
    far = 0.0
    while deck is not None and far < FROM_DOOR_M + AT_RAIL_M and in_ring(
            x + nx * (far + 0.1), y + ny * (far + 0.1), deck[0]):
        far += 0.1
    return round(max(0.0, far - AT_RAIL_M), 2)


def views_out(structures: list, drawn: list, site: dict) -> list:
    """The doors ``scene_views.house_view`` may look out of: those a person
    placed, as the scene has them, and those the rule gives a deck. One at a deck
    that stands has ``stand_m``, how far out of it one stands."""
    up = built_up(site)
    out = []
    for s in structures:
        if not yard_kinds.is_door(s.get("struct_id")):
            continue
        row, turn = dict(s), s.get("facing_deg")
        if up and turn is not None:
            nx, ny = math.sin(math.radians(turn)), math.cos(math.radians(turn))
            back = float(s.get("width_m") or 1.2) / 2.0
            at = [s["x"] - nx * back, s["y"] - ny * back, nx, ny]
            if before(*at, up):
                row["stand_m"] = looks_out(at, up)
        out.append(row)
    for bld in drawn if up else ():
        for d in bld.get("doors") or () if bld.get("own") is not False else ():
            if d.get("deck"):
                x, y, nx, ny = d["at"]
                out.append({"x": x, "y": y, "width_m": 0.01, "by_rule": True,
                            "facing_deg": math.degrees(math.atan2(nx, ny)) % 360,
                            "stand_m": looks_out(d["at"], up)})
    return out


def round_boxes(project: dict) -> list:
    """Where a plant may stand in the way of a deck's stairs, ``[(south, west,
    north, east), …]``: round each that stands at a height."""
    from src.projection import metres_per_deg
    out = []
    for f in (project or {}).get("features") or []:
        if not is_built(f):
            continue
        for ring in filter(None, yard_kinds.footprint_rings(f)):
            south, west, north, east = ring_bbox(ring)
            up, over = (ROUND_M / m for m in metres_per_deg((south + north) / 2))
            out.append((south - up, west - over, north + up, east + over))
    return out
