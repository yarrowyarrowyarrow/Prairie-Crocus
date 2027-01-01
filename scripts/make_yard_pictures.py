"""
make_yard_pictures.py — the picture beside each thing on Placement › Yard
(F414, V5.12; docs/plans/V5.12-the-yards-things-made-real.md).

    python scripts/make_yard_pictures.py [key …] [--sheet PATH]

A picture is of the thing as a person's own yard will draw it, so it is taken by
the app's own 3D page (html/scene3d.html at Lifelike, in July), of a throwaway
yard with one of everything in it, and written to ``html/assets/yard/<key>.jpg``,
where ``src/yard_rows.py`` finds it. **Change how a thing is drawn and take its
picture again**; look at the sheet at the size a row shows it before committing.

With no key it takes them all, in a minute or two. It needs a Chromium, as
``scripts/render_yard.py`` does, whose server and page it uses, and it touches
neither the network nor anybody's own database.
"""

from __future__ import annotations

import argparse
import io
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import render_yard as ry                                       # noqa: E402

FOLDER = os.path.join(ROOT, "html", "assets", "yard")
#: What is kept, and how much larger it is drawn before it is made that small.
SIZE, DRAWN = (264, 176), 3

LAT0, LNG0 = ry.LAT0, ry.LNG0
KX, KY = ry.KX, ry.KY

#: Where each stands, in metres east and north, and the camera: how far up it
#: looks, from how far, how steeply down, and how far round from the south.
SHOTS = {
    "scan": ((112, 17), (0.0, 22.0, 52, 24)),
    "building": ((112, 16.6), (2.2, 13.6, 8, 34)),
    "driveway": ((110, 65), (0.55, 9.4, 14, 27)),
    "existing_tree": ((10, 12), (3.75, 9.0, 3, 20)),
    "hedge": ((26, 12), (0.8, 4.7, 9, 40)),
    "fence": ((42, 12), (0.62, 3.9, 9, 36)),
    "wall": ((58, 12), (0.4, 3.2, 14, 40)),
    "door": ((110.6, 12.6), (1.08, 3.0, 3, 20)),
    "bed": ((10, 26), (0.4, 2.75, 17, 20)),
    "mulch": ((26, 26), (0.45, 3.3, 21, 18)),
    "lawn": ((42, 26), (0.0, 5.6, 17, 20)),
    "path": ((58, 26), (0.0, 3.8, 27, 12)),
    "patio": ((74, 26), (0.0, 3.8, 25, 28)),
    "deck": ((90, 26), (0.1, 3.7, 20, 28)),
    "pond": ((10, 40), (0.0, 3.2, 25, 20)),
    "rain_garden": ((26, 40), (0.2, 3.5, 20, 20)),
    "swale": ((42, 40), (-0.05, 2.9, 14, 78)),          # (along it: it goes down)
    "rain_barrel": ((58, 40), (0.65, 1.8, 9, 22)),
    "downspout": ((116.2, 12.6), (1.0, 3.0, 7, -34)),
    "spigot": ((108.6, 12.6), (0.49, 0.46, 5, 32)),
    "native_lawn": ((74, 40), (0.12, 2.6, 16, 20)),
    "rock_garden": ((90, 40), (0.12, 2.95, 20, 18)),
    "remnant": ((10, 54), (0.42, 3.4, 11, 20)),
    "leaf_litter": ((26, 54), (0.0, 2.5, 27, 14)),
    "bare_ground": ((42, 54), (0.0, 1.75, 28, 14)),
    "brush_pile": ((58, 54), (0.42, 2.5, 12, 24)),
    "bee_hotel": ((74, 54), (1.24, 1.15, 3, 22)),
    "bee_log": ((90, 54), (0.26, 1.25, 12, 26)),
    "snag": ((10, 68), (1.75, 3.9, 2, 24)),
    "compost_bin": ((26, 68), (0.5, 2.05, 14, 28)),
    "fire_pit": ((42, 68), (0.2, 1.6, 17, 24)),
    "bench": ((58, 68), (0.42, 1.95, 8, 26)),
    "fruit_tree": ((106, 54), (2.32, 5.3, 2, 24)),
    "pergola": ((74, 68), (1.42, 5.9, 5, 27)),
    "cabana": ((90, 68), (1.36, 6.0, 5, 26)),
}
#: The year of the plan (0: grown) and the month of a picture that is not of a
#: fifth summer's July: a fruit tree is known by its fruit.
WHEN = {"fruit_tree": (0, 8)}
WIDE, DEEP = 128.0, 80.0


def _ll(e: float, n: float) -> tuple:
    return (LAT0 + n / KY, LNG0 + e / KX)


