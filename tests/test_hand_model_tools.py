"""
tests/test_hand_model_tools.py — some of tools/hand_models/'s tools (V4.79, F369).

``walk.py`` writes the two designs the owner walks through to look at the
plants made by hand. If one of them missed a plant, or stood it inside its
neighbour, the look it was made for would be of nothing. ``greens.py`` says how
far a crown's green is from its photographs', and the viewer's table of tints
was written from it. ``shoot.py --loupe`` and ``compare.py`` (V4.88) put one
spikelet beside its photograph, and read the colour of either, and ``--bed``
stands five of each plant in one bed. ``check.py`` finds a light plant that
would lay black bars on the ground beside a see-through one. ``sketch.py``
(V5.19) draws a shrub's body, by which its settings are chosen.
"""

from __future__ import annotations

import json
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests._support import run_node, skip_without_node, temp_db

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "hand_models"))
import check  # noqa: E402
import compare  # noqa: E402
import gather  # noqa: E402
import greens  # noqa: E402
import shoot  # noqa: E402
import side  # noqa: E402
import sketch  # noqa: E402
import walk  # noqa: E402
from src import town_trees  # noqa: E402
from src.taxon_names import two_words  # noqa: E402

try:
    import numpy as np
except ImportError:
    np = None


class TheWalks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp_db()
        from src.permadesign_api import query_plants
        from src.vine_seating import crown_m_of
        cls.by_name = {walk.two(r): r for r in query_plants()}
        cls.made = walk.made()
        cls.plans = {k: walk.design(k, rows, cls.by_name) for k, rows in cls.made.items()}
        cls.crown = staticmethod(lambda r: max(0.35, crown_m_of(r)))

    def test_every_plant_made_is_in_one_of_them(self):
        from tests import test_hand_models, test_woody_parts
        want = set(test_hand_models._models()) | set(test_woody_parts._models())
        got = {walk.two(r).lower() for rows in self.made.values() for r in rows}
        self.assertEqual(want & {n.lower() for n in self.by_name}, got)
        for which, rows in self.made.items():
            proj, _ = self.plans[which]
            stands = {p["plant_id"] for p in proj.placed_plants}
            self.assertEqual({r["id"] for r in rows} - stands, set(), which)

    def test_the_files_for_the_owner_have_every_one(self):
        """``docs/walks/`` is written again when a release makes plants:
        ``python tools/hand_models/walk.py``."""
        for which, rows in self.made.items():
            doc = json.loads((walk.WALKS / walk.FILES[which]).read_text(encoding="utf-8"))
            names = {f["properties"]["common_name"] for f in doc["features"]
                     if f["properties"].get("element_type") == "plant"}
            self.assertEqual({r["common_name"] for r in rows} - names, set(),
                             "run python tools/hand_models/walk.py")

    def test_both_sexes_have_a_chance_to_show(self):
        for name in walk.TWO_SEXES:
            n = sum(p["plant_id"] == self.by_name[name]["id"] for proj, _ in self.plans.values() for p in proj.placed_plants)
            self.assertEqual(n, 4, name)

    @skip_without_node
    def test_both_sexes_show(self):
        """V4.80: which sex a plant is goes by the tenth of a metre it stands on,
        and all four of V4.79's pussy willows were female: the owner had no male
        to look at. Asked of the viewer, whose rules walk.py keeps a copy of."""
        from src.scene_contract import build_scene
        from tests import test_woody_parts as woody
        rule = "".join(re.search(rf"function {name}\(.*?\n\}}", woody._js(chunk), re.S).group(0)
                       for name, chunk in (("hashPid", "01-core.js"), ("indHash", "04-quality.js")))
        want, seen = {n.lower() for n in walk.TWO_SEXES}, {}
        for proj, _ in self.plans.values():
            stands = [{k: p.get(k) for k in ("species", "x", "y", "plant_id", "plant_type")}
                      for p in build_scene(proj.as_dict())["plants"] if p.get("species", "").lower() in want]
            for name, one in run_node(woody._all_code() + rule + f"""
console.log(JSON.stringify({json.dumps(stands)}.map((p) => [p.species, woodyKindOf(p) || indHash(p) % 2])));"""):
                seen.setdefault(name, set()).add(one)
        self.assertEqual({n: len(seen.get(n, ())) for n in want}, {n: 2 for n in want}, seen)

    def test_no_plant_stands_in_another_or_on_the_path(self):
        for which in self.plans:
            _, plan = self.plans[which]
            host = walk.HOST[which]
            stands = [(walk.two(r), x, y, self.crown(r) / 2, r["plant_type"]) for r, x, y in plan["plants"]]
            top = 2 * walk.PATH_M + plan["middle"]
            for i, (a, x, y, r, kind) in enumerate(stands):
                with self.subTest(which, plant=a):
                    self.assertTrue(-0.01 <= x - r and x + r <= plan["length"] + 0.01, (x, r))
                    if kind != "vine":          # it hangs on its host, over the bed's edge
                        off = min(abs(y - m) for m in (walk.PATH_M / 2, top - walk.PATH_M / 2))
                        self.assertGreaterEqual(off, walk.PATH_M / 2 + r - 0.01)
                    for b, bx, by, br, other in stands[i + 1:]:
                        if "vine" in (kind, other) and host in (a, b):
                            continue
                        self.assertGreater(math.hypot(x - bx, y - by), 0.95 * (r + br), (a, b))

    def test_the_app_opens_both(self):
        from src.project import load_project
        with tempfile.TemporaryDirectory() as tmp:
            for which, (proj, _) in self.plans.items():
                path = Path(tmp) / walk.FILES[which]
                proj.save(str(path))
                got = load_project(str(path))
                self.assertEqual(sum(f["properties"].get("element_type") == "plant" for f in got["features"]),
                                 len(proj.placed_plants), which)


