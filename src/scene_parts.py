"""
src/scene_parts.py — a building as the 3D draws it: each part of it at its own
height, and its doors (V5.36, F579 and F580;
``docs/plans/V5.36-a-garage-a-porch-and-a-front-door.md``).

Design principle P2 (the best designs disappear into their context) — see
docs/DESIGN_PHILOSOPHY.md. Most of a scene reads a building as one outline at
one height, and is to go on doing so: whose it is and its paint, the lawn's
seams, which of them is the house. So ``build_scene`` keeps with each building
what its roof was read as (:func:`told`), and hands the list to :func:`finish`
once that has been worked out. What comes back is what is *drawn*, and what a
neighbour looks up at from the street (``scene_views.street_view``).

A building with low parts (``src/house_parts.py``) comes back as several records
in place of one, the house first, each with its own ``ring``, ``height_m``,
``roof`` and ``windows``, and with

* ``outline``: the whole building's ring. All of its parts stand on one level,
  that of the highest ground round it, as the whole of it did;
* ``corners``, but on a porch: for each corner of its ring, how high over that
  level the board on it starts: 0 at the house's own corners, which are seen
  under a porch's roof too, the low roof's height where a part with walls is
  built against one, ``None`` where a part meets the house;
* ``nooks``, on a low part with walls: the inside corners where one of them comes
  up against another of the house's, ``[[x, y, ux, uy, vx, vy, high], …]``: the
  place, the way each of the two walls goes from it, and how high the lower is;
* ``part``, on all but the house itself: ``"garage"``, ``"porch"`` or
  ``"room"`` (``src/house_doors.py``). A porch has no walls: ``posts``
  (``[[x, y], …]``), ``beams`` (``[[ax, ay, bx, by], …]``, the sides it is open
  on), ``floor`` (metres over that level) and ``step`` (``[x, y, nx, ny]``),
  where one comes up to it.

And any building may have ``doors``, by rule: ``[{"kind": "garage" | "front" |
"garden", "at": [x, y, nx, ny], "w", "h"}, …]``, ``at`` its middle on the wall and
the way out. A front door has its ``sill``, metres over that level, ``"porch":
True`` where a porch is before it, and ``"shown": True`` where the house or a path
shows where it is (``house_doors.Door``). One that opens on to a deck that stands
at a height (``src/decks.py``, V5.42) has ``"deck": True``: its sill is that
deck's floor, which the viewer knows. And ``floors`` says of such a deck's wall
which of its windows are up with the floor in there (``decks.floors``).

Nothing of it depends on the month or the hour, and ``build_scene`` runs at every
step of a slider: what a design's buildings come to is kept (:func:`_drawn`), and
what it gives is shared. Qt-free, DB-free and network-free.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Optional

from src import (
    decks, house_doors, house_parts, scene_house, scene_roofs, yard_kinds,
)
from src.frontage import boundary_ring, house_of
from src.geometry import in_ring, ring_bbox, signed_area
from src.lidar_features import ROOF_KEYS
from src.projection import metres_per_deg

#: What a record keeps under until :func:`finish` has read it.
TOLD = "_told"
#: How far a low roof runs into the wall of the house it stands against, metres;
#: and, where it comes higher than that wall, at most on under the house's roof.
INTO_WALL_M, INTO_ROOF_M = 0.05, 6.0
#: Two low roofs side by side meet where their eaves are no further apart than
#: this in height, metres: a lower one than that runs on under the other's.
MEET_M = 0.35
#: A porch's posts: how far in from its edge, and the most from one to the next.
POST_IN_M, POSTS_APART_M = 0.12, 3.2
#: Where nothing of the roads is on record, the lane behind runs this far off
#: the yard's back line, metres (its middle): a garage there is driven into from
#: behind, as in the older neighbourhoods.
LANE_OFF_M, LANE_RUN_M = 3.0, 150.0
#: A path is asked whether it comes to a house where it is this near it, metres,
#: and a bed whether it lies before one.
PATH_NEAR_M = 6.0
#: A yard's own doors go by no building farther than this from its outline, metres.
NEAR_YARD_M = 5.0
#: A corner of a part is one of the house's own this near it, metres.
AT_CORNER_M = 0.15
#: What is over a front door under a porch, to its ceiling, metres: the casing and
#: a hand; its sill there is no lower than this, and so much over the floor.
OVER_DOOR_M, LEAST_SILL_M, SILL_UP_M = 0.13, 0.14, 0.04


def told(props: dict, proj) -> dict:
    """What a building's record starts with: how the survey saw its roof
    (``scene_site.add_roofs`` spends that), and for :func:`finish` the same
    again, its low parts in metres and what a person said it is."""
    seen = {k: props[k] for k in ROOF_KEYS
            if k in props and k != house_parts.KEY}
    use = props.get("building")
    use = use if use in (yard_kinds.HOUSE, yard_kinds.GARAGE,
                         yard_kinds.SHED) else ""
    return dict(seen, small_roof=use == yard_kinds.SHED, **{TOLD: {
        "seen": seen, "use": use, "low": house_parts.in_metres(
            props.get(house_parts.KEY), proj.to_xy)}})


def finish(buildings: list, project: dict, proj, boundary_xy: Optional[list],
           site: dict) -> list:
    """The scene's buildings as they are drawn, as the module's docstring says.
    ``site``: ``scene_site.site_fields``' answer."""
    kept = [bld.pop(TOLD, None) or {} for bld in buildings]
    if all(bld.get("kind") == "canopy" for bld in buildings):
        return buildings
    # Of several buildings in the outline one is the house.
    mine = house_of(boundary_xy, [
        b["ring"] for b in buildings if b.get("own")
        and b.get("kind") != "canopy"])
    rows = tuple(
        (None if bld.get("kind") == "canopy" else (
            _flat(bld["ring"]), float(bld["height_m"]), bld.get("own"),
            bool(bld.get("own")) and bld["ring"] is not mine,
            t.get("use", ""), tuple(sorted(t.get("seen", {}).items())),
            tuple((_flat(p["ring"]), p["height_m"], p["eave_m"],
                   tuple(p["falls"])) for p in t.get("low", ()))))
        for bld, t in zip(buildings, kept))
    drawn = _drawn(rows, _ways(project, proj, boundary_xy, site),
                   tuple(scene_house.doors(project, proj)),
                   *_ground(buildings, project, proj), decks.built_up(site))
    out = []
    for bld, bodies in zip(buildings, drawn):
        out += [dict(bld, **body) for body in bodies] or [bld]
    return out


