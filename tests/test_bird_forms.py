"""
tests/test_bird_forms.py — every bird has a body and feathers of its own (V5.38, F118;
docs/plans/V5.38-birds-with-feathers.md).

Python says how a bird is built and coloured (``src/bird_forms.py`` and
``src/bird_plumage.py``), by its scientific name; the viewer builds and paints what it says
(``html/scene3d/21i-birdplumage.js`` to ``21k-birds.js``) and knows no species. So the
catalogue's birds are all built here by the viewer's own code under Node, and a plain one of
each build besides, and the build listens:

* whatever Python says of a bird that no builder reads,
* whatever a builder asks for that no bird has,

and each is a failure with the word in it. What was built is measured: every number a number,
as wide as its span, as long as its row says, feet on what it stands on and nothing under
them, a grip on the twig, an eye on each side and in front, a bill that points ahead and is
its foremost point, wings that lie close when they are folded, left and right alike, no
triangle torn from one feather to another, and no more triangles than a bird is worth.

The lengths a row gives are typical ones of the field guides, recalled and nobody's
measurement (P9); nothing but the 3D reads them, which is held here too.
"""

import json
import os
import pathlib
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import bird_body_plan as BP  # noqa: E402
from src import bird_forms, bird_plumage  # noqa: E402
from tests._support import run_node, skip_without_node, viewer_function  # noqa: E402

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"
_CORE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.core.js"

#: In the order the page loads them.
_CHUNKS = ("07d-figures.js", "21b-insects.js", "21i-birdplumage.js", "21j-birdbody.js", "21k-birds.js")

#: What one may weigh, at rest and in the air: about an insect's, and two dozen animals are
#: the most a yard holds.
_TRIANGLES, _DRAWINGS = 9000, 5

#: Field-guide lengths, bill tip to tail tip, cm: the Cornell Lab's and Sibley's ranges as
#: recalled in the session that wrote them (V2.97), since the Cornell site is outside its
#: network. That is the standing of the catalogue's own wingspans (bird_morphology,
#: ``verified = 0``). Until V2.97 every bird was drawn at 2 to 3 times its length. Two to a
#: build where the catalogue has two; tests/test_accuracy_render.py measures them as drawn.
PUBLISHED_LENGTH_CM = {
    "American Robin": (20, 28),
    "Black-capped Chickadee": (12, 15),
    "Blue Jay": (25, 30),
    "Downy Woodpecker": (14, 18),
    "Northern Flicker": (28, 31),
    "Ruby-throated Hummingbird": (7, 9),
    "Red-tailed Hawk": (45, 65),
    "Merlin": (24, 30),
    "Great Horned Owl": (46, 63),
    "Ruffed Grouse": (43, 50),
    "Willow Ptarmigan": (35, 44),
    "Northern Shoveler": (44, 51),
    "Snow Goose": (69, 83),
    "Sandhill Crane": (80, 120),
}
#: A crane is seen standing: about a metre tall, 0.8 to 1.2 m by race.
PUBLISHED_STANDING_CM = {"Sandhill Crane": (80, 120)}
#: Room round a published range where a bird is measured along one line only, as
#: tests/test_accuracy_render.py does in the viewer (a hummingbird hangs bent in the air).
SLACK = 0.1