class TheGreens(unittest.TestCase):
    def test_half_way_in_blue_and_barely_in_red(self):
        red, one, blue = greens.factors((1.4, 0.36), (1.2, 0.54), (1.2, 0.54))
        self.assertEqual(one, 1)
        self.assertAlmostEqual(blue, (0.54 / 0.36) ** 1.1, places=3)
        self.assertTrue(1 < red < 1.1, red)

    def test_all_the_way_for_needles_and_a_crown_that_is_right_is_left(self):
        red, _, blue = greens.factors((1.14, 0.47), (1.27, 0.62), (1.27, 0.62), whole=True)
        self.assertAlmostEqual(blue, (0.62 / 0.47) ** 2.2, places=3)
        self.assertLess(red, 1, "it was gold")
        for v in greens.factors((1.2, 0.55), (1.2, 0.55), (1.2, 0.55)):
            self.assertAlmostEqual(v, 1)

    @unittest.skipIf(np is None, "numpy is missing")
    def test_a_pictures_pixels_are_read(self):
        """(Its pixels, not a file: the machine that tests a release has no
        Pillow, and there this was one skipped test too many, V4.79.)"""
        def sheet(*colours):
            return np.concatenate([np.tile(np.array(c, float) / 255, (800, 1)) for c in colours])
        got = greens.green(sheet((90, 120, 60)))
        self.assertAlmostEqual(got[0], 120 / 90, places=3)
        self.assertAlmostEqual(got[1], 0.5, places=3)
        for name, colour in (("bark", (120, 112, 104)), ("sky", (120, 160, 210))):
            self.assertIsNone(greens.green(sheet(colour)), name)
            self.assertIsNone(greens.shade(sheet(colour)), name)
        # Half its green in shade, at half the light, beside as much bare sky.
        self.assertAlmostEqual(greens.shade(sheet((90, 120, 60), (45, 60, 30), (120, 160, 210), (120, 160, 210))), 0.5, places=2)
        self.assertAlmostEqual(greens.shade(sheet((90, 120, 60))), 1.0, places=3)

    def test_the_viewers_table_names_plants_there_are(self):
        """A name nothing matches is a tint nothing wears."""
        table = greens.tints(greens.LEAVES.read_text(encoding="utf-8"))
        self.assertGreater(len(table), 30)
        names = {two_words(r["scientific_name"])
                 for r in json.loads((ROOT / "data" / "plants_master.json").read_text(encoding="utf-8")) + list(town_trees.trees())}
        self.assertEqual(set(table) - names, set())
        self.assertEqual(greens.WHOLE - set(table), set())
        for name, row in table.items():
            self.assertEqual(len(row), 3, name)
            self.assertTrue(all(0.6 < v < 3 for v in row), (name, row))