def doors_of(project: dict, street: str = "") -> list:
    """The doors by rule of a design's own buildings, for whoever keeps the way
    to them clear (the beds the app lays) or offers one (``src/driveway.py``,
    ``src/front_walk.py``): ``[{"kind", "lat", "lng", "bearing", "width_m"},
    …]``, ``bearing`` the way out; a front door's with ``shown``
    (``house_doors.Door``) and ``step``, the lat, lng and bearing of where one
    steps up to it. Read off the scene, so that they are where the 3D draws
    them. ``street``: its side, as told. And where stairs come down from a deck
    (``src/decks.py``): ``"stairs"``, with ``run_m``, how far out they reach."""
    from src.projection import Projector
    from src.scene_contract import build_scene
    ring = boundary_ring(project)
    if len(ring) < 3:
        return []                       # nobody can say which buildings are its own
    props, near = dict(project.get("properties") or {}), decks.round_boxes(project)
    if street:
        props["site_config"] = dict(props.get("site_config") or {},
                                    street_side=street)
    scene = build_scene(dict(project, properties=props, features=[
        f for f in project.get("features") or [] if _counts(f, ring, near)]),
        get_plant=lambda _i: None, wind=False)
    proj = Projector(scene["origin"]["lat"], scene["origin"]["lng"])
    out = []
    for deck in scene["surfaces"]:
        if deck.get("stairs"):
            lat, lng, bearing = _on_earth(proj, deck["stairs"][:4])
            out.append({"kind": "stairs", "lat": lat, "lng": lng,
                        "bearing": bearing, "width_m": deck["stairs"][4],
                        "run_m": round(decks.run_m(deck["lift_m"]), 2)})
    for bld in scene["buildings"]:
        for door in bld.get("doors", ()) if bld.get("own") else ():
            if door["kind"] == "garden":
                continue                                # (its deck is before it)
            lat, lng, bearing = _on_earth(proj, door["at"])
            out.append({"kind": door["kind"], "lat": lat, "lng": lng,
                        "bearing": bearing, "width_m": door["w"]})
            if door["kind"] == "front":
                out[-1].update(
                    shown=bool(door.get("shown")), step=_on_earth(
                        proj, steps_up(bld, door, scene["buildings"],
                                       scene["surfaces"])))
    return out


