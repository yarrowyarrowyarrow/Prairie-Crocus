"""
tests/test_mammal_forms.py — the night's small animals have bodies of their own (V5.49, F119;
docs/plans/V5.49-the-yard-at-night.md).

Python says which body a mammal of the catalogue has, how large it is, how it is coloured and
where it goes (``src/mammal_forms.py``); the viewer builds what it is told and moves it
(``html/scene3d/21m-mammals.js``) and knows no species. Until V5.49 one bat and one mouse stood
for all six, 20 cm long whoever it was; a mouse hopped its own length up with every step and a
bat hung in one spot over its tree.

So all six are built here by the viewer's own code under Node and measured: every number a
number, its nose ahead, as long in the tail as its row says, its feet on the ground, a bat as
wide as its span with its two skins of a wing on one line, and every word Python says read by a
builder. A runner's legs go by the ground it covers, and a copy's are its own; a bat flies a
minute round a tree and is never still, never in the crown and never up or down faster than it
may. In the live viewer (slow) one that is chosen by its name is seen all the while, its tree
behind it.

The sizes are typical ones of the field accounts the plan names, and nobody's measurement (P9);
nothing but the 3D reads them, which is held here too.
"""

import ast
import json
import math
import os
import pathlib
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import mammal_forms as M  # noqa: E402
from tests._support import parsed, run_node, skip_without_node, slow, temp_db, viewer_function  # noqa: E402

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"
_CORE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.core.js"
_CHUNKS = ("07d-figures.js", "21b-insects.js", "21m-mammals.js")

#: What the field accounts say, mm: an animal's whole length, its tail in it, and a bat's span.
#: They are named, each with its page, in the plan (*Where the sizes are from*).
WHOLE_MM = {"Peromyscus maniculatus": ((121, 222), (46, 123)),
            "Microtus pennsylvanicus": ((140, 195), (33, 64)),
            "Sorex cinereus": ((75, 125), (28, 50))}
SPAN_MM = {"Myotis lucifugus": (220, 270), "Eptesicus fuscus": (320, 350),
           "Lasionycteris noctivagans": (270, 310)}

#: What one may weigh: about a bird's, and two dozen animals are the most a yard holds.
_TRIANGLES, _DRAWINGS = 11000, 5

_TREE = {"x": 4.0, "y": -3.0, "canopy_m": 6.0, "height_m": 9.0}