class TheLoupe(unittest.TestCase):
    def test_a_picture_for_every_plant_month_and_width(self):
        temp_db()
        names = ["Carex utriculata", "Elymus trachycaulus"]
        routes, shots = shoot.loupe_jobs(names, Path("out"), (12.0, 4.0), months=(6, 8), part="leaf", turn=90.0)
        self.assertEqual(len(routes), 4, "a scene for each plant in each month")
        self.assertEqual(len({s["name"] for s in shots}), 8, "no picture takes another's name")
        for s in shots:
            self.assertIn(s["scene"], routes)
            self.assertIn(s["loupe"]["field"], (0.12, 0.04))
            self.assertGreaterEqual(s["loupe"]["off"], shoot.NEAREST, "nearer, the viewer cuts the plant away")
        # No month named: the one the plant is photographed in flower in.
        _, one = shoot.loupe_jobs(names[1:], Path("out"), (4.0,))
        self.assertEqual([s["name"] for s in one], ["elymus_trachycaulus_m6_pig_4cm"])

    def test_a_row_may_say_where_its_heads_are(self):
        """Heads that hang at a plant's edge are nowhere near its middle: ``head`` has the close camera find one."""
        temp_db()
        name = "Carex utriculata"
        table = shoot.spec()
        row = {**table[name], "head": 16, "nth": 2, "up": [0.8, 1.01]}
        self.assertLessEqual(set(row), gather.FIELDS, "gather.py would refuse a row that shoot.py can read")
        with mock.patch.object(shoot, "spec", lambda woody=False: {**table, name: row}):
            _, shots = shoot.jobs([name], Path("out"))
            _, general = shoot.jobs([name], Path("out"), by_rule=True)
        close = [s for s in shots if s["name"].endswith("_close")]
        self.assertTrue(close)
        for s in close:
            self.assertEqual((s["loupe"]["field"], s["loupe"]["nth"], s["loupe"]["up"]), (0.16, 2, [0.8, 1.01]))
        self.assertFalse([s["name"] for s in general if "loupe" in s], "the general layers have no head of the model's to find")

    def test_the_colour_of_a_part_is_its_middle_pixels(self):
        """(Pixels, not a file: see test_a_pictures_pixels_are_read.)"""
        got = compare.colours([(40, 20, 10)] * 30 + [(200, 100, 50)] * 41 + [(250, 250, 250)] * 29)
        self.assertEqual(got["dark"][0], "#28140a")
        self.assertEqual(got["middle"], ("#c86432", 20, 0.75, 0.78))
        self.assertEqual(got["light"][2:], (0.0, 0.98))


class TheFlatSideView(unittest.TestCase):
    def test_triangles_are_painted_from_the_back_and_a_leaf_takes_the_rows_green(self):
        g = {"pos": [0, 0, 1, 1, 0, 1, 0, 1, 1], "col": [1, 1, 1] * 3, "idx": [0, 1, 2]}
        behind = {"pos": [0, 0, -1, 1, 0, -1, 0, 1, -1], "col": [0.9, 0.8, 0.7, 0.3] * 3, "idx": [0, 1, 2]}
        got = side.triangles({"leaf": g, "pig": behind}, (0.2, 0.5, 0.1))
        self.assertEqual([round(t[0], 6) for t in got], [-1.0, 1.0])
        self.assertEqual([tuple(round(c, 6) for c in t[2]) for t in got], [(0.9, 0.8, 0.7), (0.2, 0.5, 0.1)])
        self.assertEqual(got[1][1], [(0, 0), (1, 0), (0, 1)])

    @skip_without_node
    def test_a_plant_is_as_tall_and_as_wide_as_it_is(self):
        temp_db()
        got = side.built("Festuca hallii", ["flower"])
        found = side.triangles(got["out"][0], (0.4, 0.6, 0.3))
        top = max(y for _, pts, _ in found for _, y in pts)
        self.assertGreater(top, 0.8 * got["high"])
        self.assertLess(top, 1.12 * got["high"], "the frame would cut its heads off")
        self.assertLess(max(abs(x) for _, pts, _ in found for x, _ in pts), 0.8 * got["wide"] + 1e-6)


class TheSketch(unittest.TestCase):
    def test_settings_go_with_the_plant_before_them(self):
        self.assertEqual(sketch.jobs_of(["Rhus aromatica", "Artemisia cana Pursh", '{"up": 1.5}']),
                         [("rhus aromatica", {}), ("artemisia cana", {"up": 1.5})])

    @skip_without_node
    def test_a_body_is_as_big_as_recorded_and_a_setting_changes_that_one_alone(self):
        plain, tall, again = sketch.grown([("artemisia cana", {}), ("artemisia cana", {"brush": 0.05, "crown": "vase"}), ("artemisia cana", {})])
        for one in (plain, again):
            for share in one["built"]:
                self.assertAlmostEqual(share, 1, delta=0.25)
            self.assertLess(one["triangles"], one["budget"] * 1.02)
            self.assertGreater(one["ends"], 50)
        self.assertEqual(plain["cards"], again["cards"], "what was laid over a row stayed there")
        self.assertNotEqual(plain["cards"], tall["cards"])