_BODY = r"""
const _PERCH_PITCH = 0.45, sceneNight = false;
%(code)s
const unread = {}, asked = new Set(), said = new Set(), rows = []; let now = '';
// A look that hears which of its words are read, and which it has not: each once, for a painter asks at every dot.
const tell = (v, path) => {
  if (Array.isArray(v)) return v.some((x) => x && typeof x === 'object' && !Array.isArray(x)) ? v.map((x) => tell(x, path)) : v;
  if (!v || typeof v !== 'object') return v;
  const is = (k, x, seen) => { Object.defineProperty(o, k, { value: x, enumerable: seen, configurable: true, writable: true }); return x; };
  const o = Object.create(new Proxy({}, { get(t, k) { if (typeof k !== 'string') return undefined; asked.add(path + k); return is(k, undefined, false); } }));
  for (const k of Object.keys(v)) Object.defineProperty(o, k, { configurable: true, enumerable: true, get() { asked.add(path + k); return is(k, tell(v[k], path + k + '.'), true); } });
  return o;
};
const same = (k) => k.replace(/^paint\.quills\.\w+\./, 'paint.quills.*.');               // (one painter's, whichever feather it is)
const words = (v, path) => {
  if (Array.isArray(v)) { v.forEach((x) => words(x, path)); return; }
  if (v && typeof v === 'object') for (const k of Object.keys(v)) { said.add(path + k); (unread[path + k] = unread[path + k] || now); words(v[k], path + k + '.'); }
};
// Each part of a bird, and which of its drawing's points are that part's.
const note = (name, f) => function (P, ...r) { const from = P.pos.length / 3, q = f.call(this, P, ...r); (P.notes = P.notes || []).push([name, from, P.pos.length / 3]); return q; };
bdBill = note('bill', bdBill); bdEye = note('eye', bdEye); bdTwig = note('twig', bdTwig); bdFold = note('fold', bdFold); bdTail = note('tail', bdTail); bdCoat = note('coat', bdCoat); bdLegs = note('legs', bdLegs);
bdMesh = ((f) => (P, mat, name) => Object.assign(f(P, mat, name), { notes: P.notes || [] }))(bdMesh);
inMesh = ((f) => (P, name) => Object.assign(f(P, name), { notes: P.notes || [] }))(inMesh);
// The sheet is painted from the same words (as numbers only: there is no card here to keep it).
const coatOf = birdCoat, sheets = [];
birdCoat = (look, skin) => { const px = plSheet(look, skin); let clear = 0; for (let i = 3; i < px.length; i += 4) if (px[i] !== 255) clear++; sheets.push([now, px.length, clear]); return plumeLook({ map: new THREE.DataTexture(px, PLUME.w, PLUME.h) }, PLUME.lit); };
const v = new THREE.Vector3();
for (const [name, app] of %(apps)s) {
  now = name; words(app.look, '');
  const g = makeBird(Object.assign({}, app, { look: tell(app.look, '') })), U = g.userData, L = app.look, rest = (U.folds || [])[0], air = U.air[0], pitch = app.perch_pitch == null ? _PERCH_PITCH : app.perch_pitch, walks = L.legs.on === 'ground';
  const row = { name, long: U.long, anim: U.anim, flap: U.flap, metre: g.scale.x, bad: 0, torn: [], wings: [], folds: (U.folds || []).length };
  const skin = birdSkin(L); g.scale.setScalar(1);     // (measured in its own centimetres)
  // One pose, as it is seen: [forward, up, aside] of every point of it, by part.
  const pose = (one, tip) => {
    const parts = {}, all = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9], t = { tris: 0, draws: 0 };
    one.updateMatrixWorld(true);
    const from = one.matrixWorld.clone().invert(), at = new THREE.Matrix4();
    one.traverse((o) => {
      if (!o.isMesh) return;
      at.multiplyMatrices(from, o.matrixWorld);
      const P = o.geometry.attributes.position, I = o.geometry.index.array, UV = o.geometry.attributes.uv;
      for (const A of Object.values(o.geometry.attributes)) for (const q of A.array) if (!Number.isFinite(q)) row.bad++;
      for (const i of I) if (i >= P.count) row.bad++;
      t.tris += I.length / 3; t.draws++;
      const pts = []; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(at); const c = Math.cos(tip), s = Math.sin(tip); pts.push([-(v.y * s + v.z * c), v.y * c - v.z * s, v.x]); }
      for (const [part, from, to] of o.notes) (parts[part] = parts[part] || []).push(pts.slice(from, to));
      if (o.name !== 'parts' && o.name !== 'twig') parts.feathers = (parts.feathers || []).concat(pts);
      for (const p of pts) for (let k = 0; k < 3; k++) { all[2 * k] = Math.min(all[2 * k], p[k]); all[2 * k + 1] = Math.max(all[2 * k + 1], p[k]); }
      // a triangle that runs from one feather's part of the sheet into another's, or longer than any feather's rows are apart
      for (let i = 0; i < I.length; i += 3) {
        const q = [I[i], I[i + 1], I[i + 2]];
        for (let k = 0; k < 3; k++) { const a = pts[q[k]], b = pts[q[(k + 1) %% 3]], d = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); if (d > (t.edge || 0)) t.edge = d; }
        if (!UV) continue;
        const where = q.map((k) => { const y = UV.getY(k) * PLUME.h; return y <= PLUME.coat + 0.5 ? 'coat' : Math.floor(UV.getX(k) * PLUME.w / PLUME.quill); });
        if (where[0] !== where[1] || where[1] !== where[2]) { const one = where.map((w) => (w === QUILLS.lesser || w === QUILLS.lesser + 1 ? 'small' : w)); if (one[0] !== one[1] || one[1] !== one[2]) t.torn = (t.torn || 0) + 1; }
      }
    });
    return Object.assign(t, { parts, all });
  };
  const box = (lists) => { const b = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]; for (const l of lists || []) for (const p of l) for (let k = 0; k < 3; k++) { b[2 * k] = Math.min(b[2 * k], p[k]); b[2 * k + 1] = Math.max(b[2 * k + 1], p[k]); } return b; };
  const mid = (l) => l.reduce((s, p) => [s[0] + p[0] / l.length, s[1] + p[1] / l.length, s[2] + p[2] / l.length], [0, 0, 0]);
  const looked = (q, flying) => {
    const P = q.parts, bill = P.bill[0], tip = bill.reduce((a, b) => (b[0] > a[0] ? b : a)), root = mid(bill.filter((p) => p[0] < tip[0] - 0.9 * (tip[0] - box([bill])[0]))), out = { tris: q.tris, draws: q.draws, edge: q.edge, torn: q.torn || 0, low: q.all[2], all: q.all };
    const d = [tip[0] - root[0], tip[1] - root[1], tip[2] - root[2]], n = Math.hypot(...d);
    Object.assign(out, { ahead: d[0] / n, aside: Math.abs(d[2]) / n, first: box([P.feathers])[1] - tip[0], eyes: P.eye.map(mid), sides: {}, long: Math.max(...P.tail.flat().map((p) => Math.hypot(tip[0] - p[0], tip[1] - p[1]))), coat: box(P.coat), bill: box(P.bill) });
    for (const part of ['eye', 'legs', 'fold', 'tail', 'coat', 'feathers']) if (P[part]) { const b = box(part === 'feathers' ? [P.feathers] : P[part]); out.sides[part] = (b[4] + b[5]) / (b[5] - b[4]); }
    return out;
  };
  pose(g, 0);                                // (every number of it, wings and all)
  if (rest) {
    const q = pose(rest, walks ? 0 : pitch), at = looked(q, false), P = q.parts, legs = P.legs.flat(), wide = Math.max(...Array.from({ length: 60 }, (_, i) => skin.ofU(i / 59).w));
    // how far a folded wing stands off the body where it lies on it: to the nearest of the skin's own ring there
    let out = 0; for (const l of P.fold) for (const p of l) {
      const s = skin.aside(p[0], p[1], 0), x = Math.abs(p[2]);
      if (!s || x < s.x) continue;
      let near = 1e9; for (let i = 0; i <= 24; i++) { const q = skin.point(s.u, Math.max(0, s.a - 0.6) + i / 24 * 1.2, false, 1); near = Math.min(near, Math.hypot(q[0] - x, -q[2] - p[0], q[1] - p[1])); }
      out = Math.max(out, near);
    }
    at.fold = [out / wide, Math.max(...P.fold.flat().map((p) => Math.abs(p[2]))) / wide, box(P.fold)[1]];
    at.notch = (Math.max(...P.feathers.map((p) => p[1])) - Math.max(...P.feathers.filter((p) => Math.abs(p[2]) < 0.1 * L.head[2]).map((p) => p[1]))) / L.head[2];      // (seen from in front: how far its top is parted)
    at.feet = [box([legs])[2], box([legs])[3]]; at.under = box([P.feathers])[2]; at.coatlow = box(P.coat)[2];
    if (P.twig) {                            // the twig's own line, its top, and who holds it
      const t = P.twig[0], f = L.legs.foot, r = L.perch.r;
      if (L.legs.on === 'trunk') {           // (the stem's line: the one that runs through its rings)
        const line = t.slice(0, 20 * 18), m = mid(line); let fy = 0, yy = 0; for (const p of line) { fy += (p[0] - m[0]) * (p[1] - m[1]); yy += (p[1] - m[1]) ** 2; }
        const k = fy / yy, off = legs.map((p) => Math.hypot((p[0] - m[0] - k * (p[1] - m[1])) / Math.hypot(1, k), p[2]) / r), toes = legs.filter((p, i) => off[i] < 1.5);
        at.holds = [Math.min(...off), Math.max(...toes.map((p) => p[1])) - Math.min(...toes.map((p) => p[1])), toes.some((p) => p[2] > 0), toes.some((p) => p[2] < 0)]; at.lean = k;
      } else {
        at.twig = box([t.filter((p) => Math.abs(p[2]) < L.legs.apart * 1.5)]);
        const under = legs.filter((p) => p[1] < f[1]), off = under.map((p) => Math.hypot(p[0] - f[0], p[1] - f[1] + r) / r);
        at.holds = [Math.min(...off), Math.max(...off), under.some((p) => p[0] > f[0] + 0.5 * r), under.some((p) => p[0] < f[0] - 0.5 * r)];
      }
    }
    row.rest = at;
  }
  row.air = looked(pose(air, 0), true);
  for (const { pivot, sign } of U.wings) {
    const q = pose(pivot, 0), x = pivot.position.x;
    row.wings.push({ sign, reach: sign > 0 ? q.all[5] + x : -q.all[4] - x, joint: x * sign, tris: q.tris, torn: q.torn || 0, edge: q.edge, draws: q.draws, thick: q.all[3] - q.all[2], chord: q.all[1] - q.all[0] });
  }
  // Who walks: six metres over flat ground, and then it stands. Where the soles are, and the lowest point of each leg.
  if (U.step) {
    const S = U.step, w = row.walk = { legs: S.legs.map((l) => l.sign), under: 0, over: 0, slid: 0, lift: 0, far: 0 }, dt = 1 / 60, soles = [null, null], at = new THREE.Vector3();
    g.scale.setScalar(0.01);
    for (let i = 0; i < 900; i++) {
      if (i < 600) { g.position.z -= 0.6 * dt; w.far += 0.6 * dt; }
      birdSteps(g, dt); g.updateMatrixWorld(true);
      const low = S.legs.map((l, k) => {
        const P = l.pivot.children[0].geometry.attributes.position; let y = 9;
        for (let j = 0; j < P.count; j++) if (P.getY(j) < l.foot[1] * 0.8) y = Math.min(y, v.fromBufferAttribute(P, j).applyMatrix4(l.pivot.matrixWorld).y);
        at.set(...l.foot).applyMatrix4(l.pivot.matrixWorld);
        if (y < 0.0004 && soles[k] !== null && i > 60 && i < 600) w.slid += Math.abs(at.z - soles[k]);
        soles[k] = y < 0.0004 ? at.z : null;
        return y * 100;
      });
      w.under = Math.min(w.under, ...low); w.over = Math.max(w.over, Math.min(...low)); w.lift = Math.max(w.lift, ...low);
    }
    w.ends = S.legs.map((l) => Math.abs(l.pivot.rotation.x));
    const was = S.at; birdSteps(g, 0); w.still = S.at === was;
    figureMade(name, g); const a = figureLike(name), b = figureLike(name); a.position.z = b.position.z = 0; birdSteps(a, dt); birdSteps(b, dt); a.position.z = -0.05; birdSteps(a, dt); birdSteps(b, dt);
    w.own = a.userData.step.at !== b.userData.step.at && a.userData.step.legs[0].pivot !== b.userData.step.legs[0].pivot && a.userData.step.legs[0].pivot.parent.parent === a;
  }
  rows.push(row);
}
for (const k of asked) delete unread[k];
// Two of a kind wear one sheet; a wing that is thinned by its beat is still feathers; and the looks asked for ahead are the two it can wear.
const two = %(apps)s.slice(0, 2).map((a) => a[1].look), A = coatOf(two[0], birdSkin(two[0])), B = coatOf(JSON.parse(JSON.stringify(two[0])), birdSkin(two[0])), C = coatOf(two[1], birdSkin(two[1])), thin = A.clone();
console.log(JSON.stringify({ rows, sheets, unread, unsaid: (() => { const all = new Set([...said].map(same)); return [...new Set([...asked].map(same))].filter((k) => !all.has(k)); })(), quills: Object.keys(QUILLS),
  worn: [A === B, A !== C, !!A.userData.kept, thin !== A, thin.customProgramCacheKey() === A.customProgramCacheKey(), thin.onBeforeCompile === A.onBeforeCompile, !thin.userData.kept], ahead: birdLooks().map((m) => [m.customProgramCacheKey(), !!m.map, m.transparent]) }));
"""


