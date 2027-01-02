"""
bird_body_plan.py — which body a bird is drawn with, and where it stands (F174,
V2.97).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md. The 3D scene drew every
bird as one of three builds picked by words in its common name, and perched
every one inside the crown of a plant it is tied to. So a Sandhill Crane sat
0.74 m up an arrowhead as a three-metre songbird, a Snow Goose among the stems
of a saltgrass, a Red-tailed Hawk inside a poplar's leaves, and a Ruffed Grouse
in a bearberry mat 15 cm tall. Over 400 random designs those birds were in 45%
of them. Seeing where an animal lives is the point of drawing it; drawing it
where it could not be teaches the opposite.

Two things here, both decided once, in Python, for the viewer to draw:

* **the body** — its BUILD, one of nine, from the bird's GENUS
  (:data:`PLAN_BY_GENUS`), a recorded field, where the name words could only ever
  find woodpeckers and hummingbirds. The build says where it stands and how it
  sits. What the bird looks like is its own since V5.38 (F118): its form is a row of
  ``src/bird_forms.py`` and its colours one of ``src/bird_plumage.py``, which
  :func:`appearance` sends as ``look`` and the viewer draws
  (``html/scene3d/21k-birds.js``);
* **where it stands** — :func:`place`, by the build's stance: perched in a crown
  (the songbirds, as before), on the top of a real tree (hawks, owls), on the
  ground beside its plant (grouse, cranes), or on a pond's water (ducks, geese).
  A songbird's twig is the viewer's to find since V5.41 (``21l-perches.js``): it
  knows where the plant's shoots end. Over a plant of ``LOW_PLANT_M`` or less the
  songbird stands on the ground (``scene_wildlife``).

Three numbers of the bodies are needed to place them (:data:`PERCH_PITCH`,
:data:`WATERLINE`, :data:`PERCH_FOOT`). They were the baked builds' until V5.38, and
the bodies drawn since are made to them: ``tests/test_bird_forms.py`` holds that a
hawk's soles are where its tree's top is, and that a swimmer lies in the water.

Qt-free and DB-free.
"""

from __future__ import annotations

import math
from typing import Callable, Optional

from src import bird_forms
from src.pond_habit import (DRAWN_WATER_M, POND_WATER_RX, POND_WATER_RY,
                            WATER_SURFACE_M)

# ── The body ──────────────────────────────────────────────────────────────────

#: Genus → build. The catalogue's genera, and the ones next to them in the same
#: families a prairie list is likely to add.
PLAN_BY_GENUS = {
    # hawks and falcons
    "falco": "raptor", "buteo": "raptor", "accipiter": "raptor",
    "circus": "raptor",
    # owls
    "bubo": "owl", "strix": "owl", "asio": "owl", "aegolius": "owl",
    "athene": "owl", "megascops": "owl", "glaucidium": "owl",
    # grouse and ptarmigan
    "bonasa": "grouse", "lagopus": "grouse", "dendragapus": "grouse",
    "canachites": "grouse", "tympanuchus": "grouse", "centrocercus": "grouse",
    # ducks, geese, cranes
    "anas": "duck", "spatula": "duck", "mareca": "duck", "aythya": "duck",
    "bucephala": "duck", "anser": "goose", "branta": "goose", "chen": "goose",
    "grus": "crane", "antigone": "crane",
    # woodpeckers and hummingbirds (what the name words used to find)
    "dryobates": "woodpecker", "picoides": "woodpecker", "colaptes": "woodpecker",
    "sphyrapicus": "woodpecker", "melanerpes": "woodpecker",
    "dryocopus": "woodpecker",
    "archilochus": "hummer", "selasphorus": "hummer", "calypte": "hummer",
}

#: For a bird with no scientific name only: the words the name table used.
_NAME_WORDS = (("woodpecker", "woodpecker"), ("sapsucker", "woodpecker"),
               ("flicker", "woodpecker"), ("hummingbird", "hummer"))

#: Where each build stands.
STANCE = {"passerine": "crown", "woodpecker": "crown", "hummer": "crown",
          "raptor": "tree", "owl": "tree", "grouse": "ground",
          "crane": "ground", "duck": "water", "goose": "water"}

