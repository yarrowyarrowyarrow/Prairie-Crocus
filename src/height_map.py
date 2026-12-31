"""
height_map.py — the plan drawn by how tall each plant grows (V3.89, F303).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The owner (V3.89), of the picture in the V3.88 plan: "I like the height map.
Maybe lets include this in the pdf export document as another map/visual."

The planting map (``planting_map``) answers *where each kind goes*; it draws
every plant as the same numbered dot. It cannot answer what V3.88's grammar is
for: *what a person sees from where they stand*. This drawing can. Each plant
is a disc as wide as it grows (``yard_overview.canopy_m``, an estimate where
no spread is recorded), shaded in three steps of one hue by its grown height,
at the grammar's own steps (``bed_composition.GROUND_M``, ``STRUCTURE_M``), so
the drawing and the grammar cannot disagree about what is low and what is tall.
Trees, shrubs, vines and water plants are grey, as what they are: a woody plant
is taller than every band and its crown would bury the planting the bands are
for, and a water plant stands in water. A plant with no height recorded is
drawn open, never guessed into a band (P9).

Under the plants, pale, is what the person drew: buildings, paths, patios,
decks, lawns, beds, water, fences, walls and hedges. Where the beds are seen
from is said in words on the drawing: each path, patio, deck and lawn
(``sight_lines.NOUNS``), and the street's side only when it is known, told or
measured (``frontage``), as the 3D preview draws a street (P9: never where it
is only assumed). Beside each, the page says how many of the banded plants
stand within ``sight_lines.BESIDE_M`` of it and how tall the tallest grows: the
sight line (F304) made checkable on paper, for a plan or a hand-placed design
alike.

Qt-free: metres in, metres out; ``pdf_height_map`` draws it on the page.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional

#: Room around the drawing (m).
MARGIN_M = 1.0
#: The smallest disc drawn (m), so a plant with a tiny spread still shows.
MIN_RADIUS_M = 0.12
#: The bands, in the key's order, with their colours: one hue light to dark
#: (checked as an ordered scale on the page's paper, the V3.89 plan), then
#: the plants with rules of their own, then the unrecorded.
BANDS = ("low", "mid", "tall", "own", "unknown")
COLOURS = {"low": "#519ced", "mid": "#2370cd", "tall": "#0e3d7e",
           "own": "#b3b3b3", "unknown": "#ffffff"}
#: Each drawn area's look, by what it is: (fill, outline).
AREA_LOOK = {"building": ("#d6d6d6", "#8a8a8a"),
             "path": ("#e6e2da", "#9a9488"),
             "lawn": ("#eef3e6", "#a9b99a"),
             "bed": ("#f4f0e6", "#c9bfa8"),
             "dug": ("#e7f0ec", "#8fb3a8"),
             "channel": ("#e1ebf0", "#8fabb8"),
             "water": ("#e8eef0", "#9fb3ba"),
             "other": ("#efefef", "#b0b0b0"),
             "canopy": ("", "#9e9e9e")}
#: A drawn line's look: one that stands (a fence or a wall), an existing
#: hedge, or any other; and a tick down into a rain garden or a swale
#: (``src/hollow.py``, V5.21).
LINE_LOOK = {"built": "#6d6d6d", "hedge": "#8aa37b", "line": "#9a9a9a",
             "tick": "#7f9fa8"}
_OWN_TYPES = {"tree": "tree", "shrub": "shrub", "vine": "vine",
              "aquatic": "water plant"}


@dataclass
class HeightMap:
    width_m: float = 0.0
    height_m: float = 0.0
    boundary: list = field(default_factory=list)   # [(x, y)]
    discs: list = field(default_factory=list)      # [(x, y, r, band)]
    areas: list = field(default_factory=list)      # [(look, [(x, y)])]
    lines: list = field(default_factory=list)      # [(look, [(x, y)])]
    labels: list = field(default_factory=list)     # [(x, y, words, angle)]
    key: list = field(default_factory=list)        # [(band, words, count)]
    seen: list = field(default_factory=list)       # [(noun, count, tallest)]
    frame: tuple = ()        # (centre lat, centre lng, x0, y0): V4.31's key


def band_of(row: dict) -> str:
    """``low``, ``mid`` or ``tall`` by the grammar's steps; ``own`` for a
    tree, shrub, vine or water plant; ``unknown`` with no height."""
    from src import bed_composition as bc
    t = ((row or {}).get("plant_type") or "").strip().lower()
    if t in _OWN_TYPES:
        return "own"
    h = bc.height_of(row)
    if h <= 0:
        return "unknown"
    return ("low" if h < bc.GROUND_M else "mid" if h < bc.STRUCTURE_M
            else "tall")


def key_words(band: str, own_types: Optional[list] = None) -> str:
    """The key's words for a band."""
    from src import bed_composition as bc
    low, tall = round(bc.GROUND_M * 100), round(bc.STRUCTURE_M * 100)
    if band == "own":
        names = own_types or ["tree", "shrub"]
        words = (", ".join(names[:-1]) + " or " + names[-1]
                 if len(names) > 1 else names[0])
        return words[0].upper() + words[1:]
    return {"low": f"Under {low} cm", "mid": f"{low} to {tall} cm",
            "tall": f"{tall} cm and taller",
            "unknown": "Height not recorded"}[band]


