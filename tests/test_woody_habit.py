"""
tests/test_woody_habit.py — how a tree or a shrub branches (V4.67, F369).

The owner, of the Silverberry: *"Should look more branched and like a shrub"*;
of the Balsam Poplar: *"Tree form is too skinny at maturity"*, and asked what
was thin, *"I think the trunk and limbs"*. A shrub was straight stems with
straight side twigs, and nothing on it forked.

``html/scene3d/22h-habit.js`` sets a crown's leafy ends out over the outline
the catalogue records and grows the wood back from them to the ground, by a
species' own numbers (``HABITS``) over its growth form's (``HABIT_FORMS``).
Under Node, on the real chunks and every read tree and shrub in the catalogue:

* every row names a plant of the catalogue and every number in it is known,
  explained at the top of the chunk, and read;
* a body is inside its recorded outline, on the ground, full on every side,
  and forks again and again between the ground and a leaf;
* wood never thickens outward, no arm is thicker than what bears it, and a
  branch does not double back on itself;
* a shrub recorded as bare below is bare there; a poplar's trunk is a big
  tree's and an aspen's is slender;
* a plant drawn by rule, and one that lies on the ground, keep the older body,
  under another name in the store.

How it LOOKS is the owner's to judge (docs/OWNER_CHECKS.md).
"""

import json
import os
import pathlib
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from tests._support import run_node, skip_without_node  # noqa: E402
from tests.test_woody_sprays import _builder, _function, _js  # noqa: E402

HABIT = "22h-habit.js"
#: What the owner said of, or ticked, for its habit; and what was read beside them.
ASKED = ("elaeagnus commutata", "amelanchier alnifolia", "cornus sericea", "salix discolor", "populus balsamifera")

#: Made whole by hand (V4.70, ``html/scene3d/15*.js``), so never grown here.
WHOLE = ("rubus idaeus",)

# What draws, for the code that only grows: a canvas that takes anything, and
# geometry that keeps its arrays.
_DRAWN = """
const STYLISED = false;
const _ctx = () => new Proxy({}, {
  get: (t, k) => (k === 'getImageData' || k === 'createImageData')
    ? ((x, y, w, h) => ({ data: new Uint8ClampedArray(4 * (w || x) * (h || y)).fill(200), width: w || x, height: h || y }))
    : k in t ? t[k] : (() => ({ addColorStop() {} })),
  set: (t, k, v) => { t[k] = v; return true; } });
globalThis.document = { createElement: () => { const cv = { width: 1, height: 1 }; cv.getContext = () => (cv.own = cv.own || _ctx()); return cv; } };
THREE.BufferAttribute = class { constructor(a, n) { this.array = a; this.itemSize = n; this.count = a.length / n; } };
THREE.Float32BufferAttribute = class extends THREE.BufferAttribute { constructor(a, n) { super(new Float32Array(a), n); } };
THREE.CanvasTexture = class { constructor(cv) { this.image = cv; } };
THREE.MeshDepthMaterial = class { constructor(o) { Object.assign(this, o); } };
THREE.BufferGeometry = class {
  constructor() { this.attributes = {}; this.userData = {}; }
  setAttribute(k, a) { this.attributes[k] = a; } getAttribute(k) { return this.attributes[k]; } setIndex(i) { this.index = i; }
  computeVertexNormals() { this.attributes.normal = { array: new Float32Array(this.attributes.position.array.length) }; }
};
"""


# What a background thread hands over for a body, put through what hands it over.
_POSTS = "\n" + re.search(r"^const _awEnd = .*$", _js("28gc-aheadwoody.js"), re.M).group(0) + "\n" + _function("28gc-aheadwoody.js", "_awGive") + """
const posts = (a) => [a.foliageGeo, a.branchGeo || a.stemGeo].map((g) => { try { structuredClone(_awGive(g).data); return ''; } catch (e) { return String(e).slice(0, 90); } }).join('');
"""


