"""
tests/test_drawn_ground.py — what is drawn on the ground hides nothing that
grows in it (V4.76).

A lawn, a bed, a path and a pond are sheets a few millimetres over the ground
(``html/scene3d/02c-site.js``). Each was drawn last and tried some pixels nearer
than it lay, so that no hump of a slope came through it, and wrote that depth: so
it covered some pixels of the foot of everything on it, from any distance. A
pixel of ground is a hand's breadth from across a yard. From 8 m, and from over
the yard, a bed of pussytoes, strawberries and bearberry was bare earth, and a
pond-lily had flowers and no leaves. Nothing failed: the plants were built, in
their places, and nobody had photographed a low plant in a drawn bed.

Now a drawn surface is paint: laid on the ground before anything stands there,
and no part of what hides. This photographs a bed and a pond with plants and
without, in the real viewer, and asks how much of the picture has changed. (Until
V4.81 it asked which JPEG was longer; a bed of real soil is as long as a planted
one of brown paint.)

The third fault it holds was found on the way: the ground of a flat yard was one
square 3 km wide, and from some places its depth came out nearer than the lawn's.
"""

import math
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node, slow                # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts")]

LAT, LNG, NORTH = 53.55, -113.5, 1 / 111320            # a degree of latitude, a metre
EAST = NORTH / math.cos(math.radians(LAT))


def _ring(points) -> list:
    return [[LNG + e * EAST, LAT + n * NORTH] for e, n in [*points, points[0]]]


def _yard(ry, area: dict, plants: list) -> dict:
    """The scene of a yard 16 m wide and 20 m deep, the origin its middle, with
    one drawn area and ``plants`` as ``[(scientific name, east, north), ...]``."""
    from src.permadesign_api import Project, query_plants
    yard = Project.create("Yard", boundary=[(LAT + n * NORTH, LNG + e * EAST) for e, n in ((-8, -10), (8, -10), (8, 10), (-8, 10))])
    ids = {name: query_plants(query=name)[0]["id"] for name in {p[0] for p in plants}}
    for name, e, n in plants:
        yard.place_plant(ids[name], LAT + n * NORTH, LNG + e * EAST)
    design = yard.as_dict()
    design["features"].insert(0, area)
    return ry.scene(design, 5, 6, 13)


def _changed(one: bytes, two: bytes) -> float:
    """The share of two pictures' pixels that differ by more than a JPEG's noise."""
    try:
        from PyQt6.QtGui import QImage
    except ImportError:
        raise unittest.SkipTest("no PyQt6 to read a picture with")
    raw = []
    for data in (one, two):
        im = QImage.fromData(data).convertToFormat(QImage.Format.Format_RGB32)
        bits = im.constBits(); bits.setsize(im.sizeInBytes()); raw.append(bytes(bits))
    a, b = raw
    apart = [abs(a[i] - b[i]) + abs(a[i + 1] - b[i + 1]) + abs(a[i + 2] - b[i + 2]) for i in range(0, len(a), 4)]
    return sum(v > 60 for v in apart) / len(apart)


