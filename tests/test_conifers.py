"""
tests/test_conifers.py — needles, tiers, cones and winter (V4.65, F369).

The owner, of the Jack Pine: *"Needles should be in clumps, The tree form look
sparse and deciduous. I'm not sure if the model includes cones"*; of the Common
Juniper: *"The shape is the least accurate aspect as it looks disconnected."*
A conifer's spray was one flat painted mask, on limbs that forked as an apple
tree's do.

Under Node, on the real chunks (``html/scene3d/22g-conifers.js``):

* a branch end is built needle by needle, at the length the catalogue records
  and what its photographs show it is by, all round its twigs; a pine's are in
  pairs and only toward the end of each shoot; a tamarack in winter keeps the
  spurs they stood on;
* a spruce's limbs are tiers inside its outline, widest at the foot, none of
  them underground; a pine is a cone while it is young and not when it is old;
* a low juniper has shoots all over it, not round its rim;
* one with an outline of its own keeps to it: a fir is a spire with a steeple, a
  Douglas fir is blunt, a lodgepole pine is a column (V5.16).

With ``--all`` the real viewer draws them (``html/sprig_probe.html``): as full
from every side, one colour near and far, a juniper bronze in winter, a
tamarack bare. The cones are ``tests/test_woody_parts.py``'s, with every other
plant's flowers and fruit. How it LOOKS is the owner's (docs/OWNER_CHECKS.md).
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

from src import town_trees  # noqa: E402
from src.taxon_names import two_words  # noqa: E402
from tests._support import run_node, skip_without_node, slow  # noqa: E402
from tests.test_woody_sprays import _builder, _function, _js, _measure  # noqa: E402

CONIFERS = "22g-conifers.js"
#: species: (leaf outline, its recorded needle in metres, the branch end built)
KINDS = {
    "picea glauca": ("needle", 0.018, 0.3), "picea mariana": ("needle", 0.01, 0.22),
    "pinus banksiana": ("needle", 0.03, 0.42), "larix laricina": ("needle", 0.025, 0.38),
    "juniperus communis": ("awl", 0.012, 0.22), "juniperus horizontalis": ("scale", 0.005, 0.12),
    "pinus contorta": ("needle", 0.05, 0.5), "pseudotsuga menziesii": ("needle", 0.025, 0.34), "abies balsamea": ("needle", 0.02, 0.3),
    "juniperus scopulorum": ("scale", 0.006, 0.12),        # (recorded 2 mm: a branch end is built of none under 6, 22d-woodysprays.js)
    # What a street's are (V5.39, data/town_trees.json).
    "picea pungens": ("needle", 0.025, 0.34), "pinus sylvestris": ("needle", 0.055, 0.5), "larix sibirica": ("needle", 0.029, 0.4),
}


def _rows() -> dict:
    """Each conifer's row: the catalogue's, or the town's."""
    return {two_words(r["scientific_name"]): r for r in json.loads(
        (pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8")) + list(town_trees.trees())}


def _code():
    return _builder() + _js(CONIFERS)


_ENDS = """
const KINDS = %s, out = {};
// Every needle of a build: where it stands and where it ends.
const needles = (B) => {
  const got = [], P = B.leaf.pos, A = B.leaf.at, at = (i) => [P[3 * i], P[3 * i + 1], P[3 * i + 2]];
  for (let i = 0, foot = null; i < A.length / 3; i++) {
    if (A[3 * i + 1] === 0 && !foot) { foot = _hdMul(_hdAdd(at(i), at(i + 1)), 0.5); i++; }
    else if (A[3 * i + 1] === 1) { got.push([foot, at(i)]); foot = null; }
  }
  return got;
};
for (const sp in KINDS) {
  const [shape, L, h] = KINDS[sp], p = { species: sp, genus: sp.split(' ')[0], drawn: { leaf_m: L, leaf_shape: shape } }, row = sprigRowFor(p);
  const got = out[sp] = { row: { borne: row.needle.borne, long: row.needle.long || 1, held: row.needle.held, needled: row.needled, comb: row.needle.comb || 0 }, ends: [] };
  SPRIG_HANGS.forEach((hang, i) => {
    const g = _hdUnit(hang), how = { px: 400 }, full = sprigBuild(row, L, h, g, 77 + i, how), bare = sprigBuild(row, L, h, g, 77 + i, { px: 400, leafy: false });
    const small = sprigBuild(row, L, h, g, 77 + i, { px: 60 }), again = sprigBuild(row, L, h, g, 77 + i, how);
    let bad = 0;
    for (const B of [full, bare, small]) for (const M of [B.leaf, B.wood]) for (const k in M) for (const v of M[k]) if (!Number.isFinite(v)) bad++;
    const N = needles(full), len = N.map(([a, b]) => _hdLen(_hdSub(b, a))).sort((a, b) => a - b), area = (B) => needles(B).reduce((s, [a, b]) => s + _hdLen(_hdSub(b, a)), 0) * row.needle.wide * Math.max(1, Math.round(h / (B === small ? 60 : 400) / row.needle.wide));
    const tips = full.ends.map((e) => [e[0], e[1], e[2]]), off = N.map(([a]) => Math.min(...tips.map((t) => _hdLen(_hdSub(t, a))))).sort((a, b) => a - b);
    got.ends.push({ bad, n: N.length, built: full.n, usual: len[len.length >> 1], longest: len[len.length - 1],
      behind: N.filter(([a, b]) => b[2] - a[2] < -0.3 * L).length / N.length, before: N.filter(([a, b]) => b[2] - a[2] > 0.3 * L).length / N.length,
      far: off[Math.floor(0.97 * off.length)], top: Math.max(...tips.map((t) => t[1])),
      twigs: full.ends.length, known: full.ends.filter((e, k) => full.twigs[k] && full.twigs[k].idx[1] > full.twigs[k].idx[0]).length,
      same: JSON.stringify(full.ends) === JSON.stringify(bare.ends), again: JSON.stringify(full.leaf.pos) === JSON.stringify(again.leaf.pos),
      bare_leaf: bare.leaf.idx.length, bare_wood: bare.wood.idx.length, full_wood: full.wood.idx.length,
      small: needles(small).length, covers: area(small) / area(full), white: full.leaf.own.filter((v, k) => k %% 3 === 1 && v < -0.2).length / (full.leaf.own.length / 3) });
  });
}
console.log(JSON.stringify(out));
"""


@skip_without_node
class ABranchEndOfNeedles(unittest.TestCase):
    got = None

    @classmethod
    def setUpClass(cls):
        cls.got = run_node(_code() + _ENDS % json.dumps(KINDS))

    def _ends(self):
        for species, (_shape, leaf, length) in KINDS.items():
            for i, end in enumerate(self.got[species]["ends"]):
                yield f"{species}, end {i}", self.got[species]["row"], leaf, length, end

    def test_every_one_is_built_and_is_a_number(self):
        for which, row, _leaf, _length, end in self._ends():
            with self.subTest(which):
                self.assertTrue(row["needled"])
                self.assertEqual(end["bad"], 0)
                self.assertGreater(end["n"], 60)
                self.assertTrue(end["again"], "the same end was built two ways")

    def test_a_needle_is_as_long_as_it_is_in_life(self):
        """The recorded length, by what the photographs show where they show
        longer (`long`); shorter at a twig's very tip, where they are new."""
        for which, row, leaf, _length, end in self._ends():
            with self.subTest(which):
                life = leaf * row["long"]
                self.assertTrue(0.7 * life < end["usual"] < 1.1 * life, end["usual"] / life)
                self.assertLess(end["longest"], 1.35 * life)

    def test_they_stand_all_round_their_twig(self):
        """A twig of needles is a brush with thickness, not a comb; and a
        fir's are combed, but not to a card's flatness."""
        for which, row, _leaf, _length, end in self._ends():
            if row["borne"] == "scale":
                continue                                    # pressed to a cord
            with self.subTest(which):
                self.assertGreater(end["before"], 0.12 if not row["comb"] else 0.02, "none toward the eye")
                self.assertGreater(end["behind"], 0.06 if not row["comb"] else 0.01, "none away from it")

    def test_a_firs_are_combed_to_two_sides(self):
        """Fewer of them stand out of their twig's own plane than a spruce's
        (322665353, 588723901)."""
        def out_of_plane(species):
            ends = self.got[species]["ends"]
            return sum(e["before"] + e["behind"] for e in ends) / len(ends)
        spruce = out_of_plane("picea glauca")
        self.assertLess(out_of_plane("abies balsamea"), 0.75 * spruce)
        self.assertLess(out_of_plane("pseudotsuga menziesii"), 0.9 * spruce)

    def test_a_pines_are_clumps_at_the_ends_of_its_shoots(self):
        """*"Needles should be in clumps."* Theirs are kept for two or three
        years and a shoot is bare behind them."""
        for which, row, _leaf, length, end in self._ends():
            with self.subTest(which):
                if row["borne"] == "pair":
                    self.assertLess(row["held"], 0.5 * length)
                    self.assertLess(end["far"], 1.25 * row["held"], "needles all the way down")
                else:
                    self.assertGreaterEqual(row["held"], 1)

    def test_the_twigs_are_the_same_with_and_without_them(self):
        """A tamarack's in January are July's, with the spurs its needles stood
        on; and every twig is known, so a cone can be set along it."""
        for which, row, _leaf, length, end in self._ends():
            with self.subTest(which):
                self.assertTrue(end["same"])
                self.assertEqual(end["bare_leaf"], 0)
                self.assertEqual(end["bare_wood"], end["full_wood"])
                self.assertEqual(end["known"], end["twigs"])
                self.assertLess(end["top"], 1.08 * length)
                self.assertGreater(end["top"], 0.45 * length)
        larch, spruce = (self.got[k]["ends"][0] for k in ("larix laricina", "picea glauca"))
        self.assertGreater(larch["bare_wood"] / larch["twigs"], 1.6 * spruce["bare_wood"] / spruce["twigs"], "no spurs on it")

    def test_seen_small_they_are_fewer_and_as_much_wider(self):
        """What they cover is the same: a branch end drawn on sixty pixels has
        room for no needle at its own width."""
        for which, _row, _leaf, _length, end in self._ends():
            with self.subTest(which):
                self.assertLess(end["small"], 0.7 * end["n"])
                self.assertTrue(0.6 < end["covers"] < 1.5, end["covers"])

    def test_a_junipers_upper_side_is_white(self):
        for i, end in enumerate(self.got["juniperus communis"]["ends"]):
            with self.subTest(i):
                self.assertGreater(end["white"], 0.1)
        self.assertEqual(self.got["picea glauca"]["ends"][0]["white"], 0)

    def test_the_rows_name_plants_and_every_number_in_one_is_read(self):
        species = _rows()
        keys = run_node(_code() + """
const keys = new Set(), rows = [NEEDLE_BASE, { tier: TIER_BASE }].concat(Object.values(NEEDLE_BY_SPECIES));
for (const row of rows) for (const [k, v] of Object.entries(row)) {
  keys.add(k);
  if (v && typeof v === 'object' && !Array.isArray(v)) for (const j of Object.keys(v)) keys.add(k + '.' + j);
}
console.log(JSON.stringify([Object.keys(NEEDLE_BY_SPECIES), [...keys]]));""")
        self.assertEqual([s for s in keys[0] if s not in species], [])
        self.assertEqual(set(keys[0]), set(KINDS), "a conifer with a row and no line in this file, or the other way")
        code = "".join(_js(n) for n in (CONIFERS, "22d-woodysprays.js", "22f-spraylook.js", "03d-woody.js", "03e-crowns.js"))
        self.assertGreater(len(keys[1]), 50)
        unread = [k for k in keys[1] if not re.search(r"\.%s\b" % k.split(".")[-1], code)
                  and not re.search(r"[{,] %s[,:} ]" % k.split(".")[-1], code[code.index("const _NEEDLE_ROWS"):])]
        self.assertEqual(unread, [])


_LIMBS = """
const _wdClamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x));
const _crTaper = (r, t) => r * (1 - 0.9 * Math.pow(Math.max(0, t), 0.8));
let wood = [];
function woodStrip(B, a, b) { wood.push(a, b); }
function _crTube(B, pts) { wood.push(...pts); }
// (kind, form, height, half its width, bare below, its age as the crown has it, and whether it was just planted)
function limbs(sp, form, H, R, base, age, seed, young) {
  const row = sprigRowFor({ species: sp, genus: sp.split(' ')[0], drawn: { leaf_m: 0.018, leaf_shape: 'needle' } });
  wood = [];
  const P = { H, R, base, form, tier: age, tiers: row.tier, low: row.low, cards: 1500, budget: 9000, young: young || 0 };
  const G = { P, rng: mulberry32(seed || 9), S: null, tube: 0.01, shoots: [], env: row.tier && row.tier.shape ? (t) => tierShape(row.tier.shape, t, base) : (t) => crownEnvelope(form, t, base) }, env = G.env;
  if (row.low) _wdLow(G); else _crTiers(G, [{ pts: [[0, 0, 0], [0, H / 2, 0], [0, H, 0]], r: 0.0095 * H, y1: H }]);
  const all = wood.concat(...G.shoots.map((s) => [s.a, s.b]));
  // How far out its shoots end, by tenths of the height and by rings of one area.
  const by = Array.from({ length: 10 }, () => []), rings = new Array(9).fill(0);
  for (const s of G.shoots) {
    const r = Math.hypot(s.b[0], s.b[2]);
    by[_wdClamp(Math.floor(s.b[1] / H * 10), 0, 9)].push(r / R); rings[Math.min(8, Math.floor((r / R) * (r / R) * 9))]++;
  }
  return { n: G.shoots.length, low: Math.min(...all.map((q) => q[1])), top: Math.max(...all.map((q) => q[1])) / H,
           bad: all.filter((q) => !q.every(Number.isFinite)).length, over: Math.max(...G.shoots.map((s) => Math.hypot(s.b[0], s.b[2]) - R)) / R,
           whorls: G.shoots.filter((s) => s.a[1] < 0.5 * H && Math.hypot(s.b[0], s.b[2]) > 0.75 * R).map((s) => (s.b[1] - s.a[1]) / Math.hypot(s.b[0] - s.a[0], s.b[2] - s.a[2])).sort((a, b) => a - b),
           leader: H - G.shoots[G.shoots.length - 1].a[1],
           out: by.map((l) => { l.sort((a, b) => a - b); return l.length ? l[Math.floor(0.9 * l.length)] : null; }), rings: rings.map((n) => n / G.shoots.length),
           dark: [G.out([0, 0.4 * H, 0]), G.out([R * env(0.4), 0.4 * H, 0])] };
}
console.log(JSON.stringify({
  spruce: limbs('picea glauca', 'conical', 25, 3.75, 0.02, 1), small: limbs('picea glauca', 'conical', 3, 0.9, 0.02, 0.4),
  black: limbs('picea mariana', 'spire', 15, 2.25, 0.05, 1), larch: limbs('larix laricina', 'conical', 20, 3, 0.15, 1),
  seedling: limbs('picea glauca', 'conical', 0.5, 0.15, 0.02, 0.02, 9, 1), blackling: limbs('picea mariana', 'spire', 0.5, 0.15, 0.05, 0.033, 9, 1),
  pine: limbs('pinus banksiana', 'irregular', 15, 2.25, 0.4, 1), young: limbs('pinus banksiana', 'irregular', 4, 0.8, 0.1, 0.4),
  lodgepole: limbs('pinus contorta', 'oval', 25, 3, 0.35, 1), sapling: limbs('pinus contorta', 'oval', 4, 0.7, 0.1, 0.4), douglas: limbs('pseudotsuga menziesii', 'conical', 30, 3.75, 0.1, 1),
  fir: limbs('abies balsamea', 'conical', 20, 3.75, 0.02, 1), rocky: limbs('juniperus scopulorum', 'conical', 8, 2.25, 0.02, 1),
  blue: limbs('picea pungens', 'conical', 16, 4, 0.02, 1), scots: limbs('pinus sylvestris', 'irregular', 13, 4.5, 0.2, 1), siberian: limbs('larix sibirica', 'conical', 18, 4.25, 0.1, 1),
  common: limbs('juniperus communis', 'mat', 1.5, 1.125, 0, 1), creeping: limbs('juniperus horizontalis', 'mat', 0.3, 1.125, 0, 1) }));
"""


@skip_without_node
class HowTheirLimbsAreBorne(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        parts = "".join(_function("03e-crowns.js", f) for f in ("crownEnvelope", "_crAt", "_crDir"))
        leafy = _js("03c-leafy.js")
        vectors = leafy[leafy.index("const _lbAdd = "):leafy.index(";\n", leafy.index("const _lbCross = ")) + 2]
        cls.got = run_node(_code() + vectors + parts + _LIMBS)

    def test_none_is_underground_or_outside_the_outline(self):
        """The low ones of a spruce rest on the grass (V4.65: their side twigs
        went a hand's breadth under it)."""
        for name, g in self.got.items():
            with self.subTest(name):
                self.assertEqual(g["bad"], 0)
                self.assertGreater(g["n"], 45 if name.endswith("ling") else 60)
                self.assertGreaterEqual(g["low"], 0)
                self.assertLess(g["over"], 0.35)
                self.assertGreater(g["top"], 0.75)

    def test_a_spruce_is_widest_at_its_foot(self):
        for name in ("spruce", "small", "larch"):
            with self.subTest(name):
                out = [v for v in self.got[name]["out"] if v is not None]
                self.assertGreater(max(out[:3]), 0.7)
                self.assertLess(out[-1], 0.35)
                # Narrower as it climbs, over any three tenths of it.
                for low, high in zip(out, out[3:]):
                    self.assertLess(high, low + 0.05)

    def test_a_black_spruce_is_a_column_with_a_club(self):
        out = self.got["black"]["out"]
        self.assertGreater(out[0], 1.4 * out[4])
        self.assertGreater(out[8], 0.75 * out[5], "no club near its top")

    def test_a_seedling_is_a_close_little_cone(self):
        """Of half a metre, as a nursery sells it: whorls a hand's breadth
        apart that climb, a leader above them, and a cone whatever its kind
        grows into. Out of the numbers of a tree of fifteen metres it was three
        plates on a stick, the lowest flat on the grass (V4.99)."""
        for name in ("seedling", "blackling"):
            with self.subTest(name):
                g = self.got[name]
                out = [v for v in g["out"] if v is not None]
                self.assertGreater(len(out), 7, "a gap up its stem")
                self.assertGreater(max(out[:4]), 1.4 * max(out[-3:-1]))
                self.assertGreater(g["whorls"][len(g["whorls"]) // 2], 0.1, "its limbs hang")
                self.assertGreater(g["leader"], 0.08)
                self.assertGreater(g["low"], 0.02)

    def test_a_pine_is_a_cone_only_while_it_is_young(self):
        young, grown = ([v for v in self.got[k]["out"] if v is not None] for k in ("young", "pine"))
        self.assertLess(young[-2], 0.6 * max(young[:3]))
        self.assertGreater(grown[-2], 0.6 * max(grown[:3]))

    def test_each_keeps_to_its_own_outline(self):
        """Not one cone at four widths (V5.16): the fir's top is a steeple, the
        Douglas fir's and the pine's are blunt, and the pine is widest a third
        of the way up what it has."""
        out = {name: self.got[name]["out"] for name in ("lodgepole", "douglas", "fir", "rocky")}
        self.assertLess(out["fir"][8], 0.45)
        for name in ("lodgepole", "douglas", "rocky"):
            with self.subTest(name):
                self.assertGreater(out[name][8], 1.25 * out["fir"][8], "no blunter than a fir")
        self.assertEqual([v for v in out["lodgepole"][:3] if v is not None], [], "needles down a bare trunk")
        self.assertGreater(out["lodgepole"][7], 0.7 * max(v for v in out["lodgepole"] if v is not None), "a cone, not a column")

    def test_a_lodgepole_pine_is_a_cone_while_it_is_young(self):
        young = [v for v in self.got["sapling"]["out"] if v is not None]
        self.assertLess(young[-2], 0.65 * max(young[:3]))

    def test_a_low_juniper_is_leafy_all_over(self):
        """*"It looks disconnected"*: spokes, with a ring of leaves at their
        ends and nothing in the middle. Of nine rings of one area, the inner
        six each have a share of the shoots, and none has a third of them."""
        for name in ("common", "creeping"):
            with self.subTest(name):
                rings = self.got[name]["rings"]
                self.assertGreater(min(rings[:6]), 0.05, rings)
                self.assertLess(max(rings), 0.33, rings)

    def test_a_streets_own_three_keep_to_theirs(self):
        """A Colorado Blue Spruce is a broad cone to the grass, a Siberian Larch a
        narrower one, and a Scots Pine no cone but a broad head on a bare trunk."""
        out = {name: [v or 0 for v in self.got[name]["out"]] for name in ("blue", "siberian", "scots")}
        for name in ("blue", "siberian"):
            with self.subTest(name):
                self.assertGreater(max(out[name][:3]), 0.75)
                self.assertLess(out[name][8], 0.5)
                # (Its lowest limbs are short ones, at the foot of its crown.)
                for low, high in zip(out[name][1:], out[name][4:]):
                    self.assertLess(high, low + 0.05)
        self.assertEqual(out["scots"][0], 0, "needles down to the grass")
        self.assertGreater(out["scots"][7], 0.55, "a cone")

    def test_it_is_darker_within(self):
        for name, g in self.got.items():
            with self.subTest(name):
                self.assertTrue(0.4 < g["dark"][0] < 0.9 * g["dark"][1] <= 1.0, g["dark"])


#: What is drawn in the real viewer, and in which months.
SEEN = {"picea glauca": (7,), "pinus banksiana": (7,), "larix laricina": (7, 1), "juniperus communis": (7, 1), "juniperus horizontalis": (7, 1)}


@slow("five conifers drawn in the real viewer")
class InTheRealViewer(unittest.TestCase):
    got = None

    @classmethod
    def setUpClass(cls):
        import model_references as mr
        import render_yard
        if render_yard.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        render_yard.use_throwaway_database()
        rows = _rows()
        scenes = {f"{name}|{month}": {"scene": mr.scene_for(rows[name], 1, month, by_rule=True), "sizes": [400, 60],
                                      "round": 8 if month == months[0] else 0} for name, months in SEEN.items() for month in months}
        plants = [mr._subject(mr.scene_for(rows[name], 1, 7), rows[name]) for name in KINDS]
        cls.got = _measure({"plants": plants, "scenes": scenes})

    def test_each_has_branch_ends_of_its_own_at_life_size(self):
        self.assertEqual({k.lower() for k in self.got["plans"]}, set(KINDS))
        for name, by in self.got["plans"].items():
            for q, plan in by.items():
                with self.subTest(name, detail=q):
                    self.assertEqual(plan["bad"], 0)
                    self.assertIsNotNone(plan["sprig"], "a painted spray")
                    self.assertAlmostEqual(plan["gain"], 1.0, delta=0.05)
                    self.assertGreater(plan["cards"], 150)

    def test_needles_shade_more_than_leaves(self):
        """V4.80: a shadow lets by what its leaf lets through, and a needle is thick."""
        cast = self.got["scenes"]["picea glauca|7"]["cast"]
        self.assertGreater(cast["laid"] / cast["cover"], 0.7)
        self.assertLess(cast["laid"] / cast["cover"], 0.9)

    def test_each_is_as_full_from_every_side(self):
        for name, row in self.got["scenes"].items():
            if row["round"]:
                with self.subTest(name):
                    cover = [r["cover"] for r in row["round"]]
                    self.assertGreater(min(cover), 0.7 * max(cover), cover)

    def test_near_and_far_are_one_colour_and_one_fullness(self):
        for name, row in self.got["scenes"].items():
            with self.subTest(name):
                near, far = row["sizes"]["400"], row["sizes"]["60"]
                self.assertTrue(0.88 < far["cover"] / near["cover"] < 1.3, far["cover"] / near["cover"])
                for a, b in zip(near["colour"], far["colour"]):
                    self.assertAlmostEqual(b, a, delta=0.15 * a + 0.015)

    def test_a_tamarack_drops_its_needles_and_the_others_keep_theirs(self):
        for name, row in self.got["scenes"].items():
            with self.subTest(name):
                bare = name == "larix laricina|1"
                self.assertEqual(row["sheet"]["state"], "bare" if bare else "leaf")
                self.assertEqual(row["sheet"]["blended"], bare)
        July, January = (self.got["scenes"][f"larix laricina|{m}"]["sizes"]["400"]["cover"] for m in (7, 1))
        self.assertLess(January, 0.6 * July)

    def test_a_juniper_is_browner_in_winter(self):
        """The common one's green goes olive and the creeping one's tips turn
        bronze (their January photographs, docs/plans/V4.65-the-conifers.md);
        and it is as full of leaf as in July."""
        for name in ("juniperus communis", "juniperus horizontalis"):
            with self.subTest(name):
                (r0, g0, _), (r1, g1, _) = (self.got["scenes"][f"{name}|{m}"]["sheet"]["colour"] for m in (7, 1))
                self.assertGreater(r1 / g1, 1.15 * r0 / g0)
                July, January = (self.got["scenes"][f"{name}|{m}"]["sizes"]["400"]["cover"] for m in (7, 1))
                self.assertAlmostEqual(January, July, delta=0.05 * July)


if __name__ == "__main__":
    unittest.main()
