"""
plan_drawing.py — the design PDF's keyed plan (V4.31, F351).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The page the owner asked for after the park's hand-drawn A3 sheet: the lot from
above, each named place numbered on it and named in a key beneath. The drawing
underneath is ``height_map.build_height_map``'s (the same frame, outlines and
plants, so the two pages agree); this numbers what is drawn on the ground.

* **Pieces that share a name share a number** (22 "Garden court" pieces are one
  entry), said once within :data:`REACH_M`, largest piece first: the map's own
  rule for its names (V4.30).
* **What nobody named goes by what it is** (V5.13): a bed by the name its own
  page gives it (*Bed 1*, ``planting_places.names``), a deck as the deck. Until
  then only what a person had named was in the key, and few name a bed: a
  homeowner's page read "1 Downspout (×3)" and nothing else, and the next one
  sent them to *Bed 1*.
* **The scan's "Building" is no name** (V5.13): the key had begun "Building
  (×3), 460 m²", a person's house and two neighbours' of which a hand's width
  shows. A house reads as a house; one with a name of its own is numbered.
* **Beds first, in the order of their own pages** (so *Bed 1* is number 1 where
  none has a name), **then the other places, then things placed**, each in
  reading order from the north-west, so a number is found where the eye expects
  it.
* **Every number in the key is on the drawing** (V5.11). A house next door that
  shows as a strip at the lot's edge has its number on the strip, and what lies
  past the drawing's edge has neither: the example yard's key began "1 House
  next door" and "11 Garage next door" with no 1 and no 11 to find.
* **The key counts; it does not describe.** An area's size, and the plants and
  kinds placed inside it, counted from the design. The sketch's hand-written
  lines were the author's; the app does not pretend to write them. **A plant is
  counted once**, in the bed ``planting_places.homes`` says it is planted in, so
  a bed's number of plants is the same here and on its own drawing. **A fruit
  tree is counted by itself** (V5.21): it is to plant and is none of the design's
  plants, and an orchard of six had "nothing planted" in it.

Qt-free: ``pdf_plan_drawing`` draws it, so a test reads the model directly.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field
from typing import Callable, NamedTuple, Optional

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
    fruit: int = 0           # fruit trees to plant (src/fruit_trees.py)
    most: list = field(default_factory=list)   # up to three, most placed first
    bed: bool = False        # somewhere to plant, so worth saying when empty


@dataclass
class PlanDrawing:
    under: object = None                       # height_map.HeightMap
    marks: list = field(default_factory=list)  # [(number, [(x, y)])]
    pieces: dict = field(default_factory=dict)  # number: every piece's (x, y),
                                               # for one with no room at its first
    key: list = field(default_factory=list)    # [KeyEntry]
    trees: int = 0                             # trees already standing


def build_plan_drawing(project: dict, *, get_plant: Optional[Callable] = None
                       ) -> PlanDrawing:
    """The keyed plan of ``project``, in the height map's metres."""
    from src.height_map import build_height_map
    from src.planting_places import homes, names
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
    beds: list = []                            # every bed's ring, named or not
    feats = project.get("features") or []
    fruit = [at(f["geometry"]["coordinates"][1], f["geometry"]["coordinates"][0])
             for f in feats if _to_plant(f)]
    called = names(project, ProjectStore(project).placed_plants)
    turn = {n: i for i, n in enumerate(called)}
    for n, f in enumerate(feats):
        pd.trees += _piece(f, at, (hm.width_m, hm.height_m), groups, beds,
                           called.get(n, ""), turn.get(n, len(turn)))
    home = homes([where for where, _name in plants], beds)
    entries = [_entry(what, name, pieces, plants, home,
                      _inside_of(pieces, fruit, homes(fruit, beds)))
               + (min(p.turn for p in pieces),)
               for (what, name), pieces in groups.items()]
    entries.sort(key=lambda e: (not e[0].bed, e[0].what != "area",
                                e[3], _reading(e[1][0])))
    for number, (entry, marks, every, _t) in enumerate(entries, start=1):
        entry.number = number
        pd.key.append(entry)
        pd.marks.append((number, marks))
        pd.pieces[number] = every
    return pd


class _Piece(NamedTuple):
    """One drawn thing of a name: where its number goes, its ring where it is
    an area, which of the beds it is, and its turn among their pages."""
    area: float
    mark: tuple
    ring: Optional[list] = None
    bed: Optional[int] = None
    turn: int = 0


def _to_plant(f: dict) -> bool:
    """A tree marked as one to plant: a fruit tree (V5.21)."""
    props = f.get("properties") or {}
    return bool(props.get("element_type") == "existing_tree"
                and props.get("to_plant")
                and (f.get("geometry") or {}).get("type") == "Point")


