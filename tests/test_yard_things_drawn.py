"""
tests/test_yard_things_drawn.py — a yard with one of everything Placement → Yard
offers, drawn by the real viewer (V5.12, F431).

The files are held by ``tests/test_yard_things.py``, the shapes by
``tests/test_yard_shapes.py`` and ``tests/test_yard_lies.py``, which need no
browser. What only the viewer can say is here:

* a thing drawn as the box it was before, because its model or its looks never
  came, or each of its looks drawn once for every thing that wears it;
* stone, boards and grass at another height than the ground beside them: stones that
  stood on a lawn like cushions, a deck under its own floor;
* grass, leaves, chips and scorched soil in the snow, or at Stylised, which stays plain;
* the edge of a bed cut into a path, and a lawn burnt round a fire on a patio;
* curtains in a shed.

The yard is ``docs/walks/the-yards-things.perma.geojson``, which the owner opens as
it is (``python tools/ground_walk.py`` writes it).
"""

import copy
import json
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import slow                                            # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]
YARD = ROOT / "docs" / "walks" / "the-yards-things.perma.geojson"
STYLISED, BALANCED, LIFELIKE = 0, 1, 2


class TheYardForTheOwner(unittest.TestCase):

    def test_it_has_one_of_everything_on_the_yard_list(self):
        from src import fruit_trees, yard_kinds
        from src.project import load_project
        features = load_project(str(YARD))["features"]
        there = {k.key for k in map(yard_kinds.kind_of, features) if k} | {f["properties"].get("element_type") for f in features}
        there |= {"fruit_tree" for f in features if fruit_trees.to_plant(f["properties"])}       # (a tree among the trees)
        for heading, keys in yard_kinds.PALETTE:
            for key in keys:
                if key in ("scan", "custom"):               # the one finds what is there, the other is anything
                    continue
                with self.subTest(heading, key=key):
                    self.assertIn(key, there, "run python tools/ground_walk.py")

    def test_its_door_its_downspout_and_its_tap_are_on_the_house(self):
        from src.project import load_project
        from src.yard_kinds import struct_id_of
        props = [f["properties"] for f in load_project(str(YARD))["features"]]
        on = {struct_id_of(p): p.get("facing_deg") for p in props if struct_id_of(p) in ("door", "downspout", "spigot")}
        self.assertEqual(on, {"door": 180.0, "downspout": 180.0, "spigot": 270.0})


def _moved(ring, east):
    return [[p[0] + east, p[1]] for p in ring]


