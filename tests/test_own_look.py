"""
tests/test_own_look.py — no two plants of a kind are the same in 3D (V5.34, F266;
docs/plans/V5.34-grass-that-bends.md).

Every plant of a kind had one height and one green, to the last number, and a drift of
them was one plant stamped. ``ownLook`` (``html/scene3d/01d-season.js``) says what is a
plant's own, and it is run here under Node word for word: how far it may be from its kind,
that neighbours do not agree, that it is the same in every month, and that a plant is of one
tone near by and from afar. How a bed of them looks is the plan's picture.
"""

import json
import pathlib
import re
import unittest

from tests._support import run_node, skip_without_node, viewer_function

_S3D = pathlib.Path(__file__).resolve().parents[1] / "html" / "scene3d"


def _js(name):
    return (_S3D / name).read_text(encoding="utf-8")


#: The chunk, what it asks of the two before it, and a colour. The season's own colour is
#: a number of the month here, so that each month is another one.
_VIEWER = "\n".join([
    "let STYLISED = false; const window = {};",
    "class Color { constructor(r, g, b) { this.setRGB(r, g, b); } clone() { return new Color(this.r, this.g, this.b); }",
    "  setRGB(r, g, b) { this.r = typeof r === 'number' ? r : 0.2; this.g = g === undefined ? 0.4 : g; this.b = b === undefined ? 0.1 : b; return this; }",
    "  lerp(c, t) { for (const k of 'rgb') this[k] += (c[k] - this[k]) * t; return this; } set() { return this; } }",
    "const THREE = { Color };",
    viewer_function("mulberry32", "01-core.js"), viewer_function("hashPid", "01-core.js"),
    viewer_function("indHash", "04-quality.js"),
    _js("01d-season.js"),
    "function witherColor(c, health) { return health < 0.85 ? c.clone().lerp(new Color(0.5, 0.5, 0.2), 0.5) : c; }",
    "function fadeColor(c) { return c.clone(); }",
    "seasonColor = (p, month) => new Color(0.1 + 0.03 * month, 0.5 - 0.02 * month, 0.1);",
    "const rgb = (c) => [c.r, c.g, c.b], yard = (id) => { const out = [];",
    "  for (let i = 0; i < 40; i++) for (let j = 0; j < 40; j++) out.push({ plant_id: id, x: 0.4 * i + 1, y: 0.4 * j + 1, health: 1 }); return out; };",
])


def _run(code):
    return run_node(_VIEWER + "\n" + code)


def _agree(a, b):
    """How far two lists go together: 1 is always, 0 not at all."""
    n, ma, mb = len(a), sum(a) / len(a), sum(b) / len(b)
    return (sum((x - ma) * (y - mb) for x, y in zip(a, b))
            / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5)


