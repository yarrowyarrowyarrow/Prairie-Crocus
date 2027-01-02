"""
src/scene_drives.py: how a driveway reaches the road (V5.37, F581).

Design principle P9 (uncertainty is a feature: never false precision). See
docs/DESIGN_PHILOSOPHY.md.

A person draws their driveway up to the lot line, because that is where their
yard ends. The car does not stop there. Between the line and the road lie the
City's sidewalk and its strip of grass, and in 3D the drive ended at that grass:
in July a lawn to drive over, in January a bank of snow.

So where a driveway comes to the outline it goes on, straight, as wide as it is,
to the asphalt. Past a sidewalk it is the City's, a concrete strip over the
boulevard; where there is none, as on a lane behind, what the drive is made of
goes on. Nothing is supposed by it but that it is a driveway. One that stops
inside the yard is a pad, and ends where it was drawn; so does one with no street
in front of it, or with a building in its way.

**A neighbour's garage door has a way to the road as well.** The door is there by
rule since V5.36, a garage being recorded, and every one of 72 front garages
looked at on the satellite picture (24 each in Windermere, Rutherford and
Terwillegar) has a driveway before it. It is drawn as quietly as the walk, only
where the way is open, and is counted in nothing. **The person's own garage gets
none by rule**: their map would not show it, and the 3D shows what the map does.
The scan offers them the one it guesses (``src/driveway.py``).

**And a neighbour's front door has its walk** (V5.40, F586), where a garage's side
wall, a porch or an entry says where it runs (``src/front_walk.py``, which offers
the person theirs by the same rule): along the garage into the driveway, or
straight out to the sidewalk. Elsewhere the door stands at the lawn, as it did.

What it adds to the scene's ``street`` (:func:`src.scene_site.street`), laid by
``html/scene3d/02u-street.js`` in the sidewalk's look:

* ``crossings``: ``[{ring, at: [x, y, ux, uy], width_m}]``, strips of concrete,
  two side by side where a drive is two slabs wide, and a walk one a stretch.
  ``at``: where the strip's middle line begins and which way it runs.
* ``lips``: ``[{kind, ring}]``, where what is laid in the yard ends against a
  ``sidewalk`` (or a crossing) or the ``road``. Paving lies a little over the
  lawn and those do not, so from low down a line of grass showed under its end;
  what it ends against goes on in under it.

And a drive has a longer ``ring`` among the ``surfaces`` where it goes on as
itself, or was drawn a little short of the lot line, as most are by a hand.

Qt-free, DB-free, network-free, in scene metres. Needs shapely; without it there
are none. What it works out is kept: no year and no month moves any of it.
"""

from __future__ import annotations

import math
from functools import lru_cache

from src.log import get_logger

_log = get_logger(__name__)

#: The least width a car comes in by, and the most that is one drive, metres.
LEAST_M, MOST_M = 1.8, 12.0
#: A drive ends at the outline when it stops no farther short of it than this.
SHORT_M = 0.8
#: The farthest the road may be from the outline, and from a neighbour's door.
REACH_M, DOOR_REACH_M = 16.0, 24.0
#: How much wider than its door a drive is, each side.
BESIDE_M = 0.3
#: Two doors this near each other, or nearer, share one.
TOGETHER_M = 1.5
#: Concrete is poured in two strips from this width up (``SLAB_M``, 02h-groundlook.js).
TWO_M = 2.2
#: How far a walk or a road goes in under what ends against it.
LIP_M = 0.35
#: Less than this of a strip is no crossing, m².
LEAST_M2 = 0.5


def add(site: dict, drawn: list, plants: list, boundary_xy) -> None:
    """Put the ``crossings`` and ``lips`` into ``site["street"]``, and give a
    drive that goes on as itself its longer ring. ``drawn``: the scene's
    buildings with their doors (``scene_parts.finish``); ``plants``: its plants,
    for the trees that stood there before."""
    street = site.get("street")
    if not street or not boundary_xy or len(boundary_xy) < 3:
        return
    from src.scene_seams import PAVED
    drives = [s for s in site.get("surfaces") or ()
              if s.get("driven") and not s.get("base") and not s.get("lift_m")
              and len(s["ring"]) >= 3]
    try:
        crossings, longer, lips = _worked_out(
            _flat(boundary_xy),
            _rings(street.get("asphalt") or [street.get("road")]),
            # The yard's own stretch of sidewalk, and how that goes on.
            _rings([street.get("sidewalk")]),
            tuple((_flat(w["points"]), float(w["width_m"]))
                  for w in street.get("walks") or ()),
            _rings([s["ring"] for s in drives]),
            *_doors(drawn),
            _rings([b["ring"] for b in drawn if b.get("kind") != "canopy"]),
            tuple((p["x"], p["y"]) for p in plants
                  if p.get("existing") and p.get("plant_type") == "tree"),
            # (Up to the line by what fills a seam as well, scene_seams.py.)
            _rings([s["ring"] for s in site.get("surfaces") or ()
                    if s["kind"] in PAVED and not s.get("lift_m")]))
    except Exception:                                       # noqa: BLE001
        # shapely refuses a shape now and then, and a yard without its ways out
        # to the road is still a yard: without a scene there is none to see.
        _log.exception("no driveway's way out to the road was worked out")
        return
    for which, ring in longer:
        drives[which]["ring"] = [list(p) for p in ring]
    if crossings:
        street["crossings"] = [
            {"ring": [list(p) for p in ring], "at": list(at), "width_m": wide}
            for ring, at, wide in crossings]
    if lips:
        street["lips"] = [{"kind": kind, "ring": [list(p) for p in ring]}
                          for kind, ring in lips]


