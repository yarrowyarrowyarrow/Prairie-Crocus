"""
tests/test_twining.py — a woody vine at life size (V4.69, F369).

``html/scene3d/22-vines.js`` says where a vine's stems run, and
``22j-twining.js`` lays on them what a shrub's crown is made of: leafy branch
ends of the vine's own, built leaf by leaf at true size, with the vine's
flowers and fruit (``22w-climbers.js``) at the ends of its shoots.

Under Node, on the real chunks:

* which vines are drawn this way: a woody one whose leaves somebody has read,
  and nothing drawn by rule or on graphics that cannot take the pictures;
* a vine is built in the frame of what it climbs, whatever that frame is: the
  same vine in the same place, so that it sways with its host and not beside it;
* as many shoots as the ground it covers asks for, on the side it is on;
* what flowers is what stands out to the light, not the foot of the climb;
* on the ground it lies on the ground, uphill and down.

With ``--all`` the real viewer draws both vines (``html/part_probe.html``): the
climbing one in its host's frame, each flower on the end of one of the vine's own
shoots, moving with the leaves it sits among; a herbaceous vine and one drawn by
rule as they were. How it LOOKS is the owner's to judge (docs/OWNER_CHECKS.md).
"""

import html as _html
import json
import math
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from tests._support import run_node, skip_without_node, slow  # noqa: E402
from tests.test_woody_parts import _CORE, _MODULE, _catalogue, _js, _models  # noqa: E402
from tests.test_woody_sprays import _builder, _function  # noqa: E402

#: The vines with a row of their own in TWINERS: (species, months it is drawn in below).
VINES = {"Lonicera dioica": (6, 9, 1), "Clematis occidentalis": (5, 8), "Clematis ligusticifolia": (7, 9)}


def _key(sci):
    return " ".join(sci.split()[:2]).lower()


def _layer():
    """The vines' chunks and what they stand on, with the vendored three.js
    and no viewer."""
    code = _builder()
    start = code.index(_MODULE)
    code = code[:start] + code[code.index("};\n", start) + 3:]
    leafy, wood = _js("03c-leafy.js"), "03d-woody.js"
    small = leafy[leafy.index("// ── a geometry being written"):leafy.index("// A simple leaf's half-width")]
    bark = "".join(_function("02f-bark.js", name) for name in ("_bkAcross", "woodStrip"))
    return (code + "const WOOD_STRIP = 2, woodStart = () => 0, woodGirths = () => 1, woodFrame = () => {};\n"
            + small + bark + "".join(_function(wood, name) for name in ("woodySites", "woodyWears", "_wdGeometry"))
            + _js("22-vines.js") + _js("22j-twining.js"))


def _run(body):
    return run_node("(async () => {\nconst THREE = await import(%s);\n%s\n%s\n})()"
                    ".catch((e) => { console.error(e); process.exit(1); });" % (json.dumps(_CORE.as_uri()), _layer(), body))