def _on_earth(proj, at) -> tuple:
    """A place in a scene and the way it looks, as ``(lat, lng, bearing)``."""
    x, y, nx, ny = at
    return (*proj.to_latlng(x, y), math.degrees(math.atan2(nx, ny)) % 360.0)


def steps_up(bld: dict, door: dict, drawn: list, areas=()) -> tuple:
    """Where one steps up to a front ``door`` of ``bld``, ``(x, y, out x, out
    y)``: its own place, or the edge of the porch before it (another of the
    ``drawn`` rows of that house), or of the deck (one of a scene's ``areas``)."""
    if door.get("deck"):
        for row in areas:
            if row.get("stairs") and decks.before(
                    *door["at"], [(row["ring"], row["lift_m"])]):
                return tuple(row["stairs"][:4])
    if door.get("porch"):
        for row in drawn:
            if row.get("step") and row.get("outline") == bld.get("outline"):
                return tuple(row["step"])
    return tuple(door["at"])


def _counts(feature: dict, yard: list, near: list = ()) -> bool:
    """Whether a yard's own doors go by a thing of its design: no plant but by a
    deck's stairs (``near``, ``decks.round_boxes``), and no building down the
    street (a scan brings a whole block, whose roofs take a second to work
    out)."""
    from src.sun_shade import is_tree
    props = feature.get("properties") or {}
    if props.get("element_type") == "plant" or is_tree(props):
        at = (feature.get("geometry") or {}).get("coordinates") or ()
        return any(len(at) == 2 and s <= at[1] <= n and w <= at[0] <= e
                   for s, w, n, e in near)
    if not yard_kinds.is_building_footprint(props):
        return True
    south, west, north, east = ring_bbox(yard)
    up, over = (NEAR_YARD_M / m for m in metres_per_deg((south + north) / 2))
    return any(s <= north + up and n >= south - up and w <= east + over
               and e >= west - over for s, w, n, e in map(
                   ring_bbox, filter(None, yard_kinds.footprint_rings(feature))))


def _flat(ring) -> tuple:
    return tuple((float(p[0]), float(p[1])) for p in ring)


def _ground(buildings: list, project: dict, proj) -> tuple:
    """``(paths, beds, drives)`` of the design that come near a house of its own:
    a door is where a path comes, and never behind a bed (or a pond); a garage's
    where a driveway ends."""
    from src.scene_site import _flat_areas
    boxes = []
    for bld in buildings:
        if bld.get("own"):
            xs, ys = [p[0] for p in bld["ring"]], [p[1] for p in bld["ring"]]
            boxes.append((min(xs) - PATH_NEAR_M, min(ys) - PATH_NEAR_M,
                          max(xs) + PATH_NEAR_M, max(ys) + PATH_NEAR_M))
    paths, beds, drives = [], [], []
    for f, ring in _flat_areas(project, proj) if boxes else ():
        kind = yard_kinds.kind_of(f)
        into = None if kind is None else paths if kind.key == "path" else (
            drives if kind.key == "driveway" else
            beds if kind.planting == yard_kinds.FILL
            or kind.ground == yard_kinds.WET else None)
        # Its box, and not its corners: a path may pass with none of them near.
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        if into is not None and any(
                min(xs) <= x1 and max(xs) >= x0 and min(ys) <= y1
                and max(ys) >= y0 for x0, y0, x1, y1 in boxes):
            into.append(_flat(ring))
    return tuple(paths), tuple(beds), tuple(drives)


