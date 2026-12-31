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
house of this size would have one: a storey for every 2.7 m of wall (each its
share of a taller one), a window 1.2 m wide every 3 m along a wall, none within
0.9 m of a corner, and none over a door the design has (``wall_objects``: a door
is a person's to place).
A building too small to be a house (an outbuilding, under 75 m² and 3.5 m to
its eaves: a double garage is 50 to 65) gets one small window every 4 m of its
longest wall without a door, and as low as a shed's walls ask (V5.12, F431: a
shed's roof is pitched since, and its walls under 2 m). A house whose walls are
under 2.2 m gets none.

:func:`dress` adds ``windows`` to each building record ``build_scene`` makes
(via ``scene_site.site_fields``): ``[[x, y, nx, ny, width, sill, head], ...]``,
the window's middle on the wall line, the way out of the building, its width,
and its sill and head above the building's lowest ground, metres.

**Whose house, and its paint (V4.17, F331; ``docs/plans/V4.17-houses-by-rule.md``).**
With nothing to choose (the owner, V4.16: "I need less options not more"): a
building whose middle is inside the design's outline is ``own``, one outside
it a neighbour's, and with no outline nobody's is known (no ``own`` at all).
Your buildings wear one of :data:`PALETTES`, picked by a stable rule of the
largest one's shape (:func:`palette_for`); the viewer paints the siding and
draws the neighbours quieter.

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
#: Walls lower than this get no window (a carport's roof), and an outbuilding's
#: lower than its own (a shed's walls are 1.8 to 2 m).
MIN_WALL_M, SMALL_MIN_WALL_M = 2.2, 1.75
#: Smaller than this is an outbuilding (a garage, a shed), m²: **a stated
#: estimate**; the smallest bungalows are about 80. But not with walls taller
#: than this, metres (V5.12): a narrow house of two storeys had a shed's windows.
OUTBUILDING_M2, OUTBUILDING_WALL_M = 75.0, 3.5
#: An outbuilding's window: width, height, and its head above the ground (less
#: under low eaves), metres; and one every so far along the wall.
SMALL_W, SMALL_H, SMALL_HEAD, SMALL_PITCH_M = 0.6, 0.6, 1.9, 4.0
#: A door this close to a wall's line is on it, metres (it stands out by
#: half its doorstep, ``wall_objects``).
DOOR_ON_WALL_M = 1.5
#: Clear wall either side of a door, metres.
DOOR_CLEAR_M = 0.3
#: A door's width when its definition does not say, metres.
DOOR_W = 0.9


def wall_top(bld: dict) -> float:
    """How high the walls stand above the building's lowest ground, metres:
    under a gable or a hip, the ridge's rise less; under a flat roof, the slab
    less."""
    height = float(bld.get("height_m") or 0.0)
    roof = bld.get("roof") or {}
    if roof.get("form") in ("gable", "hip"):
        return height - float(roof.get("rise_m") or 0.0)
    if roof.get("form") == "flat" and height > 1:
        return height - 0.2
    return height


def storeys(top: float) -> int:
    """How many storeys walls this tall hold. The upper one may stand partly in
    the roof (V5.12): a house off the map is 6 m to its ridge for two storeys
    (``osm_features``), and its walls 4.8 m; it had one row of windows. A
    third asks for its whole height (V5.13, F465): two storeys over a raised
    main floor are 7.0 to 7.4 m to the eaves in the City's survey, and had
    three rows, like a block of flats."""
    n = int((top + 0.8) // STOREY_M)
    return max(1, n if n < 3 else max(2, int((top + 0.3) // STOREY_M)))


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
    if bld.get("kind") == "canopy" or len(ring) < 3:
        return []
    small = (abs(signed_area(ring)) < OUTBUILDING_M2
             and top < OUTBUILDING_WALL_M)
    if top < (SMALL_MIN_WALL_M if small else MIN_WALL_M):
        return []
    walls = list(_walls(ring))
    out = []

    def add(wall, t, w, sill, head):
        ax, ay, ux, uy, nx, ny, _ = wall
        out.append([round(ax + ux * t, 2), round(ay + uy * t, 2),
                    round(nx, 3), round(ny, 3), w, round(sill, 2),
                    round(head, 2)])

    if small:
        head = min(SMALL_HEAD, top - 0.42)         # clear of the gutter
        for wall in sorted(walls, key=lambda w: -w[6]):
            if (wall[6] >= SMALL_W + 2 * CORNER_M
                    and not _doors_on(wall, door_list)):
                n = max(1, int(wall[6] // SMALL_PITCH_M))
                for i in range(n):
                    add(wall, wall[6] * (i + 0.5) / n, SMALL_W,
                        head - SMALL_H, head)
                break
        return out

    levels = storeys(top)
    each = max(STOREY_M, (top - FLOOR_M) / levels)
    for level in range(levels):
        floor = FLOOR_M + level * each
        head = min(floor + HEAD_M, top - 0.25)
        if head - (floor + SILL_M) < 0.6:
            continue
        for wall in walls:
            on = _doors_on(wall, door_list) if level == 0 else []
            for t in _slots(wall[6]):
                if _clear(t, WINDOW_W / 2.0, on):
                    add(wall, t, WINDOW_W, floor + SILL_M, head)
    return out


# ── whose house, and its paint (V4.17, F331) ─────────────────────────────────

#: Six quiet palettes for your own house: siding, trim, roof. Mid-tones that
#: stand behind flowers rather than compete with them (P13): no white, which
#: glares, nothing saturated, which shouts. Held as the render test holds any
#: house (``tests/test_yard_render``): the siding as seen (the lap texture
#: darkens it by about a tenth) at least 150 brighter, summed, than the roof,
#: and its channels within about 30 of each other. None is anybody's house.
PALETTES = (
    {"name": "sage", "siding": "#a3ad9b", "trim": "#ece8dd", "roof": "#4f4c48"},
    {"name": "warm grey", "siding": "#b3ab9f", "trim": "#f0ece3",
     "roof": "#4f4a46"},
    {"name": "slate", "siding": "#8f9ca6", "trim": "#eeeae2", "roof": "#45474a"},
    {"name": "clay", "siding": "#ae9d8f", "trim": "#efe9de", "roof": "#574a42"},
    {"name": "oat", "siding": "#c2b8a6", "trim": "#f3efe6", "roof": "#5e574f"},
    {"name": "stone", "siding": "#a19f97", "trim": "#ebe8e1", "roof": "#484643"},
)


def _middle(ring: list) -> tuple:
    xs = [float(p[0]) for p in ring]
    ys = [float(p[1]) for p in ring]
    return sum(xs) / len(xs), sum(ys) / len(ys)


def is_own(bld: dict, boundary_xy: Optional[list]) -> Optional[bool]:
    """Whether a building is the design's own (its middle inside the
    outline), or ``None`` with no outline: then nobody's house is known."""
    ring = bld.get("ring") or []
    if not boundary_xy or len(boundary_xy) < 3 or len(ring) < 3:
        return None
    return in_ring(*_middle(ring), [tuple(p) for p in boundary_xy])


def palette_for(bld: dict) -> dict:
    """The palette a house is painted: a stable rule of its own shape (its
    area to 5 m² and the bearing of its long side to 10°), so the same house
    is the same colour on every push and nothing about it is claimed."""
    ring = bld.get("ring") or []
    walls = list(_walls(ring)) if len(ring) >= 3 else []
    area = abs(signed_area([tuple(p) for p in ring])) if len(ring) >= 3 else 0
    bearing = 0
    if walls:
        ux, uy = max(walls, key=lambda w: w[6])[2:4]
        bearing = int(round(math.degrees(math.atan2(ux, uy))
                            % 180.0 / 10.0)) % 18
    key = int(round(area / 5.0)) * 31 + bearing
    return dict(PALETTES[key % len(PALETTES)])


def dress(buildings: list, project: Optional[dict], proj,
          boundary_xy: Optional[list] = None) -> None:
    """Give every building record its ``windows``, and with an outline its
    ``own`` (in place); your buildings take the largest one's ``paint``
    (one household, one paint; V4.17)."""
    door_list = doors(project, proj)
    yours = []
    for bld in buildings or []:
        if bld.get("kind") == "canopy":
            continue
        bld["windows"] = windows_for(bld, door_list)
        own = is_own(bld, boundary_xy)
        if own is not None:
            bld["own"] = own
        if own:
            yours.append(bld)
    if yours:
        biggest = max(yours, key=lambda b: abs(signed_area(
            [tuple(p) for p in b.get("ring") or []])))
        paint = palette_for(biggest)
        for bld in yours:
            bld["paint"] = dict(paint)
