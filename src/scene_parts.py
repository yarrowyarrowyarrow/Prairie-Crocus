"""
src/scene_parts.py — a building as the 3D draws it: each part of it at its own
height, and its doors (V5.36, F579 and F580;
``docs/plans/V5.36-a-garage-a-porch-and-a-front-door.md``).

Design principle P2 (the best designs disappear into their context) — see
docs/DESIGN_PHILOSOPHY.md. The rest of a scene reads a building as one outline
at one height, and is to go on doing so: whose it is and its paint, the lawn's
seams, where a neighbour stands to look. So what is *drawn* of it is made last,
once all of that has been worked out. ``build_scene`` keeps with each building
what its roof was read as (:func:`told`) and hands the list to :func:`finish`.

A building with low parts (``src/house_parts.py``) comes back as several records
in place of one, the house first, each with its own ``ring``, ``height_m``,
``roof`` and ``windows``, and with

* ``outline``: the whole building's ring. All of its parts stand on one level,
  that of the highest ground round it, as the whole of it did;
* ``part``, on all but the house itself: ``"garage"``, ``"porch"`` or
  ``"room"`` (``src/house_doors.py``). A porch has no walls: ``posts``
  (``[[x, y], …]``), ``beams`` (``[[ax, ay, bx, by], …]``, the sides it is open
  on) and ``step`` (``[x, y, nx, ny]``), where one comes up to it.

And any building may have ``doors``, by rule: ``[{"kind": "garage" | "front",
"at": [x, y, nx, ny], "w", "h"}, …]``, ``at`` its middle on the wall and the way
out; ``"porch": True`` on a front door that a porch is before.

Nothing of it depends on the month or the hour, and ``build_scene`` runs at every
step of a slider: what a design's buildings come to is kept (:func:`_drawn`), and
what it gives is shared. Qt-free, DB-free and network-free.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Optional

from src import house_doors, house_parts, scene_house, scene_roofs, yard_kinds
from src.geometry import in_ring, signed_area
from src.lidar_features import ROOF_KEYS

#: What a record keeps under until :func:`finish` has read it.
TOLD = "_told"
#: How far a low roof runs into the wall of the house it stands against, metres;
#: and, where it comes higher than that wall, at most on under the house's roof.
INTO_WALL_M, INTO_ROOF_M = 0.05, 6.0
#: A porch's posts: how far in from its edge, and the most from one to the next.
POST_IN_M, POSTS_APART_M = 0.12, 3.2
#: Where nothing of the roads is on record, the lane behind runs this far off
#: the yard's back line, metres (its middle): a garage there is driven into from
#: behind, as in the older neighbourhoods.
LANE_OFF_M, LANE_RUN_M = 3.0, 150.0
#: A path is asked whether it comes to a house where it is this near it, metres.
PATH_NEAR_M = 6.0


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
    rows = tuple(
        (None if bld.get("kind") == "canopy" else (
            _flat(bld["ring"]), float(bld["height_m"]), bld.get("own"),
            t.get("use", ""), tuple(sorted(t.get("seen", {}).items())),
            tuple((_flat(p["ring"]), p["height_m"], p["eave_m"],
                   tuple(p["falls"])) for p in t.get("low", ()))))
        for bld, t in zip(buildings, kept))
    drawn = _drawn(rows, _ways(project, proj, boundary_xy, site),
                   tuple(scene_house.doors(project, proj)),
                   _paths(buildings, site))
    out = []
    for bld, bodies in zip(buildings, drawn):
        out += [dict(bld, **body) for body in bodies] or [bld]
    return out


def _flat(ring) -> tuple:
    return tuple((float(p[0]), float(p[1])) for p in ring)


def _paths(buildings: list, site: dict) -> tuple:
    """The paths of the design that come near a house of its own."""
    boxes = []
    for bld in buildings:
        if bld.get("own"):
            xs, ys = [p[0] for p in bld["ring"]], [p[1] for p in bld["ring"]]
            boxes.append((min(xs) - PATH_NEAR_M, min(ys) - PATH_NEAR_M,
                          max(xs) + PATH_NEAR_M, max(ys) + PATH_NEAR_M))
    if not boxes:
        return ()
    return tuple(_flat(s["ring"]) for s in site.get("surfaces") or []
                 if s.get("kind") == "path" and any(
                     x0 <= x <= x1 and y0 <= y <= y1
                     for x0, y0, x1, y1 in boxes for x, y in s["ring"]))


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
           paths: tuple) -> tuple:
    """For each of ``rows`` the records it is drawn as: what of each differs
    from the building's own, or nothing where that is drawn as it is."""
    from src.scene_site import roof_for
    houses, roofs = [], []
    for row in rows:
        if row is None:
            houses.append(None)
            roofs.append(None)
            continue
        ring, height, own, use, seen, low = row
        got = house_parts.apart(ring, [
            {"ring": r, "height_m": h, "eave_m": e, "falls": f}
            for r, h, e, f in low], height) if low else None
        mains, lows = got or ([list(map(list, ring))], [])
        # The roof over the house alone: its own slopes, its own ridge.
        roof = [roof_for(m, height, dict(seen), use == yard_kinds.SHED)
                for m in mains]
        top = scene_house.wall_top({"height_m": height, "roof": roof[0]})
        houses.append(house_doors.House(ring, tuple(mains), tuple(lows),
                                        height, top, use, own))
        roofs.append(roof)
    stand = [h for h in houses if h is not None]
    return tuple(() if house is None else
                 _records(house, roof, stand, ways, list(placed), paths)
                 for house, roof in zip(houses, roofs))


