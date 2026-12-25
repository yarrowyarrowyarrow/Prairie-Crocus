"""
tests/test_hand_models.py — a plant made by hand (V4.48, F369).

The species the owner starred on the reference page are drawn whole by a
model of their own (``html/scene3d/15j-byhand.js`` and one chunk a species),
not by the layers that draw every other plant. What holds that together:

* a model is keyed by a scientific name the catalogue has, and its chunk is
  loaded after the pen it draws with;
* its stage for a month comes from the plant's recorded flowering, and every
  stage it can name is one its builder knows;
* it builds, whole and light, in every stage: numbers only, the light one a
  fraction of the whole one, both inside the plant's own height and width;
* the plant goes to its model before any other layer and to no flower layer
  after; a still chooses the whole plants first; the loop steps them.

With ``--all`` the five are drawn by the real viewer, near and far.
"""

import contextlib
import io
import json
import math
import os
import pathlib
import re
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from tests._support import pixels_changed, run_node, skip_without_node, slow  # noqa: E402

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"
_THREE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.module.js"
_CORE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.core.js"

#: What Node needs in place of the page: a colour, and the two objects the
#: layer keeps for its step (never used by a builder).
_STUBS = """
const THREE = {
  Color: class { constructor(a, b, c) {
    if (typeof a === 'string') { const n = parseInt(a.slice(1), 16);
      this.r = (n >> 16 & 255) / 255; this.g = (n >> 8 & 255) / 255; this.b = (n & 255) / 255; }
    else { this.r = a; this.g = b; this.b = c; } } },
  Matrix4: class {}, Vector3: class {},
};
function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0;
  let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
  return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
let DIED = false;
function diedBack() { return DIED; }
"""


def _js(name):
    return (_S3D / name).read_text(encoding="utf-8")


def _cards_code():
    """The far pictures, with what their light is read from (V4.84): the leaf's
    own numbers, and how a plant's neighbours shade it."""
    return "".join(_js(name) for name in ("01c-leaves.js", "15ib-handdepth.js", "15id-handgeo.js", "15ia-handcards.js"))


def _chunks():
    return re.findall(r"'scene3d/([\w.-]+)'", _js("chunks.js"))


def _model_chunks():
    """The species' chunks: what chunks.js lists after the kit and before the
    next thing. A new one goes there, whatever it is called."""
    names = _chunks()
    return names[names.index("15j-byhand.js") + 1:names.index("16-editing.js")]


def _models():
    """{scientific name: chunk} for every model a chunk registers."""
    out = {}
    for name in _model_chunks():
        code = _js(name)
        for key in re.findall(r"HAND_MODELS\['([a-z -]+)'\] = ", code):
            out[key] = name
        # A chunk that makes several kinds from one model names them in a table.
        if "HAND_MODELS[key] = " in code:
            table = code[code.index("const KINDS = {"):code.index("let T = KINDS[")]
            for key in re.findall(r"^    '([a-z]+ [a-z-]+)': \{", table, re.M):
                out[key] = name
            for key in re.findall(r"^  KINDS\['([a-z]+ [a-z-]+)'\] = \{", table, re.M):
                out[key] = name
    return out


def _all_code():
    # Every species' chunk, not only those _models() could read a name out of:
    # test_the_viewer_registers_what_the_chunks_name holds the two equal.
    return _STUBS + _js("15id-handgeo.js") + _js("15j-byhand.js") + "".join(_js(c) for c in _model_chunks())


class TheModelsAndTheCatalogue(unittest.TestCase):

    @skip_without_node
    def test_the_viewer_registers_what_the_chunks_name(self):
        """The models found by reading the chunks are the ones the viewer has
        once they are loaded. The reading missed *uva-ursi* for its hyphen
        (V4.52), and a model it misses is in no test below. Nothing here counts
        the models or names them: a batch adds none of its own to this file
        (V4.53)."""
        got = run_node(_all_code() + "console.log(JSON.stringify(Object.keys(HAND_MODELS).sort()));")
        self.assertEqual(got, sorted(_models()))

    def test_no_chunk_among_them_makes_nothing(self):
        named = set(_models().values())
        for chunk in _model_chunks():
            with self.subTest(chunk):
                self.assertIn(chunk, named, "between the kit and 16-editing.js every chunk is a plant's")

    @skip_without_node
    def test_by_rule_draws_a_made_species_by_the_general_layers(self):
        key = sorted(_models())[0]
        got = run_node(_all_code() + "console.log(JSON.stringify([!!handModelFor({species: %s}), "
                       "handModelFor({species: %s, by_rule: true})]));" % (json.dumps(key), json.dumps(key)))
        self.assertEqual(got, [True, None])

    @skip_without_node
    def test_a_plant_of_the_water_lies_on_it_and_not_on_its_ice(self):
        # V4.75: a pond is an opaque sheet above the ground (src/pond_habit.py),
        # so a duckweed stood on the ground is under it; and 23-pond.js draws
        # none of the water's plants once it is frozen. A reed stands as it did.
        got = run_node(_all_code() + """
globalThis.terrainHeightAt = () => 2;
const weed = { drawn: { body: 'floating', water_m: 0.1 } }, reed = { drawn: { body: 'reed', water_m: 0 } };
const out = [weed, reed, {}].map((p) => [handFoot(p, 0, 0, null), !!handSunk(p, 1)]);
DIED = true;
console.log(JSON.stringify(out.concat([weed, reed, {}].map((p) => !!handSunk(p, 1)))));""")
        self.assertEqual(got, [[2.1, False], [2, False], [2, False], True, False, False])
        buckets, layer = _js("15j-byhand.js").split("function handBuckets(")[1].split("function buildHandLayer(")
        self.assertIn("if (handSunk(p, month)) continue;", buckets)
        self.assertIn("const gy = handFoot(p, x, wy, terrain)", layer)

    @skip_without_node
    def test_what_floats_says_so(self):
        """V4.75: on a pond it is its light mat at a distance and never a
        picture on a card, half of which would stand under the water. Until
        V4.76 it was also pulled over a drawn pond's sheet, which hid whatever
        lay low on it (tests/test_drawn_ground.py)."""
        afloat = run_node(_all_code() + "console.log(JSON.stringify(Object.keys(HAND_MODELS)"
                                        ".filter((k) => HAND_MODELS[k].afloat).sort()));")
        rows = {" ".join(r["scientific_name"].split()[:2]).lower(): r for r in json.loads(
            (pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))}
        self.assertEqual(afloat, sorted(key for key in _models() if rows[key].get("growth_form") in ("floating", "submerged")))
        self.assertIn("&& !b.model.afloat ? handCardsFor(", _js("15j-byhand.js"))

    def test_the_general_layers_tests_ask_for_them(self):
        """Their subjects are drawn by rule whatever is made by hand (V4.53).
        Four releases each moved those subjects to another species first, and
        V4.55's grasses emptied the tufts' test, which nobody had marked."""
        for name in ("test_flower_backs.py", "test_flower_clusters.py", "test_accuracy_render.py",
                     "test_tuft_render.py", "test_crown_render.py"):
            with self.subTest(name):
                self.assertIn("by_rule", (pathlib.Path(ROOT) / "tests" / name).read_text(encoding="utf-8"))

    def test_the_brambles_folds_lie_on_the_drawn_veins(self):
        """V4.58: the dewberry's and the dwarf raspberry's leaflets are folded
        along their veins (the owner: "striation is necessary for the full
        effect"), every fourth row of the sheet (the raspberry's, V4.70, every
        second), and each row is given the leaf shader's own coordinate so
        that the veins it draws fall on the folds: a vein is drawn wherever
        that coordinate times LEAF_VEINS is a whole number and a half. Node has
        no 01c-leaves.js, and the kit keeps the number for it: the two are one."""
        veins = float(re.search(r"const LEAF_VEINS = ([\d.]+);", _js("01c-leaves.js")).group(1))
        kept = re.search(r"typeof LEAF_VEINS !== 'undefined' \? LEAF_VEINS : ([\d.]+)\)", _js("15j-byhand.js"))
        self.assertTrue(kept, "the folded leaflet no longer gives its rows the shader's coordinate")
        self.assertEqual(float(kept.group(1)), veins)
        for fine in (2, 4):
            got = run_node(_STUBS + _js("15j-byhand.js") + """
const B = handPen(2), L = { veins: 6, wide: 0.6, peak: 0.4, foot: 0.3, tip: 1, bite: 0.1, slant: 0.4, pleat: 0.1,
                            hang: [0, 0], asym: 0, edge: [1, 1, 1] };
handPleat(B, [0, 0, 0], [1, 0, 0], [0, 1, 0], L, { len: 0.1, side: 0, shade: 1, rnd: () => 0.5, fine: %d });
const at = [], P = B.leaf.pos;       // of each row across it: how steeply the half blade stands, where it is drawn to be
for (let i = 0; i * 9 < P.length; i++)
  at.push([(P[i * 9 + 1] - P[i * 9 + 4]) / Math.abs(P[i * 9 + 2]), B.leaf.uv[i * 6 + 3]]);
console.log(JSON.stringify(at.slice(1, -1)));""" % fine)
            low = min(slope for slope, _ in got)
            valleys = [uv * veins for slope, uv in got if slope < low + 1e-6]
            self.assertEqual(len(valleys), 6, "a valley to a vein")
            for v in valleys:
                with self.subTest(fine=fine, at=v):
                    self.assertAlmostEqual(v % 1, 0.5, places=6)

    def test_every_model_is_a_plant_the_catalogue_has(self):
        rows = json.loads((pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))
        names = {" ".join(r["scientific_name"].replace("'", " ").split()[:2]).lower() for r in rows}
        for key in _models():
            with self.subTest(key):
                self.assertIn(key, names, "a renamed species would leave its model drawing nothing")

    def test_a_model_loads_after_its_pen_and_before_the_camera(self):
        order = _chunks()
        pen = order.index("15j-byhand.js")
        self.assertGreater(pen, order.index("15h-clusters.js"), "it asks nearChoice")
        for key, chunk in _models().items():
            with self.subTest(key):
                self.assertGreater(order.index(chunk), pen)
                self.assertLess(order.index(chunk), order.index("29-camera.js"))

    def test_no_hook_and_no_control(self):
        for name in ["15j-byhand.js"] + sorted(set(_models().values())):
            self.assertNotIn("window.perma", _js(name), name)

    def test_the_shader_hooks_are_in_the_vendored_three_js(self):
        three = _THREE.read_text(encoding="utf-8") + _CORE.read_text(encoding="utf-8")
        for hook in set(re.findall(r"'(#include <\w+>)'", _js("15j-byhand.js"))):
            with self.subTest(hook):
                self.assertIn(hook, three)
        for word in ("USE_COLOR_ALPHA", "USE_INSTANCING_COLOR", "RE_Direct_Physical",
                     "getHemisphereLightIrradiance"):
            self.assertIn(word, three)