#: A shrub 3 m tall and as wide, drawn turned and stretched, and a vine planted at its edge.
_CLIMB = """
let reads = true, can = true;
globalThis.vineReadFor = () => (reads ? 'climbing' : null);
globalThis.woodySpraysCan = () => can;
globalThis.qn = (n) => n;
const plant = (species, more) => Object.assign({ species, genus: species.split(' ')[0], x: 2.9, y: 0.6, foliage_type: 'deciduous',
  leaf_size_cm: 6, leaf_shape: 'elliptic', leaf_arrangement: 'opposite' }, more);
const host = { x: 2, z: -0.9, gy: 0.4, sxz: 1, sy: 3, rotY: 0, R: 1.5, geos: [] };
const seat = { habit: 'climbing', height_m: 2.5, canopy_m: 1.5, support: { canopy_m: 3, toward: [0.95, -0.3] } };
// A vine on `host`, built in the frame `W`; its leaves' corners and its sites as they stand in the yard.
function climb(species, W, seed, leaf) {
  const p = plant(species, Object.assign({ drawn: seat }, leaf)), own = twinerFor(p), rng = mulberry32(seed);
  const paths = _climbPaths(p, p.drawn, host, host.gy, rng, own.lay);
  paths.climbing = true;
  own.floor = host.gy + 0.3 * 2.5; own.top = 2.5;
  for (const pa of paths) pa.low = pa.pts.map((q) => q.y < host.gy + own.bare * 2.5);
  const g = twineGeo(own, paths, W, rng, null);
  const M = new THREE.Matrix4().compose(new THREE.Vector3(W.x, W.gy, W.z),
    new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), W.rotY), new THREE.Vector3(W.sxz, W.sy, W.sxz));
  const v = new THREE.Vector3(), out = (x, y, z) => v.set(x, y, z).applyMatrix4(M).toArray();
  const P = g.leaves.getAttribute('position'), corners = [];
  for (let i = 0; i < P.count; i++) corners.push(out(P.getX(i), P.getY(i), P.getZ(i)));
  const S = g.stems.getAttribute('position'), wood = [];
  for (let i = 0; i < S.count; i++) wood.push(out(S.getX(i), S.getY(i), S.getZ(i)));
  return { corners, wood, sites: g.leaves.userData.sites.map((s) => [out(s.x, s.y, s.z), out(s.fx, s.fy, s.fz), s.len]),
           facts: g.leaves.userData.woody, area: paths.area, paths: paths.length, floor: own.floor, cover: own.cover, most: own.most,
           segments: paths.reduce((n, pa) => n + pa.pts.length - 1, 0) };
}
"""


@skip_without_node
class WhichVines(unittest.TestCase):

    def test_a_vine_with_numbers_of_its_own_is_a_vine_with_leaves_and_a_model(self):
        """A renamed species would leave its row unread. Each has its leaves
        (22c-leafrows.js), its bark (22e-woodybark.js) and its flowers and fruit
        (22w-climbers.js)."""
        rows, models = _catalogue(), _models()
        code = _js("22j-twining.js")
        table = code[code.index("const TWINERS = {"):]
        keys = re.findall(r"^  '([a-z]+ [a-z-]+)': \{", table[:table.index("};")], re.M)
        self.assertEqual(sorted(keys), sorted(_key(sci) for sci in VINES))
        for key in keys:
            with self.subTest(key):
                self.assertEqual(rows[key]["plant_type"], "vine")
                self.assertNotEqual(rows[key].get("foliage_type"), "herbaceous")
                self.assertIn(key, models)
                self.assertIn(f"'{key}': {{", _js("22c-leafrows.js"))
                self.assertIn(f"'{key}': {{", _js("22e-woodybark.js"))

    def test_what_is_drawn_this_way_and_what_is_not(self):
        got = _run(_CLIMB + """
const is = (p) => { const own = twinerFor(p); return own && { L: own.L, cover: own.cover, row: own.row.key, end: own.end }; };
const out = { named: is(plant('lonicera dioica')), other: is(plant('celastrus scandens', { leaf_size_cm: 9 })),
              rule: is(plant('lonicera dioica', { by_rule: true })), soft: is(plant('lathyrus venosus', { foliage_type: 'herbaceous' })),
              none: is(null) };
can = false; out.cannot = is(plant('lonicera dioica'));
can = true; reads = false; out.unread = is(plant('lonicera dioica'));
console.log(JSON.stringify(out));""")
        self.assertAlmostEqual(got["named"]["L"], 0.06)
        self.assertEqual(got["named"]["row"].split("|")[0], "lonicera dioica")
        self.assertIsNotNone(got["other"], "any woody vine somebody has read, by its genus's leaves or its outline's")
        self.assertAlmostEqual(got["other"]["L"], 0.09)
        for what in ("rule", "soft", "none", "cannot", "unread"):
            with self.subTest(what):
                self.assertIsNone(got[what], "these keep their painted shoots (22b-vineleaves.js)")


