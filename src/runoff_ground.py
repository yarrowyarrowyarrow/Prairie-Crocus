"""
runoff_ground.py — the ground a downspout's water runs over, with what
stands on it, and the water's walk across it (V3.87, F297).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The owner (V3.87): the downspouts' water "currently runs through other
buildings and things". It did: the heights are bare earth (the City draws its
contours with the houses taken out), and V3.83's trace read nothing else, on a
3 m grid, so a path ran through the house it came off, the garage, and the
house next door, and stepped over a swale narrower than a cell. This puts the
design's own things on the ground first:

* **what the water goes round** (``yard_kinds.blocks_water``): every
  building's outline, the neighbours' included, a wall, a raised bed, and the
  solid things that stand on the ground. ``hydrology.flow_accumulation`` routes
  round them on a finer grid (``hydrology.routing_grid``, 0.5 m), so water
  that meets a wall runs along it, or, where the ground falls toward the wall,
  stands against it, which is a foundation's problem, and both are said;
* **what catches it**: a rain garden or a pond, which it fills and then
  overflows, the overflow followed in turn; a swale, which carries it to its
  lower end when it falls along its length and holds it when it is level, as
  its *about* says one drawn along the contour does;
* **what it runs over**: paving, where it freezes in a thaw.

:func:`ground_for` reads them once a design; :func:`walk` follows one
downspout's water. Qt-free and network-free.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional

from src import hydrology, yard_kinds
from src.geometry import in_ring
from src.projection import M_PER_DEG_LAT

LEAVES, POOLS, CAUGHT, RUNS_ON, FLAT, UNKNOWN, AGAINST = (
    "leaves", "pools", "caught", "runs_on", "flat", "unknown", "against")
#: Where the water leaves the yard, measured against the street's side.
TO_STREET, OUT_BACK = "street", "back"

#: Less fall than this along the path, metres: too flat for the heights to say
#: which way it goes (the contours are 0.5 m apart).
MIN_FALL_M = 0.05
#: A path is followed this far, metres.
MAX_PATH_M = 40.0
#: Water standing this near a wall stands against it, metres.
AGAINST_M = 1.0
#: Water that runs this far within :data:`AGAINST_M` of one wall runs along
#: it, and is said: the foundation's problem again, met on the way.
ALONG_MIN_M = 2.0

_M_PER_DEG = M_PER_DEG_LAT
_DIRS = ("north", "north-east", "east", "south-east", "south", "south-west",
         "west", "north-west")


@dataclass
class Catcher:
    """A rain garden, a pond or a swale, on the routing grid."""
    words: str                        # "rain garden", "pond", "swale"
    line: list = field(default_factory=list)   # a carrying swale, high end
                                               # first: [(lat, lng)]
    overflows: bool = True            # it fills, then spills (an area)


@dataclass
class Ground:
    """The ground one design's water runs over."""
    elev: dict                        # the routing grid
    flow: dict                        # hydrology.flow_accumulation round walls
    walls: dict                       # (r, c) -> what stands there, in words
    wall_grid: Optional[list]         # hydrology.blocked_grid of ``walls``
    catch: dict                       # (r, c) -> index into ``catchers``
    catchers: list                    # [Catcher]
    paved: dict                       # (r, c) -> the paving's words


# ── the ground ─────────────────────────────────────────────────────────────

def _line_latlng(feature) -> list:
    geom = (feature or {}).get("geometry") or {}
    if geom.get("type") != "LineString":
        return []
    return [(float(p[1]), float(p[0])) for p in geom.get("coordinates") or []
            if len(p) >= 2]


def thing_words(feature) -> str:
    """What a thing the water goes round is called: "the house", "the garage
    next door", "the wall", "the compost bin"."""
    from src.project import scans_word
    props = (feature or {}).get("properties") or {}
    if yard_kinds.is_building_footprint(props):
        label = (props.get("label") or "").strip()
        if label and not scans_word(props):
            return "the " + label.lower()
        kind = props.get("building")
        named = dict(yard_kinds.BUILDINGS).get(kind)
        return f"the {named.lower()}" if named else "a building"
    k = yard_kinds.kind_of(feature)
    if k is None:
        return "something solid"
    if yard_kinds.option(k, "raised_cm") is not None:
        return "the raised bed"
    return "the " + k.words.lower()