def _look(f: dict) -> Optional[str]:
    from src import yard_kinds
    props = f.get("properties") or {}
    if yard_kinds.is_building_footprint(props):
        return "building"
    kind = yard_kinds.kind_of(f)
    key = kind.key if kind is not None else ""
    if key in ("path", "patio", "deck"):
        return "path"
    if key in ("lawn", "native_lawn"):
        return "lawn"
    if yard_kinds.look_of(f) == "water":
        return "water"
    if yard_kinds.is_dug(f):
        return "dug"
    if yard_kinds.is_fill(f):
        return "bed"
    return "other" if kind is not None else None


def build_height_map(project: dict, *, get_plant: Optional[Callable] = None,
                     sights: bool = True) -> HeightMap:
    """The height drawing of ``project``: its placed plants, what is drawn
    under them and the words for where it is seen from, in metres east and
    north of the drawing's corner. ``sights=False`` leaves out how tall the
    plants beside each path and lawn stand, half the work, for a drawing that
    does not say it (``yard_sketch``, V5.03)."""
    from src.project_store import ProjectStore
    from src.projection import Projector
    from src.yard_overview import canopy_m
    if get_plant is None:
        from src.db.plants import get_plant                 # noqa: PLC0415
    hm = HeightMap()
    project = project or {}
    plants = [p for p in ProjectStore(project).placed_plants
              if p.get("lat") is not None and p.get("lng") is not None]
    ring = _boundary(project)
    pts = ring or [(float(p["lat"]), float(p["lng"])) for p in plants]
    if not pts:
        return hm
    proj = Projector(sum(p[0] for p in pts) / len(pts),
                     sum(p[1] for p in pts) / len(pts))
    rows: dict = {}
    raw = []
    for p in plants:
        pid = p.get("plant_id")
        if pid not in rows:
            rows[pid] = get_plant(pid) or {}
        x, y = proj.to_xy(float(p["lat"]), float(p["lng"]))
        raw.append((x, y, max(MIN_RADIUS_M, canopy_m(rows[pid]) / 2.0),
                    band_of(rows[pid]), rows[pid]))
    lot = [proj.to_xy(la, ln) for la, ln in ring]
    xs = [x for x, _y in lot] + [d[0] + s * d[2] for d in raw for s in (-1, 1)]
    ys = [y for _x, y in lot] + [d[1] + s * d[2] for d in raw for s in (-1, 1)]
    x0, y0 = min(xs) - MARGIN_M, min(ys) - MARGIN_M
    hm.width_m = round(max(xs) + MARGIN_M - x0, 2)
    hm.height_m = round(max(ys) + MARGIN_M - y0, 2)
    hm.frame = (proj.lat0, proj.lng0, x0, y0)

    def at(x, y):
        return (round(x - x0, 3), round(y - y0, 3))

    hm.boundary = [at(x, y) for x, y in lot]
    if hm.boundary and hm.boundary[0] != hm.boundary[-1]:
        hm.boundary.append(hm.boundary[0])
    # Biggest first, so the small plants are drawn over them.
    for x, y, r, band, _row in sorted(raw, key=lambda d: -d[2]):
        hm.discs.append((*at(x, y), round(r, 3), band))
    _drawn(hm, project, proj, at)
    _street(hm, project, lot, at)
    counts = {b: sum(1 for d in raw if d[3] == b) for b in BANDS}
    own = []
    for d in raw:
        name = _OWN_TYPES.get((d[4].get("plant_type") or "").lower())
        if name and name not in own:
            own.append(name)
    order = [n for n in _OWN_TYPES.values() if n in own]
    for band in BANDS:
        if band in ("low", "mid", "tall") or counts[band]:
            hm.key.append((band, key_words(band, order), counts[band]))
    hm.seen = _seen(project, proj, raw) if sights else []
    return hm


