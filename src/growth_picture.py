"""
growth_picture.py — the yard from the side, in any year of its growing up
(F408, V5.03; docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md.

Design › Over time had a slider and a paragraph under it: *Year 8, shrubs
establishing: 1,926/2,347 plants at maturity (82%)*. What a year looks like
was on the map, seen from above, where a tree of two metres and one of twenty
are two circles. This is the same year seen from where people stand: every
plant at its height, in front of an outline of what the design is to become.

* **The sizes are the 3D's** (``scene3d.plant_3d_state``: one answer to how
  big a plant is in a year), and so is which plants are there: one planted in
  a later year of the plan is not in yet (``scene3d.first_summer``), and a
  short-lived kind is fewer plants, not paler ones
  (``scene_contract.still_there``).
* **Planting day is what is carried in from the car**: a tree or a shrub as
  the nursery sells it (``woody_growth``), anything else a plug
  (:data:`PLUG_M`).
* **It is one summer's day**: the month with the most of this design in
  flower, so a colour in it is a flower that is out, and the rest is leaf.
* **It is seen from the street**, told or measured (where neither, the words
  say the side it is seen from), and where a house hides some of the planting
  from there, from the back of the yard as well (:func:`sides_of`: the side
  that hides less first).

Metres in, metres out; ``growth_view`` draws it. Qt-free.
"""

from __future__ import annotations

import math
from typing import Callable, NamedTuple, Optional

#: How tall a flower or a grass is on the day it is planted, in metres.
PLUG_M = 0.1
#: The month drawn where no plant's flowering is recorded.
A_SUMMER_MONTH = 7

#: How a plant is drawn, by its type; a tree and a shrub have their own rule.
_LOOKS = {"grass": "grass", "sedge": "grass", "rush": "grass",
          "groundcover": "mat", "vine": "shrub", "aquatic": "grass",
          "fern": "grass"}
#: A shrub no taller than this lies along the ground.
LOW_M = 0.4


class Stand(NamedTuple):
    """One plant: where it stands and what it is."""
    along: float                # metres from the picture's left edge
    back: float                 # metres from its front
    look: str                   # conifer, tree, shrub, grass, mat, flower
    colour: str                 # its flower's, when out in the month drawn
    plant_id: int
    lat: float
    lng: float
    first: Optional[int]        # the year of the plan it goes in
    row: Optional[dict] = None  # its record, for a fruit tree (V5.21): a
                                # thing of the yard's, in no catalogue


class Block(NamedTuple):
    """Something there already: a building, or a tree nobody planted."""
    left: float
    right: float
    back: float
    tall: float
    look: str = "building"


class Side(NamedTuple):
    """A yard from the side: what does not change with the year."""
    wide_m: float = 0.0
    deep_m: float = 0.0
    tall_m: float = 0.0         # the tallest thing in it once all is grown
    stands: tuple = ()          # the farthest first
    blocks: tuple = ()          # the farthest first
    month: int = A_SUMMER_MONTH
    seen: str = ""              # "from the street"
    behind: int = 0             # plants a building hides, all grown
    stood: int = 0              # a wild landscape's summers before year 1

    @property
    def empty(self) -> bool:
        return not self.stands or self.wide_m <= 0


class Grown(NamedTuple):
    """A plant as tall and as wide as it is in a year."""
    stand: Stand
    tall: float
    wide: float


def look_of(plant: dict) -> str:
    kind = (plant.get("plant_type") or "").strip().lower()
    if kind == "tree":
        return ("conifer" if plant.get("leaf_shape") in
                ("needle", "scale", "awl") else "tree")
    if kind == "shrub":
        tall = float(plant.get("mature_height_meters") or 1.0)
        return "mat" if tall <= LOW_M else "shrub"
    return _LOOKS.get(kind, "flower")


def _months(plant: dict) -> list:
    """The months its flowers are out, for a plant whose flowers show: a
    grass flowers for the wind (``forage_calendar``), and so does a spruce."""
    from src.forage_calendar import is_pollinator_forage
    from src.habitat_score import parse_month_range
    if not is_pollinator_forage(plant) or look_of(plant) == "conifer":
        return []
    return parse_month_range(plant.get("bloom_period") or "")


def month_of(plants: list) -> int:
    """The month the most of ``plants`` are in flower, the first of equals."""
    counts = [0] * 13
    for plant in plants:
        for m in _months(plant):
            counts[m] += 1
    most = max(counts)
    return counts.index(most) if most else A_SUMMER_MONTH


