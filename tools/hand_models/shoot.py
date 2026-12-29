#!/usr/bin/env python3
"""
tools/hand_models/shoot.py — photograph plants through the real 3D viewer,
for the before-and-after sheets of the plants made by hand (F369; V4.48 on).

    python tools/hand_models/shoot.py OUT "Achillea borealis" "Solidago rigida"
    python tools/hand_models/shoot.py OUT --all                 # every plant in shots.json
    python tools/hand_models/shoot.py OUT --root OLD/html NAMES # the same pictures from another checkout's viewer
    python tools/hand_models/shoot.py OUT --woody "Prunus virginiana"   # a tree or shrub whose parts are made by hand
    python tools/hand_models/shoot.py OUT --loupe 12,4 "Carex retrorsa" # one of its heads, 12 cm and 4 cm across
    python tools/hand_models/shoot.py OUT --bed 5 "Carex retrorsa" "Carex aurea"  # five of each in one bed, from its edge

For each plant, from ``shots.json`` beside this file: in the middle of its
flowering, a close picture of its flowers, one of the whole plant and one from
seven metres through a long lens (where the light version is drawn); and the
other months listed for it. Each as ``<slug>_m<month>_<view>.jpg`` in OUT, and
``counts.json`` with the triangles the viewer drew for each.

The plant stands in a round bed of soil on a lawn (``in_a_bed``; V4.84), or in
its pond. The cameras come from the plant's own height and width, so a picture
from ``--root`` (the release before) is from the same place. ``focus`` in
shots.json is how far up the plant its flowers are (0.9 where it does not say).

``--woody`` (V4.57) is for a tree or a shrub, whose parts are made by hand on
the body the app grows (``html/scene3d/22k-woodyparts.js``): the rows are
``woody_shots.json``'s, each month its own list of views, and the cameras are
a shrub's (``woody_cameras``): 0.3 m, 0.7 m and 1 m off the crown's surface,
where its blossom and fruit are carried; 4, 10 and 40 m off; the stems' foot;
above. The three cameras above stand at a herb's size from the plant's
middle, which on a 5 m shrub is inside the crown. The air is held still for
these pictures (the top of a shrub swings by more than its close camera
stands off, so a picture was another one every run). ``--kind male`` photographs
the plant as that kind, where its model names kinds (a willow's two sexes: a
plant is one or the other by where it stands, and this one stands at the
origin, where it is the first its model lists); the pictures' names end
``_male``.

``--loupe`` (V4.88) is a magnifier. The close camera looks at the plant's middle
line, and a head that leans out is not in it. This one finds, among the made
plant's own shapes between two heights (``--up``), the thickest cluster of them
that stands nearest the camera, and photographs that from 0.3 m through a long
lens, so many centimetres across: at 4 cm a millimetre is 20 pixels, and one
spikelet can be laid beside its photograph at the same size
(``compare.py``). It reads no row of ``shots.json`` but the flowering month.

``--bed 5`` (V4.88) is a person at the edge of a bed: five of every plant named,
the low in front, drawn as a yard draws them, the nearest whole and the rest
as their pictures. It shows what a plant alone in front of the camera does not:
dead leaves that lie as straight spokes, stems that vanish between a tuft and
its heads, a clump too thin or too bright beside its neighbours.

It plans nothing, uses a throwaway database and reaches no network. It needs
Node with Playwright and a Chromium (as the render tests do). Dev tool: nothing
in ``src/`` imports it and the installers leave ``tools/`` out.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

PX = 800
#: Where the long lens stands, in the viewer's axes (y up).
FAR = (3.5, 1.7, 6.0)


#: How near the close camera may stand (m). The viewer draws nothing nearer
#: than 0.1 m to its camera (01-core.js), so from 0.17 m every flower more than
#: 7 cm this side of the middle was cut away and its stalk ended in the air
#: (V4.75).
NEAREST = 0.3


def cameras(height: float, width: float, focus: float, close: float = 0.0) -> dict:
    """The three cameras for a plant ``height`` tall and ``width`` across whose
    flowers are ``focus`` of the way up it: {view: (at, looks_at, fov or None)}.
    ``close`` is how far the near one stands (m), where a row of shots.json
    says: a flower a centimetre across wants it nearer than a quarter metre.
    Nearer than ``NEAREST`` it stands there instead, with a lens as much
    longer, so the picture holds the same width of the plant."""
    size = max(height, width)
    close = close or min(0.5, max(0.25, 0.28 * height + 0.18))
    lens = None
    if close < NEAREST:
        lens = round(math.degrees(2 * math.atan(math.tan(math.radians(25)) * close / NEAREST)), 1)
        close = NEAREST
    whole = size * 1.7 + 0.25
    aim = focus * height
    reach = math.dist(FAR, (0, 0.5 * height, 0))
    fov = min(20.0, max(4.0, math.degrees(2 * math.atan(0.9 * size / reach)) * 1.6))
    return {
        "close": ([0.55 * close, aim + 0.45 * close, 0.7 * close], [0, aim, 0], lens),
        "whole": ([0.13 * whole, 0.45 * height + 0.33 * whole, whole], [0, 0.5 * height, 0], None),
        "far": (list(FAR), [0, 0.5 * height, 0], round(fov, 1)),
        # From nearly overhead, and from half way up the sky: where a far plant
        # is its flat card, and where it is changing from one card to the other.
        "above": ([0.04 * whole, 0.5 * height + 1.25 * whole, 0.1 * whole], [0, 0.5 * height, 0], None),
        "high": ([0.1 * whole, 0.5 * height + 0.85 * whole, 0.8 * whole], [0, 0.5 * height, 0], None),
        # Down at the leaves about its foot, where they are what a plant is known by.
        "leaf": ([0.2 * width, 0.3 * height + 0.4 * width, 0.9 * width], [0.06 * width, 0.08 * height, 0.24 * width], 32),
    }


def spec(woody: bool = False) -> dict:
    """The rows: shots.json beside this file (``woody``: woody_shots.json), or
    the file ``HAND_SHOTS`` names (a plant whose row is not in the shared one
    yet)."""
    shared = HERE / ("woody_shots.json" if woody else "shots.json")
    return json.loads(Path(os.environ.get("HAND_SHOTS") or shared).read_text(encoding="utf-8"))


#: A plant's id picks its variant (15j-byhand.js: ``indHash(p) % variants``),
#: and ``scene_for`` gives plant ``i`` the id ``i + 1``. Numbered so, every
#: plant photographed is its model's first variant, whichever of the names it
#: is: the one its far picture is of, and, where the variants are the sexes,
#: the one its row's captions are about (V4.60: the second name on the command
#: line had been drawn as the male and the first as the female).
FIRST = 2

#: The bearing a shrub's cameras stand on, from east round toward south: the
#: side the noon sun lights.
WOODY_BEARING = math.radians(50)
#: A shrub's views off its crown's surface: (metres off it, how much higher
#: than the point looked at, as a share of that distance). ``macro`` is 0.3 m
#: off ONE part, the one near that point that stands proudest (shot.cjs: `part`).
WOODY_OFF = {"macro": (0.3, 0.15), "near": (0.7, 0.25), "m1": (1.0, 0.2), "m4": (4.0, -0.1)}
WOODY_ONE = {"macro": 0.3}
#: The same point from 4.7 m, through a lens narrowed to keep it the same size:
#: either side of where a part becomes its picture at Lifelike (4.2 m).
WOODY_SWAP = 4.7


def woody_cameras(height: float, width: float, focus: float = 0.6, edge: float = 0.95) -> dict:
    """The cameras for a tree or shrub ``height`` tall and ``width`` across:
    {view: (at, looks_at, fov or None)}. ``focus`` is how far up the crown its
    close cameras look and ``edge`` how far out the crown's surface is there,
    as a share of its half width (a rounded crown is narrower above its
    middle)."""
    cs, sn = math.cos(WOODY_BEARING), math.sin(WOODY_BEARING)
    r, y = 0.47 * width * edge, focus * height
    on = [r * cs, y, r * sn]

    def off(dist: float, lift: float) -> list:
        return [(r + dist) * cs, y + lift * dist, (r + dist) * sn]

    out = {view: (off(dist, lift), on, None) for view, (dist, lift) in WOODY_OFF.items()}
    lens = math.degrees(2 * math.atan(math.tan(math.radians(25)) * WOODY_OFF["m4"][0] / WOODY_SWAP))
    out["m4b"] = (off(WOODY_SWAP, WOODY_OFF["m4"][1]), on, round(lens, 2))
    middle = [0, 0.5 * height, 0]
    # From a person's height, as far off as the name says from the plant's middle.
    for view, dist in (("m10", 10.0), ("m40", 40.0)):
        out[view] = ([dist * cs * 0.98, 1.7, dist * sn * 0.98], middle, None)
    # The same from 40 m through a long lens, to see what the far picture is made of.
    out["m40long"] = (out["m40"][0], middle, round(math.degrees(2 * math.atan(0.75 * max(height, width) / 40.0)), 2))
    foot = max(1.0, 0.35 * width)
    out["foot"] = ([0.55 * foot, 0.55, 0.75 * foot], [0, 0.35, 0], None)
    whole = max(height, width) * 1.25 + 1.0
    out["above"] = ([0.05 * whole, height + whole, 0.12 * whole], [0, 0.6 * height, 0], None)
    return out


def flower_month(row: dict, want: dict) -> int:
    """The month a plant is photographed in flower: the one shots.json names,
    else the middle of its recorded flowering."""
    import model_references as mr
    from src.scene_contract import _bloom_months
    start, end = _bloom_months(row.get("bloom_period"))
    return int(want.get("flower") or (mr._middle(start, end) if start else 7))


def turned(point: list, degrees: float) -> list:
    """``point`` carried round the plant's own upright axis by ``degrees``."""
    a = math.radians(degrees)
    x, y, z = point
    return [x * math.cos(a) + z * math.sin(a), y, -x * math.sin(a) + z * math.cos(a)]