def _flat(ring) -> tuple:
    return tuple((round(float(p[0]), 2), round(float(p[1]), 2)) for p in ring)


def _rings(rings) -> tuple:
    return tuple(_flat(r) for r in rings if r and len(r) >= 3)


def _doors(drawn: list) -> tuple:
    """The neighbours' garage doors, ``(x, y, out x, out y, width, house)``, those
    beside each other in one wall as one; and their front doors, ``(x, y, out x,
    out y, shown, house)``, from where one steps up to each. ``house``: whose."""
    from src.scene_parts import steps_up
    garages, fronts, house, last = [], [], 0, None
    for bld in drawn:
        if bld.get("own") is not False:
            continue                            # the person's, or nobody can say
        # (The parts of a house come one after the other, each with all its ring.)
        house += bld.get("outline") is None or bld["outline"] != last
        last = bld.get("outline")
        runs: list = []                         # [x, y, nx, ny, from, to] along it
        for door in bld.get("doors") or ():
            if door.get("kind") == "front":
                fronts.append((*(round(float(v), 3) for v in steps_up(
                    bld, door, drawn)), bool(door.get("shown")), house))
            if door.get("kind") != "garage":
                continue
            x, y, nx, ny = door["at"]
            half = float(door["w"]) / 2.0
            for run in runs:
                px, py, ox, oy, lo, hi = run
                along = (x - px) * -oy + (y - py) * ox
                if ((nx, ny) == (ox, oy)
                        and abs((x - px) * ox + (y - py) * oy) < BESIDE_M
                        and lo - TOGETHER_M < along + half
                        and along - half < hi + TOGETHER_M):
                    run[4:] = [min(lo, along - half), max(hi, along + half)]
                    break
            else:
                runs.append([x, y, nx, ny, -half, half])
        for x, y, nx, ny, lo, hi in runs:
            mid = (lo + hi) / 2.0
            garages.append((*(round(float(v), 3) for v in (
                x - ny * mid, y + nx * mid, nx, ny, hi - lo)), house))
    return tuple(garages), tuple(fronts)


@lru_cache(maxsize=8)
def _worked_out(lot: tuple, roads: tuple, sidewalk: tuple, walks: tuple,
                drives: tuple, doors: tuple, fronts: tuple, solid: tuple,
                trunks: tuple, laid: tuple) -> tuple:
    """``(crossings, longer, lips)``: ``((ring, at, width), …)``, ``((which of
    drives, its ring), …)`` and ``((kind, ring), …)``."""
    try:
        from shapely.geometry import LineString, Point, Polygon
        from shapely.ops import unary_union
    except ImportError:                                     # pragma: no cover
        return (), (), ()
    yard = Polygon(lot).buffer(0)
    road = unary_union([Polygon(r).buffer(0) for r in roads])
    walk = unary_union([Polygon(r).buffer(0) for r in sidewalk] + [
        LineString(line).buffer(wide / 2, cap_style=2)
        for line, wide in walks if len(line) > 1])
    if yard.is_empty or road.is_empty:
        return (), (), ()
    walls = [Polygon(r).buffer(0) for r in solid]
    strips, longer = [], []
    for which, ring in enumerate(drives):
        drive = Polygon(ring).buffer(0)
        goes = _way_out(drive, yard, road, walls)
        if goes is None:
            continue
        way, at, wide = goes
        past = way.difference(yard).difference(drive)
        if past.intersection(walk).area > LEAST_M2:
            strips += _slabs(past, at, wide)
            way = way.intersection(yard)
        if way.difference(drive).area < 0.02 * wide:
            continue                                        # drawn that far itself
        whole = unary_union([drive, way]).simplify(0.02)
        if whole.geom_type == "Polygon" and not whole.interiors:
            longer.append((which, tuple(_corners(whole))))
    feet, theirs = [Point(p) for p in trunks], {}
    for x, y, nx, ny, door, house in doors:
        wide = door + 2 * BESIDE_M
        way = _reach(x, y, nx, ny, wide / 2, DOOR_REACH_M, road, walls)
        # A strip over the person's own yard would be one on their map.
        if way is None or way.intersection(yard).area > 0.1 * way.area:
            continue
        under = way.buffer(-0.4)
        if any(under.contains(p) for p in feet):
            continue
        theirs.setdefault(house, []).append(way)
        strips += _slabs(way.difference(yard), (x, y, nx, ny), wide)
    strips += _walks(fronts, theirs, walls, road, walk, yard, feet)
    # (To the centimetre a strip's own corners can cross each other.)
    beside = unary_union([walk, *(Polygon(r).buffer(0)
                                  for r, _at, _w in strips)])
    lips: list = []
    for kind, under in (
            ("sidewalk", beside.buffer(LIP_M).intersection(yard)),
            ("road", road.buffer(LIP_M).difference(unary_union([road, beside])))):
        for ring in (*laid, *(ring for _which, ring in longer)):
            paved = Polygon(ring).buffer(0)
            lips += [(kind, tuple(_corners(p))) for p in _polygons(
                paved.intersection(under)) if p.area > 0.02 and not p.interiors]
            under = under.difference(paved)
    return tuple(strips), tuple(longer), tuple(lips)