_BODY = r"""
let sceneNight = false;
%(code)s
const out = { rows: [], unread: {} }, asked = new Set(), said = new Set(), v = new THREE.Vector3(); let now = '';
// A look that hears which of its words are read.
const tell = (look) => new Proxy(look, { get(t, k) { if (typeof k === 'string') asked.add(k); return t[k]; } });
const eyes = [], eyeOf = mmEye; mmEye = (P, o, t, a, r, C) => { eyes.push(inOn(o, t, a)[0].slice()); return eyeOf(P, o, t, a, r, C); };
const box = (o) => { const b = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9], t = { tris: 0, draws: 0, bad: 0 }; o.updateMatrixWorld(true);
  o.traverse((m) => { if (!m.isMesh) return; const P = m.geometry.attributes.position, I = m.geometry.index.array; t.tris += I.length / 3; t.draws++;
    for (const A of Object.values(m.geometry.attributes)) for (const q of A.array) if (!Number.isFinite(q)) t.bad++;
    for (const i of I) if (i >= P.count) t.bad++;
    for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld); ['x', 'y', 'z'].forEach((k, j) => { b[2 * j] = Math.min(b[2 * j], v[k]); b[2 * j + 1] = Math.max(b[2 * j + 1], v[k]); }); } });
  return Object.assign(t, { box: b }); };
const glow = (o) => { let n = 0, s = 0; o.traverse((m) => { if (m.isMesh) for (const x of m.geometry.attributes.aGlow.array) { s += x; n++; } }); return s / n; };
for (const [name, app] of %(apps)s) {
  now = name; for (const k of Object.keys(app.look)) { said.add(k); (out.unread[k] = out.unread[k] || name); }
  eyes.length = 0; const g = makeMammal(Object.assign({}, app, { look: tell(app.look) })), U = g.userData, row = Object.assign({ name, form: app.form, anim: U.anim, flies: U.flies || '', long: U.long, eyes: eyes.slice() }, box(g));
  sceneNight = true; row.night = glow(makeMammal(app)) / glow(g); sceneNight = false;
  if (app.form === 'bat') {
    row.wings = U.wings.map(({ pivot, sign }) => { const b = box(pivot).box; return sign > 0 ? b[1] : -b[0]; });      // how far out each reaches
    // The line a hand turns about: how near it comes to a point of either skin, all along the fifth finger.
    row.seam = U.hands.map(({ pivot }) => { const seat = pivot.parent, arm = seat.parent.children.find((c) => c.name === 'arm'), at = seat.matrix.clone().invert(), long = Math.hypot(...[0, 1, 2].map((k) => MM_WING.fifth[k] - MM_WING.wrist[k])); let worst = 0;
      for (const [mesh, M] of [[pivot.children[0], new THREE.Matrix4()], [arm, at]]) for (let q = 0; q <= 5; q++) { let near = 1e9; const P = mesh.geometry.attributes.position; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(M); near = Math.min(near, Math.hypot(v.x, v.y, v.z - long * q / 5)); } worst = Math.max(worst, near); }
      return worst; });
    row.turns = U.turns.length === 2 && U.turns.every((j, i) => j === U.hands[i].pivot);
  } else {
    // Ten of its strides over flat ground, and then it stands a second.
    const size = app.mm / 1000, dt = 1 / 60, W = row.walk = { most: 0, hind: 0, turns: 0, hop: 0, under: 0 }; g.scale.setScalar(size); let was = 0, far = 0;
    const fore = U.run.fore.rotation, hind = U.run.hind.rotation, step = U.run.pace * dt; mammalSteps(g, dt);
    for (let i = 0; i < 90; i++) { g.position.z -= step; mammalSteps(g, dt); }          // (it has come to its run)
    const from = U.run.at; W.hop = 0;
    for (; far < 10 * MAMMAL.stride * size; far += step) { g.position.z -= step; const up = mammalSteps(g, dt); W.hop = Math.max(W.hop, up / size); W.under = Math.min(W.under, up); W.most = Math.max(W.most, Math.abs(fore.x)); W.hind = Math.max(W.hind, fore.x * hind.x); if (was * fore.x < 0) W.turns++; if (fore.x) was = fore.x; }
    for (let i = 0; i < 60; i++) mammalSteps(g, dt); W.ends = Math.max(Math.abs(fore.x), Math.abs(hind.x));
    row.feet = U.turns.map((j) => { g.scale.setScalar(1); g.position.set(0, 0, 0); j.rotation.set(0, 0, 0); const b = box(j).box; return [b[2], b[0], b[1]]; });
    // One like it is a copy, and its legs are its own.
    figureMade(name, makeMammal(app)); const a = figureLike(name), b = figureLike(name); for (const o of [a, b]) { o.position.z = 0; mammalSteps(o, dt); } for (let i = 0; i < 20; i++) { a.position.z -= 0.02; mammalSteps(a, dt); mammalSteps(b, dt); }
    row.own = a.userData.run.fore !== b.userData.run.fore && a.userData.run.fore.parent === a && b.userData.run.hind.parent === b && Math.abs(a.userData.run.fore.rotation.x) + a.userData.run.on > 0.5 && b.userData.run.on < 0.01 && b.userData.run.fore.rotation.x === 0;
  }
  out.rows.push(row);
}
for (const k of asked) delete out.unread[k];
out.unsaid = [...asked].filter((k) => !said.has(k)); out.stations = Object.entries(MM_GROUND).map(([k, f]) => [k, f.S[0][0], f.S[f.S.length - 1][0]]);

// ── a minute on the wing ──
const _goesGround = () => 0; out.flights = [];
for (const [seed, hz, tree, round] of %(rounds)s) {
  const o = makeMammal(%(bat)s); o.scale.setScalar(0.24); Object.assign(o.userData.flap, { speed: hz * 2 * Math.PI / 1000 });
  const R = round.map(([x, y, h]) => ({ x, y: h, z: -y })), c = { obj: o, route: R, ri: 0, pos: new THREE.Vector3(R[0].x, R[0].y, R[0].z), wanderPh: seed, speed: 0.8, bodyR: 0.1 };
  const f = { slow: 1e9, fast: 0, climb: 0, near: 1e9, far: 0, low: 1e9, high: 0, turn: 0, tail: 0, beats: 0, hand: [0, 0], rounds: 0, still: 0 }, dt = 1 / 60; let yaw = null, way = 0, up = null, round2 = 0, was = null;
  for (let i = 0; i < 3600; i++) {
    const a = c.pos.clone(); batFlies(c, dt, 1000 + i * dt * 1000); const b = c.pos, flat = Math.hypot(b.x - a.x, b.z - a.z) / dt, from = Math.hypot(b.x - tree[0], b.z + tree[1]);
    f.slow = Math.min(f.slow, flat); f.fast = Math.max(f.fast, flat); f.climb = Math.max(f.climb, Math.abs(b.y - a.y) / dt); f.near = Math.min(f.near, from); f.far = Math.max(f.far, from); f.low = Math.min(f.low, b.y); f.high = Math.max(f.high, b.y);
    const nose = new THREE.Vector3(0, 0, -1).applyEuler(new THREE.Euler(0, o.rotation.y, 0)); f.tail = Math.max(f.tail, 1 - (nose.x * (b.x - a.x) + nose.z * (b.z - a.z)) / (flat * dt));
    if (yaw !== null) { const d = Math.atan2(Math.sin(o.rotation.y - yaw), Math.cos(o.rotation.y - yaw)); f.turn = Math.max(f.turn, Math.abs(d) / dt); } yaw = o.rotation.y;
    const at = Math.atan2(b.x - tree[0], b.z + tree[1]); if (was !== null) round2 += Math.atan2(Math.sin(at - was), Math.cos(at - was)); was = at;
    const wing = o.userData.wings[1].pivot.rotation.z * o.userData.wings[1].sign, hand = o.userData.hands[1].pivot.rotation.z * o.userData.hands[1].sign; if (up !== null && way * (wing - up) < 0) f.beats += 0.5; if (up !== null && wing !== up) way = wing - up; up = wing; f.hand = [Math.min(f.hand[0], hand), Math.max(f.hand[1], hand)];
  }
  f.rounds = Math.abs(round2) / (2 * Math.PI); out.flights.push(f);
}
console.log(JSON.stringify(out));
"""