def _box(x: float, y: float, w: float, d: float) -> list:
    return [_ll(x + sx * w / 2, y + sy * d / 2)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _round(x: float, y: float, w: float, d: float, waves=(3, 0.06),
           n: int = 40) -> list:
    """An outline somebody drew: no circle, and no corner."""
    k, much = waves
    at = [(2 * math.pi * i / n) for i in range(n)]
    return [_ll(x + w / 2 * math.cos(a) * (1 + much * math.sin(k * a + x)),
                y + d / 2 * math.sin(a) * (1 + much * math.sin(k * a + x)))
            for a in at]


def _yard() -> dict:
    """One of everything on the list, each by itself on a lawn, and a house for
    what stands against one."""
    from src.permadesign_api import Project, query_plants
    p = Project.create("Pictures", boundary=[
        _ll(0, 0), _ll(WIDE, 0), _ll(WIDE, DEEP), _ll(0, DEEP)])
    p.draw_area("lawn", _box(WIDE / 2, DEEP / 2, WIDE - 0.4, DEEP - 0.4))
    at = {key: where for key, (where, _camera) in SHOTS.items()}
    known: dict = {}

    def plant(name: str, e: float, n: float) -> None:
        if name not in known:
            rows = query_plants(query=name)
            known[name] = next(r["id"] for r in rows
                               if r["common_name"].lower() == name.lower())
        p.place_plant(known[name], *_ll(e, n))

    def planted(key: str, names: list, w: float, d: float, gap: float) -> None:
        """``names`` over an oval, no two rows alike."""
        x, y = at[key]
        rng, i = random.Random(key), 0
        for r in range(int(d / gap) + 1):
            for c in range(int(w / gap) + 1):
                u = -w / 2 + (c + 0.5 * (r % 2)) * gap
                v = -d / 2 + r * gap
                if (2 * u / w) ** 2 + (2 * v / d) ** 2 > 1.02:
                    continue
                plant(names[i % len(names)], x + u + rng.uniform(-0.3, 0.3) * gap,
                      y + v + rng.uniform(-0.3, 0.3) * gap)
                i += 1

    # The house, and round it what a scan would find.
    x, y = at["building"]
    p.draw_area("building", _box(x, y, 10.0, 8.0), building="house",
                height_m=5.0)
    for key in ("door", "downspout", "spigot"):
        p.place_structure(key, *_ll(*at[key]))
    p.draw_area("building", _box(x - 9.5, y + 5.5, 4.0, 3.2), building="shed",
                height_m=2.6)
    p.draw_area("path", _box(at["door"][0], y - 7.4, 1.2, 6.4),
                surface="pavers")
    for e, n, tall, wide, foliage in ((8.6, -4.6, 7.5, 2.8, "deciduous"),
                                      (-8.8, -3.2, 6.5, 2.4, "deciduous"),
                                      (8.4, 6.2, 9.0, 2.0, "evergreen")):
        p._gen.project["features"].append(
            _tree(x + e, y + n, tall, wide, foliage))

    x, y = at["driveway"]                            # and what it leads to
    p.draw_area("building", _box(x, y + 6.5, 6.6, 6.0), building="garage",
                height_m=3.9)
    p.draw_area("driveway", _box(x, y - 0.75, 5.4, 8.5))

    x, y = at["existing_tree"]
    p._gen.project["features"].append(_tree(x, y, 7.4, 2.9, "deciduous"))
    from src import fruit_trees
    lat, lng = _ll(*at["fruit_tree"])
    p._gen.project["features"].append({
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [lng, lat]},
        "properties": fruit_trees.props_for("apple", 4.5, 4.5)})
    x, y = at["hedge"]
    p.draw_line("hedge", [_ll(x - 4, y), _ll(x + 4, y)])
    x, y = at["fence"]
    p.draw_line("fence", [_ll(x - 6, y), _ll(x + 6, y)], fence_kind="rail")
    x, y = at["wall"]
    p.draw_line("wall", [_ll(x - 4, y), _ll(x + 4, y)], height_m=0.8)

    x, y = at["bed"]
    p.draw_area("bed", _round(x, y, 3.4, 2.0))
    planted("bed", ["Wild Bergamot", "Blanketflower", "Boreal Yarrow",
                    "Dotted Blazingstar", "Blanketflower"], 2.9, 1.5, 0.34)
    x, y = at["mulch"]
    p.draw_area("mulch", _round(x, y, 3.8, 2.5))
    for name, e, n in (("Common Snowberry", 0.75, 0.25),
                       ("Prairie Rose", -0.85, 0.2),
                       ("Shrubby Cinquefoil", -0.1, -0.55)):
        plant(name, x + e, y + n)
    x, y = at["lawn"]
    p.draw_area("mulch", _round(x + 1.9, y + 3.4, 3.4, 1.5))
    for e, name in ((-0.9, "Prairie Rose"), (0.6, "Shrubby Cinquefoil")):
        plant(name, x + 1.9 + e, y + 3.4)
    p.draw_line("fence", [_ll(x - 9, y + 5.6), _ll(x + 9, y + 5.6)],
                fence_kind="board")
    x, y = at["path"]
    bend = [(math.sin(t / 2.6) * 0.8, t) for t in
            [i * 0.5 - 5 for i in range(21)]]
    p.draw_area("path", [_ll(x + e - 0.6, y + n) for e, n in bend]
                + [_ll(x + e + 0.6, y + n) for e, n in reversed(bend)],
                surface="flagstone")
    x, y = at["patio"]
    p.draw_area("patio", _box(x, y, 4.0, 3.0), surface="pavers")
    x, y = at["deck"]
    p.draw_area("deck", _box(x, y, 3.8, 2.8))

    x, y = at["pond"]
    p.draw_area("pond", _round(x, y, 3.4, 2.4))
    x, y = at["rain_garden"]
    p.draw_area("rain_garden", _round(x, y, 4.2, 2.8))
    planted("rain_garden", ["Joe-Pye Weed", "Bebb's Sedge", "Canada Anemone",
                            "Leafy Arnica", "Wire Rush",
                            "Ledingham's False Dragonhead"], 3.3, 2.0, 0.5)
    x, y = at["swale"]
    p.draw_line("swale", [_ll(x - 6, y - 1.4), _ll(x - 2.4, y + 0.1),
                          _ll(x + 0.6, y - 0.2), _ll(x + 6, y + 1.2)],
                width_m=1.8)

    x, y = at["native_lawn"]
    p.draw_area("native_lawn", _round(x, y, 8.0, 6.0))
    planted("native_lawn", ["Blue Grama Grass", "Blanketflower", "June Grass",
                            "Boreal Yarrow", "Prairie Crocus"], 6.6, 4.6, 0.62)
    x, y = at["rock_garden"]
    p.draw_area("rock_garden", _round(x, y, 3.4, 2.4))
    # (Its rocks are laid by the area's id: this one has a big one at either end.)
    p._gen.project["features"][-1]["properties"]["shape_id"] = "rock garden 9"
    planted("rock_garden", ["Harebell", "Blue Grama Grass", "Blanketflower",
                            "Ball Cactus"], 2.6, 1.7, 0.7)
    x, y = at["remnant"]
    p.draw_area("remnant", _round(x, y, 9.0, 6.0))
    planted("remnant", ["Rough Fescue", "Prairie Sage",
                        "Western Porcupine Grass", "Northern Bedstraw",
                        "Blue Grama Grass", "Wild Bergamot"], 7.0, 4.4, 0.95)
    x, y = at["leaf_litter"]
    p.draw_area("leaf_litter", _round(x, y, 2.9, 2.0))
    x, y = at["bare_ground"]
    p.draw_area("bare_ground", _round(x, y, 1.9, 1.3))
    for key, sid in (("rain_barrel", "rain_barrel"),
                     ("brush_pile", "brush_pile"), ("bee_hotel", "bee_hotel"),
                     ("bee_log", "native_bee_log"), ("snag", "snag"),
                     ("compost_bin", "compost_bin"), ("fire_pit", "fire_pit"),
                     ("bench", "bench"), ("pergola", "pergola"),
                     ("cabana", "cabana")):
        p.place_structure(sid, *_ll(*at[key]))
        if key in ("pergola", "cabana"):            # its front to the south
            p._gen.project["features"][-1]["properties"]["bearing_deg"] = 90.0
    return p.as_dict()


