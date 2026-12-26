"""
tests/test_elm_and_oak.py — the American Elm and the Bur Oak (V5.02, F402).

The owner, 26 December 2026: *"Rebuild elms and oak"*. The example park's two
great elms and its oak were the last crude trees in it: a painted ball on a
baked trunk, black poles from across the grass, for neither had been read from
photographs. ``docs/plans/V5.02-the-elm-and-the-oak.md`` says what the
photographs show and what was made of it.

Neither grows like a tree the viewer had. An elm has no trunk above a quarter
of its height: it divides there into steep arms that arch out, and its twigs
hang from them. A bur oak's trunk goes on, short and stout, and bears great
crooked limbs nearly level. So ``html/scene3d/22h-habit.js`` has words it had
not (`split`, `stout`, `arch`, `curve`, `off`), the crown an outline (`vase`),
the bark a pattern (`ridge`), and a leaf a lopsided foot (`skew`), a wheel at
the end of its shoot (`tuft`) and lobes cut to the midrib. Under Node, on the
real chunks, at the sizes the scene gives them:

* the elm's trunk ends where it divides, a young one's does not, and each arm
  comes out of the trunk's side and carries its share;
* its twigs hang from its arms; the oak's do not, and none is a nest on its bark;
* a great limb is carried round its bends at Lifelike and turns no corner;
* the ridges run up the trunk and not round it;
* the leaves are an elm's and a bur oak's.

What every read tree must do (its size, its budget, its year of parts) is held
for these two with the rest, in ``test_woody_habit``, ``test_woody_sprays``,
``test_woody_parts`` and ``test_bark``. How they LOOK is the owner's to judge
(docs/OWNER_CHECKS.md).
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
from tests.test_bark import _code as _barks  # noqa: E402
from tests.test_woody_habit import _bodies  # noqa: E402

ELM, OAK = "Ulmus americana", "Quercus macrocarpa"


def _row(name):
    rows = json.loads((pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))
    return next(r for r in rows if r["scientific_name"] == name)


def _tree(name, tall, wide, grown=True):
    """The tree as the scene has it, this tall and this wide: a grown one at a
    size of its own, or a young one of the size the catalogue records."""
    from src import tree_habit
    row = _row(name)
    full = (tall, wide) if grown else (float(row["mature_height_m"]), 1.5 * float(row["spacing_m"]))
    p = dict(row, height_m=tall, canopy_m=wide, mature_height_m=full[0], mature_canopy_m=full[1], x=0, y=0)
    tree_habit.apply_tree_habits([p])
    sci = name.lower()
    return {"species": sci, "genus": sci.split()[0], "plant_type": "tree", "height_m": tall, "drawn": p["drawn"]}


_GROW = """
const PS = %s, WITHOUT = %s, out = {};
let AX = [], ENDS = [], BODY = null, TRUNKS = [], ROOTS = [], RINGS = [];
{ const was = _hbWood; _hbWood = (G, pts, rs) => { AX.push({ pts, rs }); return was(G, pts, rs); }; }
{ const was = _hbAxis; _hbAxis = (G, hb, at, d, Q, most, root) => { if (TRUNKS === null) ROOTS.push({ at, n: Q.length, root }); return was(G, hb, at, d, Q, most, root); }; }
{ const was = _hbEnds; _hbEnds = (G, ...a) => { ENDS = was(G, ...a); BODY = G; return ENDS; }; }
{ const was = _hbTree; _hbTree = (G, hb) => { TRUNKS = null; const T = was(G, hb); return (TRUNKS = T); }; }
{ const was = _crTube; _crTube = (S, pts, r, end, sides, fall, wide) => { if (wide) RINGS = pts.map((q, i) => [q[1], wide(i) / r]); return was(S, pts, r, end, sides, fall, wide); }; }
const turn = (a, b, c) => { const u = _lbUnit(_lbAdd(b, a, -1)), v = _lbUnit(_lbAdd(c, b, -1)); return Math.acos(Math.max(-1, Math.min(1, _hbDot(u, v)))); };
const far = (a, b) => _hbLen(_lbAdd(b, a, -1));
function measure(p) {
  AX = []; ROOTS = []; RINGS = [];
  buildCrownGeo(p, 0);
  const { H, R } = BODY.P, T = TRUNKS[0], thick = [];
  let down = 0, nest = 0, low = 0;
  for (const { pts, rs } of AX) {
    const m = pts.length, a = pts[m - 2], b = pts[m - 1];
    for (let j = 1; j + 1 < m; j++) if (rs[j] >= 0.06 && Math.min(far(pts[j], pts[j - 1]), far(pts[j], pts[j + 1])) > 0.02) thick.push(turn(pts[j - 1], pts[j], pts[j + 1]));
    if ((b[1] - a[1]) / far(a, b) < -0.25) down++;                       // hangs: more than a sixth of a right angle under level
  }
  for (const s of ENDS) if (s.b[1] < T.y1) { low++; if (_lbLen2(s.b[0], s.b[2]) < 0.15 * R) nest++; }
  const arms = ROOTS.filter((r) => r.root);
  return { H: H, ends: ENDS.length, trunk: T.y1 / H, girth: 2 * T.r, arms: ROOTS.length, share: Math.min(...arms.map((r) => r.n * ROOTS.length / ENDS.length)),
    from: Math.min(...ROOTS.map((r) => r.at[1])) / H, inside: arms.map((r) => { const t = r.root[1] / T.y1; return far(r.root, _crAt(T.pts, t)) / T.at(t); }),
    turns: thick.length, worst: Math.max(0, ...thick), corners: thick.filter((t) => t > 0.85).length, down: down / AX.length, nest: low ? nest / low : 0, rings: RINGS };
}
for (const n in PS) for (const q of [1, 2]) { QUALITY = q; out[n + '|' + q] = measure(PS[n]); }
for (const [n, word] of WITHOUT) {
  const row = HABITS[PS[n].species], was = row[word]; delete row[word]; QUALITY = 2;
  out[n + '|2|' + word] = measure(PS[n]); row[word] = was;
}
console.log(JSON.stringify(out));
"""

#: (which, height, crown, whether it is grown): the two sizes the example park has them at, the catalogue's own, and young.
TREES = {"elm": (ELM, 19.5, 18.6, True), "elm grown": (ELM, 25.0, 15.0, True), "elm young": (ELM, 2.8, 2.0, False), "elm half": (ELM, 12.0, 8.0, False),
         "oak": (OAK, 7.0, 6.0, True), "oak slim": (OAK, 7.0, 3.0, True), "oak grown": (OAK, 18.0, 15.0, True)}
#: What a tree is without one word of its row.
WITHOUT = [("elm", "arch"), ("elm", "droop"), ("elm", "curve"), ("oak grown", "curve"), ("oak grown", "off")]


class TheReadings(unittest.TestCase):

    def test_both_are_read_off_photographs_and_drawn_from_that(self):
        """The oak's leaf was put down as 20 cm with no source. The Flora of North
        America gives 7 to 15 for most, and the plan says why it is 14 and what
        two leaves held in a hand measure."""
        for name, form, leaf in ((ELM, "vase", 12), (OAK, "rounded", 14)):
            with self.subTest(name):
                row = _row(name)
                self.assertEqual((row["leaf_data_source"], row["crown_shape"], float(row["leaf_size_cm"])), ("photo", form, leaf))
                drawn = _tree(name, 18.0, 15.0)["drawn"]
                self.assertEqual((drawn["body"], drawn["form"], drawn["trunks"], drawn["leaf_m"]), ("crown", form, 1, leaf / 100))

    def test_no_other_tree_is_called_a_vase(self):
        """(Some shrubs are, in a vocabulary of their own: src/shrub_habit.py.)"""
        rows = json.loads((pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))
        self.assertEqual([r["scientific_name"] for r in rows if r["plant_type"] == "tree" and r.get("crown_shape") == "vase"], [ELM])


@skip_without_node
class HowTheyBranch(unittest.TestCase):
    """At both Details that draw a crown leaf by leaf, 1 Balanced and 2 Lifelike."""

    @classmethod
    def setUpClass(cls):
        cls.got = run_node(_bodies() + _GROW % (json.dumps({k: _tree(*v) for k, v in TREES.items()}), json.dumps(WITHOUT)))

    def _each(self, *names):
        for name in names:
            for detail in (1, 2):
                with self.subTest(f"{name}, Detail {detail}"):
                    yield self.got[f"{name}|{detail}"]

    def test_an_elm_has_no_trunk_above_a_quarter_of_its_height(self):
        for g in self._each("elm", "elm grown", "elm half"):
            self.assertAlmostEqual(g["trunk"], 0.24, 2)
            self.assertTrue(0.15 <= g["from"] <= 0.2, "its arms leave where the trunk divides")
            self.assertTrue(4 <= g["arms"] <= 6, "a few that are as good as trunks")

    def test_a_young_one_still_has_its_leader(self):
        for g in self._each("elm young"):
            self.assertGreater(g["trunk"], 0.7)
            self.assertEqual(g["inside"], [])

    def test_an_oaks_goes_on(self):
        for g in self._each("oak", "oak grown"):
            self.assertAlmostEqual(g["trunk"], 0.64, 2)
            self.assertGreater(g["arms"], 12)

    def test_an_arm_comes_out_of_the_trunk_and_carries_its_share(self):
        """Begun at the trunk's middle, the trunk had a waist under its arms;
        begun at its edge, an arm stood beside it. And an arm with a handful of
        twigs was a long bare pole up the middle of the crown."""
        for g in self._each("elm", "elm grown", "elm half"):
            self.assertEqual(len(g["inside"]), g["arms"] - 1)
            self.assertTrue(all(0.1 < r < 0.95 for r in g["inside"]), g["inside"])
            if g["arms"] > 4:
                self.assertGreater(g["share"], 0.5)

    def test_the_trunk_is_the_same_trunk_at_both_details(self):
        """Balanced gives a crown fewer twigs, and what each adds had a most it
        might be: an elm of 25 m stood on 46 cm at one Detail and 73 at the other."""
        for name in TREES:
            with self.subTest(name):
                self.assertAlmostEqual(self.got[f"{name}|1"]["girth"], self.got[f"{name}|2"]["girth"], 3)
        self.assertTrue(0.6 < self.got["elm|2"]["girth"] < 0.8)
        self.assertTrue(0.8 < self.got["elm grown|2"]["girth"] < 1.0)
        self.assertTrue(0.6 < self.got["oak grown|2"]["girth"] < 0.85)

    def test_a_slim_crown_stands_on_a_slimmer_trunk(self):
        """The oak by the park's road was measured 7 m by 3: on the trunk of one
        twice as broad it was, in April, a snag with twigs on it."""
        broad, slim = self.got["oak|1"]["girth"], self.got["oak slim|1"]["girth"]
        self.assertTrue(0.15 < slim < 0.22, slim)
        self.assertGreater(broad, 1.3 * slim)

    def test_a_stout_trunk_stands_on_a_foot(self):
        """Its own next points were among the rings of its foot, and a short
        stout one was given none: it went into the ground like a post."""
        for g in self._each("elm", "elm grown", "oak grown", "oak"):
            up, wide = zip(*g["rings"])
            self.assertEqual(list(up), sorted(up), "the rings are out of order: the trunk folds over itself")
            self.assertGreater(wide[0], 1.4)
            self.assertLess(wide[3], 1.05)

    def test_an_elms_twigs_hang_from_its_arms(self):
        with_, without = self.got["elm|2"]["down"], self.got["elm|2|arch"]["down"]
        self.assertGreater(with_, 0.2)
        self.assertGreater(with_, 1.4 * without)

    def test_a_great_limb_is_carried_round_its_bends(self):
        """Drawn straight from fork to fork, a crooked limb over whoever stands
        under it was a bent pipe. At Lifelike it is cut into lengths that go
        round, and none turns more than an elbow does."""
        for name in ("elm", "oak grown"):
            with self.subTest(name):
                round_, straight = self.got[f"{name}|2"], self.got[f"{name}|2|curve"]
                self.assertGreater(round_["turns"], 1.4 * straight["turns"])
                self.assertLess(round_["worst"], 0.8 * straight["worst"])
        for g in self._each("elm", "elm grown", "elm half", "oak", "oak grown"):
            self.assertEqual(g["corners"], 0)

    def test_no_nest_of_twigs_on_an_oaks_bark(self):
        """Where a round crown's outline comes in to the trunk its lowest leafy
        ends lay against the bark."""
        with_, without = self.got["oak grown|2"]["nest"], self.got["oak grown|2|off"]["nest"]
        self.assertGreater(without, 0.02)
        self.assertLess(with_, 0.01)


_LEAVES = """
const flat = { rise: 0, droop: 0, twist: 0, fold: 0, cup: 0, ph: 0 }, out = {};
const blade = (o, pts, own) => { const B = _spNew(); sprigBlade(B, [0, 0, 0], [0, 1, 0], [0, 0, 1], 1, o, pts, own, flat); return B.leaf; };
const area = (L) => { let sum = 0, over = 0; for (let i = 0; i < L.idx.length; i += 3) { const [a, b, c] = [0, 1, 2].map((k) => L.pos.slice(3 * L.idx[i + k], 3 * L.idx[i + k] + 3));
  const s = ((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2; sum += s; if (s < -1e-6) over -= s; } return { sum: Math.abs(sum), over: over }; };
const inside = (pts) => { let s = 0; for (let i = 0; i + 1 < pts.length; i++) s += (pts[i][0] + pts[i + 1][0]) * (pts[i + 1][1] - pts[i][1]); return s; };        // both halves of the outline
{ // An elm's foot, and the same leaf with no lean to it.
  const o = sprigRowFor({ species: 'ulmus americana', genus: 'ulmus', drawn: { leaf_m: 0.12, leaf_shape: 'elliptic', arrangement: 'alternate' } }).leaf, pts = sprigOutline(o, 200);
  const foot = (oo, own) => { const L = blade(oo, pts, own), low = [0, 0]; for (let i = 0; i < L.pos.length; i += 3) { const x = L.pos[i], y = L.pos[i + 1], k = x > 0 ? 1 : 0; if (Math.abs(x) > 0.02) low[k] = Math.min(low[k], y); } return low; };
  out.elm = { skew: [[0.01, 0], [0.05, 0]].map((own) => foot(o, own)), plain: foot(Object.assign({}, o, { skew: 0 }), [0.01, 0]) };
}
{ // An oak's two outlines: what is filled is the leaf, and not the bays between its lobes.
  const row = sprigRowFor({ species: 'quercus macrocarpa', genus: 'quercus', drawn: { leaf_m: 0.14, leaf_shape: 'lobed', arrangement: 'alternate' } }), o = Object.assign({}, row.leaf, { other: null });
  const one = (pts) => { const a = area(blade(o, pts, [0, 0])), b = area(blade(o, pts.map((q) => [q[0], q[1]]), [0, 0])); return { filled: a.sum / inside(pts), over: a.over / inside(pts), unsaid: b.over / inside(pts) }; };
  out.oak = [row.leaf.shape, row.leaf.other[0]].map(one);
  const waist = row.leaf.shape.filter((q) => q[1] > 0.4 && q[1] < 0.55).map((q) => q[0]);
  out.waist = Math.min(...waist) / Math.max(...row.leaf.shape.map((q) => q[0]));
  // Where its leaves are on a branch end: the share of them within a hand's breadth of the end of a shoot.
  const g = _hdUnit(SPRIG_HANGS[0]), hold = (r) => { const B = sprigBuild(r, 0.14, 0.69, g, 77), most = B.leaves.map((l) => Math.min(...B.ends.map((e) => _hdLen(_hdSub(l.at, e.slice(0, 3)))))); return most.filter((v) => v < 0.1).length / most.length; };
  out.wheel = [hold(row), hold(Object.assign({}, row, { tuft: 0 }))];
}
out.vase = [0, 0.2, 0.3, 0.5, 0.7, 0.8, 0.9, 1].map((u) => crownEnvelope('vase', 0.2 + 0.8 * u, 0.2));
out.round = [0, 0.2, 0.42, 0.7, 0.9].map((u) => crownEnvelope('rounded', 0.2 + 0.8 * u, 0.2));
console.log(JSON.stringify(out));
"""


@skip_without_node
class TheirLeaves(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.got = run_node(_bodies() + _LEAVES)

    def test_an_elms_leaf_is_lopsided_at_its_foot(self):
        """One side of the blade starts lower down the stalk than the other, and
        not the same side on every leaf."""
        (l0, r0), (l1, r1) = self.got["elm"]["skew"]
        self.assertGreater(abs(l0 - r0), 0.02)
        self.assertGreater(abs(l1 - r1), 0.02)
        self.assertLess((l0 - r0) * (l1 - r1), 0, "every leaf leans one way")
        left, right = self.got["elm"]["plain"]
        self.assertAlmostEqual(left, right, 6)

    def test_an_oaks_leaf_is_open_between_its_lobes(self):
        """A lobe that goes straight out from the midrib folded its strip over the
        bay beside it, and the leaf was a paddle."""
        for name, leaf in zip(("fan over a waist", "four pairs"), self.got["oak"]):
            with self.subTest(name):
                self.assertAlmostEqual(leaf["filled"], 1, 2)
                self.assertLess(leaf["over"], 0.04, "a strip folded back over a bay")
        self.assertLess(self.got["waist"], 0.15, "cut nearly to the midrib")

    def test_an_oaks_leaves_are_in_a_wheel_at_the_end(self):
        tuft, along = self.got["wheel"]
        self.assertGreater(tuft, 0.8, "within a hand's breadth of it")
        self.assertLess(along, 0.7, "the word does nothing")

    def test_the_outline_of_an_elm_is_a_vase(self):
        """Slim where its twigs hang lowest, widest at seven tenths, and nearly
        flat over the top; a round crown is widest under its middle."""
        v = self.got["vase"]
        self.assertLess(v[0], 0.4)
        self.assertEqual(max(v), v[4])
        self.assertGreater(v[5], 0.9)
        self.assertGreater(v[6], 0.75)
        self.assertAlmostEqual(v[7], 0)
        self.assertGreater(self.got["round"][0], 1.8 * v[0])


@skip_without_node
class TheirBark(unittest.TestCase):

    def test_its_ridges_run_up_the_trunk(self):
        """What was there before stood in rings on a bole as stout as these. A
        mark changes less up the trunk than as far round it, at each of three
        distances, and by more than the older pattern's did."""
        got = run_node(_barks() + """
const out = {};
for (const name of ['ridge', 'furrow']) {
  const a = barkBytes(name, 96), at = (x, y) => a.skin[(((y + a.h) % a.h) * a.w + (x + a.w) % a.w) * 4 + 1];
  const off = (dx, dy) => { let d = 0; for (let y = 0; y < a.h; y++) for (let x = 0; x < a.w; x++) d += Math.abs(at(x, y) - at(x + dx, y + dy)); return d / (a.w * a.h); };
  out[name] = [2, 4, 6].map((k) => off(k, 0) / off(0, k));
}
console.log(JSON.stringify(out));""")
        for ridge, furrow in zip(got["ridge"], got["furrow"]):
            self.assertGreater(ridge, 1.3)
            self.assertGreater(ridge, 1.12 * furrow)


if __name__ == "__main__":
    unittest.main()