def _walks(fronts: tuple, theirs: dict, walls: list, road, sidewalk, yard,
           feet) -> list:
    """The neighbours' front walks, in the strips they are poured in. ``theirs``:
    each house's driveways."""
    from shapely.geometry import MultiPoint, Polygon
    from shapely.ops import clip_by_rect, unary_union
    from src import front_walk
    boxes, trees, out = [w.bounds for w in walls], MultiPoint(feet), []
    far, aside = front_walk.MOST_M + 2.0, front_walk.ASIDE_M + 1.0
    for x, y, nx, ny, shown, house in fronts:
        drives = unary_union(theirs.get(house) or [Polygon()])
        if drives.is_empty and not shown:
            continue
        # Only what lies before this door: a block has a street and a hundred
        # walls, and every one of them was looked at from each of its doors.
        xs, ys = zip(*((x + a * nx - c * ny, y + a * ny + c * nx)
                       for a in (-1.0, far) for c in (-aside, aside)))
        here = (min(xs), min(ys), max(xs), max(ys))
        street = unary_union([clip_by_rect(g, *here) for g in (road, sidewalk)])
        near = unary_union([
            clip_by_rect(w, *here) for w, (x0, y0, x1, y1) in zip(walls, boxes)
            if x0 < here[2] and x1 > here[0] and y0 < here[3] and y1 > here[1]])
        walk = front_walk.way((x, y, nx, ny), shown, near, drives, street)
        cut = walk and front_walk.laid(walk, unary_union([street, drives]))
        if (not cut or cut.intersection(yard).area > 0.1 * cut.area
                or cut.intersects(trees)):
            continue
        for ring, at in front_walk.pieces(walk):
            out += [(tuple(_corners(p)), tuple(round(v, 3) + 0.0 for v in at),
                     walk.width) for p in _polygons(
                         Polygon(ring).intersection(cut).difference(yard))
                    if p.area > 0.1 and not p.interiors]
    return out


def _way_out(drive, yard, road, walls):
    """``(the strip from inside a drive's end to the road, (x, y, ux, uy), how
    wide)``, or ``None`` where it does not come to the outline, or no road it
    could go out to lies beyond. A drive has more ends than one: it is the one
    that leads away from the building it stands against, and straight on (a
    strip that slants across an end is a wider one)."""
    if drive.is_empty or drive.geom_type != "Polygon":
        return None
    near = min(walls, key=drive.distance, default=None)
    if near is not None and near.distance(drive) > 1.0:
        near = None
    best = None
    for ux, uy in _bearings(drive):
        end = _end(drive, ux, uy)
        if end is None:
            continue
        x, y, wide = end
        way = _reach(x, y, ux, uy, wide / 2, REACH_M + 3.0, road, walls)
        if way is None:
            continue
        past = way.difference(yard).difference(drive).area
        short = way.intersection(yard).difference(drive).area
        if short > SHORT_M * wide or past > REACH_M * wide:
            continue
        away = 0.0
        if near is not None:
            c = near.centroid
            away = (((x - c.x) * ux + (y - c.y) * uy)
                    / (math.hypot(x - c.x, y - c.y) or 1.0))
        score = 10.0 * away - wide - 0.2 * past / wide
        if best is None or score > best[0]:
            best = (score, way, (x, y, ux, uy), wide)
    return best and best[1:]


