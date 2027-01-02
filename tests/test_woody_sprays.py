"""
tests/test_woody_sprays.py — the leaves of the trees and shrubs at their true
size (V4.64, F369).

A crown is cards, as many as its triangles buy, and until V4.64 each held a
painted shoot of six leaves, drawn up to three times life size to cover the
crown. A card now holds a branch end built leaf by leaf
(``html/scene3d/22d-woodysprays.js``) from what its species' photographs show
(``22c-leafrows.js``), photographed once for each state of the year and lit
leaf by leaf (``22f-spraylook.js``).

Under Node, on the real chunks:

* a leaf is the length the catalogue gives, a branch end as long as it says,
  and nothing in it is not a number;
* the twigs are the same twigs in every month, with a bud where a leaf was;
* leaves turn their faces to the light and hang toward the ground, whichever
  way the ground is for that end;
* a crown's cards are drawn outermost first, and its flowers and fruit are
  dealt from all its sides.

With ``--all`` the real viewer builds every tree and shrub in the catalogue and
draws some of them (``html/sprig_probe.html``): every broad leaf at its own
size within the crown's budget; the leaves on the sheet the plant's own
colour; a crown as full from one side as from another and the same colour near
and far; its flowers on its twigs; the kept pictures under their limit. And
where no picture can be taken, the painted crowns the viewer had before.
How it LOOKS is the owner's to judge (docs/OWNER_CHECKS.md).
"""

import html as _html
import json
import math
import os
import pathlib
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from tests._support import run_node, skip_without_node, slow  # noqa: E402
from tests.test_hand_models import _STUBS  # noqa: E402

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"

#: Shrubs and trees whose leaves differ in every way a row can say: simple and
#: divided, lobed, in pairs, on spurs, large and small. (species, outline,
#: arrangement, leaf in metres, branch end in metres)
KINDS = [
    ("cornus sericea", "ovate", "opposite", 0.08, 0.244),
    ("amelanchier alnifolia", "obovate", "alternate", 0.04, 0.244),
    ("dasiphora fruticosa", "compound_pinnate", "alternate", 0.02, 0.135),
    ("rosa woodsii", "compound_pinnate", "alternate", 0.07, 0.244),
    ("viburnum trilobum", "palmately_lobed", "opposite", 0.09, 0.283),
    ("betula papyrifera", "ovate", "alternate", 0.07, 0.38),
    ("salix discolor", "elliptic", "alternate", 0.08, 0.283),
]


def _js(name):
    return (_S3D / name).read_text(encoding="utf-8")


def _function(chunk, name):
    """The text of one top-level function of a chunk."""
    code = _js(chunk)
    start = code.index(f"\nfunction {name}(") + 1
    return code[start:code.index("\n}\n", start) + 3]


def _lengths():
    """``Math.hypot`` by our own hand (V4.86), which most of these ask."""
    return _function("03c-leafy.js", "_lbLen2") + _function("03c-leafy.js", "_lbLen")


def _builder():
    """The leafy ends' chunks and what they stand on, with no viewer."""
    return ("const window = globalThis; let QUALITY = 2;\n" + _STUBS + _function("01-core.js", "hashPid")
            + _lengths() + _js("15j-byhand.js") + _js("22c-leafrows.js") + _js("22d-woodysprays.js"))


_BUILD = """
const KINDS = %s, out = {};
const mean = (l) => l.reduce((a, b) => a + b, 0) / Math.max(1, l.length);
for (const [sp, shape, arrangement, L, h] of KINDS) {
  const p = { species: sp, genus: sp.split(' ')[0], drawn: { leaf_m: L, leaf_shape: shape, arrangement } }, row = sprigRowFor(p);
  const got = out[sp] = { ends: [] };
  SPRIG_HANGS.forEach((hang, i) => {
    const g = _hdUnit(hang), full = sprigBuild(row, L, h, g, 77 + i), bare = sprigBuild(row, L, h, g, 77 + i, { leafy: false });
    const young = sprigBuild(row, L, h, g, 77 + i, { size: 0.5, shut: 0.6 }), again = sprigBuild(row, L, h, g, 77 + i);
    let bad = 0, top = 0;
    for (const B of [full, bare, young]) for (const M of [B.leaf, B.wood]) for (const k in M) for (const v of M[k]) if (!Number.isFinite(v)) bad++;
    for (let k = 1; k < full.leaf.pos.length; k += 3) top = Math.max(top, full.leaf.pos[k]);
    const S = sprigShade(full, L * (row.parts ? row.parts.len : 1), 96), own = full.leaf.own.filter((v, k) => k %% 3 === 2);
    got.ends.push({ leaves: full.leaves.length, blades: full.n, bad, top,
      longest: Math.max(...full.leaves.map((l) => l.len)), usual: mean(full.leaves.map((l) => l.len)),
      young: mean(young.leaves.map((l) => l.len)), bare_leaf: bare.leaf.idx.length, bare_wood: bare.wood.idx.length,
      same_twigs: JSON.stringify(full.ends) === JSON.stringify(bare.ends) && JSON.stringify(full.ends) === JSON.stringify(young.ends),
      same_again: JSON.stringify(full.leaf.pos) === JSON.stringify(again.leaf.pos),
      // Each side shoot of the bare end, and which of its wood it is: from its foot to its end, one after another.
      shoots: bare.twigs.map((t, k) => t && { end: Math.hypot(...[0, 1, 2].map((j) => bare.ends[k][j] - t.from[j])), idx: t.idx }).filter(Boolean),
      out: mean(full.leaves.map((l) => l.n[2])), up: mean(full.leaves.map((l) => -_hdDot(l.n, g))),
      hang: mean(full.leaves.map((l) => _hdDot(l.d, g))), stand: mean(young.leaves.map((l) => _hdDot(l.d, g))),
      cover: S.cover, dark: Math.min(...own), light: Math.max(...own) });
  });
}
console.log(JSON.stringify(out));
"""


