"""
tests/test_ground_look.py — the ground is built of what it is made of (V4.81,
F393; the owner, 23 December 2026: "Lawn, beds and road").

``html/scene3d/02g-ground.js`` builds a square of each ground out of blades,
crumbs, chips or stones and photographs it; ``02h-groundlook.js`` lays it over
the yard and lights it. What would show from a walk and fail nothing else:

* a **seam**: a square is laid side by side with itself, so its edges have to
  meet, or a yard is ruled in one-metre lines;
* a **ring round the walker**: underfoot the eye's line is followed blade by
  blade, and farther off the mean of that is drawn. If the two are not as bright
  as each other, a circle walks with you;
* **grass where there is none**: blades hang over a bed's edge only where lawn is
  what lies outside it;
* a surface that **hides** what grows in it, which is V4.76's fault: all of this
  is still paint;
* no picture at all on a machine that cannot take one: it keeps the painted look.
"""

import json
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
JS = ROOT / "html" / "scene3d"

LAT, LNG, NORTH = 53.55, -113.5, 1 / 111320            # a degree of latitude, a metre
EAST = NORTH / math.cos(math.radians(LAT))
#: Laid stones, whose joints a square's edge may run along.
LAID = {"flagstone", "pavers", "deck", "stepping_stones"}


def _tables() -> dict:
    src = "".join((JS / name).read_text(encoding="utf-8") for name in ("02g-ground.js", "02h-groundlook.js"))
    looks = re.search(r"const SURFACE_LOOK = \{.*?\n\};", (JS / "02c-site.js").read_text(encoding="utf-8"), re.S).group(0)
    more = re.search(r"Object\.assign\(SURFACE_LOOK, \{.*?\n\}\);", (JS / "02d-kinds.js").read_text(encoding="utf-8"), re.S).group(0)
    return run_node("const THREE = { Vector4: function () {} };\n" + looks + more + src + """
console.log(JSON.stringify({ of: Object.fromEntries(Object.entries(GROUND_OF).map(([k, v]) => [k, { make: v.make, like: v.like || null }])),
  make: Object.keys(GROUND_MAKE), look: GROUND_LOOK, surfaces: Object.keys(SURFACE_LOOK) }));""")


class TheTables(unittest.TestCase):
    @skip_without_node
    def test_every_row_names_what_there_is(self):
        t = _tables()
        for kind, row in t["look"].items():
            with self.subTest(kind):
                self.assertIn(kind, t["surfaces"], "a look for a surface nothing draws")
                self.assertIn(row["of"], t["of"])
                self.assertIn(row.get("asleep", "lawn"), t["of"])
        for kind, row in t["of"].items():
            with self.subTest(kind):
                self.assertIn(row["make"], t["make"])
                self.assertIn(row["like"] or "lawn", t["of"])

    @skip_without_node
    def test_what_the_owner_asked_for_has_its_own(self):
        self.assertLessEqual({"lawn", "bed", "mulch", "road", "sidewalk"}, set(_tables()["look"]))


def _ring(points) -> list:
    return [[LNG + e * EAST, LAT + n * NORTH] for e, n in [*points, points[0]]]


BED, PATH = [(-5, -4), (-1, -4), (-1, -1), (-5, -1)], [(-3.6, -8), (-2.6, -8), (-2.6, 3), (-3.6, 3)]