def _bearings(drive) -> list:
    """The ways a drive may run: along each side of it, both ways, and of the
    box it fits in (one with a bend in it runs as its last stretch does)."""
    out: list = []
    for ring in (drive.minimum_rotated_rectangle.exterior.coords,
                 drive.exterior.coords):
        for (ax, ay), (bx, by) in zip(ring, ring[1:]):
            run = math.hypot(bx - ax, by - ay)
            if run < 0.8:
                continue
            for s in (1, -1):
                u = (s * (bx - ax) / run, s * (by - ay) / run)
                if all(u[0] * v[0] + u[1] * v[1] < 0.999 for v in out):
                    out.append(u)
    return out


def _end(drive, ux: float, uy: float):
    """A place in the middle of a drive, a step in from its end toward ``(ux,
    uy)``, and how wide it is there; ``None`` where that is no car's width."""
    from shapely.geometry import LineString
    along = [x * ux + y * uy for x, y in drive.exterior.coords]
    across = [y * ux - x * uy for x, y in drive.exterior.coords]
    top, deep = max(along), max(along) - min(along)
    best = None
    # (Its end may lie askew to it: a little farther in it is as wide as it gets.)
    for back in (0.25, 0.5, 1.0, 1.5):
        t = top - min(back, deep / 2)
        line = LineString([(t * ux - c * uy, t * uy + c * ux)
                           for c in (min(across) - 1, max(across) + 1)])
        for part in _lines(drive.intersection(line)):
            (x0, y0), (x1, y1) = part.coords[0], part.coords[-1]
            c0, c1 = sorted((y0 * ux - x0 * uy, y1 * ux - x1 * uy))
            if best is None or c1 - c0 > best[1] - best[0] + 0.05:
                best = (c0, c1, t)
    if best is None or not LEAST_M <= best[1] - best[0] <= MOST_M:
        return None
    c, t = (best[0] + best[1]) / 2, best[2]
    return t * ux - c * uy, t * uy + c * ux, best[1] - best[0]


def _reach(x, y, ux, uy, half, reach, road, walls):
    """The strip from a place out to the road, ``half`` to either side, or
    ``None`` where none is in ``reach`` or a building stands in the way."""
    from shapely.geometry import Polygon

    def strip(to):
        return Polygon([(x + a * ux - c * uy, y + a * uy + c * ux)
                        for a, c in ((0.02, -half), (to, -half),
                                     (to, half), (0.02, half))])
    whole, start = strip(reach), strip(0.1)
    if not whole.intersects(road):
        return None
    way = [p for p in _polygons(whole.difference(road))
           if p.intersection(start).area > 0.01]
    # It has to come to the road from side to side, or it runs on beside its end.
    if len(way) != 1 or max((px - x) * ux + (py - y) * uy
                            for px, py in way[0].exterior.coords) > reach - 0.05:
        return None
    inner = way[0].buffer(-0.1)
    if any(w.intersection(inner).area > 0.05 for w in walls):
        return None
    return way[0]


def _slabs(way, at: tuple, wide: float) -> list:
    """``way`` as the strips it is poured in: one, or two side by side."""
    from shapely.geometry import Polygon
    x, y, ux, uy = at
    n, out = 2 if wide >= TWO_M else 1, []
    for k in range(n):
        lo, hi = (wide * ((k + i) / n - 0.5) for i in (0, 1))
        mid, far = (lo + hi) / 2, DOOR_REACH_M + 10.0
        half = Polygon([(x + a * ux - c * uy, y + a * uy + c * ux)
                        for a, c in ((-5, lo - 0.01), (far, lo - 0.01),
                                     (far, hi + 0.01), (-5, hi + 0.01))])
        out += [(tuple(_corners(p)),
                 tuple(round(v, 3) + 0.0 for v in (x - mid * uy, y + mid * ux, ux, uy)),
                 round(wide / n, 2))
                for p in _polygons(way.intersection(half))
                if p.area >= LEAST_M2 / 2 and not p.interiors]
    return out


def _polygons(g) -> list:
    if g.geom_type == "Polygon":
        return [] if g.is_empty else [g]
    return [p for part in getattr(g, "geoms", ()) for p in _polygons(part)]


def _lines(g) -> list:
    if g.geom_type == "LineString":
        return [] if g.is_empty else [g]
    return [ln for part in getattr(g, "geoms", ()) for ln in _lines(part)]


def _corners(p) -> list:
    """A polygon's outline, open, to the centimetre."""
    ring = [(round(x, 2), round(y, 2)) for x, y in p.exterior.coords[:-1]]
    return [q for i, q in enumerate(ring) if q != ring[i - 1]]