def _tree(e: float, n: float, tall: float, wide: float, foliage: str) -> dict:
    lat, lng = _ll(e, n)
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": {"element_type": "existing_tree", "height_m": tall,
                           "canopy_radius_m": wide, "label": "Tree",
                           "struct_id": "existing_tree", "source": "canopy",
                           "tree_foliage": foliage}}


def _camera(key: str) -> dict:
    (e, n), (up, far, down, turn) = SHOTS[key]
    x, y = e - WIDE / 2, n - DEEP / 2             # a scene's middle is its zero
    d, t = math.radians(down), math.radians(turn)
    return {"at": [round(x + far * math.cos(d) * math.sin(t), 3),
                   round(up + far * math.sin(d), 3),
                   round(-(y - far * math.cos(d) * math.cos(t)), 3)],
            "looks_at": [round(x, 3), up, round(-y, 3)]}


def _alone(made: dict, key: str) -> dict:
    """The yard with only what stands by one thing: nothing on the horizon."""
    (e, n), _camera_ = SHOTS[key]
    x, y = e - WIDE / 2, n - DEEP / 2
    reach = 22.0 if x > 38 and y < -16 else 7.5       # round the house, or not

    def by(points) -> bool:
        return any(math.hypot(px - x, py - y) < reach for px, py in points)

    out = dict(made)
    for part, where in (("plants", lambda r: [(r["x"], r["y"])]),
                        ("structures", lambda r: [(r["x"], r["y"])]),
                        ("lines", lambda r: [
                            (a[0] + (b[0] - a[0]) * t / 20,
                             a[1] + (b[1] - a[1]) * t / 20)
                            for a, b in zip(r["points"], r["points"][1:])
                            for t in range(21)]),
                        ("buildings", lambda r: r["ring"])):
        out[part] = [r for r in made.get(part) or [] if by(where(r))]
    out["surfaces"] = [s for s in made["surfaces"]
                       if s["kind"] == "lawn" or by(s["ring"])]
    return out