@skip_without_node
class WhatIsItsOwn(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        got = _run("console.log(JSON.stringify({ far: OWN_LOOK, of: yard(7).map(ownLook), other: yard(8).map(ownLook) }));")
        cls.far, cls.of, cls.other = got["far"], got["of"], got["other"]

    def test_it_is_as_tall_as_is_recorded_give_or_take_a_twentieth(self):
        """The card says how tall the kind grows, and it stands beside a plant."""
        self.assertLessEqual(self.far["size"], 0.05)
        for what, far in (("tall", "size"), ("wide", "size"), ("light", "light"), ("warm", "warm")):
            some = [p[what] for p in self.of]
            with self.subTest(what):
                self.assertLessEqual(max(abs(v - 1) for v in some), self.far[far])
                self.assertGreater(max(some) - min(some), 1.9 * self.far[far], "all of what it may")
                self.assertAlmostEqual(sum(some) / len(some), 1, delta=self.far[far] / 15,
                                       msg="a bed is as tall and as green as its kind")

    def test_its_neighbour_is_another(self):
        for what in ("tall", "wide", "light", "warm"):
            rows = [[p[what] for p in self.of[i:i + 40]] for i in range(0, 1600, 40)]
            beside = [v for r in rows for v in r[:-1]], [v for r in rows for v in r[1:]]
            self.assertLess(abs(_agree(*beside)), 0.1, what)
            self.assertLess(abs(_agree([p[what] for p in self.of], [p[what] for p in self.other])), 0.1,
                            "and one of another kind at the same place")
        self.assertLess(abs(_agree([p["tall"] for p in self.of], [p["light"] for p in self.of])), 0.1)

    def test_it_is_not_so_far_that_it_reads_as_another_kind(self):
        """A choice of the eye and not a measurement: at 0.22 and 0.12 a drift of avens was
        of two pinks."""
        self.assertLessEqual(self.far["light"], 0.2)
        self.assertLessEqual(self.far["warm"], 0.1)
        self.assertGreaterEqual(self.far["light"], 0.1, "and at 0.1 nobody saw it")

    def test_it_is_the_same_in_every_month_and_year(self):
        got = _run("""const p = { plant_id: 7, x: 3.2, y: -4.1 };
const at = [{}, { height_m: 2, canopy_m: 3, season: { look: 'dry', up: 0.2 } }, { health: 0.4, opacity: 0.5, year: 9 }].map((o) => ownLook(Object.assign({}, p, o)));
console.log(JSON.stringify(at));""")
        self.assertEqual(got[0], got[1])
        self.assertEqual(got[0], got[2])


@skip_without_node
class WhatIsDrawnInIt(unittest.TestCase):

    def test_all_of_a_plant_is_of_one_tone_in_every_month(self):
        """From a distance it is a picture of its kind, which has one colour to be
        multiplied by: so its leaves and its flowers near by have the same."""
        got = _run("""const all = yard(7).slice(0, 60), out = [];
for (const p of all) for (const m of [1, 5, 7, 10]) {
  const a = rgb(bodyColor(p, m)), k = rgb(kindColor(p, m)), w = rgb(ownTone(p, new Color(1, 1, 1)));
  out.push(a.map((v, i) => v / k[i] / w[i]));
}
const ill = Object.assign({}, all[0], { health: 0.3 });
console.log(JSON.stringify([out, rgb(bodyColor(ill, 7)).map((v, i) => v / rgb(kindColor(ill, 7))[i]), rgb(ownTone(all[0], new Color(1, 1, 1)))]));""")
        for ratio in got[0]:
            for v in ratio:
                self.assertAlmostEqual(v, 1, places=9)
        for a, b in zip(got[1], got[2]):
            self.assertAlmostEqual(a, b, places=9, msg="and one that is failing")

    def test_a_diagram_has_one_green_to_a_kind(self):
        got = _run("""STYLISED = true;
console.log(JSON.stringify(yard(7).slice(0, 50).map((p) => rgb(bodyColor(p, 7)))));""")
        self.assertEqual(len({tuple(c) for c in got}), 1)

    def test_a_kinds_pictures_are_nobodys(self):
        """Each picture is kept under its colour. In one plant's own there would be one to
        a plant, and the first that was asked for would tint all of them."""
        got = _run(viewer_function("handSheetColour", "15j-byhand.js") + viewer_function("_wpSheetColour", "22k-woodyparts.js") + """
const two = [{ plant_id: 7, x: 1, y: 1, health: 0.2, opacity: 0.4 }, { plant_id: 7, x: 9, y: -4 }], model = { leaf: '#456' };
console.log(JSON.stringify([two.map((p) => rgb(handSheetColour({ plants: [p], model, stage: 'leaf' }, 7))), two.map((p) => rgb(_wpSheetColour(p, 7, false))),
  two.map((p) => rgb(bodyColor(p, 7)))]));""")
        self.assertEqual(got[0][0], got[0][1])
        self.assertEqual(got[1][0], got[1][1])
        self.assertNotEqual(got[2][0], got[2][1])

    def test_the_whole_plant_and_its_picture_are_told_the_same(self):
        """Read in the two chunks: the leaves of the whole plant are its own colour, and its
        flowers and its far picture (``pigCol``) are multiplied by the same tone."""
        hand, woody, cards = _js("15j-byhand.js"), _js("22k-woodyparts.js"), _js("15ia-handcards.js")
        self.assertRegex(hand, r"leafCol: bodyColor\(as, month\), pigCol: ownTone\(p, ")
        self.assertRegex(woody, r"pigCol = F\.bare \? plain : ownTone\(p, plain\)")
        self.assertIn("card.setColorAt(i, H.items[b.from + i].pigCol)", cards)

    def test_it_is_stood_as_tall_as_it_is(self):
        got = _run(viewer_function("_hdStand", "15j-byhand.js") + """
const p = { plant_id: 7, x: 2.4, y: 5.1, height_m: 0.9, canopy_m: 0.45 }, own = ownLook(p);
console.log(JSON.stringify([_hdStand(p, 0.9, 0.45, false), own, (indHash(p) % 628) / 100]));""")
        (wide, tall, turn), own, way = got
        self.assertAlmostEqual(tall, 0.9 * own["tall"])
        self.assertAlmostEqual(wide, 0.9 * own["wide"])
        self.assertEqual(turn, way)

    def test_nobody_goes_round_it(self):
        """A layer that colours a plant asks ``bodyColor``: one that asked for the season
        alone would be of another green than the rest of its plant."""
        asks = {}
        for path in sorted(_S3D.glob("*.js")):
            if path.name in ("01d-season.js", "01-core.js"):
                continue
            for name in re.findall(r"(?<![\w.])(seasonColor|seasonalColor|kindColor)\(", path.read_text(encoding="utf-8")):
                asks.setdefault(path.name, set()).add(name)
        self.assertEqual(asks, {
            "15j-byhand.js": {"kindColor"}, "22k-woodyparts.js": {"kindColor"},   # a kind's pictures
            "22f-spraylook.js": {"seasonColor"},                                    # a kind's crown, as it is photographed
            "24-succulents.js": {"seasonalColor"}}, json.dumps({k: sorted(v) for k, v in asks.items()}))


if __name__ == "__main__":
    unittest.main()