def woody_jobs(names: list, out: Path, by_rule: bool = False, turn: float = 0.0, views: tuple = (),
               months: tuple = (), kind: str = "") -> tuple:
    """(routes, shots) for the trees and shrubs named, from woody_shots.json:
    each month's own views, or only ``views`` of them, in ``months`` or all.
    ``kind`` marks each plant as that kind of its model's (22k-woodyparts.js
    woodyKindOf) and ends its pictures' names with it. A row's own ``kind`` says
    which one its pictures show, where that is not the one its place draws (the
    Wild Clematis is photographed female, for her plumes: V5.19)."""
    import model_references as mr
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    plan, routes, shots = spec(woody=True), {}, []
    tail = f"_{kind}" if kind else ""
    for i, sci in enumerate(names):
        row, want = rows[sci], plan.get(sci, {})
        slug = mr.slug(sci)
        for month, shown in sorted((want.get("shots") or {}).items(), key=lambda kv: int(kv[0])):
            month = int(month)
            shown = [v for v in shown if not views or v in views]
            if not shown or (months and month not in months):
                continue
            scene = mr.scene_for(row, FIRST * i + 1, month, by_rule=by_rule)
            subject = mr._subject(scene, row)
            if kind or want.get("kind"):
                subject["woody_kind"] = kind or want["kind"]
            cams = woody_cameras(float(subject.get("height_m") or 1.0), float(subject.get("canopy_m") or 1.0),
                                 float(want.get("focus") or 0.6), float(want.get("edge") or 0.95))
            url = f"/__yard/{slug}_{month}{tail}.json"
            routes[url] = scene
            for view in shown:
                at, looks_at, fov = cams[view]
                if turn:
                    at, looks_at = turned(at, turn), turned(looks_at, turn)
                name = f"{slug}_m{month}_{view}{tail}"
                shots.append({"name": name, "scene": url, "at": at, "looks_at": looks_at, "fov": fov,
                              "part": WOODY_ONE.get(view), "aim": (want.get("aim") or {}).get(str(month)),
                              "out": str(out / f"{name}.jpg")})
    return routes, shots