def _seen(project: dict, proj, raw: list) -> list:
    """``[(noun, count, tallest_m)]``: for each place a person stands, the
    banded plants within ``sight_lines.BESIDE_M`` of it and the tallest of
    them, in the order they were drawn; none without shapely."""
    from src import bed_composition as bc
    from src import sight_lines
    try:
        views = sight_lines.views_for(proj, project.get("features") or [])
    except ImportError:
        return []
    near: dict = {}
    for x, y, _r, band, row in raw:
        if band not in ("low", "mid", "tall"):
            continue
        d, noun = views.nearest(x, y)
        if d is not None and d <= sight_lines.BESIDE_M:
            n, top = near.get(noun, (0, 0.0))
            near[noun] = (n + 1, max(top, bc.height_of(row)))
    return [(noun, *near[noun]) for noun in views.nouns if noun in near]


def height_words(metres: float) -> str:
    """A grown height in words: centimetres under a metre."""
    return (f"{round(metres * 100)} cm" if metres < 1.0
            else f"{metres:.1f} m".replace(".0 m", " m"))


def _boundary(project: dict) -> list:
    """The first property-boundary ring as ``[(lat, lng)]``."""
    for f in project.get("features") or []:
        props = f.get("properties") or {}
        if props.get("element_type") != "property_boundary":
            continue
        coords = ((f.get("geometry") or {}).get("coordinates") or [[]])[0]
        ring = [(float(c[1]), float(c[0])) for c in coords if len(c) >= 2]
        if len(ring) >= 3:
            return ring
    return []


def _drawn(hm: HeightMap, project: dict, proj, at) -> None:
    """What the person drew, pale, and the words for each viewpoint."""
    from src import hollow, sight_lines, yard_kinds
    hollows = []
    for f in project.get("features") or []:
        props = f.get("properties") or {}
        et = props.get("element_type")
        if props.get("plant_id") or et == "property_boundary":
            continue
        geom = f.get("geometry") or {}
        if geom.get("type") == "LineString":
            look = ("hedge" if yard_kinds.hedge_kind(f) else "built"
                    if yard_kinds.line_height(f) else "line")
            pts = [at(*proj.to_xy(c[1], c[0]))
                   for c in geom.get("coordinates") or [] if len(c) >= 2]
            if yard_kinds.is_dug(f):
                ring, marks = hollow.drawn(f, pts, hollow.every(hm.width_m))
                if ring:
                    hm.areas.append(("channel", ring))
                    hollows.append((ring, marks))
            elif len(pts) >= 2:
                hm.lines.append((look, pts))
            continue
        if et == "existing_tree" and geom.get("type") == "Point":
            hm.areas.append(("canopy", _circle(proj, at, geom, props)))
            if props.get("to_plant"):           # a fruit tree, named (V5.21)
                lng, lat = geom["coordinates"][:2]
                hm.labels.append((*at(*proj.to_xy(lat, lng)),
                                  str(props.get("label") or ""), 0))
            continue
        look = _look(f)
        ring = yard_kinds.footprint_ring(f) if look else None
        if not ring or len(ring) < 4:
            continue
        xy = [at(*proj.to_xy(c[1], c[0])) for c in ring]
        hm.areas.append((look, xy))
        if look == "dug":
            hollows.append(hollow.drawn(f, xy, hollow.every(hm.width_m)))
        words = _object_words(f) if et == "structure" else ""
        if words:
            # A brush pile is a pale circle that reads as a plant with no
            # height recorded unless it says what it is.
            x, y = _inside(xy)
            hm.labels.append((x, y, words, 0))
        if yard_kinds.bed_edge(f) == "front":
            kind = yard_kinds.kind_of(f)
            noun = sight_lines.NOUNS.get(kind.key if kind else "", "path")
            x, y = _inside(xy)
            hm.labels.append((x, y, noun, 0))
    hm.areas = largest_first(hm.areas)
    ground = [ring for look, ring in hm.areas if look not in _ABOVE]
    for ring, marks in hollows:
        hm.lines += [("tick", list(t))
                     for t in hollow.in_sight(marks, ring, ground)]


