"""
plan_drawing.py — the design PDF's keyed plan (V4.31, F351).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The page the owner asked for after the park's hand-drawn A3 sheet: the lot from
above, each named place numbered on it and named in a key beneath. The drawing
underneath is ``height_map.build_height_map``'s (the same frame, outlines and
plants, so the two pages agree); this numbers what the person named.

* **Pieces that share a name share a number** (22 "Garden court" pieces are one
  entry), said once within :data:`REACH_M`, largest piece first: the map's own
  rule for its names (V4.30).
* **Places first, then things placed**, each in reading order from the
  north-west, so a number is found where the eye expects it.
* **The key counts; it does not describe.** An area's size, and the plants and
  kinds placed inside it, counted from the design. The sketch's hand-written
  lines were the author's; the app does not pretend to write them.

Qt-free: ``pdf_plan_drawing`` draws it, so a test reads the model directly.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field
from typing import Callable, Optional

#: How near two marks of one number may stand (m): the map's said-once rule.
REACH_M = 15.0
#: The height of a reading-order row (m): marks within it read west to east.
ROW_M = 12.0


@dataclass
class KeyEntry:
    number: int
    name: str
    what: str                # "area" or "object"
    pieces: int
    area_m2: float = 0.0     # an object's is 0
    plants: int = 0
    kinds: int = 0
    most: list = field(default_factory=list)   # up to three, most placed first


@dataclass
class PlanDrawing:
    under: object = None                       # height_map.HeightMap
    marks: list = field(default_factory=list)  # [(number, [(x, y)])]
    key: list = field(default_factory=list)    # [KeyEntry]
    trees: int = 0                             # trees already standing


def build_plan_drawing(project: dict, *, get_plant: Optional[Callable] = None
                       ) -> PlanDrawing:
    """The keyed plan of ``project``, in the height map's metres."""
    from src.height_map import build_height_map
    from src.project_store import ProjectStore
    from src.projection import Projector
    project = project or {}
    hm = build_height_map(project, get_plant=get_plant)
    pd = PlanDrawing(under=hm)
    if not hm.frame:
        return pd
    lat0, lng0, x0, y0 = hm.frame
    proj = Projector(lat0, lng0)

    def at(lat, lng):
        x, y = proj.to_xy(float(lat), float(lng))
        return (x - x0, y - y0)

    plants = [(at(p["lat"], p["lng"]), p.get("common_name") or "")
              for p in ProjectStore(project).placed_plants
              if p.get("lat") is not None and p.get("lng") is not None]
    groups: dict = {}
    for f in project.get("features") or []:
        pd.trees += _piece(f, at, groups)
    entries = [_entry(what, name, pieces, plants)
               for (what, name), pieces in groups.items()]
    entries.sort(key=lambda e: (e[0].what != "area", _reading(e[1][0])))
    for number, (entry, marks) in enumerate(entries, start=1):
        entry.number = number
        pd.key.append(entry)
        pd.marks.append((number, marks))
    return pd


def _piece(f: dict, at, groups: dict) -> int:
    """File ``f`` under its name in ``groups``; 1 for a tree already standing."""
    from src import yard_kinds
    from src.geometry import signed_area
    from src.height_map import _inside
    props = f.get("properties") or {}
    et = props.get("element_type")
    geom = f.get("geometry") or {}
    if props.get("plant_id") or et == "property_boundary":
        return 0
    if et == "existing_tree":
        return 1
    name = str(props.get("label") or props.get("name") or "").strip()
    if not name:
        return 0
    if et == "structure" and geom.get("type") == "Point":
        lng, lat = geom["coordinates"][:2]
        groups.setdefault(("object", name), []).append((0.0, at(lat, lng),
                                                        None))
        return 0
    if geom.get("type") != "Polygon" or yard_kinds.kind_of(f) is None:
        return 0
    ring = yard_kinds.footprint_ring(f)
    if not ring or len(ring) < 4:
        return 0
    xy = [at(c[1], c[0]) for c in ring]
    groups.setdefault(("area", name), []).append(
        (abs(signed_area(xy)), _inside(xy), xy))
    return 0


def _entry(what: str, name: str, pieces: list, plants: list) -> tuple:
    """A key entry (numbered later) and its marks, said once within reach."""
    from src.geometry import in_ring
    pieces = sorted(pieces, key=lambda p: -p[0])
    inside: set = set()
    for _area, _pt, xy in pieces:
        if xy is None:
            continue
        xs, ys = [p[0] for p in xy], [p[1] for p in xy]
        lo_x, hi_x, lo_y, hi_y = min(xs), max(xs), min(ys), max(ys)
        for i, ((px, py), _name) in enumerate(plants):
            if (lo_x <= px <= hi_x and lo_y <= py <= hi_y
                    and in_ring(px, py, xy)):
                inside.add(i)
    counts = Counter(plants[i][1] for i in inside)
    marks: list = []
    for _area, pt, _xy in pieces:
        if all(math.dist(pt, m) >= REACH_M for m in marks):
            marks.append((round(pt[0], 3), round(pt[1], 3)))
    entry = KeyEntry(0, name, what, len(pieces),
                     area_m2=round(sum(p[0] for p in pieces), 1),
                     plants=len(inside), kinds=len(counts),
                     most=[n for n, _c in counts.most_common(3) if n])
    return entry, marks


def _reading(pt: tuple) -> tuple:
    """Reading order: rows from the north, west to east within a row."""
    return (-math.floor(pt[1] / ROW_M), pt[0])


def key_lines(e: KeyEntry) -> tuple:
    """The key's words for ``e``: its name, what it holds, and the plants
    placed in it most."""
    name = e.name + (f" (×{e.pieces})" if e.pieces > 1 else "")
    if e.what == "object":
        return name, "", ""
    size = (f"{e.area_m2:.0f} m²" if e.area_m2 >= 10 else
            f"{e.area_m2:.1f} m²")
    if not e.plants:
        return name, f"{size}, nothing planted", ""
    plants = "1 plant" if e.plants == 1 else f"{e.plants:,} plants"
    kinds = "1 kind" if e.kinds == 1 else f"{e.kinds} kinds"
    return (name, f"{size}, {plants} of {kinds}",
            "Most: " + ", ".join(e.most) if e.most else "")