@skip_without_node
class AVineOnAShrub(unittest.TestCase):
    got = None

    @classmethod
    def setUpClass(cls):
        rows = _catalogue()
        # Each with its own leaf: how many shoots cover a side follows from its size.
        leaves = {_key(sci): {k: rows[_key(sci)][k] for k in ("leaf_size_cm", "leaf_shape", "leaf_arrangement")} for sci in VINES}
        cls.got = _run(_CLIMB + """
const out = {};
for (const [sp, leaf] of Object.entries(%s)) out[sp] = { plain: climb(sp, Object.assign({}, host, { sy: 1 }), 5, leaf),
                                 turned: climb(sp, Object.assign({}, host, { sxz: 1.7, sy: 3.1, rotY: 0.9 }), 5, leaf) };
console.log(JSON.stringify(out));""" % json.dumps(leaves))

    def test_it_is_the_same_vine_whatever_frame_its_host_was_drawn_in(self):
        """It is written in its host's units and placed by its host's matrix,
        so the wind moves the two as one. Turned the wrong way it would stand
        round the far side of its host; stretched, off its surface."""
        for key, g in self.got.items():
            plain, turned = g["plain"], g["turned"]
            self.assertEqual(len(plain["corners"]), len(turned["corners"]))
            self.assertGreater(len(plain["corners"]), 400)
            with self.subTest(key):
                off = max(math.dist(a, b) for a, b in zip(plain["corners"], turned["corners"]))
                self.assertLess(off, 1e-5)
                off = max(math.dist(a[k], b[k]) for a, b in zip(plain["sites"], turned["sites"]) for k in (0, 1))
                self.assertLess(off, 1e-5, "a flower's place on it")

    def test_as_many_shoots_as_the_side_it_covers_asks_for(self):
        for key, g in self.got.items():
            for frame, v in g.items():
                with self.subTest(f"{key} {frame}"):
                    asked, shoots = v["facts"]["asked"], v["facts"]["shoots"]
                    self.assertLess(asked, v["most"])
                    self.assertAlmostEqual(shoots, asked, delta=max(2, 0.03 * asked))
                    self.assertEqual(len(v["corners"]), 4 * shoots)
                    self.assertEqual(v["facts"]["stemTriangles"], 2 * v["segments"], "a stem is strips")
                    self.assertLess(v["facts"]["triangles"], 6000)

    def test_it_clothes_the_side_it_stands_on_and_hangs_on_the_surface(self):
        """The host's crown here is an ellipsoid 1.5 m across from its axis; the
        vine was planted at (2.9, 0.6), which is its east side."""
        for key, g in self.got.items():
            v = g["turned"]
            with self.subTest(key):
                east = sum(1 for c in v["corners"] if c[0] > 2)
                self.assertGreater(east, 0.95 * len(v["corners"]))
                proud = []
                for c in v["corners"]:
                    up = (c[1] - 0.4) / 3 * 2 - 1
                    if c[1] > v["floor"] and abs(up) < 0.8:
                        proud.append(math.hypot(c[0] - 2, c[2] + 0.9) - 1.5 * math.sqrt(1 - up * up))
                self.assertGreater(min(proud), -0.35, "a leaf inside the shrub")
                self.assertLess(max(proud), 0.6, "a leaf out in the air")

    def test_what_flowers_stands_out_to_the_light(self):
        for key, g in self.got.items():
            v = g["turned"]
            with self.subTest(key):
                self.assertGreater(len(v["sites"]), 0.35 * v["facts"]["shoots"])
                self.assertLess(len(v["sites"]), v["facts"]["shoots"])
                for end, foot, long in v["sites"]:
                    self.assertGreater(end[1], v["floor"] - 0.35)
                    self.assertGreater(long, 0.005)
                out = [math.hypot(e[0] - 2, e[2] + 0.9) - math.hypot(f[0] - 2, f[2] + 0.9) for e, f, _long in v["sites"]]
                self.assertGreater(sum(1 for d in out if d > 0) / len(out), 0.7, "most point away from what it climbs")