def sides_of(project: dict, *, get_plant: Optional[Callable] = None) -> list:
    """``project`` from the street, and where a building hides some of the
    planting from there also from the back of the yard, the side that hides
    less first; ``[]`` with no plants."""
    from src.frontage import frontage_for_project
    from src.landing_check import boundary_rings
    from src.project_store import ProjectStore
    from src.projection import Projector
    from src.reference_ecosystem import stood
    from src.scene3d import first_summer, mature_size
    if get_plant is None:
        from src.db.plants import get_plant                 # noqa: PLC0415
    project = project or {}
    placed = [p for p in ProjectStore(project).placed_plants
              if p.get("lat") is not None and p.get("lng") is not None]
    if not placed:
        return []
    rows = {pid: get_plant(pid) or {} for pid in {p["plant_id"]
                                                  for p in placed}}
    month = month_of(list(rows.values()))
    kinds = {pid: (look_of(r), _colour(r, month), mature_size(r)[0])
             for pid, r in rows.items()}
    plants = [(p["lat"], p["lng"], p["plant_id"], first_summer(p))
              for p in placed]
    rings = boundary_rings(project)
    edge = rings[0] if rings else [p[:2] for p in plants]
    proj = Projector(sum(q[0] for q in edge) / len(edge),
                     sum(q[1] for q in edge) / len(edge))
    front = frontage_for_project(project)
    street = "from the street" if front.known else f"from the {front.side}"
    out: list = []
    for turn, seen in ((0.0, street), (180.0, "from the back of the yard")):
        if out and not out[0].behind:
            break                                   # all of it seen already
        out.append(_side(project, plants, kinds, edge if rings else [],
                         _looking(front.bearing + turn, proj),
                         month)._replace(
                             month=month, seen=seen, stood=stood(project)))
    return sorted(out, key=lambda s: s.behind)


def _fruit(project: dict, at: Callable, left: float, near: float,
           month: int) -> list:
    """The yard's fruit trees that go in with the design (V5.21): drawn
    growing as the plants are, and counted as none of them."""
    from src import fruit_trees
    from src.scene3d import first_summer
    out = []
    for f in project.get("features") or []:
        props = f.get("properties") or {}
        row = fruit_trees.as_plant(props)
        if row is None:
            continue
        lng, lat = f["geometry"]["coordinates"][:2]
        x, y = at(lat, lng)
        out.append(Stand(x - left, y - near, "tree", _colour(row, month),
                         f"{row['key']} {row['mature_height_meters']} "
                         f"{row['mature_canopy_m']}", lat, lng,
                         first_summer(props), row))
    return out


def _side(project: dict, plants: list, kinds: dict, edge: list,
          at: Callable, month: int) -> Side:
    """The yard for a person who sees a point at ``at(lat, lng)``."""
    spots = [at(lat, lng) for lat, lng, _pid, _first in plants]
    lot = [at(*q) for q in edge]
    along, away = zip(*(lot + spots))
    left, right = min(along) - 0.6, max(along) + 0.6
    near, far = min(away), max(away)
    blocks = [b._replace(left=b.left - left, right=b.right - left,
                         back=b.back - near)
              for b in _blocks(project, at, lot)
              if b.right > left and b.left < right and near <= b.back <= far]
    stands = [Stand(x - left, y - near, kinds[pid][0], kinds[pid][1], pid,
                    lat, lng, first)
              for (x, y), (lat, lng, pid, first) in zip(spots, plants)]
    stands += _fruit(project, at, left, near, month)
    houses = [b for b in blocks if b.look == "building"]
    behind = sum(1 for s in stands if s.row is None and any(
        b.left < s.along < b.right and s.back > b.back
        and kinds[s.plant_id][2] < b.tall for b in houses))
    return Side(right - left, far - near,
                max([s.row["mature_height_meters"] if s.row
                     else kinds[s.plant_id][2] for s in stands]
                    + [b.tall for b in blocks]),
                tuple(sorted(stands, key=lambda s: -s.back)),
                tuple(sorted(blocks, key=lambda b: -b.back)), behind=behind)


def _colour(plant: dict, month: int) -> str:
    """The colour its flowers are in ``month``, "" when none is out."""
    from src import flower_colour
    from src.season_picture import SWATCHES
    if month not in _months(plant):
        return ""
    found = flower_colour.colours(plant)
    return SWATCHES.get(found[0] if found else "", SWATCHES[""])


def _looking(bearing: float, proj) -> Callable:
    """``at(lat, lng)`` → ``(metres to the right, metres away)`` for a person
    standing on the ``bearing`` side of the yard and looking into it."""
    b = math.radians(bearing)
    sin, cos = math.sin(b), math.cos(b)

    def at(lat, lng):
        east, north = proj.to_xy(float(lat), float(lng))
        return (north * sin - east * cos, -(east * sin + north * cos))
    return at