#: A cell whose middle is this near an outline's edge is inside it, metres:
#: water running along a wall is drawn beside it, not on it.
EDGE_M = 0.05


def _cells_of(elev, feature, half_width_m=None) -> set:
    ring = yard_kinds.footprint_ring(feature)
    if ring:
        return hydrology.cells_in_ring(elev, ring, EDGE_M)
    geom = (feature or {}).get("geometry") or {}
    if geom.get("type") == "LineString":
        props = (feature or {}).get("properties") or {}
        half = half_width_m if half_width_m is not None else \
            float(props.get("width_m") or 0.2) / 2.0
        return hydrology.cells_along(elev, geom.get("coordinates") or [],
                                     half)
    return set()


def _height(elev, lat, lng) -> Optional[float]:
    rc = hydrology.cell_at(elev, lat, lng)
    return None if rc is None else float(elev["grid"][rc[0]][rc[1]])


def _catcher(elev, feature, kind) -> Catcher:
    words = kind.words.lower()
    line = _line_latlng(feature)
    if kind.verb != yard_kinds.LINE or len(line) < 2:
        return Catcher(words)
    a, b = _height(elev, *line[0]), _height(elev, *line[-1])
    if a is None or b is None or abs(a - b) < MIN_FALL_M:
        return Catcher(words, overflows=False)        # level: it holds it
    return Catcher(words, line=line if a > b else line[::-1],
                   overflows=False)


def _free_near(walls: dict, rows: int, cols: int, rc: tuple
               ) -> Optional[tuple]:
    """``rc``, or the nearest cell nothing stands on, within 3 m at the
    routing step; ``None`` when there is none."""
    if rc not in walls:
        return rc
    for k in range(1, 7):
        ring = [(rc[0] + i, rc[1] + j) for i in range(-k, k + 1)
                for j in range(-k, k + 1) if max(abs(i), abs(j)) == k]
        free = [p for p in ring if 0 <= p[0] < rows and 0 <= p[1] < cols
                and p not in walls]
        if free:
            return min(free, key=lambda p: (p[0] - rc[0]) ** 2
                       + (p[1] - rc[1]) ** 2)
    return None


def ground_for(features, elev: dict, roofs=()) -> Ground:
    """The design's things on ``elev`` read at the routing step. ``roofs``:
    ``(lat, lng, m²)`` of roof whose water reaches the ground there, at the
    foot of a downspout (``runoff.ground``), counted as that much ground: a
    roof's cells gather nothing where they stand."""
    rg = hydrology.routing_grid(elev)
    walls: dict = {}
    catch: dict = {}
    catchers: list = []
    paved: dict = {}
    for f in features or []:
        if yard_kinds.blocks_water(f):
            words = thing_words(f)
            for rc in _cells_of(rg, f):
                walls.setdefault(rc, words)
            continue
        k = yard_kinds.kind_of(f)
        if k is None:
            continue
        # Wet ground on the ground: not a barrel, which a pipe fills.
        if k.ground == yard_kinds.WET and k.verb != yard_kinds.OBJECT:
            catchers.append(_catcher(rg, f, k))
            for rc in _cells_of(rg, f):
                catch.setdefault(rc, len(catchers) - 1)
        elif yard_kinds.is_paved(f):
            props = (f or {}).get("properties") or {}
            words = ((props.get("label") or "").strip().lower()
                     or k.words.lower())
            for rc in _cells_of(rg, f):
                paved.setdefault(rc, "the " + words)
    blocked = set(walls)
    for rc in blocked:
        catch.pop(rc, None)
        paved.pop(rc, None)
    extra: dict = {}
    for lat, lng, m2 in roofs or ():
        rc = hydrology.cell_at(rg, lat, lng)
        rc = (_free_near(walls, rg["rows"], rg["cols"], rc)
              if rc is not None else None)
        if rc is not None and m2:
            extra[rc] = extra.get(rc, 0.0) + float(m2)
    flow = hydrology.flow_accumulation(rg, blocked=blocked, extra=extra)
    return Ground(elev=rg, flow=flow, walls=walls,
                  wall_grid=hydrology.blocked_grid(rg["rows"], rg["cols"],
                                                   blocked),
                  catch=catch, catchers=catchers, paved=paved)


# ── geometry ───────────────────────────────────────────────────────────────