def _ways(project: dict, proj, boundary_xy, site: dict) -> house_doors.Ways:
    """The streets and the lanes: those on record, and where the person said
    which side the street is on and none is on record past it, the one the
    scene draws there."""
    from src.frontage import LANES, roads_in_project
    lines: dict = {True: [], False: []}
    for road in roads_in_project(project):
        line = tuple((round(x, 2), round(y, 2)) for x, y in (
            proj.to_xy(p[1], p[0]) for p in road["line"]))
        lines[(road.get("highway") or "") in LANES].append(line)
    streets, lanes, front = lines[False], lines[True], None
    street = site.get("street")
    if street and boundary_xy:
        turn = math.radians(street["bearing"])
        front = (round(math.sin(turn), 6), round(math.cos(turn), 6))
        strip = street.get("road")
        if strip:
            a, b, c, d = strip[:4]
            nothing = not streets and not lanes
            streets.append((((a[0] + d[0]) / 2, (a[1] + d[1]) / 2),
                            ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)))
            if nothing:
                lanes.append(_behind(boundary_xy, front))
    return house_doors.Ways(tuple(streets), tuple(lanes), front)


def _behind(ring: list, front: tuple) -> tuple:
    """Where a lane behind a yard would run."""
    (fx, fy), (sx, sy) = front, (-front[1], front[0])
    back = min(p[0] * fx + p[1] * fy for p in ring) - LANE_OFF_M
    mid = sum(p[0] * sx + p[1] * sy for p in ring) / len(ring)
    return tuple((round(back * fx + (mid + far) * sx, 2),
                  round(back * fy + (mid + far) * sy, 2))
                 for far in (-LANE_RUN_M, LANE_RUN_M))


# ── a design's buildings, worked out once ────────────────────────────────────

@lru_cache(maxsize=16)
def _drawn(rows: tuple, ways: house_doors.Ways, placed: tuple,
           paths: tuple, beds: tuple, drives: tuple = (), up: tuple = ()) -> tuple:
    """For each of ``rows`` the records it is drawn as: what of each differs
    from the building's own, or nothing where that is drawn as it is."""
    from src.scene_site import roof_for
    houses, roofs = [], []
    for row in rows:
        if row is None:
            houses.append(None)
            roofs.append(None)
            continue
        ring, height, own, second, use, seen, low = row
        got = house_parts.apart(ring, [
            {"ring": r, "height_m": h, "eave_m": e, "falls": f}
            for r, h, e, f in low], height) if low else None
        mains, lows = got or ([list(map(list, ring))], [])
        # The roof over the house alone: its own slopes, its own ridge.
        roof = [roof_for(m, height, dict(seen), use == yard_kinds.SHED)
                for m in mains]
        top = scene_house.wall_top({"height_m": height, "roof": roof[0]})
        houses.append(house_doors.House(ring, tuple(mains), tuple(lows),
                                        height, top, use, own, second))
        roofs.append(roof)
    stand = [h for h in houses if h is not None]
    return tuple(() if house is None else
                 _records(house, roof, stand, ways, list(placed), paths, beds,
                          drives, bool(row[6]), up)
                 for row, house, roof in zip(rows, houses, roofs))


