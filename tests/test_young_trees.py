"""
tests/test_young_trees.py — a young tree is not an old one shrunk (V4.99, F407).

The owner, 26 December 2026, of the 3D view's first year: the trees *"start
smaller than year 1 indicates"*. ``src/woody_growth.py`` starts them as a nursery
sells them; drawn out of the body of a grown one, a poplar of 1.2 m was that tree
in miniature, crown and all, with leaves of six millimetres on a post.

``html/scene3d/03d-woody.js`` (`_woodyTier`, `_woodyBroad`), ``03e-crowns.js``
(`YOUNG_TREE`), ``22h-habit.js`` and ``22g-conifers.js`` build one under four
tenths of its grown height at a height of its own. Under Node, on the real
chunks and every read tree and shrub of the catalogue, at the sizes the growth
rule gives them:

* each is built near its own height, and at few enough heights to be kept;
* its leaves are life size and its stem is as thin as a whip's;
* a shrub in its pot stands on more than one thin stem;
* nothing flowers or fruits the summer it is planted, but what does in its pot;
* a grown one, and a tree already standing in a yard, are what they were.

How it LOOKS is the owner's to judge (docs/OWNER_CHECKS.md).
"""

import json
import os
import pathlib
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from tests._support import run_node, skip_without_node  # noqa: E402
from tests.test_woody_habit import WHOLE, _bodies  # noqa: E402

YEARS = (1, 3, 6)