def _mammals() -> list:
    with open(os.path.join(ROOT, "data", "fauna_master.json"), encoding="utf-8") as fh:
        return [r for r in json.load(fh) if r.get("taxon") == "mammal"]


class TestTheTable(unittest.TestCase):
    """Python's side alone."""

    def test_every_mammal_has_a_row_and_no_row_is_for_nobody(self):
        self.assertEqual(sorted(r["scientific_name"] for r in _mammals()), sorted(M.FORMS))

    def test_the_sizes_lie_in_what_the_field_accounts_say(self):
        """Every one of them was 200 mm until V5.49: a shrew's body is 60."""
        for sci, row in M.FORMS.items():
            with self.subTest(sci):
                if row["form"] == "bat":
                    low, high = SPAN_MM[sci]
                    self.assertTrue(low <= row["mm"] <= high, row["mm"])
                else:
                    tail = row["mm"] * row["look"]["tail_long"]
                    for (low, high), is_ in zip(WHOLE_MM[sci], (row["mm"] + tail, tail)):
                        self.assertTrue(low <= is_ <= high, (is_, low, high))

    def test_each_looks_itself(self):
        """Three bats, three animals of the ground, and no two in one coat."""
        looks = [M.appearance(s)["look"] for s in M.FORMS]
        self.assertEqual(len({json.dumps(look, sort_keys=True) for look in looks}), 6)
        self.assertEqual(sorted(M.appearance(s)["form"] for s in M.FORMS), ["bat"] * 3 + ["mouse", "shrew", "vole"])
        for look in looks:
            for word in re.findall(r'"(#[^"]*)"', json.dumps(look)):
                self.assertRegex(word, r"^#[0-9a-f]{6}$")

    def test_nobody_has_looked_at_it_yet(self):
        """One added to the catalogue after these is the plainest of its sort, by its name."""
        for name, form in (("Hoary Bat", "bat"), ("Prairie Vole", "vole"), ("Water Shrew", "shrew"), ("Thirteen-lined Ground Squirrel", "mouse"), ("", "mouse")):
            with self.subTest(name):
                self.assertEqual(M.appearance("Nova bestia", name)["form"], form)
        self.assertEqual(M.appearance("", "Little Brown Bat"), M.appearance("Myotis lucifugus"))

    def test_only_a_bat_flies(self):
        from src import scene_wildlife
        for sci in M.FORMS:
            row = {"taxon": "mammal", "scientific_name": sci, "common_name": sci}
            flight = scene_wildlife._flight_for(row, None)
            with self.subTest(sci):
                self.assertEqual(bool(flight), M.flies(sci))
                if flight:
                    self.assertTrue(4 < flight["true_hz"] < 12, flight)
                    self.assertEqual(flight["hz"], flight["true_hz"], "slow enough to be drawn as it is")

    def test_an_estimate_stays_out_of_the_catalogue(self):
        """P9: the table is a likeness. Nothing but the 3D reads it."""
        readers = {path.name for path in (pathlib.Path(ROOT) / "src").rglob("*.py") for node in ast.walk(parsed(path)[1])
                   if isinstance(node, (ast.Import, ast.ImportFrom)) and "mammal_forms" in " ".join([getattr(node, "module", "") or ""] + [a.name for a in node.names])}
        self.assertEqual(readers, {"scene_wildlife.py"})

    def test_the_viewer_names_no_species(self):
        code = re.sub(r"//.*", "", (_S3D / _CHUNKS[-1]).read_text(encoding="utf-8")).lower()
        for row in _mammals():
            for word in (row["common_name"], row["scientific_name"], row["scientific_name"].split()[0]):
                self.assertNotIn(word.lower(), code)