def _json(*where) -> list:
    with open(os.path.join(ROOT, *where), encoding="utf-8") as fh:
        return json.load(fh)


def _birds() -> dict:
    """The catalogue's birds, by their scientific names as the tables have them."""
    return {" ".join(r["scientific_name"].lower().split()[:2]): r
            for r in _json("data", "fauna_master.json") if r.get("taxon") == "bird"}


class TestTheTables(unittest.TestCase):
    """Python's side alone."""

    def test_every_bird_has_a_row_and_no_row_is_for_nobody(self):
        """A bird renamed or taken out of the catalogue leaves its row behind, and is drawn as
        a plain one of its build from then on."""
        birds = set(_birds())
        self.assertEqual(sorted(birds - set(bird_forms.BIRDS)), [], "no body of its own")
        self.assertEqual(sorted(birds - set(bird_plumage.PLUMAGE)), [], "no colours of its own")
        self.assertEqual(sorted(set(bird_forms.BIRDS) - birds), [], "a row for a bird the catalogue has not")
        self.assertEqual(sorted(set(bird_plumage.PLUMAGE) - birds), [], "colours for a bird the catalogue has not")
        self.assertEqual(sorted(set(bird_forms.SHAPES) - {r["shape"] for r in bird_forms.BIRDS.values()}), [], "a shape nobody has")

    def test_the_span_is_the_recorded_one(self):
        """The viewer draws a bird until its width is the recorded wingspan, so every length in
        a row is right only if the row's span is that one."""
        recorded = {r["scientific_name"].lower(): r["wingspan_mm"] / 10
                    for r in _json("data", "bird_morphology_master.json") if r.get("wingspan_mm")}
        for sci, row in bird_forms.BIRDS.items():
            with self.subTest(sci):
                self.assertAlmostEqual(row["span"], recorded[sci], delta=0.051)

    def test_nobody_has_looked_at_it_yet(self):
        """A bird added to the catalogue after these is a plain one of its build, and each build has one."""
        self.assertEqual(set(bird_forms.PLAIN), set(BP.STANCE))
        for build, sci in bird_forms.PLAIN.items():
            self.assertEqual(BP.plan_for(sci), build, "the plain one of a build is of that build")
            self.assertEqual(bird_forms.look_for("Nova avis", build), bird_forms.look_for(sci, build))
        for name, sci in (("Nobody's Sparrow", ""), ("", "")):
            self.assertTrue(BP.appearance(name, sci)["look"])

    def test_a_body_stands_as_its_build_does(self):
        """Who stands on the ground and on the water has its feet at its origin; a hawk's and an
        owl's are as far under it as src/bird_body_plan.py puts it over its tree."""
        on = {"ground": "ground", "water": "ground", "tree": "twig", "crown": "twig"}
        for sci in bird_forms.BIRDS:
            build, look = BP.plan_for(sci), bird_forms.look_for(sci)
            legs = look["legs"]
            with self.subTest(sci):
                self.assertEqual(legs["on"], {"woodpecker": "trunk", "hummer": "air"}.get(build, on[BP.STANCE[build]]))
                self.assertEqual(bool(look.get("hover")), build == "hummer")
                if legs["on"] == "ground":
                    self.assertEqual(legs["foot"][1], 0)
                if build in BP.PERCH_FOOT:
                    self.assertAlmostEqual(-legs["foot"][1], BP.PERCH_FOOT[build] * look["span"], delta=0.01)

    def test_a_swimmer_lies_in_the_water(self):
        """The water stands WATERLINE of its span over its feet: some of it is under, more is not."""
        for sci in bird_forms.BIRDS:
            build, look = BP.plan_for(sci), bird_forms.look_for(sci)
            if build not in BP.WATERLINE:
                continue
            trunk = look["rest"][look["neck"]:]
            low, high, water = min(r[3] for r in trunk), max(r[1] for r in trunk), BP.WATERLINE[build] * look["span"]
            with self.subTest(sci):
                self.assertTrue(0.12 < (water - low) / (high - low) < 0.45, f"{(water - low) / (high - low):.2f} of its body under water")

    @skip_without_node
    def test_the_viewer_lets_it_lie_there(self):
        """A goose's feet are under the level of the ground its pond lies on. Kept at 0, as until V5.38, it floated 7 cm
        too high, its legs in sight. What stands at 0 stands there, and nothing goes about under the snow."""
        js = viewer_function("_putAt", "07-wildlife.js") + "let snow = 0; const snowTopAt = () => snow; const all = () => [-0.071, 0, undefined, 1.5].map((h) => _putAt(0, 0, h)), bare = all(); snow = 0.2; console.log(JSON.stringify([bare, all()]));"
        self.assertEqual(run_node(js), [[-0.071, 0, 0.3, 1.5], [0.2, 0.2, 0.3, 1.5]])

    def test_every_colour_is_one(self):
        """A colour mistyped is white in the viewer, and says nothing."""
        for sci, colours in bird_plumage.PLUMAGE.items():
            for word in re.findall(r'"(#[^"]*)"', json.dumps([colours, bird_forms.BIRDS[sci]])):
                self.assertRegex(word, r"^#[0-9a-f]{6}$", sci)

    def test_an_estimate_stays_out_of_the_catalogue(self):
        """P9: the tables are a likeness. Nothing but the 3D reads them."""
        readers: dict = {"bird_forms": set(), "bird_plumage": set()}
        for path in (pathlib.Path(ROOT) / "src").rglob("*.py"):
            for line in path.read_text(encoding="utf-8").splitlines():
                for name in re.findall(r"\bbird_(?:forms|plumage)\b", line) if re.match(r"\s*(from|import)\b", line) else []:
                    readers[name].add(path.name)
        self.assertEqual(readers, {"bird_forms": {"bird_body_plan.py"}, "bird_plumage": {"bird_forms.py"}})

    def test_the_viewer_names_no_species(self):
        """Python decides, the viewer draws: a bird's name in the viewer is a rule in the wrong place."""
        code = "\n".join(re.sub(r"//.*", "", (_S3D / name).read_text(encoding="utf-8")) for name in _CHUNKS[2:])
        for row in _birds().values():
            for word in (row["common_name"], row["scientific_name"], row["scientific_name"].split()[0]):
                self.assertNotIn(word.lower(), code.lower())