@slow("builds every ground's square and photographs a yard in the real viewer")
class InTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium (set CHROME= to run this)")
        ry.use_throwaway_database()
        from src.permadesign_api import Project
        from src.yard_kinds import drawn_props
        yard = Project.create("Yard", boundary=[(LAT + n * NORTH, LNG + e * EAST) for e, n in ((-8, -8), (8, -8), (8, 8), (-8, 8))]).as_dict()
        yard.setdefault("properties", {}).setdefault("site_config", {}).update(latitude=LAT, longitude=LNG, street_side="south")
        for kind, points in (("bed", BED), ("mulch", [(2, -4), (5, -4), (5, -1), (2, -1)]), ("path", PATH)):
            area = ry._shape(kind, _ring(points))
            area["properties"].update(drawn_props(kind))
            yard["features"].insert(0, area)
        july, january = ry.scene(yard, 5, 7, 13), ry.scene(yard, 5, 1, 13)
        for s in (july, january):
            s["mulch_rings"] = [[6.5, 5, 0.6]]
        bare = {**july, "surfaces": [s for s in july["surfaces"] if s["kind"] != "lawn"], "mulch_rings": []}
        cls.kinds = re.findall(r"^  (\w+): \{ make: '(?!fringe)", (JS / "02g-ground.js").read_text(encoding="utf-8"), re.M)
        #: A look down at each from a person's height, a metre and a half ahead.
        levels = [[k, [x, 1.65, y + 1.5], [x, 0, y]] for k, x, y in (("lawn", 6, 0), ("bed", -4.4, 2.6), ("mulch", 3.5, 2.6), ("road", 0, 16))]
        srv = ry.Server({"/__yard/job.json": {"squares": cls.kinds, "levels": levels, "scenes": {"july": july, "january": january, "bare": bare}}})
        try:
            dom = ry.run_probe(srv.url("ground_probe.html?job=/__yard/job.json"), budget_ms=60000)
        finally:
            srv.stop()
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        errors = re.search(r'<pre id="probe-errors">(.*?)</pre>', dom, re.S)
        if match is None:
            raise AssertionError("the probe did not finish: " + (errors.group(1) if errors else dom[-400:]))
        cls.got = json.loads(match.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        cls.errors = errors.group(1) if errors else ""

    def test_nothing_failed(self):
        self.assertFalse(self.got.get("error"), self.got.get("error"))
        self.assertFalse(self.errors.strip(), self.errors)
        self.assertTrue(self.got["renderer"], "building a square left the renderer changed")

    def test_a_square_meets_itself(self):
        self.assertGreater(len(self.kinds), 9)
        for kind in self.kinds:
            with self.subTest(kind):
                q = self.got["squares"][kind]
                self.assertIsNotNone(q, "no picture was taken")
                if kind not in LAID:
                    self.assertLess(max(q["across"], q["along"]), 1.35, "its edges do not meet")
                self.assertGreater(q["sun"], 0.3)
                self.assertGreater(q["sky"], 0.4)

    def test_each_is_the_colour_of_what_it_is(self):
        c = {k: q["colour"] for k, q in self.got["squares"].items()}
        self.assertGreater(c["lawn"][1], max(c["lawn"][0], c["lawn"][2]) + 12, "a lawn is not green")
        self.assertGreater(c["lawn_asleep"][0], c["lawn_asleep"][2] + 25, "last year's grass is not straw")
        for soil in ("bed", "mulch"):
            self.assertTrue(c[soil][0] > c[soil][1] > c[soil][2], (soil, c[soil]))
        for grey in ("road", "sidewalk"):
            self.assertLess(max(c[grey]) - min(c[grey]), 20, (grey, c[grey]))
        self.assertGreater(sum(c["sidewalk"]), sum(c["road"]) + 150)

    def _rows(self, scene: str) -> dict:
        return {r["name"]: r for r in self.got["scenes"][scene]}

    def test_every_ground_of_a_summer_yard_is_its_own(self):
        rows = self._rows("july")
        for name in ("surface:lawn", "surface:bed", "surface:mulch", "mulch-rings", "street:road", "street:sidewalk"):
            with self.subTest(name):
                self.assertTrue(rows[name]["own"], "it is still painted")
        self.assertEqual([r["name"] for r in self.got["scenes"]["january"] if r["own"] or r["name"] == "fringe"], [], "grass through the snow")

    def test_it_is_paint_and_hides_nothing(self):
        for scene, rows in self.got["scenes"].items():
            for r in rows:
                with self.subTest(scene, name=r["name"]):
                    self.assertFalse(r["depth"], "it hides the foot of what stands in it")
                    self.assertFalse(r["clear"], "drawn after the plants, it covers them")
                    self.assertLess(r["order"], 0, "drawn after what stands on it")

    def test_grass_hangs_over_an_edge_only_from_a_lawn(self):
        fringe = self._rows("july")["fringe"]
        self.assertGreater(fringe["pieces"], 60)
        self.assertGreater(fringe["order"], max(r["order"] for r in self.got["scenes"]["july"] if r["name"] != "fringe"))
        (x0, y0), (x1, y1) = PATH[0], PATH[2]
        for x, y in fringe["at"]:                       # never in the middle of the path, where it crosses the bed
            self.assertFalse(x0 + 0.2 < x < x1 - 0.2 and y0 + 0.2 < y < y1 - 0.2, (x, y))
        across = [(x, y) for x, y in fringe["at"] if x0 + 0.2 < x < x1 - 0.2 and -4.2 < y < -0.8]
        self.assertEqual(across, [], "grass along a bed's edge under a path")
        self.assertNotIn("fringe", self._rows("bare"), "blades from a lawn that is not there")

    def test_near_and_far_are_as_bright(self):
        for kind, (followed, mean) in self.got["levels"].items():
            with self.subTest(kind):
                self.assertLess(abs(followed - mean) / mean, 0.1, f"{followed} underfoot, {mean} from the same place as its mean")

    def test_it_is_painted_where_it_cannot_be_photographed(self):
        for how in ("stylised", "blind"):
            with self.subTest(how):
                rows = self.got["plain"][how]
                self.assertGreater(len(rows), 4)
                self.assertEqual([r["name"] for r in rows if r["own"] or r["name"] == "fringe"], [])


if __name__ == "__main__":
    unittest.main()