def _records(house, roofs: list, houses: list, ways, placed: list,
             paths: tuple, beds: tuple, drives: tuple, roofless: bool,
             up: tuple = ()) -> tuple:
    """A building's records, or none where it is drawn as it is. ``roofless``:
    low parts were told of it, so ``scene_site.add_roofs`` left it to this.
    ``up``: the yard's decks that stand at a height (``decks.built_up``)."""
    pick = int(round(abs(signed_area(house.ring)) * 10))
    garage, used, front = house_doors.Garage(), (), None
    if house_doors.is_garage(house):
        garage = house_doors.garage_by_itself(
            house, ways, placed, pick, drives if house.own else ())
    elif house_doors.is_house(house):
        garage = house_doors.garage_of_house(
            house, houses, ways, placed, pick, drives if house.own else ())
        used = house_doors.uses(house, garage, ways, placed)
        front = house_doors.front_door(
            house, garage, used, ways, placed, paths if house.own else (),
            beds if house.own else (), pick)
    used = used or ("room",) * len(house.lows)
    doors = list(garage.doors) + ([front] if front else [])
    if house.own is False or not house_doors.is_house(house):
        up = ()
    if up:
        doors += _out_to_decks(house, used, doors, placed, up)
    if not doors and not house.lows and not roofless and not up:
        return ()
    holes = placed + [(d.x, d.y, d.width) for d in doors]
    closed = [low["ring"] for low, use in zip(house.lows, used)
              if use != "porch"]
    porches = [low for low, use in zip(house.lows, used) if use == "porch"]
    lows = _low_roofs(house, roofs[0])

    def over(x, y, walled=False):
        """How high what is built on comes at a place, over the floor;
        ``walled``: what of it has walls."""
        high = []
        for low, roof, use in zip(house.lows, lows, used):
            if walled and use == "porch":
                continue
            rise = scene_roofs.height_at(roof, x, y)
            if rise is not None:
                high.append(low["eave_m"] + rise)
            elif not roof.get("faces") and in_ring(x, y, low["ring"]):
                high.append(low["height_m"])
        return max(high, default=None)

    out = []
    for i, (ring, roof) in enumerate(zip(house.mains, roofs)):
        bld = {"ring": ring, "height_m": house.height, "roof": roof}
        bld["windows"] = scene_house.windows_for(
            bld, holes, before=closed, over=over if lows else None,
            small=None if not lows else False)
        _floors(bld, holes, closed + [m for m in house.mains if m != ring], up)
        if i == 0:
            mine = [_door(d, porches, up) for d in doors if d.part is None]
            if mine:
                bld["doors"] = mine
        out.append(bld)
    for k, (low, roof, use) in enumerate(zip(house.lows, lows, used)):
        bld = {"ring": low["ring"], "height_m": low["height_m"], "roof": roof,
               "part": use, "windows": []}
        others = list(house.mains) + [o["ring"] for o in house.lows
                                      if o is not low]
        if use == "room":
            bld["windows"] = scene_house.windows_for(bld, holes, small=False,
                                                     before=others)
            _floors(bld, holes, others, up)
            mine = [_door(d, (), up) for d in doors if d.part == k]
            if mine:
                bld["doors"] = mine
        elif use == "garage":
            bld["doors"] = [_door(d, ()) for d in doors if d.part == k]
        if use != "porch":
            # (Where its wall comes up against another of the house's.)
            bld["nooks"] = _nooks(low, house, [
                o for o, u in zip(house.lows, used) if o is not low
                and u != "porch"])
        else:
            bld.update(_porch(low, others, front))
            before = next((d for d in out[0].get("doors", ())
                           if d["kind"] == "front"
                           and _before(front, (low,))), None)
            bld["floor"] = round((before["sill"] if before else
                                  scene_house.FLOOR_M) - SILL_UP_M, 2)
        out.append(bld)
    if len(out) > 1:
        whole = [list(p) for p in house.ring]
        for bld in out:
            bld["outline"] = whole
            if bld.get("part") != "porch":
                bld["corners"] = _corners(bld["ring"], whole,
                                          None if bld.get("part") else over)
    return tuple(out)


