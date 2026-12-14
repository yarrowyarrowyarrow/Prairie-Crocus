"""
src/scene_house.py — windows on a building's walls, drawn by rule (V4.15,
F330; ``docs/plans/V4.15-the-house-working.md``).

Design principle P2 (the best designs disappear into their context) — see
docs/DESIGN_PHILOSOPHY.md. A garden is seen against the house it belongs to,
and a house with no windows reads as a block, which pulls the eye off the
planting. The owner reopened D3 ("plain massing, no invented windows", V3.43)
with YD4: windows and doors drawn **by rule** on every house, never from a
photograph or from anything recorded about it.

So nothing here says where a real window is. The rule puts a window where a
house of this size would have one: a storey for every 2.7 m of wall, a window
1.2 m wide every 3 m along a wall, none within 0.9 m of a corner, and none
over a door the design has (``wall_objects``: a door is a person's to place).
A building too small to be a house (an outbuilding, under 75 m²: a
double garage is 50 to 65) gets one small window on its longest wall
without a door. A building whose walls are
under 2.2 m gets none.

:func:`dress` adds ``windows`` to each building record ``build_scene`` makes
(via ``scene_site.site_fields``): ``[[x, y, nx, ny, width, sill, head], ...]``,
the window's middle on the wall line, the way out of the building, its width,
and its sill and head above the building's lowest ground, metres.

Qt-free, DB-free and network-free: ``build_scene`` runs it on every slider tick.
"""

from __future__ import annotations

import math
from typing import Optional

from src import yard_kinds
from src.geometry import in_ring, signed_area

#: A storey, floor to floor, metres: **a stated estimate**, a house's usual.
STOREY_M = 2.7
#: The main floor above the ground (a foundation's height), metres.
FLOOR_M = 0.3
#: A house's window: width, and sill and head above its floor, metres.
WINDOW_W, SILL_M, HEAD_M = 1.2, 0.9, 2.1
#: One window every this far along a wall, metres.
PITCH_M = 3.0
#: No window this close to a corner, metres.
CORNER_M = 0.9
#: Walls lower than this get no window (a shed, a carport's roof).
MIN_WALL_M = 2.2
#: Smaller than this is an outbuilding (a garage, a shed), m²: **a stated
#: estimate**; the smallest bungalows are about 80.
OUTBUILDING_M2 = 75.0
#: An outbuilding's one window: width, sill and head above the ground.
SMALL_W, SMALL_SILL, SMALL_HEAD = 0.6, 1.3, 1.9
#: A door this close to a wall's line is on it, metres (it stands out by
#: half its doorstep, ``wall_objects``).
DOOR_ON_WALL_M = 1.5
#: Clear wall either side of a door, metres.
DOOR_CLEAR_M = 0.3
#: A door's width when its definition does not say, metres.
DOOR_W = 0.9


def wall_top(bld: dict) -> float:
    """How high the walls stand above the building's lowest ground, metres:
    under a gable, the ridge's rise less; under a flat roof, the slab less."""
    height = float(bld.get("height_m") or 0.0)
    roof = bld.get("roof") or {}
    if roof.get("form") == "gable":
        return height - float(roof.get("rise_m") or 0.0)
    if roof.get("form") == "flat" and height > 1:
        return height - 0.2
    return height


def storeys(top: float) -> int:
    """How many storeys walls this tall hold."""
    return max(1, int((top + 0.3) // STOREY_M))


def doors(project: Optional[dict], proj) -> list:
    """``(x, y, width)`` of every door on a wall in the design."""
    out = []
    for f in (project or {}).get("features") or []:
        props = f.get("properties") or {}
        geom = f.get("geometry") or {}
        sd = props.get("struct_def") or {}
        if (not yard_kinds.is_door(yard_kinds.struct_id_of(props))
                or geom.get("type") != "Point"):
            continue
        lng, lat = geom["coordinates"][:2]
        x, y = proj.to_xy(lat, lng)
        out.append((x, y, float(sd.get("size_m") or DOOR_W)))
    return out


def _slots(length: float) -> list:
    """Where along a wall ``length`` long the windows' middles go."""
    usable = length - 2 * CORNER_M
    if usable < WINDOW_W:
        return []
    n = max(1, int((usable + PITCH_M - WINDOW_W) // PITCH_M))
    return [CORNER_M + usable * (i + 0.5) / n for i in range(n)]


def _walls(ring: list):
    """``(ax, ay, ux, uy, nx, ny, length)`` per wall, ``n`` pointing out."""
    pts = [(float(p[0]), float(p[1])) for p in ring]
    for i, (ax, ay) in enumerate(pts):
        bx, by = pts[(i + 1) % len(pts)]
        length = math.hypot(bx - ax, by - ay)
        if length < 1e-6:
            continue
        ux, uy = (bx - ax) / length, (by - ay) / length
        nx, ny = uy, -ux
        mx, my = ax + ux * length / 2, ay + uy * length / 2
        if in_ring(mx + nx * 0.1, my + ny * 0.1, pts):
            nx, ny = -nx, -ny
        yield ax, ay, ux, uy, nx, ny, length


def _doors_on(wall, door_list) -> list:
    """``(t, half-width)`` along ``wall`` of each door on it."""
    ax, ay, ux, uy, nx, ny, length = wall
    out = []
    for x, y, w in door_list:
        t = (x - ax) * ux + (y - ay) * uy
        off = (x - ax) * nx + (y - ay) * ny
        if -0.5 <= t <= length + 0.5 and -0.2 <= off <= DOOR_ON_WALL_M:
            out.append((t, w / 2.0))
    return out


def _clear(t: float, half: float, on_wall: list) -> bool:
    return all(abs(t - dt) >= half + dh + DOOR_CLEAR_M for dt, dh in on_wall)


def windows_for(bld: dict, door_list: list) -> list:
    """The windows on one building record, by the rule above."""
    ring = bld.get("ring") or []
    top = wall_top(bld)
    if bld.get("kind") == "canopy" or len(ring) < 3 or top < MIN_WALL_M:
        return []
    walls = list(_walls(ring))
    out = []

    def add(wall, t, w, sill, head):
        ax, ay, ux, uy, nx, ny, _ = wall
        out.append([round(ax + ux * t, 2), round(ay + uy * t, 2),
                    round(nx, 3), round(ny, 3), w, round(sill, 2),
                    round(head, 2)])

    if abs(signed_area(ring)) < OUTBUILDING_M2:
        for wall in sorted(walls, key=lambda w: -w[6]):
            on = _doors_on(wall, door_list)
            t = wall[6] / 2.0
            if wall[6] >= SMALL_W + 2 * CORNER_M and not on:
                add(wall, t, SMALL_W, SMALL_SILL, min(SMALL_HEAD, top - 0.2))
                break
        return out

    for level in range(storeys(top)):
        floor = FLOOR_M + level * STOREY_M
        head = min(floor + HEAD_M, top - 0.25)
        if head - (floor + SILL_M) < 0.6:
            continue
        for wall in walls:
            on = _doors_on(wall, door_list) if level == 0 else []
            for t in _slots(wall[6]):
                if _clear(t, WINDOW_W / 2.0, on):
                    add(wall, t, WINDOW_W, floor + SILL_M, head)
    return out


def dress(buildings: list, project: Optional[dict], proj) -> None:
    """Give every building record its ``windows`` (in place)."""
    door_list = doors(project, proj)
    for bld in buildings or []:
        if bld.get("kind") == "canopy":
            continue
        bld["windows"] = windows_for(bld, door_list)