def on_a_drawn_pond(scene: dict) -> dict:
    """``scene`` with what floats in it on the pond the app draws. Every pond
    in a yard is an outline since V3.72 (``src/yard_upgrade.py``), its water a
    flat sheet of a drawn surface's kind; the gallery's own is still the pond
    model. A duckweed was built and photographed on the model for three rounds,
    and in a yard it was under the water (V4.75)."""
    from src import pond_habit, scene_kinds
    ponds = [s for s in scene.get("structures") or [] if s.get("struct_id") == "pond"]
    if not ponds:
        return scene
    ring = [[round(3 * math.cos(math.radians(11.25 * k)), 2), round(3 * math.sin(math.radians(11.25 * k)), 2)]
            for k in range(32)]
    scene["structures"] = [s for s in scene["structures"] if s not in ponds]
    scene["surfaces"] = (scene.get("surfaces") or []) + [
        {"kind": "water", "ring": ring, "shore_m": scene_kinds.POND_SHORE_M}]
    for p in scene["plants"]:
        body = (p.get("drawn") or {}).get("body")
        if body in ("floating", "submerged"):
            p["drawn"] = pond_habit.drawn_block(p, body, [], [ring])
    return scene


#: How far the bed a plant is photographed in reaches from it (m).
BED = 3.0