def _metres(a: tuple, b: tuple) -> float:
    kx = _M_PER_DEG * math.cos(math.radians((a[0] + b[0]) / 2.0))
    return math.hypot((b[1] - a[1]) * kx, (b[0] - a[0]) * _M_PER_DEG)


def direction(a: tuple, b: tuple) -> str:
    """The compass word from ``a`` to ``b`` (``(lat, lng)``)."""
    kx = _M_PER_DEG * math.cos(math.radians(a[0]))
    bearing = math.degrees(math.atan2((b[1] - a[1]) * kx,
                                      (b[0] - a[0]) * _M_PER_DEG)) % 360.0
    return _DIRS[int((bearing + 22.5) // 45) % 8]


def exit_side(lot: list, p_in: tuple, p_out: tuple,
              street: Optional[float]) -> str:
    """Which side of the lot the water leaves by: :data:`TO_STREET`,
    :data:`OUT_BACK`, or the compass word of a side, when the street's
    bearing (degrees from north, from the lot toward it) is known; ``""``
    when it is not. ``lot`` is ``[(lat, lng)]``."""
    if street is None or not lot or len(lot) < 3:
        return ""
    lat0 = sum(p[0] for p in lot) / len(lot)
    lng0 = sum(p[1] for p in lot) / len(lot)
    kx = _M_PER_DEG * math.cos(math.radians(lat0))

    def xy(p):
        return ((p[1] - lng0) * kx, (p[0] - lat0) * _M_PER_DEG)

    a0, a1 = xy(p_in), xy(p_out)
    best = None
    pts = [xy(p) for p in lot]
    for b0, b1 in zip(pts, pts[1:] + pts[:1]):
        # Where the step crosses this edge, if it does.
        d = (a1[0] - a0[0]) * (b1[1] - b0[1]) - (a1[1] - a0[1]) * (b1[0]
                                                                   - b0[0])
        if abs(d) < 1e-12:
            continue
        t = ((b0[0] - a0[0]) * (b1[1] - b0[1])
             - (b0[1] - a0[1]) * (b1[0] - b0[0])) / d
        u = ((b0[0] - a0[0]) * (a1[1] - a0[1])
             - (b0[1] - a0[1]) * (a1[0] - a0[0])) / d
        if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
            if best is None or t < best[0]:
                best = (t, b0, b1)
    if best is None:
        return ""
    _t, b0, b1 = best
    nx, ny = b1[1] - b0[1], -(b1[0] - b0[0])
    mx, my = (b0[0] + b1[0]) / 2.0, (b0[1] + b1[1]) / 2.0
    if nx * mx + ny * my < 0:                 # away from the lot's middle
        nx, ny = -nx, -ny
    out = math.degrees(math.atan2(nx, ny)) % 360.0
    diff = abs((out - float(street) + 180.0) % 360.0 - 180.0)
    if diff <= 45.0:
        return TO_STREET
    if diff >= 135.0:
        return OUT_BACK
    return _DIRS[int((out + 22.5) // 45) % 8]


# ── the walk ───────────────────────────────────────────────────────────────

def _border(elev, rc) -> bool:
    return rc[0] in (0, elev["rows"] - 1) or rc[1] in (0, elev["cols"] - 1)


def _neighbours(ground: Ground, rc: tuple):
    rows, cols = ground.elev["rows"], ground.elev["cols"]
    r, c = rc
    for dr, dc in ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1),
                   (0, -1), (-1, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and \
                hydrology.passable(ground.wall_grid, r, c, dr, dc):
            yield (nr, nc)


def off_the_wall(ground: Ground, rc: tuple) -> Optional[tuple]:
    """``rc``, or the nearest cell nothing stands on (a landing drawn just
    inside a footprint drawn a little large)."""
    return _free_near(ground.walls, ground.elev["rows"], ground.elev["cols"],
                      rc)


def wet_cells(ground: Ground, upslope_m2: float) -> set:
    """The routing cells where the water stands or gathers: a basin deeper
    than ``hydrology.PONDING_MIN_DEPTH_M`` (a pocket closed off on every side
    is left out: how it drains is not known), or a draw through which the
    water of ``upslope_m2`` of ground runs. Plan My Yard's wet ground
    (``zoning``)."""
    flow = ground.flow
    sealed = flow.get("sealed") or set()
    rows, cols = ground.elev["rows"], ground.elev["cols"]
    return {(r, c) for r in range(rows) for c in range(cols)
            if (flow["ponding"][r][c] and (r, c) not in sealed)
            or flow["accum"][r][c] >= upslope_m2}


def _wall_near(ground: Ground, rc: tuple) -> str:
    step = float(ground.elev.get("step_m") or 1.0)
    k = max(1, int(math.ceil(AGAINST_M / step)))
    best = None
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            words = ground.walls.get((rc[0] + i, rc[1] + j))
            d = i * i + j * j
            if words and (best is None or d < best[0]):
                best = (d, words)
    return best[1] if best else ""


def _wall_beside(ground: Ground, rc: tuple) -> str:
    """What stands nearest ``rc`` within :data:`AGAINST_M` (at least one
    step), measured straight, ``""`` when nothing does."""
    step = float(ground.elev.get("step_m") or 1.0)
    reach = max(AGAINST_M, step)
    k = max(1, int(reach / step + 1e-9))
    best = None
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            d = (i * i + j * j) * step * step
            if d > reach * reach + 1e-9:
                continue
            words = ground.walls.get((rc[0] + i, rc[1] + j))
            if words and (best is None or d < best[0]):
                best = (d, words)
    return best[1] if best else ""


def _pool_bottom(ground: Ground, rc: tuple) -> list:
    """The cells from ``rc`` down to the bottom of the pool it is in, on the
    ground's own heights (the filled surface is level there)."""
    grid, pond = ground.elev["grid"], ground.flow["ponding"]
    out = []
    while True:
        best = rc
        for n in _neighbours(ground, rc):
            if pond[n[0]][n[1]] and grid[n[0]][n[1]] < \
                    grid[best[0]][best[1]] - 1e-9:
                best = n
        if best == rc:
            return out
        out.append(best)
        rc = best


def _along_line(line: list, here: tuple) -> list:
    """The points of ``line`` from the one nearest ``here`` to its end."""
    best = None
    for i, (a, b) in enumerate(zip(line, line[1:])):
        kx = _M_PER_DEG * math.cos(math.radians(a[0]))
        ax, ay = 0.0, 0.0
        bx, by = (b[1] - a[1]) * kx, (b[0] - a[0]) * _M_PER_DEG
        px, py = (here[1] - a[1]) * kx, (here[0] - a[0]) * _M_PER_DEG
        d2 = bx * bx + by * by
        t = 0.0 if d2 <= 1e-12 else max(0.0, min(1.0, (px * bx + py * by)
                                                  / d2))
        d = math.hypot(px - t * bx, py - t * by)
        if best is None or d < best[0]:
            best = (d, i, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    _d, i, on = best
    return [on] + list(line[i + 1:])


def _run(ground: Ground, rc: tuple, start: tuple, lot, street,
         used: set, overflow_ok: bool = True) -> dict:
    elev = ground.elev
    rec = ground.flow["receivers"]
    pond = ground.flow["ponding"]
    path = [start]
    length = 0.0
    seen = {rc}
    crosses: list = []
    carried: list = []
    beside: dict = {}                 # what it runs along: metres
    ends, caught, against, exit_, overflow = RUNS_ON, "", "", "", None

    def go(p):
        nonlocal length
        length += _metres(path[-1], p)
        path.append(p)

    def out(p) -> bool:
        """Goes to ``p`` and ends where that is off the lot, by which side."""
        nonlocal ends, exit_
        if lot is None or in_ring(*p, lot):
            return False
        ends, exit_ = LEAVES, exit_side(lot, path[-1], p, street)
        go(p)
        return True

    while True:
        words = ground.paved.get(rc)
        if words and words not in crosses:
            crosses.append(words)
        idx = ground.catch.get(rc)
        if idx is not None and idx not in used:
            cat = ground.catchers[idx]
            if cat.line:                          # a swale that falls
                used.add(idx)
                before = length
                for p in _along_line(cat.line, path[-1]):
                    go(p)
                carried.append((cat.words, round(length - before, 1)))
                nxt = hydrology.cell_at(elev, *path[-1])
                if nxt is None:
                    ends = LEAVES
                    break
                if lot is not None and not in_ring(*path[-1], lot):
                    exit_ = exit_side(lot, path[-2], path[-1], street)
                    ends = LEAVES
                    break
                nxt = off_the_wall(ground, nxt)
                if nxt is None:
                    ends = POOLS
                    break
                rc = nxt
                seen.add(rc)
                continue
            ends, caught = CAUGHT, cat.words
            if overflow_ok and cat.overflows:
                overflow = _overflow(ground, rc, idx, lot, street, used)
            break
        if pond[rc[0]][rc[1]]:
            for cell in _pool_bottom(ground, rc):
                p = hydrology.cell_latlng(elev, *cell)
                if out(p):                  # the gutter of the street (F478)
                    break
                go(p)
                rc = cell
            if ends != LEAVES:
                against = _wall_near(ground, rc)
                ends = AGAINST if against else POOLS
            break
        nxt = rec[rc[0]][rc[1]]
        if nxt is None:
            ends = LEAVES if _border(elev, rc) else POOLS
            break
        if nxt in seen:
            ends = POOLS
            break
        seen.add(nxt)
        p = hydrology.cell_latlng(elev, *nxt)
        if out(p):
            break
        stride = _metres(path[-1], p)
        go(p)
        rc = nxt
        thing = _wall_beside(ground, rc)
        if thing:
            beside[thing] = beside.get(thing, 0.0) + stride
        if length >= MAX_PATH_M:
            break
    along = [(thing, round(metres, 1)) for thing, metres in
             sorted(beside.items(), key=lambda kv: -kv[1])
             if metres >= ALONG_MIN_M]
    return {"path": path, "ends": ends, "caught_by": caught,
            "against": against, "exit": exit_, "crosses": crosses,
            "carried": carried, "along": along, "overflow": overflow,
            "length_m": length, "end_cell": rc}


def _overflow(ground: Ground, rc: tuple, idx: int, lot, street,
              used: set) -> Optional[dict]:
    """Where a full rain garden or pond spills: down its own cells on the
    filled surface to the first cell outside it, and on from there. ``None``
    when it has no way out (it sits in a hollow closed on every side)."""
    rec = ground.flow["receivers"]
    seen = {rc}
    while ground.catch.get(rc) == idx:
        nxt = rec[rc[0]][rc[1]]
        if nxt is None or nxt in seen:
            return None
        seen.add(nxt)
        rc = nxt
    start = hydrology.cell_latlng(ground.elev, *rc)
    out = _run(ground, rc, start, lot, street, used | {idx},
               overflow_ok=False)
    out["length_m"] = round(out["length_m"], 1)
    return out


def walk(ground: Optional[Ground], lat: float, lng: float, *,
         lot: Optional[list] = None, street: Optional[float] = None) -> dict:
    """One downspout's water from where it lands, ``(lat, lng)``:
    ``{"path", "ends", "caught_by", "against", "exit", "crosses",
    "carried", "along", "overflow", "length_m", "fall_m"}``; ``along`` is
    ``[(thing, m)]``, what it runs within :data:`AGAINST_M` of for at least
    :data:`ALONG_MIN_M`, longest first. ``lot`` is the lot's
    outline ``[(lat, lng)]``; ``street`` the street's bearing when it is
    known (``src/frontage.py``, told or measured)."""
    out = {"path": [], "ends": UNKNOWN, "caught_by": "", "against": "",
           "exit": "", "crosses": [], "carried": [], "along": [],
           "overflow": None, "length_m": 0.0, "fall_m": 0.0}
    if ground is None:
        return out
    elev = ground.elev
    rc = hydrology.cell_at(elev, lat, lng)
    rc = off_the_wall(ground, rc) if rc is not None else None
    if rc is None:
        return out
    got = _run(ground, rc, (lat, lng), lot, street, set())
    end = got.pop("end_cell")
    grid = elev["grid"]
    fall = float(grid[rc[0]][rc[1]]) - float(grid[end[0]][end[1]])
    depth = float(ground.flow["depth"][end[0]][end[1]])
    got["length_m"] = round(got["length_m"], 1)
    got["fall_m"] = round(max(0.0, fall), 2)
    stands = got["ends"] in (POOLS, AGAINST) and depth >= MIN_FALL_M
    if got["ends"] != CAUGHT and not stands and fall < MIN_FALL_M:
        return dict(out, ends=FLAT, fall_m=round(max(0.0, fall), 2))
    return got