#: How far a build is tipped nose-up on a perch, radians; the songbirds use the
#: viewer's own 0.45. A hawk sits about 55 degrees from the level and an owl nearly
#: upright; each body is drawn as it sits and turned back by this (21k-birds.js).
PERCH_PITCH = {"raptor": 1.0, "owl": 1.2}

#: How high above its feet a swimming build floats, per metre of wingspan.
WATERLINE = {"duck": 0.1062, "goose": 0.118}

#: How far below its centre a tree build's feet are, per metre of wingspan: its centre
#: sits this high over the top it grips (``foot_at`` in src/bird_forms.py).
PERCH_FOOT = {"raptor": 0.1052, "owl": 0.1367}

#: A swimmer is on a drawn pond where a circle as wide as this many of itself lies
#: open between its shores; on a smaller one it would lie like a boat in a basin.
OPEN_WATER_LONG = 3.0
#: How long a swimming build is, per metre of wingspan: about (src/bird_forms.py).
SWIMS_LONG = {"duck": 0.6, "goose": 0.5}
#: m: and so far it keeps from the edge of that water, and from who else swims there.
SWIMS_CLEAR_M = 0.1

#: A hawk or owl perches only on a tree drawn at least this tall, on its top.
TREE_MIN_M = 3.0
#: A ground bird stands IN a plant this low (a mat, a sedge), BESIDE a taller one; and
#: a songbird stands at it, and does not hang over it on a twig (V5.41).
LOW_PLANT_M = 0.4
#: A hawk with no tree to sit in circles this high over the design.
SOAR_M = 25.0
_SOAR_R = (8.0, 18.0)


def plan_for(scientific_name: str, common_name: str = "") -> str:
    """The build a bird is drawn with."""
    genus = (scientific_name or "").strip().split(" ")[0].lower()
    if genus in PLAN_BY_GENUS:
        return PLAN_BY_GENUS[genus]
    if not genus:
        n = (common_name or "").lower()
        for word, plan in _NAME_WORDS:
            if word in n:
                return plan
    return "passerine"


def appearance(name: str, scientific_name: str = "") -> dict:
    """The appearance bag the viewer draws a bird from: its build, how it moves and sits,
    and its ``look``, which is its species' own (src/bird_forms.py) or, for a bird that
    nobody has looked at yet, a plain one's of its build."""
    plan = plan_for(scientific_name, name)
    out = {"kind": "bird", "build": plan, "anim": "hover" if plan == "hummer" else "perch",
           "look": bird_forms.look_for(scientific_name, plan)}
    if plan in PERCH_PITCH:
        out["perch_pitch"] = PERCH_PITCH[plan]
    return out


# ── Where it stands ───────────────────────────────────────────────────────────