@skip_without_node
class ABranchEnd(unittest.TestCase):
    got = None

    @classmethod
    def setUpClass(cls):
        cls.got = run_node(_builder() + _BUILD % json.dumps(KINDS))

    def _ends(self):
        """[(which, its species' leaf, its length, what was built)]"""
        return [(f"{species}, end {i}", leaf, length, end) for species, _shape, _arr, leaf, length in KINDS
                for i, end in enumerate(self.got[species]["ends"])]

    def test_a_leaf_is_as_long_as_it_is_in_life(self):
        """The largest on an end is the catalogue's length and a tenth, and most
        are somewhat under it: young ones at the tips, small ones at the feet."""
        for which, leaf, _length, end in self._ends():
            with self.subTest(which):
                self.assertGreater(end["leaves"], 6)
                self.assertLessEqual(end["longest"], 1.2 * leaf)
                self.assertGreater(end["longest"], 0.9 * leaf)
                self.assertGreater(end["usual"], 0.65 * leaf)

    def test_an_end_is_as_long_as_it_says(self):
        for which, leaf, length, end in self._ends():
            with self.subTest(which):
                self.assertLess(end["top"], length * 1.08)
                self.assertGreater(end["top"], length * 0.7)

    def test_nothing_is_not_a_number(self):
        for which, _leaf, _length, end in self._ends():
            with self.subTest(which):
                self.assertEqual(end["bad"], 0)

    def test_every_months_twigs_are_the_same_twigs(self):
        """A shrub is one shrub: out of leaf in January it has the twigs its
        leaves hung on in July, with a bud where each leaf was."""
        for which, _leaf, _length, end in self._ends():
            with self.subTest(which):
                self.assertTrue(end["same_twigs"])
                self.assertTrue(end["same_again"], "the same end was built two ways")
                self.assertEqual(end["bare_leaf"], 0)
                self.assertGreater(end["bare_wood"], 0)

    def test_a_shoot_knows_which_of_the_wood_it_is(self):
        """What is photographed in a bare shoot's place (a willow's catkin twig,
        22k-woodyparts.js) stands where it stood and takes its wood away."""
        shoots = 0
        for name, got in self.got.items():
            for i, end in enumerate(got["ends"]):
                with self.subTest(name, end=i):
                    last = 0
                    for shoot in end["shoots"]:
                        a, b = shoot["idx"]
                        shoots += 1
                        self.assertGreater(shoot["end"], 0.005)
                        self.assertGreaterEqual(a, last)
                        self.assertGreater(b, a)
                        self.assertEqual((a % 3, b % 3), (0, 0))
                        last = b
                    self.assertLess(last, end["bare_wood"] + 1)
        self.assertGreater(shoots, 40)

    def test_a_spring_leaf_is_smaller_and_stands(self):
        for which, _leaf, _length, end in self._ends():
            with self.subTest(which):
                self.assertAlmostEqual(end["young"] / end["usual"], 0.5, delta=0.02)

    def test_leaves_face_the_light_and_hang_to_the_ground(self):
        """Whichever way the ground is for that end: a card takes the end whose
        ground is nearest its own (SPRIG_HANGS)."""
        for which, _leaf, _length, end in self._ends():
            with self.subTest(which):
                self.assertGreater(end["out"], 0.25, "leaves with their backs to the light")
                self.assertGreater(end["up"], 0.2, "leaves with their faces to the ground")
        for species, *_ in KINDS:
            ends = self.got[species]["ends"]
            # A steep shoot's leaves point up it; a drooping one's down.
            self.assertGreater(ends[3]["hang"], ends[0]["hang"], species)

    def test_a_leaf_with_others_over_it_is_darker(self):
        for which, _leaf, _length, end in self._ends():
            with self.subTest(which):
                self.assertGreater(end["dark"], 0.1)
                self.assertLessEqual(end["light"], 1.0)
                self.assertLess(end["dark"], 0.75 * end["light"])
                self.assertTrue(0.2 < end["cover"] < 0.9, end["cover"])

    def test_the_rows_name_what_they_say_they_do(self):
        """Every row is for a species or a genus the catalogue has, or a fruit
        tree of the yard (V5.21) or a town tree (V5.39): a name spelt wrong is
        a row nobody reads."""
        from src.existing_trees import records
        from src.scene_contract import _species_of
        rows = json.loads((pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8")) + list(records())
        species = {_species_of(r) for r in rows}
        got = run_node(_builder() + "console.log(JSON.stringify([Object.keys(LEAF_BY_SPECIES), Object.keys(LEAF_BY_GENUS)]));")
        self.assertEqual([s for s in got[0] if s not in species], [])
        self.assertEqual([g for g in got[1] if g not in {s.split()[0] for s in species}], [])

    def test_every_number_a_row_gives_is_read(self):
        """A young leaf's own colour (`new`) stood in three rows for a day and was
        read nowhere: a row that says what nothing listens to looks like data."""
        got = run_node(_builder() + """
const keys = new Set(), rows = [LEAF_BASE].concat(...[LEAF_BY_SHAPE, LEAF_BY_GENUS, LEAF_BY_SPECIES].map((t) => Object.values(t)));
for (const row of rows) for (const [k, v] of Object.entries(row)) {
  keys.add(k);
  if (v && typeof v === 'object' && !Array.isArray(v)) for (const j of Object.keys(v)) keys.add(k + '.' + j);
}
console.log(JSON.stringify([...keys]));""")
        code = _js("22d-woodysprays.js") + _js("22f-spraylook.js")
        self.assertGreater(len(got), 40)
        self.assertEqual([k for k in got if not re.search(r"\.%s\b" % k.split(".")[-1], code) and not re.search(r"[{,] %s[,:} ]" % k, code)], [])

    def test_prickles_stand_on_a_twig_and_change_nothing_else(self):
        """A bristly currant's twig bristles all along, and a gooseberry's has
        three longer ones under each bud (V4.72). They have a chance of their
        own: the twigs, their buds and their leaves are the ones there would be
        without them, in every season."""
        got = run_node(_builder() + """
let picks = [];
{ const was = _spPrick; _spPrick = (W, q, out, r, len, wide, c) => { picks.push([len, wide, r]); return was(W, q, out, r, len, wide, c); }; }
const got = {};
for (const [sp, shape, L] of [['ribes lacustre', 'palmately_lobed', 0.045], ['ribes oxyacanthoides', 'palmately_lobed', 0.03], ['rosa acicularis', 'compound_pinnate', 0.08]]) {
  const row = sprigRowFor({ species: sp, genus: sp.split(' ')[0], drawn: { leaf_m: L, leaf_shape: shape, arrangement: 'alternate' } });
  const bald = Object.assign({}, row, { twig: Object.assign({}, row.twig, { prickles: null, spines: null }) });
  for (const leafy of [true, false]) {
    picks = [];
    const has = sprigBuild(row, L, 0.24, [0, -1, 0], 77, { leafy: leafy }), had = picks, B = (picks = [], sprigBuild(bald, L, 0.24, [0, -1, 0], 77, { leafy: leafy }));
    got[sp + (leafy ? '' : ', bare')] = { had: had, none: picks.length, more: (has.wood.idx.length - B.wood.idx.length) / 6, bad: has.wood.pos.filter((v) => !Number.isFinite(v)).length,
      same: JSON.stringify([has.leaf.pos, has.ends]) === JSON.stringify([B.leaf.pos, B.ends]), row: [row.twig.prickles, row.twig.spines || null] };
  }
}
console.log(JSON.stringify(got));""")
        for which, row in got.items():
            with self.subTest(which):
                prickles, spines = row["row"]
                self.assertTrue(row["same"], "the prickles moved the twigs or the leaves")
                self.assertEqual((row["none"], row["bad"]), (0, 0))
                self.assertEqual(row["more"], len(row["had"]), "two faces each")
                longest = max([prickles["len"][1]] + ([1.25 * spines["len"]] if spines else []))
                self.assertGreater(len(row["had"]), 40)
                self.assertLessEqual(max(p[0] for p in row["had"]), longest)
                self.assertGreaterEqual(min(p[0] for p in row["had"]), prickles["len"][0])
        self.assertTrue(got["ribes oxyacanthoides"]["row"][1]["each"] == 3)

    def test_a_buckeyes_leaflets_hang_and_its_shoots_end_in_a_big_bud(self):
        """Lying flat, an Ohio Buckeye's five leaflets ran together and read as a
        maple's leaf (V5.46). Neither moves anything else: the twigs are the
        ones there would be without them."""
        got = run_node(_builder() + """
const L = 0.15, g = [0, -1, 0], row = sprigRowFor({ species: 'aesculus glabra', genus: 'aesculus', drawn: { leaf_m: L, leaf_shape: 'compound_palmate', arrangement: 'opposite' } });
const flat = Object.assign({}, row, { parts: Object.assign({}, row.parts, { hang: 0 }) }), small = Object.assign({}, row, { bud: Object.assign({}, row.bud, { end: null }) });
const low = (B) => { let s = 0; for (let i = 1; i < B.leaf.pos.length; i += 3) s += B.leaf.pos[i]; return s / (B.leaf.pos.length / 3); };
const a = sprigBuild(row, L, 0.4, g, 77), b = sprigBuild(flat, L, 0.4, g, 77), c = sprigBuild(row, L, 0.4, g, 77, { leafy: false }), d = sprigBuild(small, L, 0.4, g, 77, { leafy: false });
console.log(JSON.stringify({ fell: (low(b) - low(a)) / L, leaves: a.leaves.length, blades: a.n, flat: b.n, more: c.wood.idx.length - d.wood.idx.length, ends: c.ends.length,
  same: JSON.stringify([a.ends, a.wood.pos, c.ends]) === JSON.stringify([b.ends, b.wood.pos, d.ends]) }));""")
        self.assertTrue(got["same"], "the leaflets or the buds moved the twigs")
        self.assertEqual((got["blades"], got["flat"]), (5 * got["leaves"], 5 * got["leaves"]))
        self.assertGreater(got["fell"], 0.05)
        self.assertGreater(got["more"], 0)

    def test_few_cards_are_ever_seen_edge_on(self):
        """A card turns its nearer face to the eye. Until V4.72 it was always
        its front, and one seen from behind was brought edge-on by its own
        turning: one in seven of a crown's cards was a bundle of blades. And
        what a crown's fullness is reckoned by is what is then seen of one."""
        S = run_node(_builder() + "console.log(JSON.stringify(SPRIG));")
        turns = [math.pi * (i + 0.5) / 4000 for i in range(4000)]
        seen = [abs(math.cos(t - S["turn"] * math.sin(t) * max(-1.0, min(1.0, math.cos(t) / S["over"])))) for t in turns]
        self.assertLess(sum(w < 1 / 3 for w in seen) / len(seen), 0.07)
        broad = sum(seen) / len(seen)
        self.assertGreater(broad, 0.85)
        # (Of its length it shows 0.88 on the mean: twigs run across the way a person looks more than along it.)
        self.assertAlmostEqual(S["seen"], 0.88 * broad, delta=0.02)
        look = _js("22f-spraylook.js")
        for number in ("SPRIG.turn", "SPRIG.over", "SPRIG.thin[0]", "SPRIG.thin[1]"):
            self.assertIn("${f(" + number + ")}", look)
        # And what turning puts under the ground is laid on it: a low card's leaves ended along a straight line.
        self.assertLess(look.index("transformed += spGo;"), look.index("transformed.y = max( transformed.y, min( position.y, 0.01 ) );"))

    def test_an_evergreens_leaves_hang_in_the_frost(self):
        """Labrador Tea's leaves hang straight down along the twig in the cold
        (V4.73), which its row says and nobody else's does; and a few of its
        older leaves are last year's, going over. Another species' leaves are
        where they were, in the cold and out of it, to the last number."""
        got = run_node(_builder() + """
const got = {};
for (const [sp, shape, arr, L] of [['ledum groenlandicum', 'lanceolate', 'alternate', 0.04], ['vaccinium myrtilloides', 'elliptic', 'alternate', 0.03], ['cornus sericea', 'ovate', 'opposite', 0.08]]) {
  const row = sprigRowFor({ species: sp, genus: sp.split(' ')[0], drawn: { leaf_m: L, leaf_shape: shape, arrangement: arr } });
  const down = [], warm = [], old = [], same = [];
  SPRIG_HANGS.forEach((hang, i) => {
    const g = _hdUnit(hang), A = sprigBuild(row, L, 0.2, g, 31 + i), B = sprigBuild(row, L, 0.2, g, 31 + i, { cold: true });
    for (const l of A.leaves) { warm.push(_hdDot(l.d, g)); old.push(l.own[1] < 0 ? 1 : 0); }
    for (const l of B.leaves) down.push(_hdDot(l.d, g));
    same.push(JSON.stringify(A.leaf.pos) === JSON.stringify(B.leaf.pos), JSON.stringify(A.ends) === JSON.stringify(B.ends));
  });
  const mean = (l) => l.reduce((a, b) => a + b, 0) / l.length;
  got[sp] = { warm: mean(warm), cold: mean(down), least: down.sort((a, b) => a - b)[Math.floor(down.length / 10)], old: mean(old), leaves: old.length, same, aged: row.aged || null };
}
console.log(JSON.stringify(got));""")
        tea = got.pop("ledum groenlandicum")
        self.assertGreater(tea["cold"], 0.9, "they hang")
        self.assertGreater(tea["least"], 0.75, "nine in ten of them within forty degrees of plumb")
        self.assertLess(tea["warm"], 0.5)
        self.assertTrue(all(tea["same"][1::2]), "the frost moved its twigs")
        self.assertTrue(0.01 < tea["old"] <= tea["aged"][0] + 0.03, tea["old"])
        for which, row in got.items():
            with self.subTest(which):
                self.assertTrue(all(row["same"]), "the frost moved the leaves of one that has none to hang")
                self.assertEqual((row["old"], row["aged"]), (0, None))

    def test_a_green_too_pure_is_drawn_in(self):
        """The purest greens the catalogue records are the furthest from their
        photographs. A grey leaf is not made green by it, nor a plain one moved
        far, and a species that was measured has its own."""
        got = run_node(_function("22f-spraylook.js", "sprigTint") + """
const lin = (h) => { const [r, g, b] = [1, 3, 5].map((i) => Math.pow(parseInt(h.slice(i, i + 2), 16) / 255, 2.2)); return { r, g, b }; };
console.log(JSON.stringify({ pure: sprigTint({}, lin('#3f6e32')), plain: sprigTint({}, lin('#6a8c50')), grey: sprigTint({}, lin('#a8ae9c')),
  black: sprigTint({}, { r: 0, g: 0, b: 0 }), own: sprigTint({ tint: [1, 2, 3] }, lin('#3f6e32')) }));""")
        self.assertGreater(got["pure"][0], 1.2)
        self.assertGreater(got["pure"][2], 1.6, "a currant's leaf had two thirds of the blue one has (V4.79)")
        for k in ("plain", "grey"):
            for v in got[k]:
                self.assertTrue(0.88 < v < 1.3, (k, got[k]))
        for v in got["black"] + got["pure"]:
            self.assertTrue(0.89 < v < 2.11, got)
        self.assertEqual(got["own"], [1, 2, 3])


@skip_without_node
class NearTheGround(unittest.TestCase):
    """A leafy end that starts low lies along the ground, not in it (V4.67): the
    Prairie Rose's leaves were cut off along the lawn in straight lines."""

    def test_no_corner_of_one_is_in_the_turf(self):
        leafy = _js("03c-leafy.js")
        vectors = leafy[leafy.index("const _lbAdd"):leafy.index(";", leafy.index("const _lbCross")) + 1]
        got = run_node(_builder() + vectors + """
const sp = { h: 0.33, tiles: [{ box: [-0.15, 0.13, -0.01, 0.33] }, { box: [-0.12, 0.16, 0, 0.32] }] };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], unit = (a) => { const l = Math.hypot(...a); return a.map((x) => x / l); };
let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, out = { low: [], kept: 0, turned: 0, off: 0, under: 1 };
for (let i = 0; i < 4000; i++) {
  const T = unit([rnd() - 0.5, 1.4 * rnd() - 0.5, rnd() - 0.5]), n = unit([rnd() - 0.5, 0.2 + rnd(), rnd() - 0.5]);
  const N = unit(n.map((x, k) => x - dot(n, T) * T[k])), high = i % 2, at = [0, high ? 0.6 + rnd() : 0.02 + 0.3 * rnd(), 0], k = 0.88 + 0.24 * rnd();
  const [t, m] = _spLie(sp, at, T, N, k), s = cross(t, m);
  if (high) { if (t !== T || m !== N) out.turned++; continue; }
  out.off = Math.max(out.off, Math.abs(dot(t, m)), Math.abs(Math.hypot(...t) - 1), Math.abs(Math.hypot(...m) - 1));
  if (t === T && m === N) out.kept++;
  for (const [x, y] of [[-0.16, 0], [0.16, 0], [-0.16, 0.33], [0.16, 0.33]]) out.under = Math.min(out.under, at[1] + k * (s[1] * x + t[1] * y));
}
console.log(JSON.stringify(out));
""")
        self.assertEqual(got["turned"], 0, "one with room under it is as it was")
        self.assertGreater(got["kept"], 100, "and so is a low one that clears the ground already")
        self.assertLess(got["off"], 1e-6, "a card's two directions are square to each other")
        self.assertGreater(got["under"], 0.0, "metres above the ground, the lowest corner of any")


@skip_without_node
class TheOrderOfThings(unittest.TestCase):
    def test_a_crowns_cards_are_drawn_outermost_first(self):
        """What a nearer card covers need not be worked out again: a shrub
        filling the picture took half as long (V4.64)."""
        got = run_node(_lengths() + _function("03d-woody.js", "woodyOuterFirst") + """
const F = { pos: [], idx: [] }, P = { R: 2, H: 3 }, at = [[0, 1.5, 0], [1.9, 1.5, 0], [0.5, 1.6, 0.2], [0, 2.95, 0], [0, 1.5, -1]];
at.forEach((c, i) => { for (const [x, y] of [[-0.05, -0.05], [0.05, -0.05], [0.05, 0.05], [-0.05, 0.05]]) F.pos.push(c[0] + x, c[1] + y, c[2]);
  F.idx.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); });
const was = F.idx.slice(); woodyOuterFirst(F, P);
const order = []; for (let i = 0; i < F.idx.length; i += 6) order.push(F.idx[i] / 4);
console.log(JSON.stringify({ order, kept: JSON.stringify(F.idx.slice().sort((a, b) => a - b)) === JSON.stringify(was.sort((a, b) => a - b)),
  whole: order.every((c, i) => [0, 1, 2, 0, 2, 3].every((k, j) => F.idx[6 * i + j] === 4 * c + k)) }));
""")
        self.assertEqual(sorted(got["order"][:2]), [1, 3])
        self.assertEqual(got["order"][-1], 0)
        self.assertTrue(got["kept"] and got["whole"], "a card was lost, doubled or turned over")

    def test_a_few_flowers_are_on_every_side_of_the_crown(self):
        """Every 37th place, stepped through by sevens, put 52 of a cinquefoil's
        63 flowers on one half of it. Sixteen now reach all eight sides,
        whatever the count and whichever layer steps through them."""
        got = run_node(_lengths() + _function("01b-surface.js", "_lcg") + _function("03d-woody.js", "woodyEnds") + """
const out = [];
for (const n of [90, 453, 632, 777, 2000]) {
  // Shoots a golden angle apart, four cards each: how the shrubs' own lie.
  const pts = []; for (let i = 0; i < n; i++) { const a = Math.floor(i / 4) * 2.39996, r = 0.6 + 0.4 * ((i * 7919) % 97) / 97; pts.push([Math.cos(a) * r, 0.5 + 0.5 * ((i * 104729) % 89) / 89, Math.sin(a) * r]); }
  const ends = woodyEnds({ R: 1, H: 1 }, pts, 1, 1, 0);
  for (const [step, few] of [[7, 16], [7, 63], [11, 40]]) {
    const sides = new Array(8).fill(0), N = ends.length;
    for (let k = 0; k < Math.min(few, N); k++) { const q = ends[(k * (N % step ? step : 1) + 5) % N]; sides[Math.floor((Math.atan2(q.z, q.x) / 6.2832 + 0.5) * 8) % 8]++; }
    out.push({ n, N, step, few, least: Math.min(...sides), most: Math.max(...sides), once: new Set(ends).size === N });
  }
}
console.log(JSON.stringify(out));
""")
        for row in got:
            with self.subTest(**row):
                self.assertTrue(row["once"])
                self.assertGreaterEqual(row["least"], 1)
                if row["few"] <= row["N"] / 3:
                    self.assertLessEqual(row["most"], 2.5 * row["few"] / 8)

    def test_a_flower_starts_at_the_end_of_a_twig_that_is_drawn(self):
        anchors, blooms, fruit = _js("15b-anchors.js"), _js("15c-woodybloom.js"), _js("15d-woodyfruit.js")
        self.assertIn("if (twigs) for (const a of out) a.twig = true;", anchors)
        self.assertIn("out: q.twig ? 0.05 : tree ? 0.6 : 0.35", blooms)
        self.assertIn("out: q.twig ? 0.2 : 0.45", fruit)
        # Beside leaves of their own size, flowers and fruit are of theirs.
        gain = _function("15b-anchors.js", "woodyBloomGain")
        self.assertIn("geos[0].userData.sprig) return 1;", gain)
        self.assertIn("own ? WOODY_FRUIT_TRUE", fruit)


#: Drawn from eight sides and at two sizes: a shrub in pairs, one on spurs, one
#: with divided leaves, and a tree. (species, months)
SEEN = {"cornus sericea": (7, 1), "amelanchier alnifolia": (7,), "rosa woodsii": (7, 9), "betula papyrifera": (7, 5),
        "viburnum opulus": (9,), "dasiphora fruticosa": (7,)}


def _woody_rows():
    """The catalogue's trees and shrubs, by lower-case binomial."""
    rows = json.loads((pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))
    return {" ".join(r["scientific_name"].split()[:2]).lower(): r for r in rows if r["plant_type"] in ("tree", "shrub")}


def _measure(job, query=""):
    import render_yard
    from tests.test_scene3d_render import fail_on_viewer_errors
    try:
        server = render_yard.Server({"/__yard/job.json": job})
    except OSError as exc:
        raise unittest.SkipTest(f"cannot bind a local port: {exc}")
    try:
        dom = render_yard.run_probe(server.url("sprig_probe.html?job=/__yard/job.json" + query), budget_ms=240000, timeout=600)
    except Exception as exc:                                  # noqa: BLE001
        raise unittest.SkipTest(f"Chromium would not run headlessly: {exc}")
    finally:
        server.stop()
    fail_on_viewer_errors(dom)
    match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
    if not match:
        raise unittest.SkipTest("the probe never reported: no WebGL in this environment")
    return json.loads(_html.unescape(match.group(1)))


@slow("every tree and shrub built, and some drawn, in the real viewer")
class TheCrownsInTheRealViewer(unittest.TestCase):
    got = blind = None

    @classmethod
    def setUpClass(cls):
        import model_references as mr
        import render_yard
        if render_yard.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        render_yard.use_throwaway_database()
        rows, plants, cls.needled = _woody_rows(), [], set()
        for i, (name, row) in enumerate(sorted(rows.items())):
            plant = mr._subject(mr.scene_for(row, i, 7), row)
            drawn = plant.get("drawn") or {}
            if drawn.get("body") not in ("woody", "crown") or not drawn.get("leaf_m"):
                continue
            plants.append(plant)
            # (A broad-leaved tree's spray is 'leaf'; a conifer's is 'frond', 'tuft' or 'rosette'.)
            if drawn.get("spray", "leaf") != "leaf" or drawn.get("leaf_shape") in ("needle", "scale", "awl"):
                cls.needled.add(plant["species"].lower())
        scenes = {}
        for name, months in SEEN.items():
            for month in months:
                scenes[f"{name}|{month}"] = {"scene": mr.scene_for(rows[name], 1, month, by_rule=True), "round": 8 if month == months[0] else 0, "sizes": [400, 60]}
        year = [mr.scene_for(rows["cornus sericea"], 1, month) for month in range(1, 13)]
        cls.got = _measure({"plants": plants, "scenes": scenes, "year": year})
        few = {k: v for k, v in scenes.items() if k in ("cornus sericea|7", "betula papyrifera|7")}
        cls.blind = _measure({"plants": plants[:6], "scenes": few}, "&blind=1")

    def test_every_broad_leaf_is_its_own_size_within_the_budget(self):
        made = 0
        for name, by in self.got["plans"].items():
            for q, plan in by.items():
                with self.subTest(name, detail=q):
                    self.assertEqual(plan["bad"], 0)
                    self.assertGreater(plan["tips"], 0)
                    if name.lower() in self.needled:
                        continue
                    self.assertIsNotNone(plan["sprig"], "a broad-leaved crown with no branch ends of its own")
                    self.assertAlmostEqual(plan["gain"], 1.0, delta=0.05)
                    self.assertGreater(plan["sprig"]["leaves"], 5)
                    made += 1
        self.assertGreater(made, 74)                         # 33 shrubs and 6 trees, at two levels of detail

    def test_the_leaves_on_the_sheet_are_the_plants_own_colour(self):
        for name, row in self.got["scenes"].items():
            with self.subTest(name):
                sheet = row["sheet"]
                self.assertTrue(sheet["visible"])
                if name == "cornus sericea|1":
                    self.assertEqual(sheet["state"], "bare")
                    self.assertLess(sheet["leaf"], 0.02)
                    continue
                self.assertGreater(sheet["leaf"], 0.65)      # a divided leaf's midrib is drawn as a twig is
                self.assertGreater(sheet["out"][2], 0.3, "the leaves on the sheet have their backs to it")
                # In the shade of one another, so under it; and all three colours alike.
                r, g, b = sheet["colour"]
                self.assertTrue(0.45 < g < 1.15, sheet["colour"])
                self.assertLess(max(r, g, b) / min(r, g, b), 1.6, sheet["colour"])

    def test_a_leafs_shadow_lets_light_by(self):
        """V4.80: one leaf put out the sun for every leaf under it. Of what a
        card covers its shadow lays the share its species' leaf keeps back, in a
        crown of any depth; a low shrub was light enough in its shade already,
        and its leaves shade whole."""
        seen = 0
        for name, row in self.got["scenes"].items():
            cast = row["cast"]
            if cast is None:                       # bare twigs cast none
                self.assertNotIn(row["sheet"]["state"], ("leaf", "turn"), name)
                continue
            seen += 1
            with self.subTest(name):
                self.assertGreater(cast["cover"], 0.05, "is anything on the card?")
                # (Where little is on a card, what is too thin to cast at all counts for more.)
                share, low = cast["laid"] / cast["cover"], row["low"]["laid"] / row["low"]["cover"]
                self.assertAlmostEqual(share, 1 - 0.9 * cast["through"], delta=0.05 if cast["cover"] > 0.2 else 0.1)
                self.assertGreater(low, 0.8)
                self.assertGreater(low, share + 0.5 * cast["through"])
        self.assertGreater(seen, 5)

    def test_a_crown_is_as_full_from_every_side(self):
        """Cards turn about their twigs toward the eye: seen edge on, a card is a line.
        (The nearer face first, since V4.72: a birch was 0.078 to 0.096 of the
        picture from its eight sides, and is 0.086 to 0.095.)"""
        for name, row in self.got["scenes"].items():
            if not row["round"]:
                continue
            with self.subTest(name):
                cover = [r["cover"] for r in row["round"]]
                self.assertGreater(min(cover), 0.78 * max(cover), cover)

    def test_near_and_far_are_one_colour_and_one_fullness(self):
        """At a seventh of the size, which is a shrub from the far side of a
        yard, a crown covers as much of what is behind it. Cards that each
        cover a share of a pixel cover the same samples of it, so soft edges
        alone left a birch half as full from there (V4.64). Measured in still
        air: the same birch came to between 0.89 and 0.94 by the moment of the
        sway it was drawn at (V4.74). In still air it is 0.91 as its leaves
        open, small and far apart, and every other crown here is 1.00 or more."""
        for name, row in self.got["scenes"].items():
            with self.subTest(name):
                near, far = row["sizes"]["400"], row["sizes"]["60"]
                self.assertGreater(far["cover"] / near["cover"], 0.90 if name == "betula papyrifera|5" else 0.95)
                # (A bare shrub's stems are drawn a little wide of a pixel there.)
                self.assertLess(far["cover"] / near["cover"], 1.25 if name.endswith("|1") else 1.08)
                for a, b in zip(near["colour"], far["colour"]):
                    self.assertAlmostEqual(b, a, delta=0.12 * a + 0.015)

    def test_bare_twigs_are_a_haze_and_leaves_are_not(self):
        """In a pixel or not, twigs covering a tenth of it were pepper on the
        snow. They are blended over what is behind them, after everything that
        writes depth, the wood too; and cast nothing, being finer than the
        shadow is drawn. Which leaf is in front matters, so leaves are cut."""
        for name, row in self.got["scenes"].items():
            with self.subTest(name):
                sheet, bare = row["sheet"], name.endswith("|1")
                self.assertEqual(sheet["state"] == "bare", bare)
                self.assertEqual((sheet["blended"], sheet["after"], sheet["casts"]), (bare, bare, not bare))

    def test_flowers_and_fruit_are_on_the_twigs(self):
        for name, part in (("cornus sericea|7", "bloom_card"), ("dasiphora fruticosa|7", "bloom_card"),
                           ("rosa woodsii|9", "fruit_card"), ("viburnum opulus|9", "fruit_card")):
            with self.subTest(name):
                row = self.got["scenes"][name]
                self.assertTrue(row["anchors"]["twig"])
                got = row["parts"][part]
                # A card's foot, within half its own height of a twig's end.
                self.assertLess(got["off"], 0.5)
                self.assertGreater(min(got["sides"]), 0, got["sides"])
                self.assertLess(max(got["sides"]), 3 * got["n"] / 8, got["sides"])

    def test_the_kept_pictures_stay_under_their_limit(self):
        kept = self.got["kept"]
        self.assertLessEqual(kept["mb"], kept["keep"] + 2 * kept["one"], kept)
        self.assertGreater(kept["looks"], 1)

    def test_with_no_picture_to_be_had_the_crowns_are_painted(self):
        """On graphics that cannot take the photographs the crown is the one it
        was before V4.64, and never a crown with no leaves on it."""
        self.assertTrue(self.got["can"])
        self.assertFalse(self.blind["can"])
        for name, by in self.blind["plans"].items():
            for q, plan in by.items():
                with self.subTest(name, detail=q):
                    self.assertIsNone(plan["sprig"])
                    self.assertTrue(plan["painted"])
        for name, row in self.blind["scenes"].items():
            with self.subTest(name):
                self.assertIsNone(row["sheet"])
                self.assertGreater(row["sizes"]["400"]["cover"], 0.5 * self.got["scenes"][name]["sizes"]["400"]["cover"])
                self.assertFalse(row["anchors"]["twig"])


if __name__ == "__main__":
    unittest.main()