def _metres(props: dict, key: str, most_are: float) -> float:
    """A size out of a design, or what most are where it has none a thing
    could be: the file may be somebody else's (V4.32)."""
    from src.design_safety import is_number
    size = props.get(key)
    return float(size) if is_number(size) and size > 0 else most_are


def _blocks(project: dict, at: Callable, lot: list) -> list:
    """The buildings and the trees already in the yard. A neighbour's, whose
    middle is outside the outline, is not the yard's."""
    from src import yard_kinds
    from src.geometry import point_in_ring
    out = []
    for f in project.get("features") or []:
        props, geom = f.get("properties") or {}, f.get("geometry") or {}
        coords = geom.get("coordinates")
        if not coords:
            continue
        if props.get("element_type") == "existing_tree":
            if geom.get("type") != "Point" or props.get("to_plant"):
                continue                        # (one to plant: _fruit)
            x, y = at(coords[1], coords[0])
            r = _metres(props, "canopy_radius_m", 3.0)
            tree = Block(x - r, x + r, y, _metres(props, "height_m", 6.0),
                         "conifer" if props.get("tree_foliage") == "evergreen"
                         else "tree")
        elif (yard_kinds.is_building_footprint(props)
              and geom.get("type") == "Polygon"):
            ring = [at(c[1], c[0]) for c in coords[0]]
            xs, ys = [q[0] for q in ring], [q[1] for q in ring]
            x, y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            tree = None
        else:
            continue
        if len(lot) < 3 or point_in_ring(y, x, lot):
            out += [tree] if tree else _as_it_stands(props, coords[0], at)
    return out


def _as_it_stands(props: dict, outline: list, at: Callable) -> list:
    """A building, and before it or beside it each garage and porch of it that
    is one storey high (V5.36): what stands behind those is seen over them."""
    from src import house_parts
    tall = _metres(props, "height_m", 5.0)
    bodies = house_parts.bodies(dict(props, height_m=tall), outline)
    house = [p for ring, high in bodies if high == tall for p in ring]
    out = []
    for ring, high in [(house, tall)] + [b for b in bodies if b[1] != tall]:
        xs, ys = zip(*(at(p[1], p[0]) for p in ring))
        out.append(Block(min(xs), max(xs), min(ys), high))
    return out


def grown(side: Side, year: Optional[int], *,
          get_plant: Optional[Callable] = None) -> list:
    """:class:`Grown` for every plant standing in ``year``: 0 is planting
    day, 1 the first summer, ``None`` the design full grown."""
    from src.scene3d import plant_3d_state
    from src.scene_contract import still_there
    from src.woody_growth import is_woody
    if get_plant is None:
        from src.db.plants import get_plant                 # noqa: PLC0415
    summer = 0 if year is None else max(1, int(year))
    states: dict = {}
    out = []
    for s in side.stands:
        if year is not None and s.first and s.first > summer:
            continue                                      # not in yet
        key = (s.plant_id, s.first)
        if key not in states:
            plant = s.row or get_plant(s.plant_id) or {}
            state = plant_3d_state(plant, s.lat, s.lng, summer,
                                   planted_year=s.first, stood=side.stood)
            tall, wide = state["height_m"], state["canopy_m"]
            if year == 0 and not is_woody(plant):
                small = min(1.0, PLUG_M / max(PLUG_M, tall))
                tall, wide = tall * small, wide * small
            fewer = (state["presence_opacity"]
                     if state["successional_role"] == "pioneer" else 1.0)
            states[key] = (tall, wide, fewer)
        tall, wide, fewer = states[key]
        if still_there(s.plant_id, s.lat, s.lng, fewer):
            out.append(Grown(s, tall, wide))
    return out


def tallest(plants: list) -> float:
    return max((g.tall for g in plants), default=0.0)


def words(side: Side, year: int, plants: list) -> str:
    """The picture in a sentence, for a screen reader."""
    from src.season_picture import MONTHS
    when = "On planting day" if year <= 0 else f"In summer {year}"
    waiting = sum(1 for s in side.stands if s.row is None and s.first
                  and s.first > max(1, year))
    count = sum(1 for g in plants if g.stand.row is None)
    said = (f"The yard {side.seen}, {MONTHS[side.month - 1]}. {when} "
            f"{count:,} plants stand, the tallest {tallest(plants):.1f} "
            f"m; full grown, {tallest(grown(side, None)):.0f} m.")
    if waiting:
        said += f" {waiting:,} more are planted in later years."
    return said