class TheBed(unittest.TestCase):
    #: (width, height) of a mat, five middling plants, a tall one: metres.
    SIZES = [(0.15, 0.15), (0.9, 1.4), (0.45, 0.6), (0.45, 0.5), (0.75, 0.7), (0.6, 0.6), (0.45, 0.9)]

    def test_no_plant_stands_in_another_and_the_low_are_in_front(self):
        places, width, depth = shoot.drifts(self.SIZES, 5)
        self.assertEqual(sorted(k for k, _, _ in places), sorted(list(range(7)) * 5))
        for i, (k, x, z) in enumerate(places):
            self.assertLessEqual(abs(x), width / 2)
            self.assertTrue(0 < z < depth)
            for j, u, v in places[:i]:
                near = 0.5 * min(self.SIZES[k][0], self.SIZES[j][0])
                self.assertGreater(math.hypot(x - u, z - v), near, "one is inside another")
        back = [min(z for k, _, z in places if k == kind) for kind in (0, 3, 6, 1)]
        self.assertEqual(back, sorted(back), "the taller stand behind")

    def test_the_eye_has_all_of_them_in_the_picture(self):
        """From as near as that can be: a mat is not looked at from across the yard."""
        tall, wide = math.radians(shoot.EYE_LENS / 2), shoot.WIDE[0] / shoot.WIDE[1]
        for sizes in ([self.SIZES[0]], [self.SIZES[1]], self.SIZES):
            places, _, _ = shoot.drifts(sizes, 5)
            back, down = shoot.bed_eye(places, sizes)
            self.assertLess(back, 4)
            for k, x, z in places:
                for up in (0.0, sizes[k][1]):
                    off = math.degrees(math.atan2(shoot.EYE - up, back + z)) - down
                    self.assertLess(abs(math.radians(off)), tall, "above the picture, or below it")
                self.assertLess(math.atan2(abs(x), back + z), math.atan(math.tan(tall) * wide), "beside it")

    def test_a_bed_a_month_with_five_of_every_plant(self):
        temp_db()
        names = ["Carex utriculata", "Elymus trachycaulus"]
        routes, shots = shoot.bed_jobs(names, Path("out"), months=(6, 9))
        self.assertEqual([s["name"] for s in shots], ["bed_m6", "bed_m9"])
        for s in shots:
            scene = routes[s["scene"]]
            self.assertEqual(len({p["id"] for p in scene["plants"]}), 10)
            self.assertEqual({p["species"] for p in scene["plants"]}, {n.lower() for n in names})
            self.assertNotIn("pond", [q.get("struct_id") for q in scene["structures"]])
            self.assertEqual([q["kind"] for q in scene["surfaces"] if q["kind"] in ("bed", "water")], ["bed"])
            self.assertEqual((s["px"], s["tall"]), shoot.WIDE)
        _, one = shoot.bed_jobs(names[1:], Path("out"))
        self.assertEqual([s["name"] for s in one], ["elymus_trachycaulus_m6_bed"])


@skip_without_node
class TheSolidShade(unittest.TestCase):
    """The light plant casts the shadow, whichever of the two is drawn."""
    #: A cloud of forty hairs on a stem, and for its light plant eight ribbons as broad as a finger, or eight hairs.
    CLOUDS = """
for (const [key, thick] of [['a barred cloud', 0.008], ['a fine cloud', 0.0012]]) {
  HAND_MODELS[key] = { variants: 1, stage: () => 'flower', build: (B, o) => {
    const foot = [0, 0, 0], neck = [0, o.H * 0.6, 0], c = [1, 1, 1], n = B.n(40, 8);
    handTube(B.pig, [foot, neck], 0.001, 4, c);
    for (let i = 0; i < n; i++) handTube(B.pig, [neck, _hdAdd(neck, _hdMul(handDir(i * 2.39996, 0.9), o.H * 0.35))], B.n(0.0004, thick), 3, c);
    handSheet(B.leaf, foot, [0, 1, 0], [0, 0, 1], { len: 0.1, wid: 0.004, rows: B.n(4, 2), cols: 1, col: () => c });
  } };
}
"""

    def test_a_see_through_head_that_throws_black_bars_is_said_to_be_wrong(self):
        from tests import test_hand_models as models
        want = {key: [0.6, 0.5, {}] for key in ("a barred cloud", "a fine cloud")}
        got = check.built(models._STUBS + models._js("15j-byhand.js"), [["clouds", self.CLOUDS]], want, solids=True)
        self.assertEqual(got["__broken"], [])
        said = {key: [line for build in got[key]["builds"] for line in check.faults(build) if "black bars" in line] for key in want}
        self.assertEqual(said["a fine cloud"], [])
        self.assertTrue(said["a barred cloud"])


if __name__ == "__main__":
    unittest.main()