def _corners(ring: list, whole: list, over) -> list:
    """The boards of one body of a house: :func:`finish`'s ``corners``.
    ``over``: how high what is built on comes at a place, for the house itself;
    ``None`` for a low part."""
    turns = 1 if signed_area([tuple(p) for p in whole]) > 0 else -1
    out = []
    for x, y in ring:
        k = next((i for i, p in enumerate(whole)
                  if math.dist((x, y), p) < AT_CORNER_M), None)
        if k is not None:
            (ax, ay), (bx, by) = whole[k - 1], whole[(k + 1) % len(whole)]
            px, py = whole[k]
            stands_out = turns * ((px - ax) * (by - py)
                                  - (py - ay) * (bx - px)) > 0
            # Where a low part comes up against the house there is none.
            out.append(0.0 if over or stands_out else None)
            continue
        by = [(x + i * 0.05, y + j * 0.05) for i in (-1, 1) for j in (-1, 1)]
        high = [h for p in by if over for h in [over(*p, walled=True)]
                if h is not None]
        porch = over and any(over(*p) is not None for p in by)
        out.append(round(max(high), 2) if high else 0.0 if porch else None)
    return out


def _nooks(low: dict, house, lows: list) -> list:
    """The inside corners of a low part: :func:`finish`'s ``nooks``. ``lows``:
    the house's other low parts that have walls."""
    bodies = [(r, house.top) for r in house.mains] \
        + [(o["ring"], o["eave_m"]) for o in lows]
    out = []
    for wall in scene_house.walls(low["ring"]):
        ends = ((wall.ax, wall.ay, 1), (wall.bx, wall.by, -1))
        for x, y, way in ends:
            ux, uy = way * (wall.bx - wall.ax) / wall.long, \
                way * (wall.by - wall.ay) / wall.long
            for ring, top in bodies:
                for face in scene_house.walls(ring):
                    t, off = face.along(x, y)
                    if abs(off) > 0.1 or not 0.1 < t < face.long - 0.1 \
                            or ux * face.nx + uy * face.ny < 0.7:
                        continue
                    px = x + (wall.nx + ux) * 0.1
                    py = y + (wall.ny + uy) * 0.1
                    if any(in_ring(px, py, r) for r, _top in bodies):
                        continue                 # another part stands in it
                    out.append([round(x, 2), round(y, 2), round(ux, 4),
                                round(uy, 4), round(wall.nx, 4),
                                round(wall.ny, 4),
                                round(min(low["eave_m"], top), 2)])
    return out


def _before(d: house_doors.Door, porches) -> Optional[dict]:
    """The porch a door opens on, or ``None``."""
    return next((low for low in porches if in_ring(
        d.x + d.nx * 0.3, d.y + d.ny * 0.3, low["ring"])), None)


def _door(d: house_doors.Door, porches, up=()) -> dict:
    out = {"kind": d.kind, "at": [round(d.x, 2), round(d.y, 2), round(d.nx, 4),
                                  round(d.ny, 4)],
           "w": round(d.width, 2), "h": round(d.height, 2)}
    if d.kind == "garden":
        out["deck"] = True
    if d.kind != "front":
        return out
    sill, high, porch = scene_house.FLOOR_M, d.height, _before(d, porches)
    if porch is None and decks.before(*out["at"], up):
        out["deck"] = True                    # the deck is before the front door
    if porch is not None:
        # A porch's ceiling is at its eaves, and some are low.
        most = porch["eave_m"] - OVER_DOOR_M
        sill = min(sill, max(LEAST_SILL_M, most - high))
        high = min(high, most - sill)
        out["porch"] = True
    if d.shown:
        out["shown"] = True
    return dict(out, sill=round(sill, 2), h=round(high, 2))