def take(keys: list) -> dict:
    """``{key: the picture's bytes, as it was drawn}``."""
    import re
    yard, wall = _yard(), SHOTS["door"][0][1] - DEEP / 2
    scenes = {}
    for when in {WHEN.get(k, (5, 7)) for k in keys}:
        scenes[when] = made = ry.scene(yard, *when, 13)
        for s in made["structures"]:              # all seen from the south
            if s.get("on_wall"):                  # as the map sets one on a wall
                s.update(facing_deg=180.0, y=wall - s["width_m"] / 2,
                         wall_h_m=3.2)
            else:
                s["bearing_deg"] = 90.0
    job = {"width": SIZE[0] * DRAWN, "height": SIZE[1] * DRAWN, "still": True,
           "once": True, "keep_shots": True, "sheets": [],
           "shots": [{"name": k, "scene": f"/__yard/{k}.json", "quality": 2,
                      "moment": 3, "view": _camera(k)} for k in keys]}
    srv = ry.Server(dict({f"/__yard/{k}.json":
                          _alone(scenes[WHEN.get(k, (5, 7))], k)
                          for k in keys},
                         **{"/__yard/shots.json": job}))
    try:
        dom = ry.run_probe(srv.url("yard_probe.html?shots=/__yard/shots.json"),
                           budget_ms=900000, timeout=600)
    finally:
        srv.stop()
    threw = re.search(r'<pre id="probe-errors"[^>]*>(.*?)</pre>', dom, re.S)
    if threw and threw.group(1).strip():
        raise SystemExit("the page threw: " + threw.group(1).strip()[:900])
    return ry.images(dom, "shot")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("keys", nargs="*", help="kinds to take (default: all)")
    ap.add_argument("--sheet", help="also lay them out here, large and as a "
                                    "row shows them")
    args = ap.parse_args(argv)
    keys = args.keys or list(SHOTS)
    unknown = [k for k in keys if k not in SHOTS]
    if unknown:
        raise SystemExit(f"no such picture: {', '.join(unknown)}")
    from PIL import Image, ImageFilter
    ry.use_throwaway_database()
    os.makedirs(FOLDER, exist_ok=True)
    got = take(keys)
    small = {}
    for key in keys:
        if key not in got:
            raise SystemExit(f"{key} was not drawn")
        im = Image.open(io.BytesIO(got[key])).convert("RGB")
        im = im.resize(SIZE, Image.LANCZOS).filter(
            ImageFilter.UnsharpMask(radius=0.8, percent=45, threshold=0))
        im.save(os.path.join(FOLDER, f"{key}.jpg"), quality=88, optimize=True)
        small[key] = im
    if args.sheet:
        cols = 6
        rows = math.ceil(len(keys) / cols)
        sheet = Image.new("RGB", (cols * 270, rows * 232), "#1a2a1a")
        for i, key in enumerate(keys):
            x, y = (i % cols) * 270, (i // cols) * 232
            sheet.paste(small[key], (x, y))
            for j, w in enumerate((66, 45)):      # a row's, and a heading's
                tiny = small[key].resize((66, 44), Image.LANCZOS)
                tiny = tiny.crop(((66 - w) // 2, 0, (66 + w) // 2, 44))
                sheet.paste(tiny, (x + j * 74, y + 180))
        sheet.save(args.sheet)
    print(f"{len(keys)} pictures in {FOLDER}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
