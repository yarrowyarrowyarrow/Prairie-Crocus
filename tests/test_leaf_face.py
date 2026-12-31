"""
tests/test_leaf_face.py — a leaf close to, and how deep in its plant it is
(V4.84, F395).

Beside a photograph taken from as near, a made plant's leaves were paint: flat
between straight pale stripes, with no shine, and as light at the foot of a
thicket of stems as on top. Three things answer that, and this holds each:

* the **face** of a leaf (``html/scene3d/01c-leaves.js``): it bulges between its
  veins, over a net of finer ones made once and repeated;
* its **skin**: every surface the catalogue records has a row, and they shine in
  the order they do in life;
* its **depth** (``html/scene3d/15ib-handdepth.js``): how much of the sky the
  rest of the plant keeps off it, and how much the plants beside it do.

The arithmetic runs under Node. With ``--all`` the real viewer draws a plant in a
bed with and without its neighbours' shade.
"""

import copy
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

for _more in ("scripts", os.path.join("tools", "hand_models")):
    if os.path.join(ROOT, _more) not in sys.path:
        sys.path.insert(0, os.path.join(ROOT, _more))

from tests._support import run_node, skip_without_node, slow  # noqa: E402
from tests.test_hand_models import _js, _models  # noqa: E402

_LEAVES = "const THREE = {};\n"
_DEPTH = """
const seasonLeavesDown = (m) => m >= 11 || m <= 3, bodyHeightOf = (p) => p.height_m;
// A level square leaf of a side `a`, its middle at x, y, z.
function leaf(P, x, y, z, a) {
  const n = P.pos.length / 3, h = a / 2;
  P.pos.push(x - h, y, z - h, x + h, y, z - h, x + h, y, z + h, x - h, y, z + h); P.idx.push(n, n + 1, n + 2, n, n + 2, n + 3);
}
"""