@skip_without_node
class AVineOnTheGround(unittest.TestCase):

    def test_it_lies_on_a_slope_as_on_the_level(self):
        """Its cards are laid by the height of the ground under each shoot's
        foot: built level, half of it was under a bank."""
        got = _run(_CLIMB + """
const out = {};
for (const slope of [0, 0.25]) {
  globalThis.terrainHeightAt = (x, y) => 1 + slope * (x + y);
  const p = plant('lonicera dioica', { drawn: { habit: 'sprawling', height_m: 0.3, canopy_m: 1.5 } }), own = twinerFor(p), rng = mulberry32(3);
  const paths = _sprawlPaths(p, p.drawn, rng, {}), gy = terrainHeightAt(p.x, p.y), W = twineFrame(p, null, gy);
  own.floor = -Infinity; own.top = 0.3;
  const g = twineGeo(own, paths, W, rng, (x, z) => terrainHeightAt(x, -z)), P = g.leaves.getAttribute('position'), over = [];
  for (let i = 0; i < P.count; i++) over.push(P.getY(i) + W.gy - terrainHeightAt(P.getX(i) + W.x, -(P.getZ(i) + W.z)));
  over.sort((a, b) => a - b);
  out[slope] = { low: over[0], under: over.filter((y) => y < -0.03).length / over.length, high: over[over.length - 1], shoots: g.leaves.userData.woody.shoots,
                 sites: g.leaves.userData.sites.length };
}
console.log(JSON.stringify(out));""")
        for slope, v in got.items():
            with self.subTest(slope):
                self.assertGreater(v["shoots"], 20)
                self.assertEqual(v["sites"], v["shoots"], "every shoot of it is in the light")
                self.assertLess(v["high"], 0.75, "it is a low tangle")
                self.assertLess(v["under"], 0.02 if slope == "0" else 0.12, "a corner of a card in the turf")
                self.assertGreater(v["low"], -0.12)