def in_a_bed(scene: dict, east: float, south: float) -> dict:
    """``scene`` with its plant in a round bed of soil, as a yard has it. Since
    V4.81 the open ground is a lawn of green blades, and a slight green plant
    alone on one could hardly be made out in the pictures it was to be judged
    by (V4.84's six). One that stands in a pond keeps its pond."""
    if any(s.get("kind") == "water" for s in scene.get("surfaces") or []):
        return scene
    ring = [[round(east + BED * math.cos(math.radians(11.25 * k)), 2),
             round(-south + BED * math.sin(math.radians(11.25 * k)), 2)] for k in range(32)]
    scene["surfaces"] = (scene.get("surfaces") or []) + [{"kind": "bed", "ring": ring}]
    return scene


def subject_of(scene: dict, row: dict) -> tuple:
    """(the plant of this row, where it stands in the viewer's axes). Mostly the
    only plant there, at the middle. A climber is posed beside a shrub, and
    ``model_references._subject`` is the tallest in the scene: the three climbing
    peas had the snowberry's size, its months and its portrait (V4.78)."""
    import model_references as mr
    plants = scene.get("plants") or []
    own = [p for p in plants if p.get("common_name") == row["common_name"]]
    if not own or len(own) == len(plants):
        return mr._subject(scene, row), (0.0, 0.0)
    mine = max(own, key=lambda p: float(p.get("height_m") or 0))
    return mine, (float(mine.get("x") or 0), -float(mine.get("y") or 0))


def jobs(names: list, out: Path, by_rule: bool = False, turn: float = 0.0, views: tuple = (),
         variant: int = 0) -> tuple:
    """(routes, shots) for the plants named: their scenes and every picture.
    ``by_rule`` draws each by the general layers, model or no model; ``turn``
    walks every camera that many degrees round the plant; ``variant`` 1 draws
    each as its model's other one (FIRST)."""
    import model_references as mr
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    plan, routes, shots = spec(), {}, []
    for i, sci in enumerate(names):
        row, want = rows[sci], plan.get(sci, {})
        slug = mr.slug(sci)
        months = {flower_month(row, want): list(views or ("close", "whole", "far"))}
        for month, more in (want.get("also") or {}).items():
            months.setdefault(int(month), [])
            months[int(month)] += [v for v in more if v not in months[int(month)]]
        for month, shown in months.items():
            scene = on_a_drawn_pond(mr.scene_for(row, FIRST * i + 1 + variant, month, by_rule=by_rule))
            subject, (east, south) = subject_of(scene, row)
            scene = in_a_bed(scene, east, south)
            cams = cameras(float(subject.get("height_m") or 0.3), float(subject.get("canopy_m") or 0.3),
                           float(want.get("focus") or 0.9), float(want.get("close") or 0))
            # A plant of the water stands on its pond, which is above the ground.
            lift = float((subject.get("drawn") or {}).get("water_m") or 0.0)
            url = f"/__yard/{slug}_{month}.json"
            routes[url] = scene
            for view in shown:
                at, looks_at, fov = cams[view]
                at = turned(at, turn) if turn else at
                at, looks_at = ([q[0] + east, q[1] + lift, q[2] + south] for q in (at, looks_at))
                name = f"{slug}_m{month}_{view}"
                shots.append({"name": name, "scene": url, "at": at, "looks_at": looks_at, "fov": fov,
                              "out": str(out / f"{name}.jpg")})
                # Heads that hang at a plant's edge are nowhere near the middle of it: `head` finds the nearest.
                if view == "close" and want.get("head") and not by_rule:
                    shots[-1]["loupe"] = {"field": want["head"] / 100, "up": want.get("up") or [0.4, 1.01], "part": "pig",
                                          "nth": int(want.get("nth") or 0), "turn": turn, "off": NEAREST}
    return routes, shots