class TestWhereItGoes(unittest.TestCase):

    def _placed(self, sci, anchor, visits=(), scene=None, seed=3):
        who = {"app": M.appearance(sci)}
        visits = [anchor, *visits]
        M.place(who, anchor, visits, seed, scene or {}, [{"name": str(i)} for i in range(len(visits))])
        return who

    def test_a_bat_goes_round_its_tree_outside_the_crown(self):
        ups = set()
        for seed in range(1, 60):
            route = M.bat_round(_TREE, seed)
            self.assertEqual(route, M.bat_round(_TREE, seed), "the same every time")
            self.assertEqual(len(route), M.BAT_PLACES)
            angles = [math.atan2(y - _TREE["y"], x - _TREE["x"]) for x, y, _ in route]
            steps = [math.remainder(b - a, 2 * math.pi) for a, b in zip(angles, angles[1:] + angles[:1])]
            self.assertAlmostEqual(abs(sum(steps)), 2 * math.pi, places=2, msg="once round")
            for x, y, h in route:
                off = math.hypot(x - _TREE["x"], y - _TREE["y"]) - _TREE["canopy_m"] / 2
                self.assertTrue(M.BAT_OUT_M[0] - 0.02 <= off <= M.BAT_OUT_M[1] + 0.02, off)
                self.assertTrue(M.BAT_UP_M[0] <= h <= M.BAT_UP_M[1], h)
                ups.add(round(h, 1))
        self.assertGreater(len(ups), 25, "all as high: it goes round on a rail")

    def test_what_runs_keeps_to_the_foot_of_its_plants(self):
        """On the ground, near the plant that feeds it, and at the foot of the others."""
        grass = {"x": 1.0, "y": 2.0, "canopy_m": 0.5}
        others = [{"x": 4.0, "y": 2.0, "canopy_m": 0.5}, {"x": 1.0, "y": -3.0, "canopy_m": 0.5}]
        for seed in range(1, 40):
            who = self._placed("Peromyscus maniculatus", grass, others, seed=seed)
            self.assertEqual(len(who["route"]), M.NEAR_PLACES + 2)
            self.assertEqual({h for *_, h in who["route"]}, {0.0}, "it floats")
            self.assertEqual((who["x"], who["y"], who["h"]), tuple(who["route"][0]))
            self.assertEqual(len(who["stops"]), len(who["route"]))
            self.assertEqual([s["name"] for s in who["stops"] if s], ["0", "1", "2"], "each plant named once")
            for (x, y, _), q in zip(who["route"], [grass] * M.NEAR_PLACES + others):
                off = math.hypot(x - q["x"], y - q["y"])
                self.assertTrue(0.25 + M.NEAR_M[0] - 0.02 <= off <= 0.25 + M.NEAR_M[1] + 0.02, off)

    def test_none_of_its_places_is_in_a_pond(self):
        pond = {"surfaces": [{"kind": "water", "ring": [[-5, -5], [5, -5], [5, 1.5], [-5, 1.5]]},
                             {"kind": "bed", "ring": [[-9, -9], [9, -9], [9, 9], [-9, 9]]}]}
        reed, wet = {"x": 0.0, "y": 1.6, "canopy_m": 0.4}, {"x": 0.0, "y": -2.0, "canopy_m": 0.4}
        for seed in range(1, 40):
            for x, y, _ in self._placed("Microtus pennsylvanicus", reed, scene=pond, seed=seed)["route"]:
                self.assertFalse(-5 < x < 5 and -5 < y < 1.5, (x, y))
            alone = self._placed("Microtus pennsylvanicus", wet, scene=pond, seed=seed)
            self.assertEqual(alone["route"], [[0.0, -2.0, 0.0]], "with no dry place it has its plant's own")

    def test_a_night_yard_has_them_as_large_as_they_are(self):
        scene = _night_yard()
        them = {c["name"]: c for c in scene["animals"] if c["kind"] == "mammal"}
        self.assertGreaterEqual(set(them), {"Little Brown Bat", "Silver-haired Bat", "Masked Shrew"})
        for name, c in them.items():
            sci = next(r["scientific_name"] for r in _mammals() if r["common_name"] == name)
            with self.subTest(name):
                row, size = M.FORMS[sci], c["size"]
                self.assertEqual(c["app"], M.appearance(sci))
                self.assertAlmostEqual(size["true_m"], row["mm"] / 1000)
                self.assertEqual(size["m"], size["true_m"], "larger than life")
                self.assertEqual((size["axis"], size["what"]), ("x", "wingspan") if M.flies(sci) else ("z", "body"))
                self.assertEqual(bool(c.get("flight")), M.flies(sci))