@skip_without_node
class ASoftVineMadeByHand(unittest.TestCase):
    """A vetch or a peavine is a whole plant that stands at its own root
    (15zo-peas.js), so it climbs by leaning (V4.78). The owner's rule of V2.89,
    "Vines should climb adjacent plant but only if it is a tree or shrub", is
    what ``src/vine_habit.py`` decides; this is how far over it goes to do it."""

    #: A shrub 1.2 m tall, 1.4 m across at its foot and 1 m at its top, and a
    #: tree whose leaves begin at 5 m.
    _HOSTS = """
globalThis.terrainHeightAt = () => 0.5;
const round = (r1, r0, h, y) => new THREE.CylinderGeometry(r1, r0, h, 48, 16, true).translate(0, y, 0);
const shrub = { x: 2, y: 1, plant_type: 'shrub' }, tree = { x: -4, y: 1, plant_type: 'tree' }, all = [shrub, tree];
const support = (i, w) => ({ index: i, x: all[i].x, y: all[i].y, height_m: 1, canopy_m: w, toward: [1, 0] });
noteVineHost(shrub, [round(0.5, 0.7, 1, 0.5)], 2, 0.5, -1, 1, 1.2, 0.3);
noteVineHost(tree, [round(0.015, 0.02, 0.6, 0.3), round(0.45, 0.45, 0.4, 0.8)], -4, 0.5, -1, 6, 8, 0);
const on = (i, away, tall, turn = 0) => {
  const x = all[i].x + away * Math.cos(turn), y = all[i].y + away * Math.sin(turn);
  const over = vineLean({ drawn: { habit: 'climbing', support: support(i, 1.4) } }, tall, x, y, all, {});
  return over && [Math.hypot(x + over[0] - all[i].x, y - over[1] - all[i].y), Math.atan2(y - over[1] - all[i].y, x + over[0] - all[i].x), over];
};
"""

    def test_its_upper_half_lies_on_the_shrub_from_wherever_it_is_rooted(self):
        got = _run(self._HOSTS + """
const out = [];
for (const away of [0.25, 0.7, 0.95, 1.2]) for (const turn of [0, 1.1, 3.0]) {
  const g = on(0, away, 0.9, turn);
  // How far out it is, and how far its leaves should be, three quarters of the way up: the shrub is 0.575 m there.
  out.push([away, turn, g && away + (g[0] - away) * 0.75, 0.575 * (1 + VINE_PROUD) + VINE_PROUD_M, g && g[1]]);
}
console.log(JSON.stringify(out));""")
        self.assertEqual(len(got), 12)
        for away, turn, at, face, bearing in got:
            with self.subTest(away=away, turn=turn):
                self.assertIsNotNone(at, "within its reach")
                self.assertAlmostEqual(at, face, delta=0.06)
                self.assertAlmostEqual(bearing, turn, delta=0.02, msg="on its own side of it")

    def test_what_is_past_its_reach_it_does_not_go_to(self):
        """From under the edge of a tree a vetch's top would go four metres
        over to the trunk. It lies down, as one with nothing beside it does."""
        got = _run(self._HOSTS + """
const plain = vineLean({ drawn: { habit: 'sprawling' } }, 0.9, 2.9, 1, all, {}), none = vineLean({}, 0.9, 2.9, 1, all, {});
console.log(JSON.stringify({ far: on(0, 2.4, 0.9), tree: on(1, 2.6, 0.9), trunk: on(1, 0.5, 0.9), young: on(0, 1.1, 0.1), plain, none }));""")
        self.assertIsNone(got["far"])
        self.assertIsNone(got["tree"])
        self.assertIsNotNone(got["trunk"], "one planted at the trunk leans on it")
        self.assertIsNone(got["young"], "one that has only come up")
        self.assertIsNone(got["plain"])
        self.assertIsNone(got["none"])

    def test_the_layer_leans_each_of_its_meshes_and_lays_the_rest_down(self):
        """The light plant is the shadow and the handle, the card the picture,
        and the whole one near the eye takes the light one's matrix."""
        code = _js("15j-byhand.js")
        body = code[code.index("function buildHandLayer("):code.index("// The whole plants of one bucket")]
        self.assertIn("if (over) for (const mesh of Object.values(b.far)) _hdLean(mesh, idx, over);", body)
        self.assertIn("card.instanceMatrix.array.set(b.ref.instanceMatrix.array);", _js("15ia-handcards.js"),
                      "the picture, which may come later (V4.95), leans as the light one does")
        kinds = code[code.index("function handBuckets("):code.index("function buildHandLayer(")]       # (which a thread is asked by too: V4.86)
        self.assertLess(kinds.index("p = handLaid(p)"), kinds.index("model.stage(p, month)"),
                        "it is laid down before its stage is chosen")
        laid = code[code.index("function handLaid("):code.index("function handBuckets(")]
        self.assertIn("{ habit: 'sprawling' }", laid)
        # What a month is made of is asked before its shrubs stand, so before
        # anybody knows whether this one reaches: it is made ready both ways (V4.88).
        self.assertIn("if (either) list = list.concat(list.filter(handClimbs).map(handLaid));", kinds)
        self.assertIn("handLayerSteps(byHand, month, year, terrain, scenePlants)", _js("04-quality.js"),
                      "the host is found among the scene's own plants")