class WhereItIsWired(unittest.TestCase):

    def test_the_plant_goes_to_its_model_first_and_to_no_flower_layer(self):
        code = _js("04-quality.js")
        kinds = code[code.index("function plantsByKind("):code.index("function treeBuckets(")]
        self.assertLess(kinds.index("handModelFor(p)"), kinds.index("p.growth_form === 'jointed'"),
                        "before any other body is chosen")
        build = code[code.index("function buildPlants("):]
        self.assertIn("const { byKind, byHand } = plantsByKind(plants);", build)
        hand = build.index("handLayerSteps(byHand")
        self.assertLess(hand, build.index("buildFlowers(plants"))
        self.assertIn("const drawn = new Set(byHand);\n    plants = plants.filter(p => !drawn.has(p));",
                      build[hand:build.index("buildFlowers(plants")],
                      "looked up, and not looked for: two thousand in a list of two thousand (V4.86)")

    def test_a_still_chooses_the_whole_plants_first(self):
        flowers = _js("05-flowers.js")
        snap = flowers[flowers.index("window.permaSnapshot = function"):]
        self.assertIn("handNearNow();", snap[:1700])

    def test_the_loop_steps_them_behind_a_guard(self):
        self.assertIn("if (typeof stepHandModels === 'function') stepHandModels(t);", _js("08-modes.js"))

    def test_a_rebuild_keeps_the_models_and_their_materials(self):
        flowers = _js("05-flowers.js")
        dispose = flowers[flowers.index("function disposeDesignGroup("):flowers.index("let lastSceneObj")]
        self.assertIn("window.handShared()", dispose)

    @skip_without_node
    def test_a_shrub_made_whole_is_what_a_vine_climbs(self):
        """V4.70: a vine climbs the shrub beside it (22-vines.js), told where
        that stands by the layers that build it. A shrub made whole is built
        here instead, after the vines are: so it is told before."""
        body = _js("04-quality.js")
        self.assertLess(body.index("noteHandHosts(byHand"), body.index("vinesSteps(byKind.vine"))
        got = run_node(_all_code() + """
const told = [];
function noteVineHost(p, bodies, x, y, z, across, tall, turn) { told.push([p.key, bodies, x, y, z, across, tall]); }
function terrainHeightAt() { return 3; }
function indHash() { return 5; }
handModelFor = (p) => HAND_MODELS[p.key];
handGeometry = (m, stage, v, lod, mh, mw) => ({ leaf: 'leaf ' + lod, pig: 'pig ' + lod });
const at = { x: 2, y: 7, bloom_start: 6, bloom_end: 7, opacity: 1, height_m: 1.2, canopy_m: 0.9 };
noteHandHosts([Object.assign({ key: 'rubus idaeus' }, at), Object.assign({ key: 'monarda fistulosa' }, at)], 6, null);
console.log(JSON.stringify(told));""")
        self.assertEqual(len(got), 1, "a herb is nothing to climb")
        self.assertEqual(got[0][:5], ["rubus idaeus", ["leaf 1", "pig 1"], 2, 3, -7])
        self.assertAlmostEqual(got[0][6], 1.2)

    @skip_without_node
    def test_a_leaf_may_be_felted_beneath(self):
        """V4.70: a raspberry's leaf is white under. The felt goes over the
        leaf's own colour, which goes on turning under it, on the under face
        alone, and only on a model that asks. All of them are one program, handed
        how much and what colour (V4.86): written in, each was a program of its
        own, and a bed of flowers asked for sixty."""
        got = run_node(_all_code() + """
const MAT_PRESETS = { herbLeaf: {} }, LEAF_TRANSLUCENCY = {}, LEAF_SKIN = { matte: {} }, LEAF_BARE = 1;
function plantMaterial(o) { return { onBeforeCompile: null, customProgramCacheKey: null, wind: o.wind }; }
_hdLight = _hdBack = handFuzzTexture = () => {};
const ask = (how) => {
  const mat = handMaterial('leaf', 'matte', false, how), sh = { vertexShader: '#include <begin_vertex>', fragmentShader: '#include <color_fragment>', uniforms: {} };
  mat.onBeforeCompile(sh);
  return { felt: sh.uniforms.uHandUnder.value, text: sh.fragmentShader, key: mat.customProgramCacheKey(), wind: mat.wind };
};
console.log(JSON.stringify([ask(null), ask({ under: ['#ffffff', 0.5] }), ask(HAND_MODELS['rubus idaeus']), ask(HAND_MODELS['monarda fistulosa'])]));""")
        plain, white, berry, herb = got
        self.assertEqual(plain["felt"][3], 0, "none of it where nobody asked")
        self.assertEqual(white["felt"], [1, 1, 1, 0.5])
        self.assertGreater(berry["felt"][3], 0)
        self.assertLess(berry["wind"], plain["wind"], "a cane is stiffer than a herb's stem")
        self.assertEqual(herb["felt"], plain["felt"], "a model that asks for nothing shares the one material")
        self.assertIn("if ( ! gl_FrontFacing ) diffuseColor.rgb = mix( diffuseColor.rgb, uHandUnder.rgb, uHandUnder.a );", plain["text"])
        self.assertEqual(len({(q["key"], q["text"]) for q in got}), 1, "one name and one text for them all")

    @skip_without_node
    def test_a_leaf_felted_on_both_faces_shows_no_vein(self):
        """V4.80: the small-leaved everlasting's leaf and the showy pussytoes'
        have wool over their upper face too. 01c-leaves.js draws the veins where
        a corner's `u` is on the blade, so every corner of theirs is off it."""
        blade = {float(n) for n in re.findall(r"abs\( vLeafUv\.x \) < ([\d.]+)", _js("01c-leaves.js"))}
        self.assertTrue(blade, "the veins are drawn by some other rule now")
        got = run_node(_all_code() + """
const out = {};
for (const key of ['antennaria parvifolia', 'antennaria pulcherrima']) for (const lod of [1, 2]) {
  const B = handPen(lod);
  HAND_MODELS[key].build(B, { stage: 'leaf', v: 0, H: 0.3, W: 0.4, rnd: mulberry32(7) });
  out[key + lod] = [B.leaf.uv.length / 2, Math.min(...B.leaf.uv.filter((_, i) => i % 2 === 0).map(Math.abs))];
}
console.log(JSON.stringify(out));""")
        for key, (corners, least) in got.items():
            with self.subTest(key):
                self.assertGreater(corners, 50)
                self.assertGreater(least, max(blade))

    def test_stylised_has_none(self):
        code = _js("15j-byhand.js")
        fn = code[code.index("function handModelFor("):code.index("// Where a month falls")]
        self.assertIn("STYLISED", fn)