@skip_without_node
class TestEveryBirdIsBuilt(unittest.TestCase):
    """The viewer's side, with Python's birds."""

    @classmethod
    def setUpClass(cls):
        cls.apps = [[row["common_name"], BP.appearance(row["common_name"], row["scientific_name"])] for row in _birds().values()]
        cls.apps += [[f"a plain {build}", dict(BP.appearance("", ""), look=bird_forms.look_for("Nova avis", build),
                                               **({"perch_pitch": BP.PERCH_PITCH[build]} if build in BP.PERCH_PITCH else {}))]
                     for build in bird_forms.PLAIN]
        code = "".join((_S3D / name).read_text(encoding="utf-8") for name in _CHUNKS)
        cls.out = run_node("(async () => {\nconst THREE = await import(%s);\n%s\n})().catch((e) => { console.error(e); process.exit(1); });"
                           % (json.dumps(_CORE.as_uri()), _BODY % {"code": code, "apps": json.dumps(cls.apps)}))
        cls.rows = {r["name"]: r for r in cls.out["rows"]}
        cls.looks = {name: app["look"] for name, app in cls.apps}

    def _faults(self, check):
        """What ``check(row, look)`` finds wrong, bird by bird."""
        found = [f"{name}: {what}" for name, r in self.rows.items() for what in check(r, self.looks[name])]
        self.assertEqual(found, [])

    def test_every_word_of_a_look_is_read(self):
        """What Python says of a bird and no builder asks for."""
        self.assertEqual(self.out["unread"], {}, "said of these, and drawn on nobody")

    def test_every_word_a_builder_asks_for_is_said_of_somebody(self):
        """What a builder can draw and no bird has: a word misspelt on either side, or one nobody needs."""
        self.assertEqual(sorted(self.out["unsaid"]), [])

    def test_every_feather_has_its_colours(self):
        names = set(self.out["quills"]) | {"under_covert"}
        for name, look in self.looks.items():
            self.assertEqual(set(look["paint"]["quills"]), names, name)
        for name, size, clear in self.out["sheets"]:
            self.assertEqual((size, clear), (4 * 512 * 512, 0), f"{name}: a hole in its sheet")

    def test_every_number_is_one(self):
        self._faults(lambda r, _: [f"{r['bad']} numbers that are none"] if r["bad"] else [])
        self.assertEqual(len(self.rows), len(_birds()) + len(bird_forms.PLAIN))

    def test_it_is_as_wide_as_its_span(self):
        """The viewer sizes a bird by its width, and that is its recorded wingspan (F166)."""
        def check(r, look):
            if r["long"] != {"x": look["span"]} or r["metre"] != 0.01:
                yield f"sized by {r['long']}, in units of {r['metre']} m"
            for w in r["wings"]:
                if abs(w["reach"] - look["span"] / 2) > 0.004 * look["span"]:
                    yield f"its wing reaches {w['reach']:.2f} cm, and half its span is {look['span'] / 2:.2f}"
            if [w["sign"] for w in r["wings"]] != [-1, 1] or min(w["joint"] for w in r["wings"]) <= 0:
                yield "a wing on the wrong side"
            if r["rest"] and max(-r["rest"]["all"][4], r["rest"]["all"][5]) > 0.5 * look["span"]:
                yield "wider with its wings folded than with them spread"
        self._faults(lambda r, look: check(dict({"rest": None}, **r), look))

    def test_it_is_as_long_as_its_row_says(self):
        """Bill tip to tail tip, stretched out in the air as a field guide measures it, and a
        hummingbird hanging bent (F119: until V5.38 a long-tailed bird was up to a quarter too
        short, and a short-tailed one too long)."""
        by_name = {row["common_name"]: bird_forms.BIRDS[sci] for sci, row in _birds().items()}

        def check(r, look):
            row = by_name.get(r["name"])
            if row and abs(r["air"]["long"] / row["long"] - (0.925 if look.get("hover") else 1.005)) > 0.03:
                yield f"{r['air']['long']:.1f} cm long, and its row says {row['long']}"
        self._faults(check)

    def test_it_is_as_long_as_the_field_guides_give(self):
        """The number V2.46 never checked: the length that comes with the width it set. The
        robin was 52 cm, the crane three metres."""
        for name, (lo, hi) in PUBLISHED_LENGTH_CM.items():
            cm = self.rows[name]["air"]["long"]
            with self.subTest(name):
                self.assertTrue(lo * 0.99 <= cm <= hi * 1.01, f"{name} is drawn {cm:.1f} cm long, and is {lo} to {hi}")
        for name, (lo, hi) in PUBLISHED_STANDING_CM.items():
            cm = self.rows[name]["rest"]["all"][3]
            with self.subTest(name + " standing"):
                self.assertTrue(lo * 0.99 <= cm <= hi * 1.01, f"{name} stands {cm:.0f} cm tall")

    def test_its_wings_can_beat(self):
        """Until V2.33 no bird's did, for two reasons at once: nobody asked them to, and the
        beat was 0 wide. Nothing failed; a person watching the preview saw it. These are the
        beats the baked birds had, and 18-flight.js writes each species' own over them."""
        for name, r in self.rows.items():
            hover = bool(self.looks[name].get("hover"))
            with self.subTest(name):
                self.assertEqual(r["flap"], {"base": 0, "amp": 1.1, "speed": 0.4} if hover else {"base": -0.55, "amp": 1.7, "speed": 0.22, "hold": 0})
                self.assertEqual(r["anim"], "hover" if hover else "perch")
                self.assertEqual(r["folds"], 0 if hover else 1, "a bird at rest folds its wings, and one that hovers never rests")
                self.assertGreater(min(w["chord"] for w in r["wings"]), 0.05 * self.looks[name]["span"], "a paddle for a wing")

    def test_its_feet_are_on_what_it_stands_on(self):
        def check(r, look):
            on, q = look["legs"]["on"], r.get("rest")
            size = look["head"][2]
            if on == "air":
                if q:
                    yield "a bird that hovers and sits"
                return
            foot = look["legs"]["foot"][1]
            if on == "ground":
                if abs(q["feet"][0]) > 0.05 * size:
                    yield f"its soles are {q['feet'][0]:.2f} cm from the ground"
                if q["low"] < q["feet"][0] - 1e-6:
                    yield f"something of it is {-q['low']:.2f} cm under the ground"
                if q["coatlow"] < 0.5 * size:
                    yield "its belly on the ground"
            elif on == "trunk":
                nearest, reach, right, left = q["holds"]
                if not (0.75 < nearest < 1.15 and reach > look["legs"]["toe"] and right and left):
                    yield f"its toes are not on the stem: {nearest:.2f} of its thickness from its line, {reach:.2f} cm of it held"
                if not -0.45 < q["lean"] < 0.45:
                    yield "its stem is no upright one"
            else:
                nearest, farthest, before, behind = q["holds"]
                if abs(q["twig"][3] - foot) > 0.35 * look["perch"]["r"]:
                    yield f"the twig's top is at {q['twig'][3]:.2f} cm and its feet at {foot:.2f}"
                if not (before and behind and nearest > 0.7 and farthest < 2.2):
                    yield f"its toes do not go round the twig: {nearest:.2f} to {farthest:.2f} of its thickness, {before}, {behind}"
        self._faults(check)

    def test_who_walks_takes_steps(self):
        """Six metres of it: one foot or the other is on the ground at every moment, neither is under it, a foot that
        stands does not slide, each is lifted on its way, and it comes to stand on both. Two of a kind step by themselves."""
        def check(r, look):
            w, walks = r.get("walk"), look["legs"]["on"] == "ground"
            if bool(w) != walks:
                yield "walks on legs that do not step" if walks else "steps, and does not walk"
            if not w:
                return
            size = look["head"][2]
            if sorted(w["legs"]) != [-1, 1]:
                yield f"its legs are {w['legs']}"
            if w["under"] < -0.06 * size or w["over"] > 0.06 * size:
                yield f"its feet go {-w['under']:.2f} cm under the ground, or both {w['over']:.2f} over it"
            if w["slid"] > 0.02 * w["far"]:
                yield f"its feet slide {100 * w['slid']:.0f} cm on a way of {100 * w['far']:.0f}"
            if not 0.3 * size < w["lift"] < 6 * size:
                yield f"its foot is lifted {w['lift']:.2f} cm"
            if max(w["ends"]) > 0.01 or not w["still"] or not w["own"]:
                yield f"it does not stand as it should: {w['ends']}, {w['still']}, {w['own']}"
        self._faults(check)

    def test_an_eye_on_each_side_and_in_front(self):
        def check(r, look):
            for at in (r.get("rest"), r["air"]):
                if not at:
                    continue
                e = at["eyes"]
                if len(e) != 2 or not e[0][2] * e[1][2] < 0 or abs(e[0][2] + e[1][2]) > 0.02 * look["head"][2] or abs(e[0][0] - e[1][0]) + abs(e[0][1] - e[1][1]) > 0.02 * look["head"][2]:
                    yield f"its eyes at {e}"
                elif min(e[0][0], e[1][0]) < at["coat"][1] - 2.2 * look["head"][2]:
                    yield "its eyes at the back of its head"
        self._faults(check)

    def test_one_crest_and_not_two_horns(self):
        """Seen from in front: the two halves of a crest stood apart until V5.41."""
        def check(r, look):
            ears = any(q.get("rest") for q in look.get("plumes", []))          # (an owl's, that stand up on either side)
            if r.get("rest") and not ears and r["rest"]["notch"] > 0.05:
                yield f"its top is parted by {r['rest']['notch']:.2f} of its head"
        self._faults(check)

    def test_the_bill_points_ahead_and_is_foremost(self):
        def check(r, look):
            for at in (r.get("rest"), r["air"]):
                if not at:
                    continue
                if at["ahead"] < 0.85 or at["aside"] > (0.15 if look["bill"].get("cross") else 0.03):
                    yield f"its bill goes {at['ahead']:.2f} forward and {at['aside']:.2f} aside"
                if at["first"] > 0:
                    yield f"feathers {at['first']:.2f} cm before its bill"
        self._faults(check)

    def test_folded_wings_lie_close(self):
        def check(r, _):
            if r.get("rest"):
                out, wide, _front = r["rest"]["fold"]
                if out > 0.42 or wide > 1.25:
                    yield f"its folded wings stand {out:.2f} of its half width off it ({wide:.2f} of it from the middle)"
        self._faults(check)

    def test_left_is_as_right(self):
        """But for a crossbill's bill, and the twig it sits on."""
        def check(r, _):
            for at in (r.get("rest"), r["air"]):
                for part, off in (at["sides"] if at else {}).items():
                    if abs(off) > (0.05 if part == "feathers" else 0.02):
                        yield f"its {part} {off:.3f} to one side"
            a, b = r["wings"]
            if abs(a["reach"] - b["reach"]) + abs(a["chord"] - b["chord"]) > 0.01 * a["reach"]:
                yield "one wing is not as the other"
        self._faults(check)

    def test_no_feather_is_torn(self):
        """A triangle from one feather's drawing into another's, or longer than the rows of any
        feather are apart, is a sliver across the bird."""
        def check(r, look):
            tail = 0.37 * max(look["tail"]["long"], look["span"] / 5)
            for what, at, most in (("at rest", r.get("rest"), tail), ("in the air", r["air"], tail), *(("its wing", w, 0.11 * look["span"]) for w in r["wings"])):
                if at and at["torn"]:
                    yield f"{at['torn']} triangles torn across it, {what}"
                if at and at["edge"] > most:
                    yield f"a triangle {at['edge']:.2f} cm long, {what}"
        self._faults(check)

    def test_what_it_weighs(self):
        def check(r, _):
            air = r["air"]["tris"] + sum(w["tris"] for w in r["wings"]), r["air"]["draws"] + 2
            for what, (tris, draws) in (("at rest", (r["rest"]["tris"], r["rest"]["draws"]) if r.get("rest") else (0, 0)), ("in the air", air)):
                if tris > _TRIANGLES or draws > _DRAWINGS:
                    yield f"{tris:.0f} triangles in {draws} drawings {what}"
        self._faults(check)

    def test_two_of_a_kind_wear_one_sheet(self):
        """A sheet is painted once to a look, and outlives the bird; a beating wing's copy does
        neither; and the two looks the graphics card is asked for before a door is entered are
        those a bird can wear (28ga-links.js)."""
        self.assertEqual(self.out["worn"], [True] * 7)
        self.assertEqual(self.out["ahead"], [["plume", True, False], ["plume", True, True]])
        self.assertIn("...birdLooks()", (_S3D / "28ga-links.js").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