def loupe_jobs(names: list, out: Path, fields: tuple, months: tuple = (), up: tuple = (0.6, 1.01),
               part: str = "pig", nth: int = 0, turn: float = 0.0, variant: int = 0) -> tuple:
    """(routes, shots) of a magnifier over each plant named: ``fields`` are how
    many centimetres each picture is across, ``months`` which (its flowering
    month where none is given). Where it looks is worked out in the page
    (shot.cjs: ``loupe``), from the model as it stands there: its ``nth``
    thickest cluster of ``part`` between the heights ``up``, nearest first."""
    import model_references as mr
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    plan, routes, shots = spec(), {}, []
    for i, sci in enumerate(names):
        row, slug = rows[sci], mr.slug(sci)
        for month in months or (flower_month(row, plan.get(sci, {})),):
            scene = on_a_drawn_pond(mr.scene_for(row, FIRST * i + 1 + variant, month))
            _, (east, south) = subject_of(scene, row)
            url = f"/__yard/{slug}_{month}_loupe.json"
            routes[url] = in_a_bed(scene, east, south)
            for field in fields:
                name = f"{slug}_m{month}_{part}_{field:g}cm" + (f"_t{turn:g}" if turn else "") + (f"_n{nth}" if nth else "")
                shots.append({"name": name, "scene": url, "at": [0, 1, 1], "looks_at": [0, 0, 0], "fov": None,
                              "loupe": {"field": field / 100, "up": list(up), "part": part, "nth": nth,
                                        "turn": turn, "off": NEAREST},
                              "out": str(out / f"{name}.jpg")})
    return routes, shots


#: A person at the edge of a bed: how high their eye is, how much of the picture's
#: height it holds (degrees), and the picture (pixels).
EYE, EYE_LENS, WIDE = 1.5, 40.0, (1600, 900)


def drifts(sizes: list, each: int = 5) -> tuple:
    """Where ``each`` of every plant stand in one bed: (places, width, depth).
    ``sizes`` is each kind's (width, height) in metres; a place is (which kind,
    metres to the right of the bed's middle, metres back from its front). The
    low stand in front. A kind is one drift, its plants by turns a little in
    front and a little behind, and every row of drifts is in the middle."""
    step = [max(0.95 * w, 0.24) for w, _ in sizes]
    room = [q * (1 + 0.5 * (each - 1)) for q in step]
    most = max(max(room), 1.5 * math.sqrt(sum(r * q * 1.2 for r, q in zip(room, step))))
    places, width, back, row = [], 0.0, 0.0, []

    def plant() -> None:
        nonlocal width, back
        long, deep = sum(room[k] for k in row) + 0.12 * (len(row) - 1), max(step[k] for k in row)
        x = -long / 2
        for k in row:
            places.extend((k, x + step[k] * (0.5 + 0.5 * i), back + step[k] * (0.3 if i % 2 else 0.65)) for i in range(each))
            x += room[k] + 0.12
        width, back = max(width, long), back + deep * 1.05

    for k in sorted(range(len(sizes)), key=lambda k: sizes[k][1]):
        if row and sum(room[j] for j in row) + room[k] > most:
            plant()
            row = []
        row.append(k)
    plant()
    return places, width, back


def bed_eye(places: list, sizes: list) -> tuple:
    """(metres off the bed's front, degrees down) for an eye at ``EYE`` that has
    every plant of ``drifts`` in the picture, from as near as that can be."""
    tall = EYE_LENS / 2
    wide = math.degrees(math.atan(math.tan(math.radians(tall)) * WIDE[0] / WIDE[1]))
    back = 1.0
    while True:
        foot = max(math.degrees(math.atan2(EYE, back + z)) for _, _, z in places)
        head = min(math.degrees(math.atan2(EYE - sizes[k][1], back + z)) for k, _, z in places)
        side = max(math.degrees(math.atan2(abs(x) + sizes[k][0] / 2, back + z)) for k, x, z in places)
        if back > 12 or (foot - head) / 2 < 0.94 * tall and side < 0.94 * wide:
            return round(back, 2), (foot + head) / 2
        back += 0.05