def _night_yard() -> dict:
    """A made-up yard on a July night, with what its plants bring."""
    import datetime
    temp_db()
    from src import scene_wildlife
    from src.permadesign_api import Project, query_plants
    from src.scene_contract import build_scene
    made = Project.create("Night", boundary=[(53.5462, -113.4942), (53.5462, -113.4936), (53.5459, -113.4936), (53.5459, -113.4942)])
    for name, (lat, lng) in {"Balsam Poplar": (53.54612, -113.49410), "Trembling Aspen": (53.54612, -113.49370),
                             "Wild Strawberry": (53.54598, -113.49372)}.items():
        made.place_plant(next(p for p in query_plants(query=name) if p["common_name"] == name)["id"], lat, lng)
    scene = build_scene(made._gen.project, year=20, when=datetime.datetime(2026, 7, 21, 23, 0))
    scene["animals"] = scene_wildlife.wildlife_for_scene(scene)
    return scene


@skip_without_node
class TestTheyAreBuilt(unittest.TestCase):
    """The viewer's side, with Python's animals."""

    @classmethod
    def setUpClass(cls):
        cls.apps = [[sci, M.appearance(sci)] for sci in M.FORMS]
        code = "".join((_S3D / name).read_text(encoding="utf-8") for name in _CHUNKS)
        code += "".join(viewer_function(n, "07-wildlife.js") for n in ("flapWings", "critterHeading"))
        rounds = [[seed, hz, [_TREE["x"], _TREE["y"]], M.bat_round(_TREE, seed)] for seed, hz in ((3, 8.7), (4, 7.0), (11, 7.2), (26, 8.7))]
        cls.out = run_node("(async () => {\nconst THREE = await import(%s);\n%s\n})().catch((e) => { console.error(e); process.exit(1); });"
                           % (json.dumps(_CORE.as_uri()), _BODY % {"code": code, "apps": json.dumps(cls.apps), "rounds": json.dumps(rounds), "bat": json.dumps(M.appearance("Myotis lucifugus"))}))
        cls.rows = {r["name"]: r for r in cls.out["rows"]}

    def _each(self, *forms):
        """(its name, its row in Python's table, what was built) of every animal of these forms."""
        return [(name, M.FORMS[name], row) for name, row in self.rows.items() if not forms or row["form"] in forms]

    def test_every_word_of_a_look_is_read(self):
        self.assertEqual(self.out["unread"], {}, "said of these, and drawn on nobody")
        self.assertEqual(self.out["unsaid"], [], "a builder asks for it, and nobody has it")

    def test_every_number_is_one_and_there_are_not_too_many(self):
        for name, _, row in self._each():
            with self.subTest(name):
                self.assertEqual(row["bad"], 0)
                self.assertLessEqual(row["tris"], _TRIANGLES)
                self.assertGreater(row["tris"], 5000, "a lump again")
                self.assertLessEqual(row["draws"], _DRAWINGS)

    def test_its_nose_is_ahead_and_its_tail_behind(self):
        """The viewer turns whoever travels so that −z goes first."""
        for form, first, last in self.out["stations"]:
            self.assertEqual((first, last), (-0.5, 0.5), form)
        for name, row, is_ in self._each("mouse", "vole", "shrew"):
            with self.subTest(name):
                x0, x1, y0, y1, z0, z1 = is_["box"]
                self.assertTrue(-0.56 < z0 < -0.49, z0)
                self.assertAlmostEqual(z1, 0.455 + row["look"]["tail_long"], delta=0.04)
                self.assertLess(y1, 0.62)
                self.assertLess(abs(x0 + x1) / (x1 - x0), 0.1, "all to one side")
        for name, row, is_ in self._each("bat"):
            with self.subTest(name):
                x0, x1, y0, y1, z0, z1 = is_["box"]
                body = row["look"]["body"]
                self.assertTrue(-0.58 * body < z0 < -0.49 * body, z0)
                self.assertAlmostEqual(z1, 0.47 * body + row["look"]["tail"], delta=0.04)

    def test_an_eye_to_each_side(self):
        for name, row, is_ in self._each():
            with self.subTest(name):
                long = row["look"]["body"] if row["form"] == "bat" else 1
                (ax, ay, az), (bx, by, bz) = is_["eyes"]
                for one, other in ((ax, -bx), (ay, by), (az, bz)):
                    self.assertAlmostEqual(one, other, places=5)
                self.assertGreater(abs(ax), 0.02 * long)
                self.assertLess(az, -0.3 * long, "its eyes are not in its head")

    def test_its_feet_are_on_the_ground(self):
        """A mouse floated 2 to 8 cm over it until V5.49."""
        for name, _, row in self._each("mouse", "vole", "shrew"):
            with self.subTest(name):
                self.assertEqual(len(row["feet"]), 2)
                for low, left, right in row["feet"]:
                    self.assertTrue(-0.02 < low < 0.01, low)
                    self.assertTrue(left < -0.04 and right > 0.04, "a leg to each side")
                self.assertGreater(row["box"][2], -0.03, "something of it is under the ground")

    def test_its_legs_go_by_the_ground_it_covers(self):
        for name, look, row in self._each("mouse", "vole", "shrew"):
            with self.subTest(name):
                walk = row["walk"]
                self.assertAlmostEqual(walk["turns"], 20, delta=1, msg="ten strides are twenty swings")
                self.assertTrue(0.6 < walk["most"] < 0.8, walk["most"])
                self.assertLessEqual(walk["hind"], 1e-9, "fore and hind go the same way")
                self.assertAlmostEqual(walk["hop"], look["look"]["hop"], delta=0.02)
                self.assertEqual(walk["under"], 0)
                self.assertLess(walk["ends"], 0.01, "it stands, and its legs go on")
                self.assertTrue(row["own"], "a copy walks with the first one's legs")

    def test_a_bat_is_as_wide_as_its_span(self):
        for name, _, row in self._each("bat"):
            with self.subTest(name):
                self.assertEqual(len(row["wings"]), 2)
                self.assertAlmostEqual(row["wings"][0], row["wings"][1], delta=0.005)
                self.assertAlmostEqual(sum(row["wings"]), 1, delta=0.02)
                self.assertEqual((row["long"]["x"], row["flies"], row["anim"]), (1, "bat", "flier"))

    def test_the_two_skins_of_a_wing_never_part(self):
        """Both lie on the line the hand turns about, from the wrist to the tip of its fifth finger."""
        for name, _, row in self._each("bat"):
            with self.subTest(name):
                self.assertTrue(row["turns"], "a hand that is no joint stands still")
                self.assertEqual(len(row["seam"]), 2)
                for worst in row["seam"]:
                    self.assertLess(worst, 0.016)

    def test_they_are_found_in_the_dark(self):
        for name, _, row in self._each():
            with self.subTest(name):
                self.assertGreater(row["night"], 2)
        for name, _, row in self._each("bat"):
            with self.subTest(name):
                self.assertGreater(row["night"], 4, "black before a black sky")

    def test_a_bat_flies_on(self):
        for f in self.out["flights"]:
            with self.subTest(f):
                self.assertGreater(f["slow"], 2, "it stopped")
                self.assertLess(f["fast"], 4.5)
                self.assertLess(f["climb"], 1.55, "it goes up like a lift")
                self.assertLess(f["turn"], 3.6)
                self.assertLess(f["tail"], 0.02, "not nose first")

    def test_it_stays_by_its_tree_and_out_of_the_crown(self):
        for f in self.out["flights"]:
            with self.subTest(f):
                self.assertGreater(f["near"], _TREE["canopy_m"] / 2)
                self.assertLess(f["far"], _TREE["canopy_m"] / 2 + M.BAT_OUT_M[1] + 1.5)
                self.assertGreater(f["rounds"], 4, "a minute, and it has not been round")
                self.assertGreater(f["low"], 1.2)
                self.assertLess(f["high"], M.BAT_UP_M[1] + 0.5)
                self.assertGreater(f["high"] - f["low"], 1, "on a rail")

    def test_its_wings_beat_as_often_as_they_are_told_and_its_hands_come_after(self):
        for f, hz in zip(self.out["flights"], (8.7, 7.0, 7.2, 8.7)):
            with self.subTest(hz):
                self.assertAlmostEqual(f["beats"], 60 * hz, delta=12)
                self.assertTrue(-1.05 < f["hand"][0] < -0.8, "folded by half a right angle as the arm is lifted")
                self.assertTrue(0.15 < f["hand"][1] < 0.3, "and spread as it comes down")