@skip_without_node
class TheStages(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        rows = {" ".join(r["scientific_name"].split()[:2]).lower(): r for r in json.loads(
            (pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))}
        from src.scene_contract import _bloom_months
        cls.windows = {k: _bloom_months(rows[k].get("bloom_period")) for k in _models()}
        cls.got = run_node(_all_code() + """
const W = %s, out = {};
for (const key in W) {
  const m = HAND_MODELS[key], p = { bloom_start: W[key][0], bloom_end: W[key][1], opacity: 1 };
  const row = { months: [], winter: null, faint: null, flowerless: !!m.flowerless };
  for (let month = 1; month <= 12; month++) row.months.push(m.stage(p, month));
  DIED = true; row.winter = m.stage(p, 1); DIED = false;
  row.faint = m.stage(Object.assign({}, p, { opacity: 0.1 }), W[key][0]);
  out[key] = row;
}
console.log(JSON.stringify(out));
""" % json.dumps(cls.windows))

    def test_in_flower_in_its_recorded_months(self):
        for key, (start, end) in self.windows.items():
            months = self.got[key]["months"]
            with self.subTest(key):
                if self.got[key]["flowerless"]:
                    # A plant whose flowering nobody records, and whose model
                    # says so, is never in one (V4.75: a duckweed's flower is a
                    # fraction of a millimetre, and years apart).
                    self.assertFalse(start, "its flowering is recorded: draw it")
                    self.assertFalse({"bud", "flower", "full", "late", "seed"} & set(months))
                    continue
                self.assertTrue(start, "a model's stages follow a recorded flowering")
                self.assertIn(months[start - 1], ("bud", "flower"), "its first month in flower")
                self.assertIn(months[end - 1], ("flower", "full", "late"))
                before = months[(start - 3) % 12]
                self.assertNotIn(before, ("flower", "full", "late", "seed"), "two months before")

    def test_winter_is_last_years_plant(self):
        for key, row in self.got.items():
            with self.subTest(key):
                self.assertIn(row["winter"], ("dry", "rest"))

    def test_a_plant_nearly_gone_is_not_in_flower(self):
        for key, row in self.got.items():
            with self.subTest(key):
                self.assertEqual(row["faint"], "leaf")

    def test_a_vine_with_nothing_to_climb_lies_down(self):
        """V4.78: src/vine_habit.py tells a vine to climb the tree or shrub
        beside it or to lie on the ground, and how high that is. A soft vine
        made by hand builds itself, so its model must keep both: every month,
        whole and light, it is low where the scene says it sprawls, and near
        its own height where it has a shrub to lean in."""
        from src.vine_habit import SPRAWL_HEIGHT_M, is_vine
        rows = {" ".join(r["scientific_name"].split()[:2]).lower(): r for r in json.loads(
            (pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))}
        vines = sorted(k for k in _models() if is_vine(rows[k]))
        self.assertTrue(vines, "none of them is made: this test holds nothing")
        got = run_node(_all_code() + """
const W = %s, out = {};
for (const key in W) {
  const m = HAND_MODELS[key], row = out[key] = { sprawling: [], climbing: [], plain: [] };
  for (const habit in row) {
    const p = { bloom_start: W[key][0], bloom_end: W[key][1], opacity: 1 };
    if (habit !== 'plain') p.drawn = { habit };
    for (const stage of new Set([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map((month) => m.stage(p, month)))) for (const lod of [1, 2]) {
      const B = handPen(lod); let top = 0;
      m.build(B, { stage, v: 0, H: 1, W: 0.75, rnd: mulberry32(7) });
      for (const part of ['leaf', 'pig', 'fuzz']) for (let i = 1; i < B[part].pos.length; i += 3) top = Math.max(top, B[part].pos[i]);
      row[habit].push([stage, lod, top]);
    }
  }
}
console.log(JSON.stringify(out));
""" % json.dumps({k: self.windows[k] for k in vines}))
        for key, row in got.items():
            self.assertEqual(row["plain"], row["climbing"], key)
            for stage, lod, top in row["sprawling"]:
                with self.subTest(f"{key} lying, {stage}, {lod}"):
                    # Its flowers stand a little out of it.
                    self.assertLess(top, SPRAWL_HEIGHT_M * 1.5)
            for stage, lod, top in row["climbing"]:
                with self.subTest(f"{key} standing, {stage}, {lod}"):
                    self.assertGreater(top, 0.7, "of the metre it was given")

    def test_phase(self):
        got = run_node(_all_code() + "console.log(JSON.stringify(["
                       "handPhase(3, 3, 5), handPhase(5, 3, 5), handPhase(6, 3, 5), handPhase(2, 3, 5),"
                       "handPhase(1, 11, 2), handPhase(7, 0, 0)]));")
        self.assertEqual(got, [0, 1, 2, -1, 2 / 3, -1])


def _level(way):
    """A direction seen from above, one long."""
    n = math.hypot(way[0], way[2]) or 1
    return way[0] / n, way[2] / n


def _joints(leaves):
    """Of `leaves` ([foot, direction] each): the pairs that stand across a stem from
    each other, [(where, which way its first leaf looks)], and how many are alone."""
    pairs, alone = [], 0
    for i, (at, way) in enumerate(leaves):
        across = [(math.dist(at, q), j) for j, (q, w) in enumerate(leaves) if i != j and math.dist(at, q) < 0.016
                  and sum(a * b for a, b in zip(_level(way), _level(w))) < -0.85]
        if not across:
            alone += 1
        elif min(across)[1] > i:
            pairs.append(([(a + b) / 2 for a, b in zip(at, leaves[min(across)[1]][0])], _level(way)))
    return pairs, alone


def _turns(pairs, near):
    """For each joint with another above it on its stem, less than `near` metres up:
    0 where that one's leaves are a quarter turn on, 1 where they stand above its own."""
    turn = []
    for at, way in pairs:
        up = [(math.dist(at, q), w) for q, w in pairs if 0.001 < q[1] - at[1] < near
              and math.hypot(q[0] - at[0], q[2] - at[2]) < 0.35 * (q[1] - at[1]) + 0.001]
        if up:
            turn.append(abs(sum(a * b for a, b in zip(way, min(up)[1]))))
    return turn


@skip_without_node
class TheGeometry(unittest.TestCase):
    """Every model, every stage, whole and light."""

    #: Node runs to share the models between, and how many at once. All of them
    #: in one took half a minute with 108 made and passed `run_node`'s minute on
    #: a busy machine (V4.75); in four, one did again with 158 (V4.83). In eight
    #: a share is an eighth of the work and twelve seconds of a busy machine's
    #: time. Raise RUNS, not `run_node`'s minute, as the list grows.
    RUNS, AT_ONCE = 8, 4

    @classmethod
    def setUpClass(cls):
        with ThreadPoolExecutor(cls.AT_ONCE) as pool:
            cls.got = {key: row for got in pool.map(cls._share, range(cls.RUNS)) for key, row in got.items()}

    @classmethod
    def _share(cls, k: int) -> dict:
        sys.path.insert(0, str(pathlib.Path(ROOT) / "tools" / "hand_models"))
        import check
        return run_node(_all_code() + check.MEASURES + f"const SHARE = [{k}, {cls.RUNS}], SIZE = {check.SUITE_SIZE};" + """
const out = {};
for (const key of Object.keys(HAND_MODELS).filter((_, i) => i % SHARE[1] === SHARE[0])) {
  const m = HAND_MODELS[key], [H, W] = SIZE;
  const src = String(m.stage), stages = new Set();
  for (const s of src.match(/'[a-z]+'/g) || []) stages.add(s.slice(1, -1));
  for (const stage of stages) {
    for (const lod of [1, 2]) {
      // Every variant a model has (V4.55: the grasses have two), the worst of them.
      let bad = 0, y0 = 1e9, y1 = -1e9, r = 0, most = 0, idle = 0, face = 1;
      for (let v = 0; v < (m.variants || 1); v++) {
        const B = handPen(lod);
        m.build(B, { stage: stage, v: v, H: H, W: W, rnd: mulberry32(7 + v * 7919) });
        let tris = 0;
        for (const part of ['leaf', 'pig', 'fuzz']) {
          const P = B[part];
          tris += P.idx.length / 3;
          if (P.idx.length % 3 || P.col.length / P.w !== P.pos.length / 3) bad++;
          if (P.uv && P.uv.length / 2 !== P.pos.length / 3) bad++;
          if (P.back && P.back.length !== P.pos.length) bad++;
          for (let i = 0; i < P.pos.length; i += 3) {
            if (!isFinite(P.pos[i]) || !isFinite(P.pos[i + 1]) || !isFinite(P.pos[i + 2])) bad++;
            y0 = Math.min(y0, P.pos[i + 1]); y1 = Math.max(y1, P.pos[i + 1]);
            r = Math.max(r, Math.hypot(P.pos[i], P.pos[i + 2]));
          }
          for (const c of P.col) if (!isFinite(c) || c < 0) bad++;
          for (const i of P.idx) if (i < 0 || i >= P.pos.length / 3) bad++;
          idle += handIdle(P);
        }
        most = Math.max(most, tris); face = Math.min(face, handFace(B.leaf));
      }
      out[key + '|' + stage + '|' + lod] = { bad: bad, tris: most, y0: y0 / H, y1: y1 / H, r: r / W, idle: idle, face: face };
    }
  }
}
console.log(JSON.stringify(out));
""")

    def test_a_small_flowers_face_is_one_piece(self):
        # V4.74: a head three millimetres across, of which a plant carries
        # thousands, is one fan: its rays, and the notches between them.
        got = run_node(_STUBS + _js("15j-byhand.js") + """
            const out = {};
            for (const [name, n, notch] of [['rays', 7, [0.3, 0]], ['dome', 5, null]]) {
              const part = { pos: [], col: [], uv: [], idx: [], back: [] };
              handStar(part, [0, 1, 0], [0, 1, 0], 0.4, n, [1, -0.2], notch, [1, 0, 0, 0], [0, 1, 0, 0], 0);
              const r = [];
              for (let i = 0; i < part.pos.length; i += 3) r.push(Math.hypot(part.pos[i], part.pos[i + 2]));
              out[name] = { tris: part.idx.length / 3, most: Math.max(...part.idx), rad: r };
            }
            console.log(JSON.stringify(out));""")
        self.assertEqual((got["rays"]["tris"], got["dome"]["tris"]), (14, 5))
        self.assertEqual((got["rays"]["most"], got["dome"]["most"]), (14, 5), "it closes on itself")
        self.assertEqual([round(r, 3) for r in got["rays"]["rad"][:5]], [0, 1, 0.3, 1, 0.3])
        self.assertEqual({round(r, 3) for r in got["dome"]["rad"][1:]}, {1})

    def test_every_stage_builds_both_ways(self):
        self.assertGreaterEqual(len(self.got), len(_models()) * 4 * 2)
        for key, g in self.got.items():
            with self.subTest(key):
                self.assertEqual(g["bad"], 0, "a number that is not one, or an index past the end")
                self.assertGreater(g["tris"], 20)

    def test_it_stands_inside_its_own_size(self):
        for key, g in self.got.items():
            with self.subTest(key):
                self.assertGreater(g["y0"], -0.12, "under the ground")
                self.assertLess(g["y1"], 1.5, "half again its recorded height")
                self.assertLess(g["r"], 0.8, "past its recorded width")

    def test_no_corner_is_left_over(self):
        """V4.79: a leaf's corners are numbered from where its part stood when
        it began. Counted from before the leaf's own stalk went into the same
        part, or with a speck put in half way, the numbers are off by a few:
        the leaf is torn, and its last corners belong to no triangle."""
        for key, g in self.got.items():
            with self.subTest(key):
                self.assertEqual(g["idle"], 0, "corners no triangle uses: is a sheet numbered from the wrong place?")

    def test_its_leaves_lie_face_up(self):
        """V4.79: the bog cranberry was first built inside out, a mat of white
        undersides. Of what the sky sees of a model's leaves more is face than
        back; of a rush's, which are round, it is half and half."""
        for key, g in self.got.items():
            with self.subTest(key):
                self.assertGreater(g["face"], 0.45)

    def test_the_light_one_is_light(self):
        for key, g in self.got.items():
            name, stage, lod = key.split("|")
            if lod != "1":
                continue
            whole = self.got[f"{name}|{stage}|2"]
            with self.subTest(key):
                self.assertLess(g["tris"], 5200, "it stands in every plant's place, in any design")
                self.assertLess(g["tris"], whole["tris"])
                self.assertLess(whole["tris"], 95000)

    def test_a_fleabanes_ground_leaves_are_straps(self):
        """V4.80. The owner, of the smooth fleabane: "The leaves are skinnier
        and longer." In the photographs they picked, a leaf at the ground is four
        to six times as long as wide; the Philadelphia's, whose leaves they ticked
        too, three to four. The showy aster's is there to say this measures it."""
        got = run_node(_all_code() + """
const out = {}, sheet = handSheet; let B, seen;
handSheet = (part, at, dir, up, o) => { if (part === B.leaf) seen.push(o.len / o.wid); return sheet(part, at, dir, up, o); };
for (const key of ['erigeron glabellus', 'erigeron philadelphicus', 'eurybia conspicua']) {
  B = handPen(2); seen = [];
  HAND_MODELS[key].build(B, { stage: 'leaf', v: 0, H: 0.45, W: 0.4, rnd: mulberry32(7) });
  out[key] = [seen.length, seen.sort((a, b) => a - b)[seen.length >> 1]];
}
console.log(JSON.stringify(out));""")
        for key, least, most in (("erigeron glabellus", 4, 6), ("erigeron philadelphicus", 3, 4), ("eurybia conspicua", 2, 3.5)):
            with self.subTest(key):
                self.assertGreaterEqual(got[key][0], 15, "a rosette of them")
                self.assertTrue(least <= got[key][1] <= most, got[key])

    def test_a_mints_leaves_are_in_pairs_and_its_flowers_between_them(self):
        """V4.82. The owner, of the wild mint: "Flowers occur at the leaf nodes. The
        leaves are polar opposite eachother." So it is in all four of the mints'
        chunk: two leaves to a joint, straight across from each other, the next two a
        quarter turn on, and every ball, cup and bud at such a joint. The hawkweed,
        whose leaves are set singly, is there to say this measures it."""
        keys = sorted(k for k, chunk in _models().items() if chunk == "15zv-mints.js")
        self.assertEqual(len(keys), 4)
        got = run_node(_all_code() + """
const out = {}, leaf = handLeaf, pleat = handPleat, lathe = handLathe; let row;
handLeaf = (B, at, dir, up, o) => { row.leaves.push([at, dir]); return leaf(B, at, dir, up, o); };
handPleat = (B, at, dir, up, L, o) => { row.leaves.push([at, dir]); return pleat(B, at, dir, up, L, o); };
handLathe = (part, at, axis, prof, sides, col) => { row.flowers.push(at); return lathe(part, at, axis, prof, sides, col); };
for (const key of %s) {
  row = out[key] = { leaves: [], flowers: [] };
  HAND_MODELS[key].build(handPen(2), { stage: 'flower', v: 0, H: 0.6, W: 0.5, rnd: mulberry32(7) });
}
console.log(JSON.stringify(out));""" % json.dumps(keys + ["hieracium umbellatum"]))

        for key in keys:
            with self.subTest(key):
                pairs, alone = _joints(got[key]["leaves"])
                self.assertGreater(len(pairs), 100)
                self.assertLess(alone / len(got[key]["leaves"]), 0.08, "leaves with none across the stem from them")
                turn = _turns(pairs, 0.06)
                self.assertGreater(len(turn), 100)
                self.assertGreater(sum(x < 0.35 for x in turn) / len(turn), 0.8, "a quarter turn on")
                off = sorted(min(math.dist(flower, at) for at, _ in pairs) for flower in got[key]["flowers"])
                self.assertGreater(len(off), 40)
                self.assertLess(off[len(off) // 2], 0.0025, "the flowers are not at the joints")
                self.assertLess(off[-1], 0.012, "a flower at no joint")
        single = got["hieracium umbellatum"]["leaves"]
        self.assertGreater(_joints(single)[1] / len(single), 0.8)

    def test_a_loosestrifes_and_a_nettles_leaves_are_in_crossed_pairs(self):
        """V4.84. Two leaves to a joint, straight across, the next two a quarter turn
        on, as their photographs show. Each leaf is found by its stalk, the first thing
        drawn of it, from the joint. The agrimony, whose leaves are set singly, is there
        to say this measures it."""
        pairs_of = ["lysimachia ciliata", "urtica gracilis"]
        got = run_node(_all_code() + """
const out = {}, tube = handTube, sheet = handSheet; let B, row;
handTube = (part, pts, rad, sides, col, cap) => { if (part === B.leaf) row.push([pts[0], _hdSub(pts[1], pts[0])]); return tube(part, pts, rad, sides, col, cap); };
handSheet = (part, at, dir, up, o) => { if (o.rows === 1) row.push([at, dir]); return sheet(part, at, dir, up, o); };
for (const key of %s) {
  row = out[key] = []; B = handPen(2);
  HAND_MODELS[key].build(B, { stage: 'leaf', v: 0, H: 1, W: 0.6, rnd: mulberry32(7) });
}
console.log(JSON.stringify(out));""" % json.dumps(pairs_of + ["agrimonia striata"]))
        for key in pairs_of:
            with self.subTest(key):
                pairs, alone = _joints(got[key])
                self.assertGreater(len(pairs), 45)
                self.assertLess(alone / len(got[key]), 0.1, "leaves with none across the stem from them")
                turn = _turns(pairs, 0.16)
                self.assertGreater(len(turn), 40)
                self.assertGreater(sum(x < 0.35 for x in turn) / len(turn), 0.8, "a quarter turn on")
        single = got["agrimonia striata"]
        self.assertGreater(len(single), 20)
        self.assertGreater(_joints(single)[1] / len(single), 0.8)

    def test_what_hangs_hangs_until_it_ripens(self):
        """V4.83. A nodding onion is named for it: every stalk of a head leaves one
        point at the end of a bent stem and most of its bells hang below it; once
        they are in pod the stalks have turned up. The oval-leaf milkweed's ball
        stands on its stem, and is there to say this measures it. A tall lungwort's
        bells, buds and cups all look down. An agrimony's buds stand out from its
        spike and its burs hang (V4.84); and a nettle's strings stand out in its first
        month of flower and hang by its last."""
        got = run_node(_all_code() + """
const out = {}, tube = handTube, lathe = handLathe; let lines, axes;
handTube = (part, pts, rad, sides, col, cap) => { lines.push([pts[0], pts[pts.length - 1][1] - pts[0][1]]); return tube(part, pts, rad, sides, col, cap); };
handLathe = (part, at, axis, prof, sides, col) => { axes.push(axis[1]); return lathe(part, at, axis, prof, sides, col); };
// The main line of a nettle's string is the one path of three steps in it.
const path = handPath; let falls;
handPath = (at, d0, d1, len, n, ease) => { const p = path(at, d0, d1, len, n, ease); if (n === 3) falls.push((p[0][1] - p[n][1]) / len); return p; };
for (const [key, stage] of [['allium cernuum', 'flower'], ['allium cernuum', 'seed'], ['asclepias ovalifolia', 'flower'], ['mertensia paniculata', 'flower'],
                            ['agrimonia striata', 'budded'], ['agrimonia striata', 'seed'], ['urtica gracilis', 'flower'], ['urtica gracilis', 'late']]) {
  lines = []; axes = []; falls = [];
  HAND_MODELS[key].build(handPen(2), { stage, v: 0, H: 0.5, W: 0.4, rnd: mulberry32(7) });
  // Ten stalks or more from one point are a head.
  const from = {};
  for (const [a, up] of lines) { const k = a.map((x) => x.toFixed(6)); (from[k] = from[k] || []).push(up); }
  const ends = Object.values(from).filter((h) => h.length >= 10), all = ends.flat();
  out[key + ' ' + stage] = { heads: ends.length, below: all.filter((y) => y < 0).length / (all.length || 1), down: axes.filter((y) => y < -0.5).length / axes.length, n: axes.length,
                               strings: falls.length, fall: falls.reduce((a, b) => a + b, 0) / (falls.length || 1) };
}
console.log(JSON.stringify(out));""")
        nods, ripe, ball = got["allium cernuum flower"], got["allium cernuum seed"], got["asclepias ovalifolia flower"]
        for name in ("allium cernuum flower", "allium cernuum seed", "asclepias ovalifolia flower"):
            self.assertGreaterEqual(got[name]["heads"], 4, name)
        self.assertGreater(nods["below"], 0.6)
        self.assertLess(ripe["below"], 0.2)
        self.assertLess(ball["below"], 0.45)
        bells = got["mertensia paniculata flower"]
        self.assertGreater(bells["n"], 150)
        self.assertGreater(bells["down"], 0.95)
        buds, burs = got["agrimonia striata budded"], got["agrimonia striata seed"]
        self.assertGreater(min(buds["n"], burs["n"]), 100)
        self.assertLess(buds["down"], 0.1)
        self.assertGreater(burs["down"], 0.8)
        first, last = got["urtica gracilis flower"], got["urtica gracilis late"]
        self.assertGreater(min(first["strings"], last["strings"]), 80)
        self.assertLess(first["fall"], 0.3, "in June a string stands out")
        self.assertGreater(last["fall"], 0.6, "and in August it hangs")

    def test_a_purple_avens_nods_in_flower_and_stands_up_in_seed(self):
        """V4.85. A purple avens' bells hang from hooked stalks and its seed heads have
        turned to the sky; a fairy bell's six petals start down from a branch's tip. A
        marsh marigold's flowers look up, and are there to say that this measures it."""
        got = run_node(_all_code() + """
const out = {}, sheet = handSheet, lathe = handLathe; let petals, hearts;
// A petal's way as it leaves its stalk, and the way what is in a head's middle looks.
handSheet = (part, o, t, n, sp) => { if (part.w === 4) petals.push(t[1] / Math.hypot(...t)); return sheet(part, o, t, n, sp); };
handLathe = (part, at, axis, prof, sides, col) => { hearts.push(axis[1] / Math.hypot(...axis)); return lathe(part, at, axis, prof, sides, col); };
for (const [key, stage] of [['geum rivale', 'flower'], ['geum rivale', 'seed'], ['prosartes trachycarpa', 'flower'], ['caltha palustris', 'flower']]) {
  petals = []; hearts = [];
  HAND_MODELS[key].build(handPen(2), { stage, v: 0, H: 0.5, W: 0.45, rnd: mulberry32(7) });
  const row = (way) => ({ n: way.length, down: way.filter((y) => y < -0.4).length / (way.length || 1), up: way.filter((y) => y > 0.4).length / (way.length || 1) });
  out[key + ' ' + stage] = { petals: row(petals), hearts: row(hearts) };
}
console.log(JSON.stringify(out));""")
        bells, brushes = got["geum rivale flower"]["hearts"], got["geum rivale seed"]["hearts"]
        self.assertGreater(min(bells["n"], brushes["n"]), 10)
        self.assertGreater(bells["down"], 0.9)
        self.assertGreater(brushes["up"], 0.9)
        fairy, bowl = got["prosartes trachycarpa flower"]["petals"], got["caltha palustris flower"]["petals"]
        self.assertGreater(min(fairy["n"], bowl["n"]), 60)
        self.assertGreater(fairy["down"], 0.9)
        self.assertLess(bowl["down"], 0.1)

    def test_a_plant_in_flower_is_taller_than_its_leaves_alone_only_where_it_is(self):
        # The prairie crocus's flowers stand low, among the leaves to come:
        # the owner, "does not get quite so tall above the foliage in flower".
        flower = self.got["pulsatilla nuttalliana|flower|2"]
        seed = self.got["pulsatilla nuttalliana|seed|2"]
        self.assertLess(flower["y1"], 0.85)
        self.assertGreater(seed["y1"], flower["y1"] + 0.2, "the stalk lengthens in seed")


class TheCards(unittest.TestCase):
    """V4.54, 15ia-handcards.js: a made plant from a distance is pictures of
    its whole model. What a browser is not needed for."""

    def test_it_is_listed_before_the_kit_and_the_kit_asks_for_it(self):
        names = _chunks()
        self.assertLess(names.index("15ia-handcards.js"), names.index("15j-byhand.js"),
                        "after the kit every chunk is a plant's")
        kit = _js("15j-byhand.js")
        self.assertIn("handCardsFor(b, ", kit)
        self.assertIn("handCardsShared()", kit, "a scene's rebuild would free the sheets")

    # V4.61: the pictures are taken from where the eye is, the card is bent to
    # the plant's own shape, and a second sheet says which way everything faces.

    @skip_without_node
    def test_the_pictures_fill_their_sheet_side_by_side(self):
        """Eight from a walker's height, seven from half way up the sky and one
        from straight above: inside the sheet, none over another, and where the
        shader looks for them. A picture in another's place is a plant that
        turns into another view of itself as the eye goes round."""
        views, grid = run_node(_STUBS + _cards_code() + """
console.log(JSON.stringify([_hdCardViews(256, 0.3), _HD_GRID]));""")
        wide, high = grid["cols"] * 256, grid["rows"] * 256
        self.assertEqual(len(views), 16)
        taken = [(v["x"], v["y"], v["x"] + v["side"], v["y"] + v["side"]) for v in views]
        self.assertEqual(sum(v["side"] ** 2 for v in views), wide * high, "bare room on the sheet, or an overlap")
        for n, (x0, y0, x1, y1) in enumerate(taken):
            self.assertTrue(0 <= x0 and 0 <= y0 and x1 <= wide and y1 <= high, views[n])
            for a0, b0, a1, b1 in taken[:n]:
                self.assertTrue(x1 <= a0 or a1 <= x0 or y1 <= b0 or b1 <= y0, views[n])
        # The shader's own addresses, by its own function: `hdPicture` reads as
        # JavaScript once `vec4`, `mod` and `floor` are there for it.
        asked = run_node(_STUBS + _cards_code() + self._SHADER + """
const vec4 = (...a) => a, mod = (a, b) => a - b * Math.floor(a / b), floor = Math.floor;
const text = shader.vertexShader.match(/vec4 (hdPicture)\\( float k, float share \\) (\\{[^}]*\\})/);
const hdPicture = eval('(function (k, share) ' + text[2] + ')');
console.log(JSON.stringify([...Array(16).keys()].map((k) => hdPicture(k, 1))));""")
        for n, (v, (x, y, size, share)) in enumerate(zip(views, asked)):
            with self.subTest(picture=n):
                self.assertAlmostEqual(v["x"] / wide, x)
                self.assertAlmostEqual(v["y"] / high, y)
                self.assertEqual((v["side"] / 256, share), (size, 1))
        for ring, ups in ((views[:8], {0.3}), (views[8:15], {views[8]["up"]}), (views[15:], {views[15]["up"]})):
            self.assertEqual({v["up"] for v in ring}, ups)
            turn = [v["az"] for v in ring]
            self.assertEqual(turn, [k * turn[1] if k else 0 for k in range(len(ring))], "evenly round the plant")

    #: The card's two shaders as three.js would hand them over to be compiled.
    _SHADER = """
Object.assign(THREE, { MeshLambertMaterial: class {}, Vector4: class {}, Vector2: class {} });
const flat = Array(HAND_CARD.bends).fill(0);
const mat = _hdCardMaterial({}, true, { R: 1, top: 1, over: 1, low: 0.2, spans: [[0, 1], [0, 1]], bends: [flat, flat] }, 256);
const shader = { uniforms: {}, vertexShader: '#include <begin_vertex>\\n#include <worldpos_vertex>',
                 fragmentShader: '#include <map_pars_fragment>\\n#include <map_fragment>' };
mat.onBeforeCompile(shader);
"""

    @skip_without_node
    def test_a_plant_shows_the_nearest_picture_and_keeps_it(self):
        """One picture, whatever the eye's bearing: the nearest of its ring.
        Mixed with the next over the last of the turn between them, one plant
        in four was a pale double of itself from wherever a person stood. The
        one it shows is kept a little past half way, and a little past the
        height the rings change at, or a plant on the line between two would
        go back and forth as the eye trembles."""
        got = run_node(_STUBS + _cards_code() + """
const over = 60 * _HD_DEG, round = [...Array(360).keys()], at = (deg, up, was) => handCardView(deg / 360 - 0.75, up * _HD_DEG, over, was);
const walk = (from, to, up) => { let was = at(from, up, -1), seen = [was]; const by = Math.sign(to - from);
  for (let d = from; d !== to + by; d += by) { const is = at(d, up, was); if (is !== was) seen.push(is); was = is; } return seen; };
const rise = (from, to) => { let was = at(270, from, -1); const seen = [was], by = Math.sign(to - from);
  for (let u = from; Math.abs(u - to) > 1e-9; u += by * 0.5) { const is = at(270, u, was); if (is !== was) seen.push([is, u]); was = is; } return seen; };
const tremble = (a, b, up) => { let was = at(a, up, -1); const seen = new Set([was]);
  for (let i = 0; i < 50; i++) seen.add(was = at(i % 2 ? a : b, up, was)); return seen.size; };
console.log(JSON.stringify({ low: round.map((d) => at(d, 10, -1)), high: round.map((d) => at(d, 42, -1)), top: round.map((d) => at(d, 70, -1)),
  there: walk(270, 630, 10), back: walk(630, 270, 10), up: rise(5, 80), down: rise(80, 5), still: [tremble(292, 293, 10), tremble(295, 296, 42)] }));""")
        # (270 degrees is a share of nought: the eye square before the plant.)
        self.assertEqual(got["low"], [round((d - 270) / 45 + 1e-9) % 8 for d in range(360)])
        self.assertEqual(got["high"], [8 + round((d - 270) / (360 / 7) + 1e-9) % 7 for d in range(360)])
        self.assertEqual(set(got["top"]), {15})
        self.assertEqual(got["there"], [0, 1, 2, 3, 4, 5, 6, 7, 0], "each in its turn, once")
        self.assertEqual(got["back"], [0, 7, 6, 5, 4, 3, 2, 1, 0])
        self.assertEqual([x[0] for x in got["up"][1:]], [8, 15])
        self.assertEqual([x[0] for x in got["down"][1:]], [8, 0])
        self.assertGreater(got["up"][1][1], got["down"][2][1], "the rings change at one height going up and at a lower one coming down")
        self.assertGreater(got["up"][2][1], got["down"][1][1])
        self.assertEqual(got["still"], [1, 1], "it goes back and forth as the eye trembles")

    @skip_without_node
    def test_one_picture_becomes_the_next_only_as_the_eye_moves(self):
        """What each plant is told: the picture it showed, the one it shows,
        and since when, from which the shader works out how far the one has
        become the other. A scene just built, a still, and a plant the eye has
        jumped round do not fade; one that has not changed is not sent again."""
        got = run_node(_STUBS + _cards_code() + """
THREE.InstancedBufferAttribute = class { constructor(array, size) { this.array = array; this.itemSize = size; this.sent = 0; }
  setUsage() {} set needsUpdate(v) { if (v) this.sent++; } };
const plant = (x) => [0.5, 0, 0, 0, 0, 0.5, 0, 0, 0, 0, 0.5, 0, x, 0, 0, 1];
const card = { instanceMatrix: { array: [...plant(0), ...plant(40), ...plant(0).map((v, i) => (i < 12 ? 0 : v))] },
               geometry: { attributes: {}, setAttribute(k, v) { this.attributes[k] = v; } } };
const b = { card, count: 3, over: 60 * _HD_DEG }, out = [];
const eye = (deg, up) => ({ x: 8 * Math.sin(deg * _HD_DEG), y: 0.25 + 8 * Math.tan(up * _HD_DEG), z: 8 * Math.cos(deg * _HD_DEG) });
const say = () => { const a = card.geometry.attributes.aView; out.push([...Array.from(a.array).slice(0, 3), a.sent]); };
handCardsTurn([b, { card: null, count: 1 }], eye(0, 5), 0, true); say();
handCardsTurn([b], eye(10, 5), 1000); say();             // still nearest the same one
handCardsTurn([b], eye(-40, 5), 2000); say();            // the next
handCardsTurn([b], eye(140, 5), 3000); say();            // half way round at once
handCardsTurn([b], eye(140, 40), 4000); say();           // over the ring's height
handCardsTurn([b], eye(140, 80), 5000); say();           // and overhead
handCardsTurn([b], eye(140, 80), 5010, true); say();     // a still: at once
console.log(JSON.stringify(out.concat([Array.from(card.geometry.attributes.aView.array).slice(6)])));""")
        one = got[2][1]
        self.assertEqual(got[0], [0, 0, -1e6, 1], "a scene just built shows its pictures at once")
        self.assertEqual(got[1], got[0], "nothing changed, and it was sent again")
        self.assertIn(one, (1, 7))
        self.assertEqual(got[2], [0, one, 2, 2], "from the first to the next, since the second second")
        self.assertEqual(got[3][0], got[3][1], "it faded through a side the eye has left behind")
        self.assertEqual(got[3][2:], [-1e6, 3])
        self.assertEqual((got[4][0], got[4][2]), (got[3][1], 4))
        self.assertTrue(8 <= got[4][1] <= 14)
        self.assertEqual(got[5][:3], [got[4][1], 15, 5])
        self.assertEqual(got[6][:3], [15, 15, -1e6], "a still taken half way through a fade")
        self.assertEqual(got[7], [0, 0, 0], "a plant not grown yet has nothing to show")
        self.assertIn("handCardsTurn(H.buckets, e, t, still);", _js("15j-byhand.js"))
        self.assertIn("handCardsTurn([b], camera.position, 0, true);", _js("15j-byhand.js"))

    @skip_without_node
    def test_a_card_is_bent_to_its_plant_and_never_folds(self):
        """Each row of the card stands as far before or behind the plant's
        middle as what is seen on it does. Whatever the model, no row is under
        the ground (it would show through a slope, or be cut off by the lawn)
        and from no height that a ring's pictures are shown at does one row
        pass another: a card that folds draws a strip of the plant twice.

        From four degrees up, that is. What lies in front of a mat's middle is
        kept a little off the ground (`rise`: a lawn is not flat), and from
        lower than that the raised edge stands before the row behind it. A
        walker's eye is that low over a plant 25 metres off."""
        from src.scene_contract import _bloom_months
        sys.path.insert(0, os.path.join(ROOT, "tools", "hand_models"))
        import check
        rows = {" ".join(r["scientific_name"].split()[:2]).lower(): r for r in json.loads(
            (pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))}
        sizes = check.sizes([rows[k]["scientific_name"] for k in _models()])
        asks = {k: [*sizes[k][:2], *_bloom_months(rows[k].get("bloom_period"))] for k in _models()}
        got = run_node(_all_code() + _js("15ia-handcards.js") + """
const ASKS = %s, out = {};
for (const key in ASKS) {
  const [H, W, start, end] = ASKS[key], m = HAND_MODELS[key], B = handPen(2), whole = {};
  m.build(B, { stage: m.stage({ bloom_start: start, bloom_end: end, opacity: 1 }, start), v: 0, H: H, W: W, rnd: mulberry32(7) });
  for (const part of HAND_PARTS) if (B[part].idx.length) whole[part] = {
    attributes: { position: { array: B[part].pos.map((v) => v / H) } }, index: { array: B[part].idx } };
  const s = _hdCardShape(whole, H), row = { under: 0, fold: 0, far: 0, top: s.top / s.y1, over: s.over / _HD_DEG, low: s.low / _HD_DEG };
  [[s.low, 4, HAND_CARD.swap[1]], [HAND_CARD.rings[1].up * _HD_DEG, HAND_CARD.swap[0], 65]].forEach(([up, from, to], ring) => {
    const [v0, v1] = s.spans[ring], n = HAND_CARD.bends, at = s.bends[ring];
    const h = at.map((b, j) => (v0 + (v1 - v0) * j / (n - 1) - b * Math.sin(up)) / Math.cos(up));
    row.under = Math.min(row.under, ...h);
    row.far = Math.max(row.far, ...at.map((b) => Math.abs(b) / s.R));
    for (let deg = from; deg <= to; deg++) for (let j = 1; j < n; j++) {
      const seen = (k) => h[k] * Math.cos(deg * _HD_DEG) + at[k] * Math.sin(deg * _HD_DEG);
      row.fold = Math.min(row.fold, seen(j) - seen(j - 1));
    }
  });
  out[key] = row;
}
console.log(JSON.stringify(out));""" % json.dumps(asks))
        self.assertEqual(set(got), set(_models()))
        for key, row in got.items():
            with self.subTest(key):
                self.assertGreater(row["under"], -1e-6, "a row of the card is under the ground")
                self.assertGreater(row["fold"], -1e-6, "a row of the card passes the one above it")
                self.assertLess(row["far"], 1.4, "a row stands well outside the plant")
                self.assertTrue(0 < row["top"] <= 1)
                self.assertTrue(48 <= row["over"] <= 74)
                self.assertTrue(6 <= row["low"] <= 20)

    @skip_without_node
    def test_each_sex_has_its_own_picture(self):
        """A kind's pictures are its first variant's, since a stem or two does
        not show from across a yard. Where its variants are its sexes they do:
        the field pussytoes' male is buttons and its female brushes, a tall
        meadow-rue's male a white cloud and its female a green one. A row of a
        chunk's table that says ``sexes`` or has a ``female`` is such a kind."""
        got = run_node(_all_code() + """
console.log(JSON.stringify(Object.keys(HAND_MODELS).filter((k) => HAND_MODELS[k].card && HAND_MODELS[k].card.each)));""")
        self.assertTrue({"antennaria neglecta", "antennaria pulcherrima", "thalictrum venulosum", "thalictrum dasycarpum"} <= set(got), got)
        self.assertIn("return b.model.card && b.model.card.each ? b.v : 0;", _js("15ia-handcards.js"))
        said = {key for name in set(_models().values()) for key in re.findall(
            r"^    '([a-z]+ [a-z-]+)': \{[^\n]*(?:\n      [^\n]*)*?\b(?:sexes|female): ", _js(name), re.M)}
        self.assertIn("thalictrum venulosum", said, "the table is no longer read")
        self.assertTrue(said <= set(got), f"variants that are sexes, and one picture for both: {sorted(said - set(got))}")

    @skip_without_node
    def test_what_is_kept_is_bounded_and_the_scene_keeps_its_own(self):
        """A year looked through leaves a sheet a kind for each month that
        changes it, 1 to 10 MB each. None the standing scene is drawn with goes
        (it would be sent to the graphics card again the next frame); of the
        others the longest unused, until the rest are under `keep`, and before
        any that a scene to come wants, the nearest of which are kept longest."""
        got = run_node(_STUBS + _cards_code() + """
// (used in this order; `soon`: made for a scene that does not stand yet, the nearer the greater, 28g-ahead.js)
const stand = (build) => { if (build !== HAND_ASKS.build) HAND_ASKS.by = new Set(); HAND_ASKS.build = build; };
const c = (key, mb, build, soon) => { stand(build); HAND_ASKS.soon = soon || 0; return handAsked({ key, mb }); };
const all = [c('old', 40, 1), c('older', 10, 1), c('newer', 40, 1), c('ahead', 40, 2, 2.5), c('mine', 80, 2), c('mine too', 80, 2)];
const gone = (build, keep) => { stand(build); return handOldest(all, keep).map((x) => x.key).sort(); };
const out = [gone(2, 96), gone(2, 1000), gone(2, 0), gone(3, 0).length];
stand(3); HAND_ASKS.soon = 0; handAsked(all[0]);
out.push(gone(3, 0), HAND_CARD.keep);
const two = [c('near', 40, 4, 4.5), c('far', 40, 4, 4.2), c('nobody', 40, 4, 3.5), c('last month', 40, 3)];
out.push([100, 60].map((keep) => { stand(4); return handOldest(two, keep).map((x) => x.key).sort(); }));
handAsked(Object.assign(two[1], {})); HAND_ASKS.soon = 4.3; handAsked(two[0]); HAND_ASKS.soon = 0;
out.push(handSoon(two[0]));
// A month put together beside another (V4.88) stands some builds after it asked: `by` is what it asked for.
const beside = new Set([two[3]]); stand(5); out.push(handOldest(two, 0).length); HAND_ASKS.by = beside; out.push(handOldest(two, 0).map((x) => x.key).sort());
console.log(JSON.stringify(out));""")
        self.assertEqual(got[0], ["old"], "over the limit by the oldest one: 40 + 40 + 10 are kept")
        self.assertEqual(got[1], [])
        self.assertEqual(got[2], ["ahead", "newer", "old", "older"], "the scene's own two are never among them")
        self.assertEqual(got[3], 6, "the next scene has asked for none of them yet")
        self.assertEqual(got[4], ["ahead", "mine", "mine too", "newer", "older"], "and keeps what it asks for")
        self.assertLessEqual(got[5], 128)
        self.assertEqual(got[6][0], ["last month", "nobody"], "what no scene in sight wants goes first, however lately made")
        self.assertEqual(got[6][1], ["far", "last month", "nobody"], "and then what the farthest wants")
        self.assertEqual(got[7], 0.5, "wanted by a nearer scene and by a farther: it is as dear as the nearer makes it")
        self.assertEqual(got[8:], [4, ["far", "near", "nobody"]], "a scene that asked before it stood keeps its own all the same")
        build = _js("04-quality.js").split("function buildPlants(")[1]
        self.assertGreater(build.index("handTrims()"), max(build.index("handLayerSteps("), build.index("woodyPartsSteps(")),
                           "trimmed before the scene is built")
        scene = _js("05-flowers.js").split("window.permaSetScene = function")[1]
        self.assertLess(scene.index("HAND_ASKS.build++"), scene.index("atOnce(sceneSteps(sc))"))

    # V4.56: a far picture's edge is a share of a pixel where the canvas keeps
    # several samples of each.

    @skip_without_node
    def test_it_is_drawn_soft_only_where_the_canvas_can(self):
        """Several samples a pixel: the picture's cover is the share of them
        drawn. One sample: a screen of dots, as many as its cover comes to.
        Which, is asked of the canvas."""
        got = run_node(_STUBS + _cards_code() + """
const canvas = (n) => ({ getContext: () => ({ SAMPLES: 7, getParameter: (what) => (what === 7 ? n : null) }) });
const out = [];
for (const n of [4, 1, 0]) { renderer = canvas(n); out.push(_hdCardSoft()); }
renderer = { getContext: () => { throw new Error('lost'); } }; out.push(_hdCardSoft());
HAND_CARD.soft = true; out.push(_hdCardSoft());
HAND_CARD.soft = false; renderer = canvas(4); out.push(_hdCardSoft());
console.log(JSON.stringify(out));""".replace("renderer = canvas(n)", "globalThis.renderer = canvas(n)")
                       .replace("renderer = {", "globalThis.renderer = {")
                       .replace("renderer = canvas(4)", "globalThis.renderer = canvas(4)"))
        self.assertEqual(got, [True, False, False, False, True, False])
        code = _js("15ia-handcards.js")
        self.assertIn("alphaToCoverage: soft", code)
        self.assertIn("#ifdef ALPHA_TO_COVERAGE", code)
        self.assertIn("if ( hdSum.a < 0.02 + 0.96 * hdDot ) discard;", code, "the way for a canvas with one sample a pixel")
        self.assertIn("ALPHA_TO_COVERAGE", (_THREE.read_text(encoding="utf-8")), "the vendored three.js no longer knows it")

    def test_a_model_may_ask_for_a_finer_picture(self):
        """A blade a millimetre wide wants a finer texel than a leaf does, and
        only its model knows: `card: { texel }`."""
        self.assertIn("own.texel || HAND_CARD.texel", _js("15ia-handcards.js"))
        for name in ("15zb-grasses.js", "15zc-sedges.js", "15zd-flax.js", "15ze-sageworts.js"):
            with self.subTest(name):
                self.assertRegex(_js(name), r"card: \{ texel: 0\.00\d+ \}")


class TheSheets(unittest.TestCase):
    """tools/hand_models: every plant made has its row, and a sheet asks only
    for pictures its row has taken."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(ROOT, "tools", "hand_models"))
        import shoot
        cls.shoot, cls.plan = shoot, shoot.spec()
        cls.rows = {r["scientific_name"]: r for r in json.loads(
            (pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))}

    def test_every_model_has_a_row(self):
        have = {" ".join(sci.split()[:2]).lower() for sci in self.plan}
        for key in _models():
            with self.subTest(key):
                self.assertIn(key, have, "add its row to tools/hand_models/shots.json with the model")

    def test_the_queue_is_what_its_script_writes(self):
        """.claude/skills/hand-models/queue.md is the region's list with what
        is made struck through: run tools/hand_models/kinship.py with a model."""
        import kinship
        self.assertEqual(kinship.OUT.read_text(encoding="utf-8"), kinship.render(),
                         "run: python tools/hand_models/kinship.py")

    def test_every_row_is_a_model(self):
        made = set(_models())
        for sci in self.plan:
            with self.subTest(sci):
                self.assertIn(" ".join(sci.split()[:2]).lower(), made)

    def test_a_sheet_shows_only_pictures_that_are_taken(self):
        for sci, want in self.plan.items():
            flower = self.shoot.flower_month(self.rows[sci], want)
            taken = {f"m{flower}_{v}" for v in ("close", "whole", "far")}
            for month, views in (want.get("also") or {}).items():
                taken |= {f"m{int(month)}_{v}" for v in views}
            for key, caption in want.get("year") or []:
                with self.subTest(f"{sci} {key}"):
                    self.assertIn(key, taken)
                    self.assertTrue(caption)

    def test_the_close_camera_looks_at_the_flowers(self):
        cams = self.shoot.cameras(0.8, 0.45, 0.9)
        self.assertEqual(set(cams), {"close", "whole", "far", "high", "above", "leaf"})
        at, looks_at, fov = cams["close"]
        self.assertAlmostEqual(looks_at[1], 0.72)
        self.assertGreater(at[1], looks_at[1], "from a little above")
        self.assertIsNone(fov)
        # Seven metres off, past where a plant is drawn whole (HAND_NEAR.reach).
        far = cams["far"]
        self.assertGreater(sum((a - b) ** 2 for a, b in zip(far[0], far[1])) ** 0.5, 5.0)
        self.assertLess(far[2], 21)

    def test_the_close_camera_never_stands_where_the_viewer_cuts(self):
        # V4.75: the viewer draws nothing nearer than 0.1 m to its camera, and
        # from 0.17 m the flowers this side of the middle were cut off their
        # stalks. It stands back and looks through a longer lens instead.
        core = _js("01-core.js")
        self.assertRegex(core, r"PerspectiveCamera\(.*, 0\.1, ")
        for close in (0.12, 0.17, 0.29):
            at, looks_at, fov = self.shoot.cameras(0.5, 0.45, 0.86, close)["close"]
            off = math.dist(at, looks_at)
            with self.subTest(close=close):
                self.assertGreaterEqual(off, self.shoot.NEAREST - 0.01)
                self.assertAlmostEqual(off * math.tan(math.radians(fov / 2)), close * math.tan(math.radians(25)), 3,
                                       "as much of the plant as from where it was asked to stand")


    def test_a_climber_is_photographed_and_not_the_shrub_beside_it(self):
        """V4.78: a vine's scene has a shrub in it to climb. The cameras, the
        size and the months were the tallest plant's, and all three climbing
        peas were a snowberry's portrait."""
        shrub = {"common_name": "Snowberry", "height_m": 1.5, "x": 0, "y": 0}
        vine = {"common_name": "Peavine", "height_m": 1.2, "x": 0.8, "y": 0.5}
        row = {"common_name": "Peavine"}
        got, at = self.shoot.subject_of({"plants": [shrub, vine]}, row)
        self.assertIs(got, vine)
        # The scene's north is the viewer's minus z.
        self.assertEqual(at, (0.8, -0.5))
        # Alone, or among its own, it is what it was: the tallest, and the
        # cameras look at the middle.
        for plants in ([vine], [vine, dict(vine, height_m=1.3, x=2)]):
            got, at = self.shoot.subject_of({"plants": plants}, row)
            self.assertEqual((got["height_m"], at), (max(p["height_m"] for p in plants), (0.0, 0.0)))

    def test_a_plant_of_the_water_is_photographed_on_the_pond_a_yard_has(self):
        """V4.75: the pictures were of the pond model, which no yard has had
        since V3.72, and could not show that the plant was under the water."""
        from src.pond_habit import DRAWN_WATER_M
        scene = {"structures": [{"struct_id": "pond", "x": 0, "y": 0, "size_m": 6}, {"struct_id": "bench"}],
                 "plants": [{"x": 0, "y": 0, "height_m": 0.02, "drawn": {"body": "floating", "water_m": 0.1}},
                            {"x": 0, "y": 0, "height_m": 1, "drawn": {"body": "reed", "water_m": 0}}, {"x": 9, "y": 0}]}
        got = self.shoot.on_a_drawn_pond(scene)
        self.assertEqual([s["struct_id"] for s in got["structures"]], ["bench"])
        self.assertEqual([s["kind"] for s in got["surfaces"]], ["water"])
        self.assertEqual([(p.get("drawn") or {}).get("water_m") for p in got["plants"]], [DRAWN_WATER_M, 0, None])
        dry = {"structures": [], "plants": []}
        self.assertEqual(self.shoot.on_a_drawn_pond(dry), {"structures": [], "plants": []})


class SeveralHands(unittest.TestCase):
    """V4.55: a batch is made by several agents at once, a family each
    (tools/hand_models/batch.workflow.js). What keeps them apart: a shots
    file of one's own, a check that says in seconds what the suite holds, and
    a gatherer that takes a row home only whole."""

    @classmethod
    def setUpClass(cls):
        cls.tools = pathlib.Path(ROOT) / "tools" / "hand_models"
        sys.path.insert(0, str(cls.tools))
        import brief
        import check
        import gather
        import refs
        import shoot
        cls.brief, cls.check, cls.gather, cls.refs, cls.shoot = brief, check, gather, refs, shoot
        cls.rows = {r["scientific_name"]: r for r in json.loads(
            (pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))}

    def test_the_check_says_what_the_stage_tests_hold(self):
        plant = {"bloom_start": 6, "bloom_end": 8}
        year = {"months": ["rest"] * 4 + ["leaf", "bud", "flower", "late", "seed", "dry", "rest", "rest"],
                "winter": "dry", "faint": "leaf"}
        self.assertEqual(self.check.year_faults(year, plant), [])
        early = dict(year, months=["rest"] * 3 + ["flower", "leaf", "leaf"] + year["months"][6:])
        self.assertEqual(len(self.check.year_faults(early, plant)), 2,
                         "not in flower in its first month, and in flower two months before it")
        self.assertEqual(len(self.check.year_faults(dict(year, winter="leaf", faint="flower"), plant)), 2)
        self.assertEqual(len(self.check.year_faults(year, {"bloom_start": None, "bloom_end": None})), 1)

    @skip_without_node
    def test_the_check_names_a_leaf_torn_or_inside_out(self):
        # V4.79: one flat leaf on a stalk, right; numbered from before its stalk;
        # and wound the other way.
        chunk = """for (const key of ['right leaf', 'torn leaf', 'turned leaf']) HAND_MODELS[key] = { stage: () => 'leaf', build(B) {
          const P = B.leaf, put = (x, z) => _hdVert(P, [x, 0.1, z], [1, 1, 1], 0, 0), early = P.pos.length / 3;
          put(0, -0.1); put(0.01, -0.1); put(0, 0); P.idx.push(early, early + 2, early + 1);       // the stalk
          const base = key === 'torn leaf' ? early : P.pos.length / 3, over = key === 'turned leaf';
          put(0, 0); put(0.1, 0); put(0, 0.1); put(0.1, 0.1);
          for (const [a, b, c] of [[0, 2, 1], [1, 2, 3]]) P.idx.push(base + a, base + (over ? c : b), base + (over ? b : c));
        } };"""
        want = {key: [1, 1, {"bloom_start": 6, "bloom_end": 7, "opacity": 1}] for key in ("right leaf", "torn leaf", "turned leaf")}
        got = run_node(_STUBS + _js("15j-byhand.js") + self.check._JS % (json.dumps([["a.js", chunk]]), json.dumps(want)))
        self.assertEqual(got.pop("__broken"), [])
        said = {key: " ".join(line for b in row["builds"] for line in self.check.faults(b)) for key, row in got.items()}
        for key, torn, turned in (("right leaf", False, False), ("torn leaf", True, None), ("turned leaf", False, True)):
            with self.subTest(key):
                self.assertEqual("no triangle uses" in said[key], torn, said[key])
                if turned is not None:          # a torn leaf lies however its corners fell
                    self.assertEqual("face down" in said[key], turned, said[key])

    @skip_without_node
    def test_the_check_names_a_model_that_moved(self):
        # V4.74: a row added to a chunk must leave its older kin as they were,
        # to the last colour, which a count of triangles cannot say.
        names, viewer = ["Viola adunca", "Campanula rotundifolia"], pathlib.Path(ROOT) / "html" / "scene3d"
        chunks = [[n, _js(n)] for n in ("15y-harebell.js", "15z-violet.js")]
        want = self.check.sizes(names)
        got = run_node(_STUBS + _js("15j-byhand.js") + self.check._JS % (json.dumps(chunks), json.dumps(want)))
        got.pop("__broken")
        with tempfile.TemporaryDirectory() as tmp:
            there = pathlib.Path(tmp)
            for name in ("15j-byhand.js", "15y-harebell.js", "15z-violet.js"):
                (there / name).write_text((viewer / name).read_text(encoding="utf-8"), encoding="utf-8")
            for moved in (False, True):
                if moved:
                    kit = there / "15j-byhand.js"
                    src = kit.read_text(encoding="utf-8")
                    self.assertIn("v * 0.97, v, v * 0.9]", src)
                    kit.write_text(src.replace("v * 0.97, v, v * 0.9]", "v * 0.96, v, v * 0.9]"), encoding="utf-8")
                said = io.StringIO()
                with self.subTest(moved=moved), contextlib.redirect_stdout(said):
                    self.assertEqual(self.check.unlike(got, there, want), 1 if moved else 0)
                self.assertEqual("NOT THE SAME" in said.getvalue(), moved, said.getvalue())

    def test_a_maker_names_a_shots_file_of_its_own(self):
        with tempfile.TemporaryDirectory() as tmp:
            mine = pathlib.Path(tmp) / "shots.json"
            mine.write_text(json.dumps({"Linum lewisii": {"focus": 0.5}}), encoding="utf-8")
            before = os.environ.get("HAND_SHOTS")
            os.environ["HAND_SHOTS"] = str(mine)
            try:
                self.assertEqual(self.shoot.spec(), {"Linum lewisii": {"focus": 0.5}})
            finally:
                if before is None:
                    del os.environ["HAND_SHOTS"]
                else:
                    os.environ["HAND_SHOTS"] = before
        self.assertIn("Pulsatilla nuttalliana", self.shoot.spec())

    def test_a_row_goes_home_only_whole(self):
        sci, models = "Viola adunca", _models()
        row = self.shoot.spec()[sci]
        with tempfile.TemporaryDirectory() as tmp:
            after = pathlib.Path(tmp) / "after"
            after.mkdir()
            said = self.gather.faults(sci, row, self.rows, models, after)
            self.assertTrue(said and all("is not there" in line for line in said), said)
            for key, _caption in row["year"]:
                (after / f"viola_adunca_{key}.jpg").write_bytes(b"a picture")
            self.assertEqual(self.gather.faults(sci, row, self.rows, models, after), [])
            for wrong in (dict(row, year=[["m2_close", "February"]]), dict(row, lens=50),
                          dict(row, refs=["a photograph"]), dict(row, also={"13": ["close"]}),
                          dict(row, also={"6": ["sideways"]})):
                with self.subTest(sorted(wrong)):
                    self.assertTrue(self.gather.faults(sci, wrong, self.rows, models, after))
            self.assertEqual(self.gather.faults(sci, {"focus": 0.9}, self.rows, {}, after),
                             ["no model is registered for it"])
            self.assertEqual(self.gather.faults("Viola nobody", row, self.rows, models, after),
                             ["not in the catalogue"])

    def test_the_shared_file_is_written_as_it_is_kept(self):
        # One row a line, so a release's diff of shots.json is its own rows.
        shared = self.tools / "shots.json"
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "shots.json"
            self.gather.write(out, json.loads(shared.read_text(encoding="utf-8")))
            self.assertEqual(out.read_text(encoding="utf-8"), shared.read_text(encoding="utf-8"))

    def test_a_brief_is_the_plants_form_and_the_owners_words(self):
        # P12 and the rule on the free-text notes: nothing of a plant's uses
        # is handed to whoever models it.
        self.assertFalse(set(self.brief.FACTS) & {"notes", "permaculture_uses", "edible_parts", "sourcing_notes"})
        pick = {"note": "as the owner wrote it", "wrong": ["leaf"], "star": True,
                "colours": {"flower": {"hex": "#7755aa"}}}
        said, row = self.brief.plant("Viola adunca", self.rows["Viola adunca"], pick, {})
        self.assertEqual(said["key"], "viola adunca")
        self.assertEqual(said["owner_note_word_for_word"], "as the owner wrote it")
        self.assertEqual(said["owner_clicked_colours"], {"flower": "#7755aa"})
        self.assertTrue(set(said["catalogue"]) <= set(self.brief.FACTS))
        height, width, _plant = self.check.sizes(["Viola adunca"])["viola adunca"]
        self.assertEqual((float(said["grown_height_m"]), said["grown_width_m"]), (height, round(width, 3)),
                         "the size in the brief is the size the check and the viewer build it at")
        self.assertEqual(set(row), {"focus", "flower"})
        unseen, _row = self.brief.plant("Viola adunca", self.rows["Viola adunca"], None, {})
        self.assertFalse(unseen["owner_reviewed"])
        self.assertIsNone(unseen["owner_note_word_for_word"])

    def test_a_review_nobody_wrote_down_is_named(self):
        # Ten were made the evening the first 73 had been read, and some twenty
        # releases went by before a session read the page again (V4.77).
        review = lambda sci, **more: {"id": sci, "data": {"sci": sci, "done": True, **more}}
        with tempfile.TemporaryDirectory() as folder:
            (pathlib.Path(folder) / "notes.txt").write_text(
                "* Viola adunca \u2014 Early Blue Violet\n  Zizia aptera \u2014 Heart-leaved Alexanders\n    note: like Salix interior\n",
                encoding="utf-8")
            new = self.refs.unwritten([review("Viola adunca"), review("Zizia aptera"), review("Salix interior"),
                                       review("Mentha canadensis", done=False)], pathlib.Path(folder))
        self.assertEqual([d["sci"] for d in new], ["Salix interior"], "one named in another plant's note is not written down")
        self.assertEqual(self.refs.unwritten([review("Salix interior"), review("Achillea borealis")]), [])

    @skip_without_node
    def test_the_batch_script_parses_and_says_its_rules(self):
        src = (self.tools / "batch.workflow.js").read_text(encoding="utf-8")
        self.assertTrue(run_node(
            "const src = %s.replace('export const meta', 'const meta');"
            "new (Object.getPrototypeOf(async function () {}).constructor)('args', 'agent', 'pipeline', 'log', src);"
            "console.log(JSON.stringify(true));" % json.dumps(src)))
        for rule in ("Write ONLY your own chunk", "do not use git", "Do not run the test suite",
                     "NEVER run pkill", "HAND_SHOTS=", "Never change the catalogue",
                     "nothing about its uses", "MUST NOT CHANGE", "owe them nothing"):
            with self.subTest(rule):
                self.assertIn(rule, src)


# ── the real viewer ──────────────────────────────────────────────────────────

@slow("draws every plant made twice in headless Chromium")
class TheRealViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import model_references as mr
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        ry.use_throwaway_database()
        rows = {" ".join(r["scientific_name"].split()[:2]).lower(): r for r in json.loads(
            (pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))}
        from src.scene_contract import _bloom_months
        routes, shots = {}, []
        for i, key in enumerate(sorted(_models())):
            row = rows[key]
            start, end = _bloom_months(row.get("bloom_period"))
            # A plant with no flowering recorded (V4.75: the duckweed) is
            # drawn when the reference page draws one: there is no middle.
            scene = mr.scene_for(row, i, mr._middle(start, end) or mr.months(row)["main"])
            url = f"/__yard/hand{i}.json"
            routes[url] = scene
            h = float(mr._subject(scene, row).get("height_m") or 0.3)
            shots.append({"name": f"{i}__near", "scene": url, "quality": 2, "sheets": False,
                          "view": {"at": [0.5, h + 0.3, 0.7], "looks_at": [0, h * 0.6, 0]}})
            shots.append({"name": f"{i}__far", "scene": url, "quality": 2,
                          "view": {"at": [6, 3, 9], "looks_at": [0, h * 0.5, 0]}})
        cls.wanted = [s["name"] for s in shots]
        # A yard's own pond, with a bed of duckweed on it and without (V4.75).
        for name in ("pond", "bare"):
            routes[f"/__yard/{name}.json"] = cls._a_yards_pond(ry, name == "pond")
            for view, (at, _more) in cls.PONDSIDE.items():
                shots.append({"name": f"{name}_{view}", "scene": f"/__yard/{name}.json", "quality": 2,
                              "view": {"at": at, "looks_at": [0, 0, 0]}})
        # A page of them at a time (V4.86). All in one took the whole of the
        # quarter of an hour a page may, on GitHub's machine, for V4.85.
        import html
        parts = [shots[k:k + cls.A_PAGE] for k in range(0, len(shots), cls.A_PAGE)]
        for k, part in enumerate(parts):
            routes[f"/__yard/shots{k}.json"] = {"width": 320, "height": 320, "keep_shots": True, "hand": True,
                                                "still": True, "once": True, "shots": part}
        cls.dom, cls.pictures, cls.hand = "", {}, {}
        srv = ry.Server(routes)
        try:
            for k, part in enumerate(parts):
                # A picture needs about half a second of page time. The page is
                # given three times that and no more: where headless Chromium goes
                # on drawing frames for the whole of its budget (it does on some
                # runs and not on others, whatever the plant: V4.52's plan), every
                # second of it is thirty frames drawn in software.
                dom = ry.run_probe(srv.url(f"/yard_probe.html?shots=/__yard/shots{k}.json"),
                                   budget_ms=30000 + 1500 * len(part))
                cls.dom += dom
                cls.pictures.update(ry.images(dom, "shot"))
                said = re.search(r'<pre id="hand">(.*?)</pre>', dom, re.S)
                cls.hand.update(json.loads(html.unescape(said.group(1))) if said else {})
        finally:
            srv.stop()

    #: How many pictures a page takes.
    A_PAGE = 120

    #: Where a pond is looked at from, and what share of the picture duckweed must
    #: change. While the water hid what lay low on it it changed nothing from
    #: either; it is 0.0014 of the picture from the bank and 0.2 from over it.
    #: (Counted in pixels since V4.83. It was the bytes the picture grew by, and
    #: water with ripples in it has bytes of its own. From the bank its fronds are
    #: a pixel or two each and nearly as light as the water: 0.0018 until V4.84,
    #: and 0.0009 while they were lightened for a shade that what floats has not.)
    PONDSIDE = {"bank": ([0, 1.7, 6], 0.0011), "over": ([0, 0.75, 0.75], 0.1)}

    @staticmethod
    def _a_yards_pond(ry, planted: bool) -> dict:
        """The scene of a design with a pond, as the window opens it."""
        from src import yard_upgrade
        from src.permadesign_api import Project, query_plants
        lat, lng, m = 53.55, -113.5, 1 / 111320
        yard = Project.create("Pond", boundary=[(lat + a * 6 * m, lng + b * 10 * m)
                                                for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
        yard.place_structure("pond", lat, lng)
        weed = query_plants(query="Ivy-leaved Duckweed")[0]["id"]
        for k in range(49 if planted else 0):
            yard.place_plant(weed, lat + (k // 7 - 3) * 0.16 * m, lng + (k % 7 - 3) * 0.27 * m)
        design = yard.as_dict()
        yard_upgrade.upgrade(design)
        return ry.scene(design, 5, 7, 13)

    def test_a_duckweed_is_seen_on_a_yards_pond(self):
        """V4.75: it lay under the water of every pond a yard has. Drawn still,
        a picture it is not in is the same picture as one of the pond without it."""
        for view, (_at, share) in self.PONDSIDE.items():
            with self.subTest(view):
                self.assertEqual(self.hand[f"pond_{view}"]["now"]["plants"], 49)
                self.assertIsNone(self.hand[f"bare_{view}"]["now"])
                self.assertGreater(pixels_changed(self.pictures[f"pond_{view}"], self.pictures[f"bare_{view}"]), share)

    def test_every_picture_was_drawn(self):
        self.assertNotIn("3D viewer error", self.dom)
        for name in self.wanted:
            with self.subTest(name):
                self.assertIn(name, self.pictures)
                self.assertGreater(len(self.pictures[name]), 3000)

    def test_near_the_eye_a_plant_is_whole_and_beyond_it_is_its_cards(self):
        """V4.54: from 11 m every made plant is pictures of its whole model on
        cards and none is whole; from under a metre the plant is whole."""
        self.assertTrue(self.hand, "the probe said nothing of the made plants")
        afloat = {str(i) for i, key in enumerate(sorted(_models())) if "afloat: true" in _js(_models()[key])}
        for name in self.wanted:
            now = self.hand[name]["now"]
            with self.subTest(name):
                self.assertGreaterEqual(now["plants"], 1)
                # What floats is its light plant instead (V4.75): a card faces
                # the eye, and half of it would be under the water.
                self.assertEqual(now["cards"], 0 if name.split("__")[0] in afloat else now["plants"])
                if name.endswith("__far"):
                    self.assertEqual(now["whole"], 0)
                else:
                    self.assertGreaterEqual(now["whole"], 1)

    def test_every_sheet_of_pictures_holds_a_plant(self):
        """A sheet that is all clear is a plant that vanishes at a distance,
        and one that is all covered is a plant drawn as a square."""
        sheets = {}
        for said in self.hand.values():
            for sheet in said["sheets"] or []:
                sheets[sheet["key"]] = sheet
        self.assertGreaterEqual(len(sheets), len([c for c in _models().values() if "afloat: true" not in _js(c)]))
        for key, sheet in sheets.items():
            with self.subTest(key):
                self.assertGreater(sheet["cover"], 0.004)
                self.assertLess(sheet["cover"], 0.75)
                self.assertIn(sheet["side"], (128, 192, 256, 384))
        # V4.56: one canvas, one way of drawing them (soft where it keeps
        # several samples a pixel: the headless viewer's keeps four).
        self.assertEqual(len({sheet["soft"] for sheet in sheets.values()}), 1)


#: A mat, a wand, a tussock and a table of flowers: what a far picture gets
#: wrong shows on one of them.
FAR = ("Antennaria neglecta", "Chamaenerion angustifolium", "Festuca saximontana", "Achillea borealis")


@slow("draws four plants whole and as their far pictures in headless Chromium")
class TheFarPicturesBesideThePlants(unittest.TestCase):
    """V4.61: what a far picture ought to look like is the whole plant from the
    same place, so the two are drawn and compared (tools/hand_models/far.py),
    as a walker sees them, as a yard looked over shows them, and from above.
    With V4.60's pictures all four failed: the mat thinned to a line, the
    fireweed's leaves lay over its flowers, and up to half of what each showed
    was in the wrong place."""

    @classmethod
    def setUpClass(cls):
        sys.path[:0] = [os.path.join(ROOT, "tools", "hand_models")]
        import far
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        cls.got = far.measure(list(FAR), up=(9, 38, 88), around=(10, 135))
        cls.said = {sci: [far.verdict(row) for row in cls.got[sci]["rows"]] for sci in FAR if sci in cls.got}

    def test_the_viewer_complained_of_nothing(self):
        self.assertEqual(self.got["faults"], [])
        self.assertEqual(sorted(self.said), sorted(FAR))

    def test_the_air_was_still(self):
        """V4.67: the wind was held before each scene was handed over, and a
        scene brings its own. The fireweed was measured in mid sway, 0.14 to
        0.32 beside itself by the moment, and failed on a busy machine."""
        for sci in FAR:
            with self.subTest(sci):
                self.assertEqual(self.got[sci]["wind"], 0)

    def _each(self):
        for sci, rows in self.said.items():
            for up, row in zip((9, 38, 88), rows):
                yield f"{sci}, {up} degrees up", row

    def test_it_covers_what_the_plant_covers(self):
        for name, row in self._each():
            with self.subTest(name):
                self.assertGreater(row["cover"], 0.8, "the plant has thinned out")
                self.assertLess(row["cover"], 1.25, "the plant is drawn thicker than it is, or twice")

    def test_it_is_where_the_plant_is(self):
        for name, row in self._each():
            with self.subTest(name):
                self.assertLess(row["apart"], 0.25)

    def test_it_is_as_bright_and_of_the_same_colour(self):
        for name, row in self._each():
            with self.subTest(name):
                self.assertGreater(row["light"], 0.8)
                self.assertLess(row["light"], 1.2)
                self.assertLess(row["colour"], 20)
                self.assertGreater(row["contrast"], 0.5, "washed out: read over more of a pixel than it should be")


if __name__ == "__main__":
    unittest.main()