def place(creature: dict, anchor: dict, plants: list, scene: dict,
          food: list, drawn_height: Callable[[dict], float],
          taken: Optional[set] = None, rels: Optional[dict] = None) -> bool:
    """Put a bird ``creature`` (a ``wildlife_for_scene`` record) where its build
    stands, rewriting its position, ``h``, ``route`` and ``app["anim"]``.

    ``anchor`` is the plant it was given, ``plants`` every plant as drawn,
    ``food`` every plant in the design this species is tied to, by any
    relationship, and ``rels`` that relationship per plant id, for the label
    when the bird sits on another of them. ``drawn_height`` is how tall the
    viewer draws a plant. ``taken`` holds the tree tops already sat on in this
    scene, so two hawks do not share one; the caller keeps it. False means the
    bird has nowhere to be here and is not drawn: an owl with no tree."""
    app = creature.get("app") or {}
    plan = app.get("build") or "passerine"
    stance = STANCE.get(plan, "crown")
    if stance == "crown":
        return True
    seed = int(creature.get("seed") or 0)
    if stance == "tree":
        taken = set() if taken is None else taken
        trees = [p for p in plants
                 if p.get("plant_type") == "tree"
                 and p.get("health_state") != "dead"
                 and drawn_height(p) >= TREE_MIN_M]
        # It sits on a tree it is tied to: its own, else another of its trees
        # in the design, nearest first; never on a top another bird holds.
        mine = sorted((t for t in trees
                       if (t is anchor or any(t is f for f in food))
                       and _top_key(t) not in taken),
                      key=lambda t: (t is not anchor, _d2(t, anchor)))
        if not mine:
            if plan == "owl":
                return False
            _soar(creature, plants, seed)
            return True
        home = mine[0]
        taken.add(_top_key(home))
        if home is not anchor:          # the label names the tree it is on
            creature["on"] = home.get("common_name", creature.get("on", ""))
            creature["on_id"] = home.get("plant_id", creature.get("on_id"))
            creature["rel"] = (rels or {}).get(home.get("plant_id"),
                                               creature.get("rel", ""))
        span = float((creature.get("size") or {}).get("m") or 0.5)
        # Then between its tree and the nearest other tall ones, top to top.
        others = sorted((t for t in trees if t is not home),
                        key=lambda t: _d2(t, home))[:3]
        route = [_tree_top(t, span, plan, drawn_height) for t in [home] + others]
        _set(creature, route, home["x"], home["y"], "perch",
             [_stop(t, rels) for t in [home] + others])
        return True
    if stance == "water":
        pond = _nearest_pond(scene, anchor)
        if pond is not None:
            _on_the_water(creature, pond, plan, seed)
            return True
        if _on_a_drawn_pond(creature, scene, plan, seed, anchor, plants, food, rels):
            return True
    _on_the_ground(creature, anchor, plants, food, seed, drawn_height, rels)
    return True


def _set(creature, route, ax, ay, anim, stops=None):
    creature["x"], creature["y"], creature["h"] = route[0]
    creature["route"] = [list(w) for w in route]
    # What each point is (V4.10, F323): a plant, or None (the sky, the water).
    creature["stops"] = list(stops) if stops else [None] * len(route)
    creature["_ax"], creature["_ay"] = ax, ay
    creature["_fixed"] = True               # spacing leaves a stance alone
    creature["app"]["anim"] = anim


def _stop(p, rels):
    """A route point's plant and what the bird does there: "" where it only
    perches (a hawk's lookout on a tree it has no record with)."""
    pid = p.get("plant_id")
    return {"id": pid, "name": p.get("common_name", ""),
            "rel": (rels or {}).get(pid, "")}