def _bodies():
    """The chunks that grow a body, as the viewer has them, with no viewer."""
    herbs = _js("03-herbs.js")
    at = herbs.index("const LEAF_WIDTH_RATIO")
    pairs = re.search(r"^const LEAFLET_PAIRS\b.*?;", herbs, re.M | re.S).group(0)
    return (_builder() + herbs[at:herbs.index("};", at) + 2] + "\n" + pairs + "\n" + _function("03-herbs.js", "isCompoundShape")
            + "\n" + _function("01b-surface.js", "_lcg") + _DRAWN
            + "\n;".join(_js(n) for n in ("02f-bark.js", "03c-leafy.js", "03d-woody.js", "03e-crowns.js",
                                         "22e-woodybark.js", "22g-conifers.js", HABIT)))


def _drawn(conifers=False):
    """{species: its plant as the scene has it} for every read tree and shrub
    whose limbs this chunk grows: not a conifer (``22g``), not one that lies flat.
    ``conifers``: those that stand up, and no others."""
    from src import shrub_habit, town_trees, tree_habit
    from src.scene_contract import _species_of
    out = {}
    for row in json.loads((pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8")) + list(town_trees.trees()):
        if row["plant_type"] not in ("tree", "shrub"):
            continue
        tall = float(row.get("mature_height_m") or row["mature_height_meters"])
        wide = float(row.get("mature_canopy_m") or row.get("spacing_m") or tall) * (1.5 if row["plant_type"] == "shrub" else 1)
        p = dict(row, height_m=tall, canopy_m=wide, mature_height_m=tall, mature_canopy_m=wide, x=0, y=0)
        shrub_habit.apply_shrub_habits([p])
        tree_habit.apply_tree_habits([p])
        d = p.get("drawn")
        sci = _species_of(row)
        if not d or d["body"] not in ("woody", "crown") or d["form"] == "mat" or (d["leaf_shape"] in ("needle", "awl", "scale")) != conifers or sci in WHOLE:
            continue
        out[sci] = {"species": sci, "genus": sci.split()[0], "drawn": d}
    return out


_GROW = """
const PS = %s, out = {};
let AX = [], ENDS = 0, BODY = null, TRUNKS = [];
{ const was = _hbWood; _hbWood = (G, pts, rs) => { AX.push({ pts, rs }); return was(G, pts, rs); }; }
{ const was = _hbEnds; _hbEnds = (G, ...a) => { const e = was(G, ...a); ENDS = e.length; BODY = G; return e; }; }
{ const was = _hbTree; _hbTree = (G, hb) => (TRUNKS = was(G, hb)); }
let FIT = [];
{ const was = _wdGeometry; _wdGeometry = (B, sy, sxz) => { FIT = [1 / sy, sxz / sy]; return was(B, sy, sxz); }; }
// How far the leaves reach by tenths of the height, of the widest, over what the outline says of it.
function reaches(geo, G) {
  const a = geo.attributes.position.array, at = Array.from({ length: 10 }, () => []), env = [];
  let top = 0;
  for (let i = 1; i < a.length; i += 3) top = Math.max(top, a[i]);
  for (let i = 0; i < a.length; i += 3) at[Math.min(9, Math.max(0, Math.floor(a[i + 1] / top * 10)))].push(Math.hypot(a[i], a[i + 2]));
  at.forEach((q, i) => { q.sort((x, y) => x - y); env.push(G.env((i + 0.5) / 10) || 0); });
  const got = at.map((q) => (q.length ? q[Math.floor(0.97 * (q.length - 1))] : 0)), wide = Math.max(...got), most = Math.max(...env);
  return got.map((r, i) => (env[i] ? r / wide / (env[i] / most) : 1));
}
const key = (q) => q.map((v) => v.toFixed(5)).join();
for (const n in PS) {
  AX = []; TRUNKS = [];
  const p = PS[n], crown = p.drawn.body === 'crown', made = crown ? buildCrownGeo(p, 0) : buildWoodyGeo(p, 0), geo = made.foliageGeo, G = BODY, { H, R } = G.P;
  // Which axis each starts on, and how many forks are passed on the way out along it.
  const on = new Map();
  AX.forEach((a, i) => a.pts.forEach((q, j) => { if (j && j < a.pts.length - 1) on.set(key(q), [i, j]); }));
  for (const a of AX) a.at = on.get(key(a.pts[0])) || null;
  const kids = AX.map(() => new Set());
  for (const a of AX) if (a.at) kids[a.at[0]].add(a.at[1]);
  const before = (i) => { const a = AX[i]; return a.at ? before(a.at[0]) + [...kids[a.at[0]]].filter((j) => j <= a.at[1]).length : crown && TRUNKS.length ? 1 : 0; };
  let bad = 0, thicker = 0, fat = 0, turns = 0, sharp = 0, top = 0, under = 0, passed = 0;
  const feet = [], sides = new Array(8).fill(0), over = [], out_of = (q) => (Math.hypot(q[0], q[2]) - R * (G.env(_wdClamp(q[1] / H, 0, 1)) || 0)) / R;
  AX.forEach((a, i) => {
    const { pts, rs } = a, m = pts.length;
    for (const q of pts) for (const v of q) if (!Number.isFinite(v)) bad++;
    for (const r of rs) if (!(r > 0)) bad++;
    for (let j = 1; j < m; j++) if (rs[j] > rs[j - 1] * 1.0001) thicker++;
    if (a.at && rs[0] > AX[a.at[0]].rs[a.at[1]] * 1.0001) fat++;
    for (let j = 2; j < m; j++) {
      const u = _lbAdd(pts[j - 1], pts[j - 2], -1), v = _lbAdd(pts[j], pts[j - 1], -1);
      if (_hbLen(u) < 1e-5 || _hbLen(v) < 1e-5) continue;
      turns++; if (_hbDot(u, v) < 0) sharp++;
    }
    // (A foot is in the ground, and a half-metre rose forks there too: what has come up does not go down again.)
    let up = false;
    for (const q of pts) { top = Math.max(top, q[1] / H); if (q[1] >= 0) up = true; else if (up) under++; }
    if (!a.at && pts[0][1] < 0.02 * H) feet.push([Math.hypot(pts[0][0], pts[0][2]) / R, pts[0][1], rs[0]]);
    const e = pts[m - 1];
    over.push(out_of(e));
    sides[Math.floor((Math.atan2(e[2], e[0]) / 6.2832 + 1) * 8) %% 8]++;
    passed += before(i) + kids[i].size;
  });
  over.sort((a, b) => a - b);
  const V = G.F.pos, lows = [];                    // the lowest corner of each card of leaves
  for (let i = 1; i < V.length; i += 12) lows.push(Math.min(V[i], V[i + 3], V[i + 6], V[i + 9]) / H);
  lows.sort((a, b) => a - b);
  out[n] = { posts: posts(made), lowest: lows[Math.floor(0.05 * lows.length)], leafy: G.leafy, fit: [FIT[0] / H, FIT[1]], reaches: reaches(geo, G), crown, H, R, ends: ENDS, axes: AX.length, bad, thicker, fat, turns, sharp, over: over[over.length - 1], usually: over[Math.floor(0.9 * over.length)], top, reach: top + G.P.sprig.h * G.P.gain / H, under, feet, passed: passed / AX.length,
    sides: Math.min(...sides) / (AX.length / 8), bare: G.P.clear || 0, low: Math.min(...G.shoots.map((s) => Math.min(s.a[1], s.b[1]))) / H,
    trunk: TRUNKS.length ? 2 * TRUNKS[0].r : 0, wood: geo.userData.woody.stemTriangles / G.P.budget, all: geo.userData.woody.triangles / G.P.budget };
}
console.log(JSON.stringify(out));
"""


@skip_without_node
class TheRows(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.chunk = _js(HABIT)
        cls.head = cls.chunk[:cls.chunk.index("const HABIT_FORMS")]
        cls.forms, cls.rows, cls.got = run_node(_bodies() + """
const of = (species, form, more) => woodyHabitFor(Object.assign({ species, genus: species.split(' ')[0], drawn: { form, body: form === 'conical' ? 'crown' : 'woody' } }, more));
const keys = (p) => [woodyHabitKey(p), woodyHabitKey(Object.assign({}, p, { by_rule: true }))];
const got = { species: of('rosa arkansana', 'thicket'), genus: of('rosa woodsii', 'thicket'), form: of('frutex ignotus', 'arching'), tree: of('arbor ignota', 'conical'), odd: of('frutex ignotus', 'nothing'),
  rule: of('rosa woodsii', 'thicket', { by_rule: true }), flat: of('juniperus communis', 'mat'), none: woodyHabitFor({ species: 'rosa woodsii' }), nothing: woodyHabitFor(null),
  keys: keys({ species: 'rosa woodsii', drawn: { form: 'thicket', body: 'woody' } }) };
HABIT_FORMS.off = true; got.off = of('rosa woodsii', 'thicket'); delete HABIT_FORMS.off;
console.log(JSON.stringify([HABIT_FORMS, HABITS, got]));""")

    def test_every_row_is_a_plant_of_the_catalogue(self):
        from src.existing_trees import records
        from src.scene_contract import _species_of
        rows = json.loads((pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8")) + list(records())
        names = {_species_of(r) for r in rows if r["plant_type"] in ("tree", "shrub")}
        genera = {n.split()[0] for n in names}
        self.assertEqual([k for k in self.rows if k not in (names if " " in k else genera)], [])
        for name in ASKED:
            self.assertIn(name, self.rows, "the owner spoke of its habit and it has no row of its own")

    def test_every_number_in_one_is_explained_and_read(self):
        """A knob with a typing mistake in its name does nothing, silently."""
        told = set(re.findall(r"^//   (\w+)  ", self.head, re.M)) | {"droop"}
        self.assertGreater(len(told), 20)
        # (`open` and `shape` are read where a crown is laid out, before it is branched.)
        body = self.chunk[self.chunk.index("const HABIT_PER_END"):] + _js("03d-woody.js") + _js("03e-crowns.js")
        for name, row in {**self.forms, **self.rows}.items():
            for knob in row:
                with self.subTest(f"{name}: {knob}"):
                    self.assertIn(knob, told)
                    self.assertRegex(body, r"\bhb\.%s\b" % knob)
        # (These are a species' or a genus's own, and no growth form has them.)
        own = {"stems", "pair", "open", "per", "roof", "stout", "arch", "split", "curve", "off", "brush", "sky", "shape"}
        self.assertEqual(told - {k for r in self.forms.values() for k in r} - own, set(), "a knob no form has")

    def test_a_species_is_over_its_genus_over_its_form(self):
        row = self.got["species"]
        self.assertEqual(row["stems"], self.rows["rosa arkansana"]["stems"])
        self.assertEqual(row["share"], self.rows["rosa"]["share"])
        self.assertEqual(row["crook"], self.forms["thicket"]["crook"])
        self.assertNotIn("stems", self.got["genus"])
        self.assertEqual(self.got["form"], self.forms["arching"])
        self.assertEqual(self.got["tree"], self.forms["tree"])
        self.assertEqual(self.got["odd"], self.forms["clump"], "a form nobody wrote is a clump")

    def test_by_rule_or_flat_on_the_ground_it_is_the_older_body(self):
        for which in ("rule", "flat", "none", "nothing", "off"):
            self.assertIsNone(self.got[which], which)
        made, by_rule = self.got["keys"]
        self.assertTrue(made)
        self.assertEqual(by_rule, "")

    def test_a_body_grown_each_way_is_two_bodies_in_the_store(self):
        for name, fn in (("03d-woody.js", "woodyKeyFor"), ("03e-crowns.js", "crownKeyFor")):
            self.assertIn("woodyHabitKey(p)", _function(name, fn), f"{name}: {fn} hands one the other's body")


@skip_without_node
class TheBodies(unittest.TestCase):
    """Every read broadleaf tree and shrub, grown as the viewer grows it."""

    @classmethod
    def setUpClass(cls):
        cls.plants = _drawn()
        cls.got = run_node(_bodies() + _POSTS + _GROW % json.dumps(cls.plants))

    def test_they_are_all_here(self):
        self.assertGreater(len(self.got), 30)
        for name in ASKED:
            self.assertIn(name, self.got)

    def test_one_branch_to_every_leafy_end(self):
        for name, g in self.got.items():
            with self.subTest(name):
                self.assertEqual(g["bad"], 0, "not a number")
                self.assertEqual(g["axes"], g["ends"])

    def test_inside_its_recorded_outline(self):
        """The outline is what the catalogue says of the plant's size, and a
        leafy end reaches past its twig, so nine twigs in ten end within it.
        The tenth stands out: a crown is not a clipped hedge. With its last
        leafy end it is as tall as it is said to be."""
        for name, g in self.got.items():
            with self.subTest(name):
                self.assertLess(g["usually"], 0.02)
                self.assertLess(g["over"], 0.3)
                self.assertLess(g["top"], 1.05)
                self.assertGreater(g["reach"], 0.95)

    def test_it_is_built_to_its_recorded_size(self):
        """What stands out of a body has the whole of it scaled to fit, its
        leaves and its flowers too: a Prairie Rose was built 1.6 times too tall,
        and its flowers were two thirds of life size. What falls short is
        stretched the same: its ends go up to its height, not its leaves (V4.76)."""
        for name, g in self.got.items():
            with self.subTest(name):
                tall, wide = g["fit"]
                self.assertTrue(0.86 < tall < 1.08, f"built {tall:.2f} times its recorded height")
                self.assertTrue(0.86 < wide < 1.1, f"scaled {wide:.2f} times as much across as up")

    def test_its_shoulders_are_out(self):
        """The outline is met at every height and not only at its widest: a
        dome of a shrub had come out a peak on a skirt, its top a few long
        shoots and its foot past the recorded width. (Of a shrub not two and a
        half of its own leafy ends high, no more can be asked; and one of 31
        ends has a gap somewhere that is a fifth of its width.)"""
        for name, g in self.got.items():
            if g["H"] < 2.5 * g["leafy"]:
                continue
            with self.subTest(name):
                leafy = [r for i, r in enumerate(g["reaches"][:9]) if i and i / 10 > g["bare"] + 0.05]
                self.assertGreater(min(leafy), 0.84 if g["ends"] > 40 else 0.8, " ".join(f"{r:.2f}" for r in g["reaches"]))

    def test_a_shrub_is_leafy_from_where_it_is_recorded_to_be(self):
        """A twentieth of its leaves are within a sixth of its height of the
        lowest leaf the catalogue records. A saskatoon's had begun at 0.32 of its
        height where 0.1 is recorded, and across a yard it was a ball on legs:
        few ends of the outline's skin fall where a crown is narrow, and those
        face the ground and stand clear of it (V4.76)."""
        seen = 0
        for name, g in self.got.items():
            if g["crown"]:
                continue
            seen += 1
            with self.subTest(name):
                self.assertLess(g["lowest"] - g["bare"], 0.17)
        self.assertGreater(seen, 20)

    def test_no_twig_is_two_side_by_side(self):
        """A branch end is a picture with its own twig in it. Where one lies
        along the wood, the wood stops at its foot: run on, it was a second twig
        a few millimetres from the first (V4.76)."""
        got = run_node(_bodies() + """
const PS = %s, out = {};
let G = null, W = []; { const was = _hbEnds; _hbEnds = (g, ...a) => { G = g; return was(g, ...a); }; }
{ const was = woodStrip; woodStrip = (S, a, b, ...r) => { W.push([a, b]); return was(S, a, b, ...r); }; }
for (const n in PS) {
  W = []; const p = PS[n];
  if (p.drawn.body === 'crown') buildCrownGeo(p, 0); else buildWoodyGeo(p, 0);
  const h = G.P.sprig.h * G.P.gain; let along = 0, past = 0;
  for (const f of G.feet) for (const [a, b] of W) {
    const d = _lbAdd(b, a, -1), l = _hbLen(d), v = _lbAdd(f.root, a, -1), t = _hbDot(v, d) / l;
    if (t < 0 || t > l || _hbLen(_lbAdd(v, d, -t / l)) > 1e-6 || _hbDot(f.T, d) / l < 0.999999) continue;      // (laid along it, not by chance within half a degree)
    along++; if (l - t > 0.1 * h) past++;      // (a stub shorter than that is inside the picture's own foot)
  }
  out[n] = [G.feet.length, along, past];
}
console.log(JSON.stringify(out));""" % json.dumps({n: self.plants[n] for n in ("alnus alnobetula", "cornus sericea", "populus tremuloides")}))
        for name, (cards, along, past) in got.items():
            with self.subTest(name):
                self.assertGreater(along, 0.08 * cards, "none lies along its shoot: nothing was tested")
                self.assertEqual(past, 0)

    def test_from_any_side_a_shoot_has_leaves_on_it(self):
        """A leaf card seen edge on is drawn in to its foot. Where all of a shoot's
        lay one way they went together, and left a bare stick with its berries on
        (V4.76): the last two now lie across each other. One end in a hundred
        went bare on these three; the rule here is the shader's (22f `spSeen`)."""
        got = run_node(_bodies() + """
const PS = %s, out = {};
const step = ([a, b], x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
let G = null, cur = -1, C = [];
{ const was = _hbEnds; _hbEnds = (g, ...a) => { G = g; g.shoots.forEach = function (f) { for (let i = 0; i < this.length; i++) { cur = i; f(this[i], i, this); } cur = -1; }; return was(g, ...a); }; }
{ const was = _spLie; _spLie = (...a) => { const r = was(...a); if (cur >= 0) C.push([cur, a[1].slice(), r[0], r[1]]); return r; }; }
for (const n in PS) {
  C = []; buildWoodyGeo(PS[n], 0);
  let bare = 0, all = 0; const far = Math.max(2.5, 1.6 * Math.max(G.P.H, 2 * G.P.R));
  for (let q = 0; q < 8; q++) {
    const eye = [far * Math.sin(q * 0.785 + 0.2), 1.65, far * Math.cos(q * 0.785 + 0.2)], most = new Map();
    for (const [i, at, T, N] of C) {
      if (G.shoots[i].on) continue;
      const e = _lbUnit(_lbAdd(eye, at, -1)), S = _lbCross(T, N), w = Math.hypot(_hbDot(e, N), _hbDot(e, S)), x = _hbDot(e, N) / w, y = _hbDot(e, S) / w, on = _hbDot(e, T);
      const t = SPRIG.turn * y * Math.max(-1, Math.min(1, x / SPRIG.over));
      most.set(i, Math.max(most.get(i) || 0, step(SPRIG.slim, Math.sqrt(Math.max(0, 1 - on * on))) * step(SPRIG.thin, Math.abs(x * Math.cos(t) + y * Math.sin(t)))));
    }
    // (A shoot that points at the eye is a dot, and no stick.)
    for (const [i, o] of most) { const s = G.shoots[i]; all++; if (o < 0.4 && Math.abs(_hbDot(_lbUnit(_lbAdd(s.b, s.a, -1)), _lbUnit(_lbAdd(eye, s.a, -1)))) < 0.85) bare++; }
  }
  out[n] = [bare / all, all];
}
console.log(JSON.stringify(out));""" % json.dumps({n: self.plants[n] for n in ("symphoricarpos albus", "salix petiolaris", "ribes hudsonianum")}))
        for name, (bare, seen) in got.items():
            with self.subTest(name):
                self.assertGreater(seen, 200)
                self.assertLess(bare, 0.007)

    def test_a_birch_is_open_and_the_sky_is_seen_through_it(self):
        """Through a paper birch's crown a third of what is behind it shows, by
        its photograph, in gaps all over it and not in a few large ones: it wears
        `open` of the leaf an even crown has, on more and smaller ends (V4.76)."""
        got = run_node(_bodies() + """
const p = %s, row = HABITS['betula papyrifera'], keep = Object.assign({}, row), out = { open: row.open };
let E = 0, G = null; { const was = _hbEnds; _hbEnds = (g, ...a) => { const e = was(g, ...a); E = e.length; G = g; return e; }; }
for (const k of ['own', 'even']) {
  if (k === 'even') { delete row.open; delete row.per; }
  const tris = buildCrownGeo(p, 0).foliageGeo.userData.woody.triangles, n = G.F.idx.length / 6;
  out[k] = { leaf: n * Math.pow(G.P.gain * G.P.sprig.h, 2), ends: E, size: G.P.sprig.h * G.P.gain, share: tris / G.P.budget };
}
console.log(JSON.stringify(out));""" % json.dumps(self.plants["betula papyrifera"]))
        self.assertAlmostEqual(got["own"]["leaf"] / got["even"]["leaf"], got["open"], delta=0.12)
        self.assertGreater(got["own"]["ends"], 1.6 * got["even"]["ends"])
        self.assertLess(got["own"]["size"], 0.85 * got["even"]["size"])
        self.assertLessEqual(got["own"]["share"], 1.0)

    def test_a_thread_can_hand_every_one_of_them_over(self):
        """What a background thread gives for a tree goes to the page as a message,
        and a message cannot hold a function. One stood in a crown's plan while
        V5.16 was made: every thread failed, and the page grew each tree itself,
        with the window standing still. Nothing looked wrong."""
        conifers = _drawn(conifers=True)
        self.assertIn("pinus contorta", conifers)
        got = run_node(_bodies() + _POSTS + """
const PS = %s, out = {};
for (const n in PS) out[n] = posts(PS[n].drawn.body === 'crown' ? buildCrownGeo(PS[n], 0) : buildWoodyGeo(PS[n], 0));
console.log(JSON.stringify(out));""" % json.dumps(conifers))
        got.update({n: g["posts"] for n, g in self.got.items()})
        self.assertGreater(len(got), 45)
        self.assertEqual({n: why for n, why in got.items() if why}, {})

    def test_its_feet_are_in_the_ground_and_nothing_else_is(self):
        for name, g in self.got.items():
            with self.subTest(name):
                self.assertEqual(g["under"], 0)
                if g["trunk"]:
                    continue
                foot = self.rows()[name]["foot"]
                self.assertTrue(g["feet"])
                for out, y, thick in g["feet"]:
                    self.assertLess(out, foot + 0.01, "a stem stands outside the plant's foot")
                    self.assertLessEqual(y, -0.8 * thick, "a leaning stem's cut edge shows")

    def rows(self):
        if not hasattr(type(self), "_rows"):
            type(self)._rows = run_node(_bodies() + "const PS = %s, o = {}; for (const n in PS) o[n] = woodyHabitFor(PS[n]); console.log(JSON.stringify(o));"
                                        % json.dumps(self.plants))
        return self._rows

    def test_it_forks_again_and_again(self):
        """*"Should look more branched and like a shrub."* From the ground to a
        leafy end wood divides several times (a half-metre rose, all of whose
        stems end in one, has nothing to divide for)."""
        seen = 0
        for name, g in self.got.items():
            with self.subTest(name):
                if g["ends"] > 100:
                    self.assertGreater(g["passed"], 3)
                    seen += 1
        self.assertGreater(seen, 25)

    def test_it_is_full_on_every_side(self):
        for name, g in self.got.items():
            with self.subTest(name):
                # (Of a shrub with fewer than thirty ends, three to an eighth, that there is one.)
                self.assertGreater(g["sides"], 0.45 if g["ends"] >= 30 else 0, "an eighth of the crown has less than half its share")

    def test_wood_thins_outward_and_an_arm_is_no_thicker_than_what_bears_it(self):
        for name, g in self.got.items():
            with self.subTest(name):
                self.assertEqual(g["thicker"], 0)
                self.assertEqual(g["fat"], 0)

    def test_a_branch_does_not_double_back(self):
        for name, g in self.got.items():
            with self.subTest(name):
                self.assertLess(g["sharp"] / g["turns"], 0.01)

    def test_one_that_is_bare_below_is_bare_there(self):
        seen = 0
        for name, g in self.got.items():
            with self.subTest(name):
                if not g["crown"] and g["bare"]:
                    seen += 1
                    self.assertGreaterEqual(g["low"], g["bare"] - 1e-6)
        self.assertGreater(seen, 5)

    def test_a_poplar_is_a_big_tree_and_an_aspen_a_slender_one(self):
        """*"Tree form is too skinny at maturity"*; *"I think the trunk and
        limbs"*. It was 48 cm through at 25 metres."""
        poplar, aspen, birch = (self.got[n] for n in ("populus balsamifera", "populus tremuloides", "betula papyrifera"))
        self.assertTrue(0.7 < poplar["trunk"] < 1.05, poplar["trunk"])
        for slender in (aspen, birch):
            self.assertLess(slender["trunk"] / slender["H"], 0.6 * poplar["trunk"] / poplar["H"])

    def test_a_sandbar_willow_is_a_patch_of_wands(self):
        """*"The whole structure is wrong. As a shrub this is essential."* It was one
        clump, its shoots lying out from stem to stem. Its photographs show upright
        wands all over a patch, tall in its middle and short at its edge, some of
        them knee high, and every shoot running up beside the stem it is on (V4.77)."""
        got = run_node(_bodies() + """
          const PS = %s, out = {};
          for (const n in PS) {
            const AX = [];
            let G = null;
            { const was = _hbWood; _hbWood = (g, pts, rs) => { AX.push(pts); G = g; return was(g, pts, rs); }; }
            const flat = [], card = woodySprigCard;
            woodySprigCard = (g, end, at, T, ...rest) => { flat.push(T[1]); return card(g, end, at, T, ...rest); };
            buildWoodyGeo(PS[n], 0);
            const { H, R } = G.P, foot = (a) => a[0][1] < 0, off = (q) => Math.hypot(q[0], q[2]) / R;
            const stems = AX.filter(foot).map((a) => [off(a[0]), a[a.length - 1][1] / H]).sort((a, b) => a[0] - b[0]);
            const up = AX.filter((a) => !foot(a)).map((a) => { const d = _lbUnit(_lbAdd(a[a.length - 1], a[0], -1)); return d[1]; });
            out[n] = { stems, up: up.sort((a, b) => a - b), flat: flat.sort((a, b) => a - b), H };
          }
          console.log(JSON.stringify(out));""" % json.dumps({n: self.plants[n] for n in ("salix interior", "salix petiolaris")}))
        g, other = got["salix interior"], got["salix petiolaris"]
        mean = lambda q: sum(q) / len(q)
        third = len(g["stems"]) // 3
        self.assertGreater(len(g["stems"]), 25)
        self.assertGreater(g["stems"][-1][0], 0.7, "its stems do not stand over the whole patch")
        self.assertGreater(mean([h for _, h in g["stems"][:third]]), 1.5 * mean([h for _, h in g["stems"][-third:]]), "no shorter at its edge")
        self.assertGreater(sum(h * g["H"] < 1.0 for _, h in g["stems"]), 4, "no young ones to make it leafy at the foot")
        # Nine shoots in ten, and nine leafy pictures in ten, stand within 60 degrees of upright.
        for what in ("up", "flat"):
            self.assertGreater(g[what][len(g[what]) // 10], 0.5, what)
            self.assertLess(other[what][len(other[what]) // 10], 0.45, "the measure tells nothing")

    def test_the_wood_leaves_the_leaves_their_share(self):
        for name, g in self.got.items():
            with self.subTest(name):
                self.assertLess(g["wood"], 0.5)
                self.assertLess(g["all"], 1.03)


if __name__ == "__main__":
    unittest.main()