def bed_jobs(names: list, out: Path, each: int = 5, months: tuple = (), by_rule: bool = False) -> tuple:
    """(routes, shots): ``each`` of every plant named in one bed, as a person at
    its edge sees them, one picture a month (the first plant's flowering month
    where none is given)."""
    import model_references as mr
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    routes, shots, plan = {}, [], spec()
    what = mr.slug(names[0]) if len(names) == 1 else "bed"
    for month in months or (flower_month(rows[names[0]], plan.get(names[0], {})),):
        scenes = [mr.scene_for(rows[n], 1, month, by_rule=by_rule) for n in names]
        own = [subject_of(scene, rows[n])[0] for scene, n in zip(scenes, names)]
        sizes = [(float(p.get("canopy_m") or 0.3), float(p.get("height_m") or 0.3)) for p in own]
        places, width, depth = drifts(sizes, each)
        scene = scenes[0]
        # (The scene's y runs north, away from the eye.)
        scene["plants"] = [dict(copy.deepcopy(own[k]), id=i + 1, x=round(x, 3), y=round(z, 3))
                           for i, (k, x, z) in enumerate(places)]
        scene["structures"] = [q for q in scene.get("structures") or [] if q.get("struct_id") != "pond"]
        # A bed with round corners, a hand's breadth or two wider than what grows in it.
        ring = []
        for turn in (math.radians(9 * k) for k in range(40)):
            ring.append([round((width / 2 + 0.3) * math.copysign(abs(math.cos(turn)) ** 0.4, math.cos(turn)), 2),
                         round(depth / 2 + (depth / 2 + 0.3) * math.copysign(abs(math.sin(turn)) ** 0.4, math.sin(turn)), 2)])
        scene["surfaces"] = [q for q in scene.get("surfaces") or [] if q.get("kind") != "water"]
        scene["surfaces"].append({"kind": "bed", "ring": ring})
        name = f"{what}_m{month}_bed" if what != "bed" else f"bed_m{month}"
        url = f"/__yard/{name}.json"
        routes[url] = scene
        back, down = bed_eye(places, sizes)
        shots.append({"name": name, "scene": url, "at": [0, EYE, back], "fov": EYE_LENS,
                      "looks_at": [0, round(EYE - 3 * math.tan(math.radians(down)), 3), round(back - 3, 3)],
                      "px": WIDE[0], "tall": WIDE[1], "out": str(out / f"{name}.jpg")})
    return routes, shots


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--all", action="store_true", help="every plant in shots.json")
    ap.add_argument("--root", default="", help="another checkout's html/: a release's own viewer")
    ap.add_argument("--draw", default="", choices=("", "whole", "far", "cut", "light", "parts", "pictures"),
                    help="every made plant whole whatever its distance; none of them (cards even close to); "
                         "none, and the cards cut out as a canvas with one sample a pixel draws them (as before "
                         "V4.56); or none and no cards (the light plant, as before V4.54): to judge a far picture "
                         "against. For a tree's or shrub's parts: every part itself whatever its distance, or "
                         "every one its picture")
    ap.add_argument("--woody", action="store_true",
                    help="trees and shrubs: the rows of woody_shots.json and a shrub's cameras")
    ap.add_argument("--months", default="", help="with --woody: only these months of each row, as 5,8; with --loupe or "
                                                 "--bed: these months in place of the flowering one")
    ap.add_argument("--loupe", default="", metavar="CM,CM",
                    help="a magnifier in place of the views: the plant's thickest cluster nearest the camera, each "
                         "picture that many centimetres across (12,4)")
    ap.add_argument("--bed", type=int, default=0, metavar="N",
                    help="in place of the views: N of every plant named in one bed, as a person at its edge sees them "
                         "(5; in the months of --months, or the first one's flowering month)")
    ap.add_argument("--up", default="0.6,1.01",
                    help="with --loupe: between which heights to look for it, as shares of the plant's top (0.1,0.3 is "
                         "a stem and its joints)")
    ap.add_argument("--part", default="pig", choices=("pig", "leaf", "fuzz"),
                    help="with --loupe: which of the model's parts it looks for: flowers and seed (pig), leaves, hair")
    ap.add_argument("--nth", type=int, default=0, help="with --loupe: 1 is the next such place, 2 the one after")
    ap.add_argument("--kind", default="",
                    help="with --woody: each plant as this kind of its model's (a willow's 'male'); names end _KIND")
    ap.add_argument("--detail", type=int, default=2, choices=(1, 2),
                    help="the viewer's Detail: 2 Lifelike (as every picture here was taken), 1 the default")
    ap.add_argument("--views", default="",
                    help="the flowering month's pictures, in place of close,whole,far: any of those, above and high")
    ap.add_argument("--turn", type=float, default=0.0,
                    help="degrees to walk every camera round the plant: the same pictures from another side")
    ap.add_argument("--variant", type=int, default=0, choices=(0, 1),
                    help="1: each plant as its model's other variant (a meadow-rue's female); same names, so a "
                         "folder of its own")
    ap.add_argument("--like", default="",
                    help="a folder of pictures already taken: stand where each of the same name stood, whatever is "
                         "drawn this time (a close-up of one part picks its place from the model, and an older "
                         "viewer has none)")
    ap.add_argument("--by-rule", action="store_true",
                    help="draw each plant by the general layers: the pictures before, from this checkout")
    args = ap.parse_args(argv)
    names = list(spec(args.woody)) if args.all else args.names
    if not names:
        ap.error("name a plant, or --all")
    import render_yard as ry
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    ry.use_throwaway_database()
    views = tuple(v for v in args.views.split(",") if v)
    months = tuple(int(m) for m in args.months.split(",") if m)
    if args.woody:
        routes, shots = woody_jobs(names, out, by_rule=args.by_rule, turn=args.turn, views=views,
                                   months=months, kind=args.kind)
    elif args.bed:
        routes, shots = bed_jobs(names, out, each=args.bed, months=months, by_rule=args.by_rule)
    elif args.loupe:
        low, high = (float(x) for x in args.up.split(","))
        routes, shots = loupe_jobs(names, out, tuple(float(x) for x in args.loupe.split(",")), months=months,
                                   up=(low, high), part=args.part, nth=args.nth, turn=args.turn, variant=args.variant)
    else:
        routes, shots = jobs(names, out, by_rule=args.by_rule, turn=args.turn, views=views, variant=args.variant)
    if args.like:
        stood = json.loads((Path(args.like) / "counts.json").read_text(encoding="utf-8"))
        for shot in shots:
            if "at" in stood.get(shot["name"], {}):
                shot.update(at=stood[shot["name"]]["at"], looks_at=stood[shot["name"]]["looks_at"], part=None)
    job = out / "job.json"
    asked = {"px": PX, "shots": shots, "draw": args.draw, "quality": args.detail, "still": bool(args.woody)}
    if args.loupe or args.bed:
        asked["still"] = True               # a head swings by more than the magnifier is across
    job.write_text(json.dumps(asked), encoding="utf-8")
    server = ry.Server(routes, viewer_root=args.root) if args.root else ry.Server(routes)
    try:
        base = server.url("/x").rsplit("/x", 1)[0]
        run = subprocess.run(["node", str(HERE / "shot.cjs"), base, str(job)],
                             capture_output=True, text=True, encoding="utf-8", timeout=3600)
    finally:
        server.stop()
    # Kept from one run to the next, so a plant shot again alone does not lose the others'.
    kept = out / "counts.json"
    counts, failed = (json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}), False
    before = len(counts)
    for line in run.stdout.splitlines():
        if line.startswith("{"):
            got = json.loads(line)
            counts[got["name"]] = {"triangles": got["triangles"], "whole": got["whole"], "cards": got.get("cards"),
                                   "at": got.get("at"), "looks_at": got.get("looks_at")}
            if got.get("parts"):
                counts[got["name"]]["parts"] = got["parts"]
        elif line.startswith(("PAGEERROR", "FAILED")):
            failed = True
            print(line)
    taken = sum(1 for shot in shots if Path(shot["out"]).exists() and shot["name"] in counts)
    kept.write_text(json.dumps(counts, indent=1), encoding="utf-8")
    print(f"{taken} of {len(shots)} pictures in {out}" + (f" ({before} counted before)" if before else ""))
    try:                                   # one picture a plant to look at, where PIL is installed
        import sheets
        for path in ([shot["out"] for shot in shots] if args.loupe or args.bed else [] if args.woody
                     else sheets.strips(names, out)):   # a strip is a herb's three views
            print(f"  look at {path}")
    except ImportError:
        pass
    if run.returncode or failed or taken != len(shots):
        print(run.stderr[-2000:])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