def _out_to_decks(house, used: tuple, doors: list, placed: list,
                  up: tuple) -> list:
    """The doors a house has out to the yard's decks (``decks.garden_doors``),
    in the walls of its main body and of the rooms built on to it."""
    closed = [low["ring"] for low, use in zip(house.lows, used)
              if use != "porch"]
    rows = [(None, w, house.top, closed + [m for m in house.mains if m != ring])
            for ring in house.mains for w in scene_house.walls(ring)]
    for k, (low, use) in enumerate(zip(house.lows, used)):
        if use == "room":
            others = list(house.mains) + [r for r in closed if r != low["ring"]]
            rows += [(k, w, low["eave_m"], others)
                     for w in scene_house.walls(low["ring"])]
    there = [(x, y, w, True) for x, y, w in placed]
    there += [(d.x, d.y, d.width, d.kind != "garage") for d in doors]
    return [house_doors.Door("garden", *got)
            for got in decks.garden_doors(rows, there, up)]


def _floors(bld: dict, holes: list, others: list, up: tuple) -> None:
    """Say which windows of a body are behind a deck that stands at a height
    (``decks.floors``). ``holes``: the house's doors; ``others``: its other
    bodies."""
    got = up and decks.floors(
        bld["ring"], bld["windows"], holes, others, up,
        scene_house.FLOOR_M + scene_house.SILL_M + 0.05)
    if got:
        bld["floors"] = got


# ── a low part's roof, and a porch ───────────────────────────────────────────