#: What stands over the ground: it stays where it was drawn.
_ABOVE = ("canopy", "building")


def largest_first(areas: list) -> list:
    """``areas`` (whose first two are a look and a ring) with the ground in
    them largest first, as the map lays it: a deck drawn before the lawn it
    stands on was under it on paper (V5.21). A house and a tree's crown keep
    their places in the order."""
    from src.geometry import signed_area
    ground = iter(sorted((a for a in areas if a[0] not in _ABOVE),
                         key=lambda a: -abs(signed_area(a[1]))))
    return [a if a[0] in _ABOVE else next(ground) for a in areas]


def _object_words(f: dict) -> str:
    """A placed object's name, "brush pile" or "bee hotel"; nothing for a
    door, downspout or spigot on a wall, which the house already says."""
    from src import wall_objects, yard_kinds
    from src.db.structures import get_structure
    props = f.get("properties") or {}
    sid = yard_kinds.struct_id_of(props)
    sdef = get_structure(sid) or props.get("struct_def") or {}
    if wall_objects.is_wall_object(sdef):
        return ""
    kind = yard_kinds.kind_of(f)
    words = kind.words if kind is not None else (sdef.get("name") or "")
    return words[:1].lower() + words[1:]


def _circle(proj, at, geom: dict, props: dict) -> list:
    import math
    lng, lat = geom["coordinates"][:2]
    cx, cy = proj.to_xy(float(lat), float(lng))
    r = float(props.get("canopy_radius_m") or 3.0)
    return [at(cx + r * math.cos(t), cy + r * math.sin(t))
            for t in (i / 32 * math.tau for i in range(33))]


def _inside(xy: list) -> tuple:
    """A point inside a drawn outline, for its words."""
    try:
        from shapely.geometry import Polygon
        pt = Polygon(xy).buffer(0).representative_point()
        return (round(pt.x, 3), round(pt.y, 3))
    except Exception:                                      # noqa: BLE001
        n = len(xy)
        return (sum(p[0] for p in xy) / n, sum(p[1] for p in xy) / n)


def _street(hm: HeightMap, project: dict, lot: list, at) -> None:
    """"street side" outside the lot edge that faces the street, only when its
    side is known (told or measured, never assumed: P9). Along an east or west
    edge it runs down or up the edge, as a map labels a road, so the words fit
    the margin a horizontal label would run out of."""
    import math
    if len(lot) < 3:
        return
    try:
        from src.frontage import frontage_for_project
        front = frontage_for_project(project)
    except Exception:                                      # noqa: BLE001
        return
    if not front.known:
        return
    b = math.radians(front.bearing)
    toward = (math.sin(b), math.cos(b))
    cx = sum(p[0] for p in lot) / len(lot)
    cy = sum(p[1] for p in lot) / len(lot)
    best = max(range(len(lot)), key=lambda i: (
        ((lot[i][0] + lot[(i + 1) % len(lot)][0]) / 2 - cx) * toward[0]
        + ((lot[i][1] + lot[(i + 1) % len(lot)][1]) / 2 - cy) * toward[1]))
    a, c = lot[best], lot[(best + 1) % len(lot)]
    mx, my = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0
    angle = 90 if toward[0] > 0.7 else -90 if toward[0] < -0.7 else 0
    hm.labels.append((*at(mx + toward[0] * 0.6, my + toward[1] * 0.6),
                      "street side", angle))