def _young():
    """{"species|summer": its plant as the scene has it} for every read
    broadleaf tree and shrub, each at the size the growth rule gives it."""
    from src import shrub_habit, tree_habit, woody_growth
    out = {}
    for row in json.loads((pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8")):
        if row["plant_type"] not in ("tree", "shrub"):
            continue
        tall, wide = float(row["mature_height_m"]), 1.5 * float(row["spacing_m"])
        sci = " ".join(row["scientific_name"].split()[:2]).lower()
        for year in YEARS + (0,):
            h, w = woody_growth.share(row, year, tall, wide)
            p = dict(row, height_m=tall * h, canopy_m=wide * w, mature_height_m=tall, mature_canopy_m=wide, x=0, y=0)
            shrub_habit.apply_shrub_habits([p])
            tree_habit.apply_tree_habits([p])
            d = p.get("drawn")
            if not d or d["body"] not in ("woody", "crown") or d["form"] == "mat" or d["leaf_shape"] in ("needle", "awl", "scale") or sci in WHOLE:
                continue
            out[f"{sci}|{year}"] = {"species": sci, "genus": sci.split()[0], "plant_type": row["plant_type"], "height_m": tall * h, "drawn": d}
    return out


_GROW = """
const PS = %s, out = {};
let AX = [], BODY = null, TRUNKS = [], LOW = 0;
{ const was = _hbWood; _hbWood = (G, pts, rs) => { AX.push({ pts, rs }); return was(G, pts, rs); }; }
{ const was = _hbEnds; _hbEnds = (G, ...a) => { BODY = G; const ends = was(G, ...a); LOW = Math.min(...ends.map((q) => q.b[1])) / G.P.H; return ends; }; }
{ const was = _hbTree; _hbTree = (G, hb) => (TRUNKS = was(G, hb)); }
for (const n in PS) {
  AX = []; TRUNKS = []; BODY = null;
  const p = PS[n], d = p.drawn, crown = d.body === 'crown', geo = (crown ? buildCrownGeo : buildWoodyGeo)(p, 0), P = geo.foliageGeo.userData.woody.plan;
  const feet = AX.filter((a) => a.pts[0][1] < 0.02 * P.H).map((a) => a.rs[0]), a = geo.foliageGeo.attributes.position.array;
  let bad = 0; for (const v of a) if (!Number.isFinite(v)) bad++;
  out[n] = { crown, tier: P.tier, H: P.H, R: P.R, young: P.young, gain: P.gain, cards: P.cards, bad, feet, trunk: TRUNKS.length ? TRUNKS[0].r : 0, trunks: TRUNKS.length,
             habit: !!BODY, low: LOW, clear: P.clear, aged: P.aged, bears: woodyBears(p), key: woodySizeKey(d), all: geo.foliageGeo.userData.woody.triangles / P.budget };
}
console.log(JSON.stringify(out));
"""


@skip_without_node
class TheSteps(unittest.TestCase):
    """What height a body is built at, for a plant of a height."""

    @classmethod
    def setUpClass(cls):
        cls.got = run_node(_bodies() + """
const of = (h, full, w) => { const d = { height_m: h, mature_h: full, canopy_m: w || 0, mature_w: 0.4 * full }; return [_woodyTier(d) * full, _woodyBroad(d), woodySizeKey(d)]; };
const hs = Array.from({ length: 120 }, (_, i) => 0.2 * Math.pow(1.04, i));
console.log(JSON.stringify({ hs, tree: hs.filter((h) => h <= 20).map((h) => [h, ...of(h, 20)]), shrub: hs.filter((h) => h <= 1.5).map((h) => [h, ...of(h, 1.5)]),
  grown: of(20, 20, 3), standing: of(7, 7, 9), seedling: of(0.5, 20, 0.4), whip: of(1.2, 20, 0.48), steps: WOODY_YOUNG_H }));""")

    def test_a_body_is_built_near_its_own_height(self):
        for which, full in (("tree", 20.0), ("shrub", 1.5)):
            for h, built, _broad, _key in self.got[which]:
                self.assertGreater(built, 0.95 * h, f"{which} of {h:.2f} m")
                if h > 0.45:                      # (the smallest there is)
                    self.assertLess(built, 1.85 * h, f"{which} of {h:.2f} m")

    def test_a_taller_one_is_never_built_smaller(self):
        for which in ("tree", "shrub"):
            built = [row[1] for row in self.got[which]]
            self.assertEqual(built, sorted(built))

    def test_there_are_few_enough_to_be_kept(self):
        """Each is a body to grow and to keep: a tree's whole life is ten."""
        self.assertLessEqual(len({row[3] for row in self.got["tree"]}), len(self.got["steps"]) + 3)
        self.assertLessEqual(len({row[3] for row in self.got["shrub"]}), 4)

    def test_a_grown_one_is_what_it_was(self):
        self.assertEqual(self.got["grown"][:2], [20, 1])
        self.assertEqual(self.got["standing"][:2], [7, 1], "a tree already there is as it was measured")

    def test_a_seedling_is_as_broad_as_it_is(self):
        """0.8 of its height, where a grown one is 0.4: built narrow and
        stretched to it, its needles were stretched as well."""
        self.assertAlmostEqual(self.got["seedling"][1], 2.0)
        self.assertAlmostEqual(self.got["whip"][1], 1.0)


@skip_without_node
class TheBodies(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.plants = _young()
        cls.got = run_node(_bodies() + _GROW % json.dumps(cls.plants))

    def _each(self, year, crown=None):
        for n, g in self.got.items():
            if n.endswith(f"|{year}") and (crown is None or g["crown"] == crown):
                yield n, g, self.plants[n]

    def test_they_are_all_here_and_whole(self):
        self.assertGreater(len(list(self._each(1))), 30)
        for n, g in self.got.items():
            with self.subTest(n):
                self.assertEqual(g["bad"], 0)
                self.assertGreater(g["cards"], 5)
                self.assertLessEqual(g["all"], 1.02)

    def test_a_grown_one_has_nothing_young_about_it(self):
        for n, g, _p in self._each(0):
            with self.subTest(n):
                self.assertEqual((g["tier"], g["young"], g["key"]), (1, 0, "1.0000x1.00"))

    def test_its_leaves_are_life_size(self):
        for n, g, _p in self._each(1):
            with self.subTest(n):
                self.assertLess(g["gain"], 1.01)

    def test_a_whip_is_a_thin_stem(self):
        """A centimetre through at the foot, as a nursery's is, and at six
        summers no thicker than a wrist."""
        for year, most in ((1, 0.016), (3, 0.06), (6, 0.12)):
            for n, g, p in self._each(year, crown=True):
                if not g["trunk"]:
                    continue
                with self.subTest(n):
                    self.assertGreater(2 * g["trunk"], 0.005)
                    self.assertLess(2 * g["trunk"], most)
                    self.assertLessEqual(g["trunks"], 3)

    def test_a_shrub_in_its_pot_has_a_few_thin_stems(self):
        """One stem as thick as a thumb had all of a dogwood's leaves on it.
        As it is drawn: a body is built at the size next above the plant's own."""
        seen = 0
        for n, g, p in self._each(1, crown=False):
            if not g["habit"] or p["drawn"]["stems"] < 4:
                continue
            seen += 1
            with self.subTest(n):
                self.assertGreaterEqual(len(g["feet"]), 2)
                self.assertLess(2 * max(g["feet"]) * p["height_m"] / g["H"], 0.0115)
        self.assertGreater(seen, 20)

    def test_a_young_shrub_is_leafy_lower_down_than_an_old_one(self):
        """What is bare under an old plant's leaves comes with its age: out of
        its pot a sagebrush stood on legs, a third of it bare."""
        seen = 0
        for n, g, p in self._each(0, crown=False):
            clear, sci = p["drawn"].get("clear") or 0, n.split("|")[0]
            self.assertEqual(g["aged"], 1, n)
            if clear < 0.1:
                continue
            seen += 1
            with self.subTest(n):
                by_age = [self.got[f"{sci}|{year}"]["clear"] for year in YEARS]
                self.assertEqual(by_age, sorted(by_age))
                self.assertLess(by_age[0], 0.35 * clear)
                self.assertAlmostEqual(g["clear"], clear)
        self.assertGreater(seen, 8)
        self.assertLess(self.got["artemisia tridentata|1"]["low"], 0.5 * self.got["artemisia tridentata|0"]["low"])

    def test_every_plan_says_how_far_its_plant_has_come(self):
        """A tree on many stems is grown as a shrub is, from its own plan."""
        for n, g in self.got.items():
            with self.subTest(n):
                self.assertTrue(0 <= g["aged"] <= 1)

    def test_nothing_flowers_the_summer_it_is_planted_but_what_does_in_its_pot(self):
        for n, g, p in self._each(1):
            with self.subTest(n):
                self.assertEqual(g["bears"], p["drawn"]["mature_h"] <= 1.2, "a cinquefoil is sold in flower; a chokecherry bears later")
        for n, g, _p in self._each(0):
            self.assertTrue(g["bears"], n)

    def test_a_shrub_bears_within_a_few_summers(self):
        for n, g, _p in self._each(6, crown=False):
            self.assertTrue(g["bears"], n)


if __name__ == "__main__":
    unittest.main()