@slow("draws a yard with one of everything in the real viewer, five times")
class InTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium (set CHROME= to run this)")
        ry.use_throwaway_database()
        from src.project import load_project
        yard = load_project(str(YARD))
        scenes = {name: ry.scene(yard, 5, month, 14) for name, month in (("july", 7), ("october", 10), ("january", 1))}
        by = {s["kind"]: s for s in scenes["july"]["surfaces"]}
        middle = lambda ring: [sum(p[k] for p in ring[:-1] if p) / (len(ring) - 1) for k in (0, 1)]          # noqa: E731
        # The same yard with its bed against the path and its fire on the patio.
        beside = scenes["beside"] = copy.deepcopy(scenes["july"])
        path_east = max(p[0] for p in by["flagstone"]["ring"])
        bed = next(s for s in beside["surfaces"] if s["kind"] == "bed")
        bed["ring"] = _moved(bed["ring"], path_east - min(p[0] for p in bed["ring"]))
        fire = next(s for s in beside["structures"] if s["struct_id"] == "fire_pit")
        fire["x"], fire["y"] = middle(by["pavers"]["ring"])
        x0, x1 = min(p[0] for p in bed["ring"]), max(p[0] for p in bed["ring"])
        y0, y1 = min(p[1] for p in bed["ring"]), max(p[1] for p in bed["ring"])
        swale = next(ln["points"] for ln in scenes["july"]["lines"] if ln.get("look") == "swale")
        job = {"scenes": scenes,
               "runs": [["july", LIFELIKE], ["july", STYLISED], ["october", BALANCED], ["january", BALANCED], ["beside", BALANCED]],
               "at": {"lawn": [-0.8, -3.0], "bed": middle(by["bed"]["ring"]), "rain garden": middle(by["rain_garden"]["ring"]), "pond": middle(by["water"]["ring"]),
                      "rock garden": middle(by["rock"]["ring"]), "swale": swale[len(swale) // 2], "path": middle(by["flagstone"]["ring"])},
               "along": {"path": [[x0, y0 + 0.2], [x0, y1 - 0.2]], "lawn": [[x1, y0 + 0.2], [x1, y1 - 0.2]]}}
        srv = ry.Server({"/__yard/job.json": job})
        try:
            dom = ry.run_probe(srv.url("things_probe.html?job=/__yard/job.json"), budget_ms=240000)
        finally:
            srv.stop()
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        errors = re.search(r'<pre id="probe-errors">(.*?)</pre>', dom, re.S)
        if match is None:
            raise AssertionError("the probe did not finish: " + (errors.group(1) if errors else dom[-400:]))
        cls.got = json.loads(match.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        cls.errors, cls.scenes = errors.group(1) if errors else "", scenes
        cls.runs = cls.got.get("runs") or {}
        cls.near, cls.plain, cls.october, cls.january, cls.beside = (cls.runs.get(k) for k in ("july 2", "july 0", "october 1", "january 1", "beside 1"))

    def test_nothing_failed(self):
        self.assertFalse(self.got.get("error"), self.got.get("error"))
        self.assertFalse(self.errors.strip(), self.errors)

    def test_a_shader_that_is_refused_is_said(self):
        """Nothing is thrown for one: what it was for is not there, and that is all. So the page asks after
        every program of the yard, and after one that is wrong on purpose."""
        self.assertIn("a shader was refused", self.got["refused"])
        self.assertIn("nothingOfThatName", self.got["refused"])
        for name, run in self.runs.items():
            self.assertGreater(run["shaders"], 20, name)

    # ── what is placed ──
    def test_each_placed_thing_is_its_own_model_at_every_detail(self):
        placed = {s["struct_id"] for s in self.scenes["july"]["structures"]}
        self.assertEqual(len(placed), 13)
        for name, run in self.runs.items():
            with self.subTest(name):
                self.assertEqual(placed - set(run["things"]), set(), "drawn as the boxes of before V5.12")
                for thing in placed:
                    self.assertGreaterEqual(len(run["things"][thing]["wears"]), 2, thing)

    def test_all_that_wear_one_look_are_one_drawing(self):
        for name, run in self.runs.items():
            worn = {k: m["many"] for k, m in run["meshes"].items() if k.startswith("thing:")}
            with self.subTest(name):
                self.assertEqual(set(worn.values()), {1}, worn)
                self.assertLess(len(worn), 22)

    def test_each_stands_on_the_ground_where_it_was_put(self):
        told = json.loads((ROOT / "html" / "assets" / "things" / "things.json").read_text(encoding="utf-8"))["things"]
        for s in self.scenes["july"]["structures"]:
            thing, box = s["struct_id"], self.near["things"][s["struct_id"]]
            under = told[thing].get("feet_m", 0)            # (its posts' concrete is in the ground: V5.21)
            with self.subTest(thing):
                self.assertTrue(box["box"][0] - 0.3 < s["x"] < box["box"][2] + 0.3 and box["box"][1] - 0.3 < s["y"] < box["box"][3] + 0.3, (s["x"], s["y"], box))
                if thing != "spigot":                       # (a tap is at a hand's height)
                    self.assertTrue(-0.05 < box["low"] + under < 0.01, box)
        self.assertTrue(0.35 < self.near["things"]["spigot"]["low"] < 0.6, self.near["things"]["spigot"])

    def test_a_downspout_comes_down_from_the_trough_over_it(self):
        trough = self.near["meshes"]["eavestroughs"]
        self.assertAlmostEqual(self.near["things"]["downspout"]["high"], trough["high"], delta=0.15)

    # ── what is laid ──
    def test_a_paths_stones_lie_at_the_lawns_level(self):
        stones, lawn = self.near["meshes"]["flagstones"], self.near["meshes"]["surface:lawn"]["high"]
        self.assertTrue(lawn < stones["high"] < lawn + 0.02, (lawn, stones))
        self.assertTrue(stones["depth"])

    def test_a_deck_is_floored_with_boards_at_its_own_height(self):
        lift = next(s["lift_m"] for s in self.scenes["july"]["surfaces"] if s["kind"] == "deck")
        floor, under = self.near["meshes"]["deck_floor"], self.near["meshes"]["surface:deck"]
        self.assertTrue(under["high"] < floor["high"] < lift + 0.05, (lift, under, floor))
        self.assertGreater(floor["of"], 80)
        for i, (a, b) in enumerate(zip(floor["box"], under["box"])):
            self.assertAlmostEqual(a, b, delta=0.03, msg=f"side {i} of the floor is not the deck's")

    def test_what_is_dug_lies_lower_and_what_is_heaped_higher(self):
        lies = {k: v[0] for k, v in self.near["at"].items()}
        self.assertEqual((lies["lawn"], lies["path"]), (0, 0))
        for place in ("rain garden", "swale"):
            self.assertTrue(-0.3 < lies[place] < -0.1, (place, lies))
        for place, most in (("bed", 0.11), ("rock garden", 0.3)):
            self.assertTrue(0.03 < lies[place] < most, (place, lies))

    def test_a_bed_is_cut_into_a_lawn_and_not_into_a_path(self):
        self.assertGreater(self.beside["cut"]["lawn"], 20)
        self.assertEqual(self.beside["cut"]["path"], 0)

    def test_a_fire_burns_a_lawn_and_not_a_patio(self):
        self.assertIn("scorch", self.near["meshes"])
        self.assertNotIn("scorch", self.beside["meshes"])
        box = self.near["meshes"]["scorch"]["box"]
        self.assertLess(max(box[2] - box[0], box[3] - box[1]), 2.0, "a bonfire")

    # ── what grows and what lies loose ──
    def test_blades_of_grass_stand_near_the_eye_and_no_more_than_so_many(self):
        self.assertTrue(4000 < self.near["blades"] <= 20000, self.near["blades"])
        self.assertTrue(800 < self.october["blades"] <= 5000, self.october["blades"])
        self.assertEqual((self.plain["blades"], self.january["blades"]), (0, 0))

    def test_snow_and_stylised_have_none_of_it(self):
        of = lambda run: {n for n in run["meshes"] if re.match(r"loose:|scorch|cut-edge|flagstones|deck_floor|paver-course", n)}       # noqa: E731
        self.assertEqual(of(self.plain), set(), "Stylised keeps its plain look")
        self.assertEqual(of(self.january), set(), "it lies under the snow")
        self.assertGreaterEqual(of(self.near), {"loose:leaf0", "loose:chip", "loose:lump", "scorch", "cut-edge", "flagstones", "deck_floor", "paver-course"})
        self.assertGreaterEqual(of(self.october), {"loose:leaf0", "scorch", "flagstones", "deck_floor"})

    def test_no_crumb_of_soil_lies_on_a_bed(self):
        """They were black from the street, and balls from a step away. The lumps are
        gravel's stones and bare ground's pebbles: this yard has a hand's worth."""
        self.assertLess(self.near["meshes"]["loose:lump"]["of"], 60)

    def test_wild_grass_stands_in_what_is_wild(self):
        for kind, most in (("young_meadow", 0.3), ("meadow", 0.7)):
            tufts = self.near["meshes"][f"tufts:{kind}"]
            self.assertTrue(0.08 < tufts["high"] < most, (kind, tufts))
            self.assertNotIn(f"tufts:{kind}", self.plain["meshes"])

    # ── the house and the shed ──
    def test_a_sheds_window_never_has_a_curtain(self):
        shed = min(self.scenes["july"]["buildings"], key=lambda b: b["height_m"])["ring"]
        x0, x1, y0, y1 = (f(p[k] for p in shed) for k, f in ((0, min), (0, max), (1, min), (1, max)))
        inside = lambda p: x0 - 0.2 < p[0] < x1 + 0.2 and y0 - 0.2 < p[1] < y1 + 0.2         # noqa: E731
        sheds, houses = [p for p in self.near["panes"] if inside(p)], [p for p in self.near["panes"] if not inside(p)]
        self.assertTrue(sheds and houses, self.near["panes"])
        self.assertEqual({p[2] for p in sheds}, {0.99})
        self.assertGreater(len({p[2] for p in houses}), 4, "every window of the house shows the same")
        self.assertEqual(self.plain["panes"], [], "Stylised keeps its plain look")

    # ── the light ──
    def test_a_broadleaf_tree_shades_its_foot_less_than_a_spruce(self):
        """Light comes through its crown and round it: one dark disc under every tree
        was a second shadow that no sun had cast."""
        self.assertEqual(sorted(o for o, _n in self.near["shade"]), [0.2, 0.7])
        self.assertEqual(self.january["shade"], [])

    def test_a_small_yards_shadows_are_fine_and_never_past_the_detail(self):
        self.assertLessEqual(self.near["sun"], 3072)
        self.assertLessEqual(self.october["sun"], 2048)
        self.assertLessEqual(self.plain["sun"], 1024)
        self.assertGreater(self.near["sun"], self.october["sun"])


if __name__ == "__main__":
    unittest.main()