def _records(house, roofs: list, houses: list, ways, placed: list,
             paths: tuple) -> tuple:
    pick = int(round(abs(signed_area(house.ring)) * 10))
    garage, used, front = house_doors.Garage(), (), None
    if house_doors.is_garage(house):
        garage = house_doors.garage_by_itself(house, ways, placed, pick)
    elif house_doors.is_house(house):
        garage = house_doors.garage_of_house(house, houses, ways, placed, pick)
        used = house_doors.uses(house, garage, ways)
        front = house_doors.front_door(house, garage, used, ways, placed,
                                       paths if house.own else (), pick)
    used = used or ("room",) * len(house.lows)
    doors = list(garage.doors) + ([front] if front else [])
    if not doors and not house.lows:
        return ()
    holes = placed + [(d.x, d.y, d.width) for d in doors]
    closed = [low["ring"] for low, use in zip(house.lows, used)
              if use != "porch"]
    porches = [low["ring"] for low, use in zip(house.lows, used)
               if use == "porch"]
    lows = [_low_roof(low, house, roofs[0]) for low in house.lows]

    def over(x, y):
        """How high what is built on comes at a place, over the floor."""
        for low, roof in zip(house.lows, lows):
            if in_ring(x, y, low["ring"]):
                up = scene_roofs.height_at(roof, x, y)
                return low["height_m"] if up is None else low["eave_m"] + up
        return None

    out = []
    for i, (ring, roof) in enumerate(zip(house.mains, roofs)):
        bld = {"ring": ring, "height_m": house.height, "roof": roof}
        bld["windows"] = scene_house.windows_for(
            bld, holes, before=closed, over=over if lows else None,
            small=None if not lows else False)
        if i == 0:
            mine = [_door(d, porches) for d in doors if d.part is None]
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
        elif use == "garage":
            bld["doors"] = [_door(d, ()) for d in doors if d.part == k]
        else:
            bld.update(_porch(low, others, front))
        out.append(bld)
    if len(out) > 1:
        for bld in out:
            bld["outline"] = [list(p) for p in house.ring]
    return tuple(out)


def _door(d: house_doors.Door, porches) -> dict:
    out = {"kind": d.kind, "at": [round(d.x, 2), round(d.y, 2), round(d.nx, 4),
                                  round(d.ny, 4)],
           "w": round(d.width, 2), "h": round(d.height, 2)}
    if any(in_ring(d.x + d.nx * 0.3, d.y + d.ny * 0.3, r) for r in porches):
        out["porch"] = True
    return out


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


def _low_roof(low: dict, house, above: dict) -> dict:
    """The roof over a low part: past its walls where it looks out, and where it
    stands against the house just into the wall, or on under the house's roof
    until that is the higher."""
    into, pitch = INTO_WALL_M, _pitch(above, house.mains[0])
    if low["height_m"] > house.top and pitch > 0.05:
        into = min(INTO_ROOF_M, (low["height_m"] - house.top) / pitch + 0.1)
    return scene_roofs.of_part(
        tuple(low["box"]), low["turn"], tuple(low["falls"]),
        round(low["height_m"] - low["eave_m"], 2),
        tuple(scene_roofs.OVERHANG_M if side in low["out"] else -into
              for side in scene_roofs._SIDES))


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
                    ends.append((x + ix, y + iy))
                    if held:
                        continue                 # the house holds it up there
                    x, y = x + ux * way * POST_IN_M, y + uy * way * POST_IN_M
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