def _named(f: dict) -> str:
    """The name a drawn or placed thing carries, if any."""
    props = f.get("properties") or {}
    return str(props.get("label") or props.get("name") or "").strip()


def _piece(f: dict, at, frame: tuple, groups: dict, beds: list,
           called: str, turn: int) -> int:
    """File ``f`` under its name in ``groups``, if the drawing (``frame``, its
    size) shows any of it, and its ring in ``beds`` if it is one; 1 for a tree
    already standing. ``called`` is what a bed nobody named goes by, ``turn``
    its place among the beds' own pages."""
    from src import hollow, yard_kinds
    from src.geometry import ring_within, signed_area
    from src.height_map import _inside
    from src.planting_places import is_bed
    from src.project import scans_word
    props = f.get("properties") or {}
    et = props.get("element_type")
    geom = f.get("geometry") or {}
    if props.get("plant_id") or et == "property_boundary":
        return 0
    name = _named(f)
    if et == "existing_tree":
        if not _to_plant(f):
            return 1
        et = "structure"                        # a fruit tree goes in with it
    if et == "canopy_footprint" and scans_word(props):
        name = ""
    if et == "structure" and geom.get("type") == "Point":
        lng, lat = geom["coordinates"][:2]
        x, y = at(lat, lng)
        if name and 0 <= x <= frame[0] and 0 <= y <= frame[1]:
            groups.setdefault(("object", name), []).append(_Piece(0.0, (x, y)))
        return 0
    kind = yard_kinds.kind_of(f)
    if geom.get("type") == "LineString" and yard_kinds.is_dug(f):
        name = name or kind.words               # a swale is ground too (V5.21)
        xy = hollow.drawn(f, [at(c[1], c[0]) for c in geom["coordinates"]])[0]
    elif geom.get("type") != "Polygon" or kind is None:
        return 0
    else:
        if not name and et == "custom_shape":
            name = called or kind.words
        xy = [at(c[1], c[0]) for c in yard_kinds.footprint_ring(f) or []]
    if len(xy) < 4:
        return 0
    bed = None
    if is_bed(f):
        bed = len(beds)
        beds.append(xy)
    seen = ring_within(xy, *frame)
    if name and seen:
        groups.setdefault(("area", name), []).append(
            _Piece(abs(signed_area(xy)), _inside(seen), xy, bed,
                   0 if bed is None else turn))
    return 0


def _inside_of(pieces: list, stems: list, home: list) -> set:
    """Which of ``stems`` (their ``(x, y)``; ``home``, the bed each is in) stand
    in one of ``pieces``: in that bed, or on that lawn or in that court and in
    no bed that lies on it."""
    from src.geometry import in_ring, ring_box
    inside: set = set()
    for piece in pieces:
        if piece.bed is not None:
            inside |= {i for i, n in enumerate(home) if n == piece.bed}
        elif piece.ring:
            lo_x, lo_y, hi_x, hi_y = ring_box(piece.ring)
            inside |= {i for i, (x, y) in enumerate(stems)
                       if home[i] is None and lo_x <= x <= hi_x
                       and lo_y <= y <= hi_y and in_ring(x, y, piece.ring)}
    return inside


def _entry(what: str, name: str, pieces: list, plants: list, home: list,
           fruit: set) -> tuple:
    """A key entry (numbered later) and its marks, said once within reach."""
    pieces = sorted(pieces, key=lambda p: -p.area)
    inside = _inside_of(pieces, [where for where, _name in plants], home)
    counts = Counter(plants[i][1] for i in inside)
    marks: list = []
    for piece in pieces:
        pt = piece.mark
        if all(math.dist(pt, m) >= REACH_M for m in marks):
            marks.append((round(pt[0], 3), round(pt[1], 3)))
    entry = KeyEntry(0, name, what, len(pieces),
                     area_m2=round(sum(p.area for p in pieces), 1),
                     plants=len(inside), kinds=len(counts), fruit=len(fruit),
                     most=[n for n, _c in counts.most_common(3) if n],
                     bed=any(p.bed is not None for p in pieces))
    return entry, marks, [p.mark for p in pieces]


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
    trees = "1 fruit tree" if e.fruit == 1 else f"{e.fruit} fruit trees"
    if not e.plants:
        holds = trees if e.fruit else "nothing planted" if e.bed else ""
        return name, f"{size}, {holds}" if holds else size, ""
    plants = "1 plant" if e.plants == 1 else f"{e.plants:,} plants"
    kinds = "1 kind" if e.kinds == 1 else f"{e.kinds} kinds"
    return (name, f"{size}, {plants} of {kinds}"
            + (f" and {trees}" if e.fruit else ""),
            "Most: " + ", ".join(e.most) if e.most else "")