def _pitch(roof: dict, ring: list) -> float:
    """How steep a roof is, metres up a metre in; 0 where it is flat."""
    if roof.get("faces"):
        return -float(roof["eave_m"]) / scene_roofs.OVERHANG_M
    if not roof.get("ridge"):
        return 0.0
    (ax, ay), (bx, by) = roof["ridge"]
    long = math.hypot(bx - ax, by - ay) or 1.0
    half = sum(abs((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / long
               for x, y in ring) / len(ring)
    return float(roof["rise_m"]) / max(half, 0.5)


def _past(low: dict, house, above: dict) -> tuple:
    """How far the roof over a low part goes on past each of its sides: out past
    its walls where it looks out, and where it stands against the house just
    into the wall, or on under the house's roof until that is the higher. Over
    another low part it goes on up that one's slope, until that is the higher."""
    def until(top, pitch):
        """How far in to go under a slope that starts from ``top``."""
        if low["height_m"] <= top or pitch < 0.05:
            return INTO_WALL_M
        return min(INTO_ROOF_M, (low["height_m"] - top) / pitch + 0.1)

    into = until(house.top, _pitch(above, house.mains[0]))
    out = [scene_roofs.OVERHANG_M if side in low["out"] else -into
           for side in scene_roofs._SIDES]
    for other in house.lows:
        side = None if other is low else _shared(low["box"], other["box"])
        if side is None or side in low["out"]:
            continue
        facing = scene_roofs._SIDES[scene_roofs._SIDES.index(side) ^ 1]
        rises = facing in other["falls"] \
            and other["height_m"] >= low["height_m"]
        out[scene_roofs._SIDES.index(side)] = -(until(
            other["eave_m"], _steep(_slopes(other))) if rises else INTO_WALL_M)
    return tuple(out)


def _slopes(low: dict) -> tuple:
    return scene_roofs.slopes(tuple(low["box"]), tuple(low["falls"]), _rise(low))


def _rise(low: dict) -> float:
    return round(low["height_m"] - low["eave_m"], 2)


def _steep(slopes: tuple) -> float:
    return max((math.hypot(a, b) for a, b, _c in slopes), default=0.0)


def _shared(box, other) -> Optional[str]:
    """The side of ``box`` that ``other`` stands against, or ``None``."""
    for k, side in enumerate(scene_roofs._SIDES):
        a, far = k // 2, k % 2
        b = 1 - a
        if abs(box[a + 2 * far] - other[a + 2 * (1 - far)]) < 0.1 and \
                min(box[b + 2], other[b + 2]) - max(box[b], other[b]) > 0.3:
            return side
    return None


def _low_roofs(house, above: dict) -> list:
    """The roofs over the low parts. Two that come together (a garage's, and the
    porch's in the corner beside it) meet in a valley: each ends where the other
    is the higher. One whose eaves are well over the other's goes on above it."""
    lows = house.lows
    past = [_past(low, house, above) for low in lows]
    slopes = [_slopes(low) for low in lows]
    foot = [low["eave_m"] - scene_roofs.OVERHANG_M * _steep(planes)
            for low, planes in zip(lows, slopes)]
    out = []
    for i, low in enumerate(lows):
        beside = []
        for k, other in enumerate(lows):
            if k == i or not slopes[k] or foot[k] > foot[i] + MEET_M \
                    or abs(other["turn"] - low["turn"]) > 1e-6:
                continue
            # Of two that lie in one plane one is to stay.
            up = other["eave_m"] - low["eave_m"] + (1e-4 if k < i else -1e-4)
            o = [abs(p) for p in past[k]]
            u0, v0, u1, v1 = other["box"]
            beside.append(((u0 - o[0], v0 - o[2], u1 + o[1], v1 + o[3]),
                           tuple((a, b, c + up) for a, b, c in slopes[k])))
        out.append(scene_roofs.of_part(
            tuple(low["box"]), low["turn"], tuple(low["falls"]), _rise(low),
            past[i], tuple(beside)))
    return out


def _porch(low: dict, others: list, front) -> dict:
    """A porch's posts, the beams they carry, and where one comes up to it."""
    posts, beams, sides = [], [], []
    for wall in scene_house.walls(low["ring"]):
        for a, b in scene_house.stretches(wall, others):
            if b - a < 0.4:
                continue
            sides.append((wall, a, b))
            ux, uy = (wall.bx - wall.ax) / wall.long, \
                (wall.by - wall.ay) / wall.long
            ix, iy = -wall.nx * POST_IN_M, -wall.ny * POST_IN_M
            n = max(1, math.ceil((b - a) / POSTS_APART_M - 0.05))
            ends = []
            for i in range(n + 1):
                t = a + (b - a) * i / n
                x, y = wall.at(t)
                if i in (0, n):
                    way = 1 if i == 0 else -1
                    held = any(house_doors._off_ring(x, y, r) < 0.35
                               for r in others)
                    if not held:
                        x, y = x + ux * way * POST_IN_M, \
                            y + uy * way * POST_IN_M
                    ends.append((x + ix, y + iy))
                    if held:
                        continue                 # the house holds it up there
                x, y = round(x + ix, 2), round(y + iy, 2)
                if all(math.dist((x, y), p) > 0.3 for p in posts):
                    posts.append([x, y])
            beams.append([round(q, 2) for p in ends for q in p])
    out = {"posts": posts, "beams": beams}
    step = _step(sides, front)
    return dict(out, step=step) if step else out


def _step(sides: list, front) -> Optional[list]:
    """Where one steps up to a porch: across from the door."""
    if front is None:
        return None
    best = None
    for wall, a, b in sides:
        if wall.nx * front.nx + wall.ny * front.ny < 0.7 or b - a < 1.0:
            continue
        t, off = wall.along(front.x, front.y)
        t = min(max(t, a + 0.5), b - 0.5)
        if off < 0 and (best is None or abs(t - wall.along(
                front.x, front.y)[0]) < best[0]):
            best = (abs(t - wall.along(front.x, front.y)[0]), wall, t)
    if best is None:
        return None
    _far, wall, t = best
    x, y = wall.at(t)
    return [round(x, 2), round(y, 2), round(wall.nx, 4), round(wall.ny, 4)]