_COMES = r"""
for (const name of sc.who) {
  click(name); const c = animal(name), trunk = sc.trunks[name], row = { name, rows: [], jump: 0, went: 0 };
  for (let k = 0; k < 12; k++) {
    let eye = null, was = c.obj.position.clone(); const secs = k ? 0.8 : 2.4;
    for (let i = 0; i < secs * 30; i++) { await follow(0.034); if (eye && k) row.jump = Math.max(row.jump, eye.distanceTo(camera.position)); eye = camera.position.clone(); row.went += was.distanceTo(c.obj.position); was = c.obj.position.clone(); }
    draw(); const q = c.obj.position.clone().project(camera), from = (p) => (trunk ? Math.hypot(p.x - trunk[0], p.z + trunk[1]) : 0);
    row.rows.push({ seen: seen(c.obj), far: far(c), off: Math.max(Math.abs(q.x), Math.abs(q.y)), over: camera.position.y - terrainHeightAt(camera.position.x, -camera.position.z, lastTerrain), out: from(camera.position) - from(c.obj.position) });
  }
  row.follows = following(); out.rows.push(row);
}
return out;
"""


@slow("a yard at night in the real viewer")
class TestComeToIt(unittest.TestCase):
    """One that is chosen by its name. A bat was come to from above until V5.49, and its own tree went by before the eye
    at every round: none of it was to be seen at some moments, and half of it at the most."""

    @classmethod
    def setUpClass(cls):
        from tests import test_come_to_it
        from tests.test_quick_scene import _BUILT, _PAGE
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import render_yard as ry
        from src import garden_list
        from src.scene_dossier import build_dossier
        scene = _night_yard()
        scene["cards"], scene["garden"] = build_dossier(scene), garden_list.build(scene)
        scene["who"] = [c["name"] for c in scene["animals"] if c["kind"] == "mammal"]
        where = {p["plant_id"]: [p["x"], p["y"]] for p in scene["plants"]}
        scene["trunks"] = {c["name"]: where[c["on_id"]] for c in scene["animals"] if c["app"].get("form") == "bat"}
        srv = ry.Server({"/__yard/yard.json": scene, "/__yard/come.js": (_BUILT + test_come_to_it._THE_YARD + _COMES).encode(), "/__come.html": (_PAGE % ("", "come")).encode()})
        try:
            cls.said = ry.run_live(srv, "__come.html")
        finally:
            srv.stop()
        cls.rows = {r["name"]: r for r in (cls.said.get("out") or {}).get("rows") or []}
        cls.trunks = scene["trunks"]

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_it_is_in_the_middle_and_near(self):
        self.assertGreaterEqual(len(self.rows), 3)
        for name, row in self.rows.items():
            with self.subTest(name):
                self.assertTrue(row["follows"])
                self.assertGreater(row["went"], 20 if name in self.trunks else 2, "it stood still: this proves nothing")
                for r in row["rows"]:
                    self.assertLess(r["off"], 0.5)
                    self.assertLess(r["far"], 3)
                    self.assertGreater(r["over"], 0.25)

    def test_its_tree_does_not_hide_a_bat(self):
        self.assertEqual(len(self.trunks), 2)
        for name in self.trunks:
            with self.subTest(name):
                self.assertGreater(min(r["seen"] for r in self.rows[name]["rows"]), 0.8)
                self.assertGreater(min(r["out"] for r in self.rows[name]["rows"]), 0, "the eye is between it and its tree")

    def test_a_shrew_is_seen_most_of_the_time(self):
        """(It goes under the leaves of its strawberry, as it should.)"""
        seen = sorted(r["seen"] for r in self.rows["Masked Shrew"]["rows"])
        self.assertGreater(seen[len(seen) // 3], 0.5, seen)

    def test_the_eye_glides(self):
        for name, row in self.rows.items():
            with self.subTest(name):
                self.assertLess(row["jump"], 0.4, "in a thirtieth of a second")


if __name__ == "__main__":
    unittest.main()