@slow("draws a bed and a pond in the real viewer")
class WhatGrowsInADrawnAreaIsSeen(unittest.TestCase):
    #: From where, and the share of the picture the plants have to change. They
    #: change 0.004 to 0.036; with the old fault put back, 0.0003 to 0.0008.
    VIEWS = {("bed", "path"): [0, 1.7, 12], ("bed", "over"): [0, 14, 17],
             ("pond", "bank"): [0, 1.5, 5.4], ("pond", "over"): [0, 5, 3.5]}
    SEEN = 0.002

    @classmethod
    def setUpClass(cls):
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium (set CHROME= to run this)")
        ry.use_throwaway_database()
        from src.yard_kinds import drawn_props
        bed = ry._shape("Garden Bed", _ring([(-2.2, -3.3), (2.2, -3.3), (2.2, -0.7), (-2.2, -0.7)]))
        pond = ry._shape("Water Feature", _ring([(1.6 * math.cos(a * math.pi / 8), -2 + 1.2 * math.sin(a * math.pi / 8)) for a in range(16)]))
        pond["properties"] = drawn_props("pond")
        low = [(("Antennaria rosea", "Fragaria virginiana")[k % 2], (k % 9 - 4) * 0.45, -2 + (k // 9 - 2) * 0.45) for k in range(45)]
        wet = [("Nuphar variegata", -0.7, -1.9), ("Caltha natans", 0.7, -1.7), ("Elodea canadensis", 0.6, -2.4)]
        routes = {f"/__yard/{name}.json": _yard(ry, area, plants) for name, area, plants in (
            ("bed", bed, low), ("bed_bare", bed, []), ("pond", pond, wet), ("pond_bare", pond, []))}
        shots = [{"name": f"{name}{bare}_{view}", "scene": f"/__yard/{name}{bare}.json", "quality": 2,
                  "view": {"at": at, "looks_at": [0, 0, 2]}}
                 for (name, view), at in cls.VIEWS.items() for bare in ("", "_bare")]
        shots.append({"name": "edge", "scene": "/__yard/pond_bare.json", "quality": 2,
                      "view": {"at": [0, 1.6, 10], "looks_at": [0, 0, 2]}})
        routes["/__yard/shots.json"] = {"width": 320, "height": 320, "keep_shots": True, "still": True, "shots": shots}
        srv = ry.Server(routes)
        try:
            cls.dom = ry.run_probe(srv.url("/yard_probe.html?shots=/__yard/shots.json"), budget_ms=60000)
        finally:
            srv.stop()
        cls.pictures = ry.images(cls.dom, "shot")

    def test_a_picture_of_it_is_not_one_of_it_bare(self):
        self.assertNotIn("3D viewer error", self.dom)
        self.assertEqual(len(self.pictures), 2 * len(self.VIEWS) + 1)
        for name, view in self.VIEWS:
            with self.subTest(name, view=view):
                self.assertGreater(_changed(self.pictures[f"{name}_{view}"], self.pictures[f"{name}_bare_{view}"]), self.SEEN)

    def test_the_lawn_is_there_from_the_edge_of_the_yard(self):
        """From the middle of a yard's edge the ground's one huge square hid the
        whole lawn."""
        try:
            from PyQt6.QtGui import QImage
        except ImportError:
            self.skipTest("no PyQt6 to read a picture with")
        picture = QImage.fromData(self.pictures["edge"])
        for x, y in ((160, 300), (40, 200), (280, 200), (160, 175)):
            with self.subTest(x=x, y=y):
                c = picture.pixelColor(x, y)
                self.assertGreater(c.green(), c.blue() + 40, f"{c.name()} is not a lawn")


class APadLiesOnItsPond(unittest.TestCase):
    @skip_without_node
    def test_a_place_on_the_water_and_not_on_the_stones(self):
        """V4.76: a pond-lily is wider than its place in a small pond, and its
        pads lay on the shore's stones and on the lawn past them."""
        kinds = (ROOT / "html/scene3d/02d-kinds.js").read_text(encoding="utf-8")
        pond = (ROOT / "html/scene3d/23-pond.js").read_text(encoding="utf-8")
        got = run_node("const SURFACE_LOOK = {}, _SITE_LIFT_M = 0.004;\n" + kinds
                       + re.search(r"function _pondSpot\(.*?\n}\n", pond, re.S).group(0) + """
let seed = 7; const rng = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const ring = [[0, 0], [3, 0], [3, 2], [0, 2]], p = { x: 0.5, y: 0.5 }, out = {};
for (const [name, surfaces] of [['drawn', [{ kind: 'water', ring: ring, shore_m: 0.5 }]], ['none', []]]) {
  setSiteRises(surfaces); seed = 7;
  out[name] = Array.from({ length: 200 }, () => _pondSpot(p, 0.9, rng, 0.1)).map(([x, z]) => [p.x + x, p.y - z]);
}
seed = 7; out.first = [rng() * Math.PI * 2, Math.sqrt(rng()) * 0.9];
console.log(JSON.stringify(out));""")
        for x, y in got["drawn"]:                      # the shore covers a quarter metre, and a pad is 0.1 m
            self.assertTrue(0.349 < x < 2.651 and 0.349 < y < 1.651 or [x, y] == [0.5, 0.5], (x, y))
        self.assertGreater(len({tuple(at) for at in got["drawn"]}), 150)
        self.assertGreater(sum(x < 0 or y < 0 for x, y in got["none"]), 20, "with no pond drawn it is dealt once")
        a, r = got["first"]
        self.assertAlmostEqual(got["none"][0][0], 0.5 + math.cos(a) * r, places=6)


if __name__ == "__main__":
    unittest.main()