@slow("the real viewer in headless Chromium, three vines on a shrub and on the ground")
class TheVinesInTheRealViewer(unittest.TestCase):
    got = None

    @classmethod
    def setUpClass(cls):
        import model_references as mr
        import render_yard
        from tests.test_scene3d_render import fail_on_viewer_errors
        render_yard.use_throwaway_database()
        rows = {r["scientific_name"]: r for r in _catalogue().values()}
        scenes = {}

        def add(name, sci, month, by_rule=False, alone=True):
            """The vine on its dogwood and one on open ground. ``alone``: the
            dogwood drawn by rule, so that every part in the scene is a vine's."""
            scene = mr.scene_for(rows[sci], 0, month, by_rule=by_rule)
            for plant in scene["plants"]:
                plant["woody_kind"] = "female"      # (a vine of two sexes: the one whose silk outlasts the flowers)
            if alone:
                scene["plants"][0]["by_rule"] = True
            scenes[name] = scene

        for sci, months in VINES.items():
            for month in months:
                add(f"{sci}|{month}", sci, month)
        add("both", "Lonicera dioica", 6, alone=False)
        add("rule", "Lonicera dioica", 6, by_rule=True)
        # The catalogue's three herbs that climb are made by hand since V4.78
        # (15zo-peas.js), so the soft vine is one it does not hold, on a row of theirs.
        rows["Lathyrus palustris"] = dict(rows["Lathyrus venosus"], scientific_name="Lathyrus palustris")
        add("soft", "Lathyrus palustris", 6)
        try:
            server = render_yard.Server({"/__yard/job.json": {"scenes": scenes, "models": {}}})
        except OSError as exc:
            raise unittest.SkipTest(f"cannot bind a local port: {exc}")
        try:
            dom = render_yard.run_probe(server.url("part_probe.html?job=/__yard/job.json"),
                                        budget_ms=40000 + 5000 * len(scenes), timeout=600)
        except (OSError, RuntimeError, Exception) as exc:    # noqa: BLE001
            server.stop()
            raise unittest.SkipTest(f"Chromium would not run headlessly: {exc}")
        server.stop()
        fail_on_viewer_errors(dom)
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        if not match:
            raise unittest.SkipTest("the probe never reported: no WebGL in this environment")
        cls.got = json.loads(_html.unescape(match.group(1)))["scenes"]

    def _vines(self):
        return [(name, row) for name, row in self.got.items() if "|" in name]

    def test_it_is_drawn_in_the_frame_of_what_it_climbs(self):
        """[x, foot, z, across, up, turn] of the matrix each plant is placed by."""
        for name, row in self._vines():
            host, climbing, lying = row["frames"]
            with self.subTest(name):
                self.assertEqual(climbing, host)
                self.assertGreater(host[4], 1.5, "the host's own size, not a metre")
                self.assertEqual(lying[3:], [1, 1, 0])
                self.assertAlmostEqual(lying[0], -3.45, places=2)

    def test_its_flowers_and_fruit_are_on_its_own_shoots(self):
        for name, row in self._vines():
            key, seats = _key(name.split("|")[0]), row["seats"]
            with self.subTest(name):
                self.assertEqual(row["drawn"]["vine"], 2)
                self.assertEqual(row["drawn"]["vine_stem"], 2)
                self.assertEqual({k["key"].split("/")[0] for k in seats["kinds"]}, {key})
                self.assertGreater(seats["parts"], 20)
                self.assertLess(seats["off"], 1e-4)
                self.assertLess(seats["turned"], 2e-3)
                self.assertGreaterEqual(seats["size"][0], 0.85, "true size")
                self.assertLessEqual(seats["size"][1], 1.16)
                self.assertEqual(len(seats["plants"]), 2, "the one that climbs and the one on the ground")

    def test_they_move_with_the_vines_own_leaves(self):
        for name, row in self._vines():
            wind = row["wind"]
            with self.subTest(name):
                for kind in ("leaf", "picture", "part"):
                    self.assertIsNotNone(wind[kind], f"the {kind}'s speck was not seen")
                leaf = wind["leaf"]
                self.assertGreater(math.hypot(leaf[0], leaf[1]), 3, "nothing moved: nothing was tested")
                for kind in ("picture", "part"):
                    self.assertLess(math.hypot(wind[kind][0] - leaf[0], wind[kind][1] - leaf[1]), 1.5)

    def test_the_vine_and_its_host_flower_side_by_side(self):
        kinds = {k["key"].split("/")[0] for k in self.got["both"]["seats"]["kinds"]}
        self.assertEqual(kinds, {"cornus sericea", "lonicera dioica"})
        self.assertLess(self.got["both"]["seats"]["off"], 1e-4)

    def test_by_rule_and_a_vine_that_dies_down_are_the_general_layers(self):
        for name in ("rule", "soft"):
            row = self.got[name]
            with self.subTest(name):
                self.assertEqual(row["drawn"]["vine"], 2)
                self.assertNotIn("part_picture", row["drawn"])
                self.assertGreater(row["drawn"].get("bloom_card", 0), 0)


if __name__ == "__main__":
    unittest.main()