@skip_without_node
class TheFaceOfALeaf(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.net = run_node(_LEAVES + _js("01c-leaves.js") + """
const N = 64, a = leafNetPixels(N, 7), mean = [0, 0, 0, 0], step = { inside: 0, over: 0 };
for (let i = 0; i < a.length; i++) mean[i % 4] += a[i] / (N * N);
for (let y = 0; y < N; y++) for (let k = 0; k < 4; k++) {
  for (let x = 1; x < N; x++) step.inside += Math.abs(a[4 * (y * N + x) + k] - a[4 * (y * N + x - 1) + k]) / (N * (N - 1) * 4);
  step.over += Math.abs(a[4 * (y * N) + k] - a[4 * (y * N + N - 1) + k]) / (N * 4);
}
let lines = 0; for (let i = 2; i < a.length; i += 4) if (a[i] > 128) lines++;
console.log(JSON.stringify({ mean, step, lines: lines / (N * N), same: leafNetPixels(N, 7).every((v, i) => v === a[i]) }));""")

    def test_the_net_leans_no_way_on_the_whole(self):
        # A net that leaned would light every leaf from one side.
        for k in (0, 1):
            self.assertAlmostEqual(self.net["mean"][k], 127.5, delta=2.5)

    def test_the_net_joins_at_its_edges(self):
        # It repeats down a blade: a seam would be a line across every leaf.
        self.assertLess(self.net["step"]["over"], 1.6 * self.net["step"]["inside"])

    def test_the_net_is_lines_and_not_blotches(self):
        self.assertGreater(self.net["lines"], 0.04)
        self.assertLess(self.net["lines"], 0.4)
        self.assertTrue(self.net["same"], "the same leaf every time")

    def test_the_veins_and_the_panels_are_one_measure(self):
        """A panel bulges between the veins that are drawn: both ask `lrPh`."""
        code = _js("01c-leaves.js")
        relief = code[code.index("function applyLeafRelief("):]
        self.assertIn("lrT = fract( lrPh ) - 0.5;", relief)
        self.assertRegex(relief, r"lrLine = [^;]*abs\( lrT \)")
        self.assertRegex(relief, r"lrUp \+= [^;]*lrT / \( abs\( lrT \) \+")

    def test_a_crease_above_is_a_ridge_beneath(self):
        self.assertIn("normal - faceDirection * lrUp", _js("01c-leaves.js"))


@skip_without_node
class ItsSkin(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.skin = run_node(_LEAVES + _js("01c-leaves.js") + "console.log(JSON.stringify(LEAF_SKIN));")

    def test_every_surface_the_catalogue_records_has_one(self):
        named = re.search(r"const LEAF_SURFACES = \[([^\]]*)\]", _js("01b-surface.js"))
        self.assertTrue(named, "01b-surface.js no longer lists the surfaces")
        self.assertEqual(set(re.findall(r"'(\w+)'", named.group(1))), set(self.skin))

    def test_they_shine_in_the_order_they_do_in_life(self):
        sky = {k: v["sky"] for k, v in self.skin.items()}
        rough = {k: v["rough"] for k, v in self.skin.items()}
        self.assertEqual(max(sky, key=sky.get), "glossy")
        self.assertEqual(min(sky, key=sky.get), "pubescent", "down scatters what a bare leaf mirrors")
        self.assertEqual(min(rough, key=rough.get), "glossy")
        self.assertEqual(max(rough, key=rough.get), "pubescent")
        self.assertEqual(max(self.skin, key=lambda k: self.skin[k]["down"]), "pubescent")

    def test_what_comes_through_a_leaf_is_greener_than_it(self):
        r, g, b = run_node(_LEAVES + _js("01c-leaves.js") + "console.log(JSON.stringify(LEAF_THROUGH));")
        self.assertGreater(g, r)
        self.assertGreater(r, b)

    def test_each_skin_is_handed_to_the_one_program(self):
        """three.js shares a compiled program by its key: written into the text,
        a skin's numbers made a program of every leaf, and left out of the key
        whichever was drawn first would have lent every other its shine. So they
        are handed over (V4.86), and the key says only that there is a skin."""
        code = _js("01b-surface.js")
        body = code[code.index("function plantMaterial("):]
        body = body[:body.index("\n}\n")]
        self.assertIn("applyLeafLight(shader, trans, skin, opts.bare)", body)
        self.assertRegex(body, r"customProgramCacheKey[\s\S]*\(skin \? '\|k' : ''\)")
        got = run_node(_LEAVES + _js("01c-leaves.js") + """
const hooks = ['color_vertex', 'color_fragment', 'normal_fragment_maps', 'lights_physical_pars_fragment', 'lights_fragment_begin', 'aomap_fragment'].map((h) => '#include <' + h + '>').join('\\n');
const ask = (T, skin, bare) => { const s = { uniforms: {}, vertexShader: hooks, fragmentShader: hooks }; applyLeafLight(s, T, skin, bare); return s; };
const all = Object.keys(LEAF_SKIN).map((k, i) => ask(0.4 + 0.05 * i, LEAF_SKIN[k], 1 + 0.1 * i)), plain = [ask(0.8), ask(0.5)];
console.log(JSON.stringify({ texts: new Set(all.map((s) => s.vertexShader + s.fragmentShader)).size, plain: new Set(plain.map((s) => s.fragmentShader)).size,
  through: plain.map((s) => s.uniforms.uLeafThrough.value), skins: all.map((s) => s.uniforms.uLeafSkin.value.concat(s.uniforms.uLeafFace.value)) }));""")
        self.assertEqual((got["texts"], got["plain"]), (1, 1), "a leaf's numbers are written into its program")
        self.assertEqual(got["through"], [[0.8] * 3, [0.5] * 3], "with no skin, a petal's or a blade of grass's light has no colour of its own")
        for (name, row), said in zip(self.skin.items(), got["skins"]):
            with self.subTest(name):
                self.assertEqual(said[:4] + said[5:], [*row["sun"], row["sky"], row["down"], row["pale"]])

    def test_a_petal_and_a_blade_of_grass_have_none(self):
        self.assertIn("applyLeafLight(shader, PETAL_TRANSLUCENCY)", "".join(
            _js(n) for n in sorted(os.listdir(os.path.join(ROOT, "html", "scene3d"))) if n.startswith("15")))
        self.assertNotIn("skin", _js("03-herbs.js"))


@skip_without_node
class HowDeepInItsPlant(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.got = run_node(_DEPTH + _js("15ib-handdepth.js") + """
const one = { pos: [], idx: [], k: 1 }, bush = { pos: [], idx: [], k: 1 };
leaf(one, 0, 0.5, 0, 0.05);
// A bush a metre each way, of 2,500 leaves strewn through it.
let n = 7; const any = () => (n = (n * 16807) % 2147483647) / 2147483647;
for (let i = 0; i < 2500; i++) leaf(bush, any() - 0.5, any(), any() - 0.5, 0.04);
const D = handDepth([bush])[0], P = bush.pos, T = handDepth([{ pos: P, idx: bush.idx, k: 0.3 }])[0];
// The mean over the leaves in a part of it: from the middle out to `r`, or from there to its side, and between two heights.
const mean = (E, r0, r1, y0, y1) => { let s = 0, c = 0; for (let v = 0, i = 0; i < P.length; v++, i += 3) { const r = Math.max(Math.abs(P[i]), Math.abs(P[i + 2]));
  if (r >= r0 && r < r1 && P[i + 1] >= y0 && P[i + 1] < y1) { s += E[v]; c++; } } return s / c; };
console.log(JSON.stringify({
  alone: Math.max(...handDepth([one])[0]), top: mean(D, 0, 0.25, 0.9, 1.01), middle: mean(D, 0, 0.25, 0.4, 0.6), foot: mean(D, 0, 0.25, -0.01, 0.1), side: mean(D, 0.42, 0.6, 0.4, 0.6),
  least: Math.min(...D), most: Math.max(...D), thin: mean(T, 0, 0.25, -0.01, 0.1), none: handDepth([{ pos: [], idx: [], k: 1 }])[0].length,
  same: handDepth([bush])[0].every((v, i) => v === D[i]), cap: 1 - HAND_DEPTH.least }));""")

    def test_a_leaf_alone_has_nearly_all_the_sky(self):
        self.assertLess(self.got["alone"], 0.2)

    def test_it_is_darker_the_deeper_in(self):
        g = self.got
        self.assertLess(g["top"], 0.6 * g["middle"])
        self.assertLess(g["middle"], g["foot"])
        self.assertLess(g["side"], 0.9 * g["middle"], "light comes in at the side")
        self.assertGreater(g["foot"], 0.5)

    def test_never_none_and_never_more_than_all(self):
        self.assertGreaterEqual(self.got["least"], 0)
        self.assertLessEqual(self.got["most"], self.got["cap"] + 1e-6)

    def test_what_stops_less_shades_less(self):
        self.assertLess(self.got["thin"], self.got["foot"])

    def test_nothing_to_count_is_nothing_said(self):
        self.assertEqual(self.got["none"], 0)
        self.assertTrue(self.got["same"])


@skip_without_node
class AndAmongItsNeighbours(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.got = run_node(_DEPTH + _js("15ib-handdepth.js") + """
const herb = (x, y, h) => ({ x, y, height_m: h || 0.5, canopy_m: 0.4, plant_type: 'herb' });
const me = herb(0, 0), bed = [me];
for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) if (i || j) bed.push(herb(i * 0.4, j * 0.4));
const tree = { x: 1, y: 0, height_m: 9, canopy_m: 6, plant_type: 'tree', foliage_type: 'deciduous' };
const shrub = { x: 1.1, y: 0, height_m: 1.6, canopy_m: 1.6, plant_type: 'shrub', foliage_type: 'deciduous' };
const ask = (all, m) => handCrowds(all, m || 7)(me, 0, 0, 0.5);
console.log(JSON.stringify({ alone: ask([me]), bed: ask(bed), tree: ask([me, tree]), bare: ask([me, tree], 1), shrub: ask([me, shrub]),
  far: ask([me, herb(5, 0)]), low: ask([me, herb(0.4, 0, 0.05)]), high: ask([me, herb(0.4, 0, 0.5)]),
  thick: ask(bed.concat(Array.from({ length: 40 }, () => tree))), most: HAND_CROWD.most }));""")

    def test_alone_it_has_all_of_it(self):
        self.assertEqual(self.got["alone"], [0, 0])
        self.assertEqual(self.got["far"], [0, 0])

    def test_in_a_bed_of_its_own_kind_its_foot_is_dark_and_its_top_is_not(self):
        foot, top = self.got["bed"]
        self.assertGreater(foot, 0.2)
        self.assertLess(top, 0.02)

    def test_under_a_tree_all_of_it_is(self):
        foot, top = self.got["tree"]
        self.assertGreater(top, 0.15)
        self.assertGreater(foot, 0.15)
        self.assertLess(max(foot, top), 0.45, "light comes in under a crown, and off the ground beside it")

    def test_a_tree_with_its_leaves_down_keeps_off_less(self):
        self.assertLess(self.got["bare"][1], 0.5 * self.got["tree"][1])

    def test_beside_a_shrub_its_foot_more_than_its_top(self):
        foot, top = self.got["shrub"]
        self.assertGreater(foot, top)
        self.assertGreater(top, 0.05)

    def test_a_low_neighbour_takes_less_than_a_tall_one(self):
        self.assertLess(self.got["low"][0], self.got["high"][0])

    def test_never_the_whole_sky(self):
        self.assertLessEqual(max(self.got["thick"]), self.got["most"])

    def test_who_stands_near_is_found_without_asking_everybody(self):
        """A park's two thousand herbs each asked all of its trees (V4.86: each
        is found from the square it stands in). Asked of a planting one
        neighbour at a time, which cannot miss one, it is the same shade."""
        got = run_node(_DEPTH + _js("15ib-handdepth.js") + """
let seed = 7; const chance = () => { seed = (Math.imul(seed, 1664525) + 1013904223) | 0; return (seed >>> 0) / 4294967296; };
const all = Array.from({ length: 700 }, (_, i) => { const big = i % 9 === 0, h = big ? 1 + 14 * chance() : 0.1 + 1.6 * chance();
  return { x: 90 * chance() - 45, y: 90 * chance() - 45, height_m: h, canopy_m: h * (0.2 + chance()), plant_type: big ? (h > 4 ? 'tree' : 'shrub') : 'herb', foliage_type: i % 2 ? 'deciduous' : 'evergreen' }; });
let far = 0, some = 0;
for (const month of [1, 7]) {
  const ask = handCrowds(all, month), one = all.map((q) => handCrowds([q], month));
  for (let i = 0; i < all.length; i += 7) {
    const p = all[i], got = ask(p, p.x, p.y, p.height_m), left = [1, 1];
    for (const f of one) { const k = f(p, p.x, p.y, p.height_m); left[0] *= 1 - k[0]; left[1] *= 1 - k[1]; }
    for (const e of [0, 1]) far = Math.max(far, Math.abs(got[e] - Math.min(HAND_CROWD.most, 1 - left[e])));
    if (got[1] > 0.02) some++;
  }
}
console.log(JSON.stringify({ far, some }));""")
        self.assertLess(got["far"], 1e-12)
        self.assertGreater(got["some"], 40, "and there is shade in it to be wrong about")


class WhatIsLitByIt(unittest.TestCase):

    def test_a_plants_far_picture_is_taken_without_its_neighbours(self):
        """The picture is one for every plant of its kind in every yard, and
        the card it is on is dimmed by where it stands: a picture that had the
        dimming in it would have it twice, and one plant's in all of them. The
        meshes that are photographed carry no `aCrowd`, which reads as none."""
        cards = _js("15ia-handcards.js")
        take = cards[cards.index("function _hdCardPicture("):]
        self.assertNotIn("aCrowd", take[:take.index("\n}\n")])
        self.assertIn("vHdSky", cards)

    @skip_without_node
    def test_a_model_says_its_leaves_surface_only_where_the_catalogue_does_not(self):
        """Its photographs show a leaf hairy that the catalogue leaves blank,
        and a blank read as the average leaf shone. What is recorded wins: the
        catalogue is what a person can read and correct."""
        code = _js("15j-byhand.js")
        self.assertIn("const surf = p.leaf_surface ? leafSurfaceFor(p) : model.skin || 'matte';", code)
        said = {}
        for name in sorted(set(_models().values())):
            for key, skin in re.findall(r"'([a-z]+ [a-z-]+)'[^\n]*[{,]\n(?: *key: [^\n]*?)? *skin: '(\w+)'", _js(name)):
                said[key] = skin
            for key, skin in re.findall(r"key: '([a-z]+ [a-z-]+)'[^\n]*? skin: '(\w+)'", _js(name)):
                said[key] = skin
        self.assertGreater(len(said), 15)
        known = re.findall(r"'(\w+)'", re.search(r"const LEAF_SURFACES = \[([^\]]*)\]", _js("01b-surface.js")).group(1))
        with open(os.path.join(ROOT, "data", "plants_master.json"), encoding="utf-8") as f:
            recorded = {r["scientific_name"].lower(): r.get("leaf_surface") for r in json.load(f)}
        for key, skin in said.items():
            with self.subTest(key):
                self.assertIn(key, _models())
                self.assertIn(skin, known)
                self.assertIn(recorded[key], (None, "", skin), "the catalogue has another: it wins, so the model's is dead")
        # And every chunk that says one hands it on.
        for name in {_models()[k] for k in said}:
            with self.subTest(name):
                self.assertRegex(_js(name), r"skin: (KINDS\[key\]\.skin|'\w+', stage: stage)")

    def test_a_part_on_a_tree_is_lit_by_the_tree(self):
        self.assertIn("if (!host && typeof handCrowdLit === 'function') handCrowdLit(shader, kind === 'leaf');",
                      _js("15j-byhand.js"))


@slow("draws a bed three times in the real viewer")
class InTheRealViewer(unittest.TestCase):

    TALL = 0.8

    @classmethod
    def setUpClass(cls):
        import model_references as mr
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium (set CHROME= to run this)")
        ry.use_throwaway_database()
        with open(os.path.join(ROOT, "data", "plants_master.json"), encoding="utf-8") as f:
            row = next(r for r in json.load(f) if r["scientific_name"] == "Monarda fistulosa")
        scene = mr.scene_for(row, 1, 7)
        one = mr._subject(scene, row)
        cls.TALL = float(one["height_m"])
        bed = [dict(copy.deepcopy(one), x=0.42 * i, y=0.42 * j, plant_id=9000 + 5 * i + j)
               for i in range(-2, 3) for j in range(-2, 3)]
        srv = ry.Server({"/__yard/job.json": {
            "scene": {**scene, "plants": bed}, "tall": cls.TALL,
            "look": {"near": [[0.1, 0.55, 2.1], [0, 0.4, 0.8]], "far": [[0.1, 1.3, 7.2], [0, 0.4, 0.8]]}}})
        try:
            dom = ry.run_probe(srv.url("leaf_probe.html?job=/__yard/job.json"), budget_ms=240000)
        finally:
            srv.stop()
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        if match is None:
            raise AssertionError("the probe did not finish: " + dom[-400:])
        cls.got = json.loads(match.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        errors = re.search(r'<pre id="probe-errors">(.*?)</pre>', dom, re.S)
        cls.errors = errors.group(1) if errors else ""

    def test_nothing_failed(self):
        self.assertEqual(self.got["error"], "")
        self.assertEqual(self.errors.strip(), "")

    def test_every_mesh_of_a_plant_carries_its_neighbours_shade(self):
        self.assertTrue(self.got["meshes"])
        self.assertEqual([k for k, has in self.got["meshes"].items() if not has], [])

    def test_a_bed_is_darker_at_its_foot_and_no_darker_at_its_top(self):
        for view in ("near", "far"):
            with self.subTest(view):
                now, apart = self.got["look"][view]["now"], self.got["look"][view]["apart"]
                self.assertLess(now["foot"], 0.97 * apart["foot"], self.got["look"])
                self.assertAlmostEqual(now["top"], apart["top"], delta=0.03, msg=self.got["look"])

    def test_a_plant_is_darker_inside_than_a_flat_one(self):
        for view in ("near", "far"):
            with self.subTest(view):
                self.assertLess(self.got["look"][view]["apart"]["foot"], 0.97, self.got["look"])

    def test_a_flower_keeps_its_light(self):
        """A petal passes on what it does not take: shaded as a leaf is, a bed's flowers were a quarter duller."""
        for view in ("near", "far"):
            with self.subTest(view):
                now = self.got["look"][view]["now"]
                self.assertGreater(now["petal"], 0.88, self.got["look"])
                self.assertGreater(now["petal"], now["leaf"] + 0.05, self.got["look"])


if __name__ == "__main__":
    unittest.main()