def _d2(a, b):
    return (a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2


def _angle(seed: int) -> float:
    return (seed % 360) * math.pi / 180.0


def _top_key(t):
    return (round(float(t["x"]), 2), round(float(t["y"]), 2))


def _tree_top(t, span, plan, drawn_height):
    """On the tree's top, feet on the tip: where hawks, falcons and owls sit to
    watch, and the one point every crown the viewer draws has. Partway out and
    partway up is inside a poplar's leaves and in the air beside a spruce, which
    has narrowed to a spire by then."""
    return (round(t["x"], 2), round(t["y"], 2),
            round(drawn_height(t) + PERCH_FOOT.get(plan, 0.1) * span, 2))


def _soar(creature, plants, seed):
    """No tree to sit in (a young design): circle over the yard, wings spread."""
    xs = [p["x"] for p in plants] or [0.0]
    ys = [p["y"] for p in plants] or [0.0]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    spread = max(max(xs) - min(xs), max(ys) - min(ys)) / 2.0
    r = min(_SOAR_R[1], max(_SOAR_R[0], spread))
    start = _angle(seed)
    route = [(round(cx + math.cos(start + k * math.pi / 4) * r, 2),
              round(cy + math.sin(start + k * math.pi / 4) * r, 2), SOAR_M)
             for k in range(8)]
    _set(creature, route, cx, cy, "soar")


def _ground_spot(p, seed, drawn_height):
    """In the patch of a low plant, at the crown's edge of a taller one: a grouse
    eats bearberry standing in it, and nothing stands inside a shrub."""
    a = _angle(seed * 11 + 5)
    c = max(0.3, float(p.get("canopy_m") or 0.5))
    r = c * 0.3 if drawn_height(p) <= LOW_PLANT_M else c / 2.0 + 0.25
    return (round(p["x"] + math.cos(a) * r, 2), round(p["y"] + math.sin(a) * r, 2), 0.0)


def _on_the_ground(creature, anchor, plants, food, seed, drawn_height,
                   rels=None):
    """Stand at its plant and walk between its plants, pausing to feed. Feet
    on the ground: a ground build's origin is its feet. Only its own plants since V4.10
    (F323): the two nearest others it once walked to were unrelated filler."""
    stops = [anchor] + [q for q in food if q is not anchor][:3]
    route = [_ground_spot(q, seed + i, drawn_height) for i, q in enumerate(stops)]
    _set(creature, route, anchor["x"], anchor["y"], "walk",
         [_stop(q, rels) for q in stops])


def _nearest_pond(scene, anchor) -> Optional[dict]:
    ponds = [s for s in (scene.get("structures") or [])
             if s.get("struct_id") == "pond" and float(s.get("size_m") or 0) > 0]
    if not ponds:
        return None
    return min(ponds, key=lambda s: _d2(s, anchor))


def _on_the_water(creature, pond, plan, seed):
    """Afloat on the water the viewer draws (pond_habit), sunk to its waterline,
    drifting between points on the same pond."""
    size = float(pond["size_m"])
    rx, ry = POND_WATER_RX * size, POND_WATER_RY * size
    span = float((creature.get("size") or {}).get("m") or 0.5)
    h = round(WATER_SURFACE_M - WATERLINE.get(plan, 0.11) * span, 3)
    start = _angle(seed)
    route = []
    for k in range(4):
        a = start + k * math.pi / 2 + ((seed >> (3 * k)) % 5) * 0.12
        f = 0.35 + 0.25 * (((seed >> (2 * k)) % 4) / 3.0)
        route.append((round(pond["x"] + math.cos(a) * rx * f, 2),
                      round(pond["y"] + math.sin(a) * ry * f, 2), h))
    _set(creature, route, pond["x"], pond["y"], "walk")
    _afloat(creature, plan, span, pond["x"], pond["y"], min(rx, ry))


def _on_a_drawn_pond(creature, scene, plan, seed, anchor, plants, food, rels) -> bool:
    """Afloat on the nearest pond a person drew that is wide enough, by the plants it
    came for and named by them as it was on the ground (V5.41, F582): it swims to where
    the open water is nearest to each, and round a little between. False: there is none."""
    span = float((creature.get("size") or {}).get("m") or 0.5)
    long = SWIMS_LONG.get(plan, 0.5) * span
    open_ = [c for c in open_waters(scene, plants) if 2 * c[2] >= OPEN_WATER_LONG * long]
    if not open_:
        return False
    cx, cy, wide = min(open_, key=lambda c: math.hypot(c[0] - anchor["x"], c[1] - anchor["y"]) - c[2])
    reach = wide - 0.5 * long - SWIMS_CLEAR_M       # its middle keeps so far from the circle's
    h = round(DRAWN_WATER_M - WATERLINE.get(plan, 0.11) * span, 3)
    route, stops = [], []
    for k, q in enumerate([anchor] + [f for f in food if f is not anchor][:3]):
        a, far = math.atan2(q["y"] - cy, q["x"] - cx), math.hypot(q["x"] - cx, q["y"] - cy)
        r = min(reach, far) * (0.9 + 0.1 * ((seed >> k) % 2))
        route.append((round(cx + r * math.cos(a), 2), round(cy + r * math.sin(a), 2), h))
        stops.append(_stop(q, rels))
    # Nobody who swims lies in one place: it has two more at least, and one across the
    # water where its plants all stand on one side of it.
    others = [_angle(seed) + 2.4 * k for k in range(len(route), 3)]
    if len(route) > 2 and max(math.dist(p, q) for p in route for q in route) < long:
        others = [math.atan2(route[0][1] - cy, route[0][0] - cx) + 2.0 + 0.23 * (seed % 10)]
    for a in others:
        route.append((round(cx + 0.7 * reach * math.cos(a), 2), round(cy + 0.7 * reach * math.sin(a), 2), h))
        stops.append(None)
    _set(creature, route, cx, cy, "walk", stops)
    _afloat(creature, plan, span, cx, cy, wide)
    return True


def _afloat(creature, plan, span, cx, cy, wide):
    creature["afloat"] = True
    creature["_water"] = (cx, cy, wide, SWIMS_LONG.get(plan, 0.5) * span)


def share_the_water(creatures: list) -> None:
    """Who swim on one pond at once: each keeps to a strip of it, all of them as deep, on the
    side where its plant is; or a goose goes through a shoveler (V5.41)."""
    ponds: dict = {}
    for c in creatures:
        if c.get("_water"):
            ponds.setdefault(c["_water"][:3], []).append(c)
    for (cx, cy, wide), on_it in ponds.items():
        if len(on_it) < 2:
            continue
        one, two = (math.atan2(c["y"] - cy, c["x"] - cx) for c in (on_it[0], on_it[-1]))
        ux, uy = math.cos(one) - math.cos(two), math.sin(one) - math.sin(two)
        far = math.hypot(ux, uy)
        # (They came for the same plant: side by side before it.)
        ux, uy = (ux / far, uy / far) if far > 0.3 else (-math.sin(one), math.cos(one))
        on_it.sort(key=lambda c: (c["x"] - cx) * ux + (c["y"] - cy) * uy)
        room = 2 * wide - sum(c["_water"][3] for c in on_it) - SWIMS_CLEAR_M * (len(on_it) + 1)
        deep, low = room / len(on_it), -wide
        if deep < 0.15:
            continue            # no room for them all (one that was *placed* has any size): as they were
        for c in on_it:
            half = c["_water"][3] / 2.0
            reach = wide - half - SWIMS_CLEAR_M
            low += SWIMS_CLEAR_M + half
            for w in c["route"]:
                dx, dy = w[0] - cx, w[1] - cy
                a = low + deep * (0.5 + 0.5 * (dx * ux + dy * uy) / reach)
                most = math.sqrt(max(0.0, reach ** 2 - a * a))
                b = min(most, max(-most, dy * ux - dx * uy))
                w[0], w[1] = round(cx + a * ux - b * uy, 2), round(cy + a * uy + b * ux, 2)
            c["x"], c["y"] = c["route"][0][:2]
            low += deep + half


def open_waters(scene: dict, plants=()) -> list:
    """``[(x, y, radius)]``: the widest open circle of each pond that was drawn, in scene
    metres: between its shores and its stones, clear of what lies over it (an island is an
    area drawn later), of what stands in it, and of the plants that rise out of it.
    Nothing without shapely."""
    rows = scene.get("surfaces") or []
    if not any(r.get("kind") == "water" for r in rows):
        return []
    try:
        from shapely.geometry import Point, Polygon
        from shapely.ops import polylabel, unary_union
    except ImportError:
        return []
    out = []
    for i, row in enumerate(rows):
        if row.get("kind") != "water" or len(row.get("ring") or []) < 3:
            continue
        water = Polygon(row["ring"]).buffer(-0.5 * float(row.get("shore_m") or 0.0))
        over = [Polygon(r["ring"]).buffer(0) for r in rows[i + 1:]
                if r.get("kind") != "water" and len(r.get("ring") or []) >= 3]
        over += [Point(s["x"], s["y"]).buffer(float(s["size_m"]) / 2.0)
                 for s in scene.get("structures") or [] if float(s.get("size_m") or 0) > 0]
        over += [Point(p["x"], p["y"]).buffer(max(0.1, float(p.get("canopy_m") or 0.3) / 2.0))
                 for p in plants if float((p.get("drawn") or p).get("height_m") or 0.0) > 0.25]
        left = water.difference(unary_union(over)) if over else water
        for part in getattr(left, "geoms", [left]):
            if part.is_empty or part.geom_type != "Polygon":
                continue
            mid = polylabel(part, 0.1)
            out.append((mid.x, mid.y, part.boundary.distance(mid)))
    return out
