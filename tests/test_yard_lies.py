"""
tests/test_yard_lies.py — how a yard's ground lies and what is laid on it
(V5.12, F431; docs/plans/V5.12-the-yards-things-made-real.md).

Two people who had not built them said what still gave the yard's things away:
soil as flat as a table, flagstones that lay like cushions, a deck of one
picture, wild grass cut to an oval, posts on a spotless lawn. What they asked
for is laid by rule now (``html/scene3d/02n-lie.js``, ``02p-tufts.js``,
``02t-laid.js``). Whether it looks real is not for a test (the plan has the
marks). What one can say:

* a heap and a dip end at the outline they were drawn with, a path across a bed
  goes through its heap, and level ground costs nothing;
* a path's stones, a patio's bricks and a deck's boards fill their outline,
  stay in it and do not lie on each other, whatever its shape;
* grass stands where a mower does not reach and nowhere else, and there is an
  end to how much of it a big yard is given.

The sums are run under Node from the chunks themselves, in two seconds. What
the viewer makes of a yard with one of everything is
``tests/test_yard_things_drawn.py``.
"""

import json
import math
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.geometry import in_ring  # noqa: E402
from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_JS = _ROOT / "html" / "scene3d"
_THREE = (_ROOT / "html" / "vendor" / "three" / "three.core.js").as_uri()


def _text(name: str) -> str:
    return (_JS / name).read_text(encoding="utf-8")


def _cut(name: str, chunk: str) -> str:
    """One function out of a chunk, as it stands there."""
    return re.search(r"^function " + name + r"\(.*?^\}", _text(chunk), re.S | re.M).group(0)


def _table() -> str:
    looks = re.search(r"const SURFACE_LOOK = \{.*?\n\};", _text("02c-site.js"), re.S).group(0)
    more = re.search(r"Object\.assign\(SURFACE_LOOK, \{.*?\n\}\);", _text("02d-kinds.js"), re.S).group(0)
    return looks + "\n" + more


#: The viewer as far as laying things out needs it.
_VIEWER = """
(async () => {
const THREE = await import(%s);
const QUALITY = 2, _SITE_LIFT_M = 0.004;
const mulberry32 = (a) => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const seasonSnow = (m) => m === 1, seasonGround = (m) => (m === 1 ? 'snow' : m === 10 ? 'dormant' : m === 4 ? 'waking' : 'green');
const standing = () => true, TRUNK_PIPE = 0.012, landHeightAt = () => 0;
const UPRIGHT_LOOK = {}, THINGS = { told: { looks: { flag: { mean: [150, 140, 125], m: 1 }, cedar: { mean: [150, 120, 95], m: 1 } } } };
const uprightMat = () => new THREE.MeshBasicMaterial(), thingMat = uprightMat;
%s
%s
%s
%s
function groundHeightAt(x, y) { return SITE_SHAPES.length ? siteShapeAt(x, y) : 0; }
%s
console.log(JSON.stringify(out));
})().catch((e) => { console.error(e); process.exit(1); });
"""


def _run(body: str, *more: str):
    """``body`` with the chunks' own functions round it; it fills ``out``."""
    found = "\n".join([_cut("_stops", "02c-site.js"), _cut("openGround", "02c-site.js"), _cut("_inRing", "02d-kinds.js"),
                       _cut("byMetre", "02d-kinds.js"), _cut("inRingOf", "02d-kinds.js")])
    chunks = "\n".join(_text(n) for n in ("02g-ground.js", "02h-groundlook.js", "02n-lie.js", "02o-wildground.js", "02p-tufts.js"))
    return run_node(_VIEWER % (json.dumps(_THREE), _table(), found, chunks,
                               "\n".join(_text(n) for n in more), "const out = {};\n" + body))


def _oval(x, y, wide, deep, n=40):
    return [[x + wide / 2 * math.cos(2 * math.pi * i / n), y + deep / 2 * math.sin(2 * math.pi * i / n)]
            for i in range(n)]


def _area(ring) -> float:
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))) / 2


def _off(x, y, ring) -> float:
    """How far a place is from the nearest side of a ring."""
    best = 1e9
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


#: Outlines a person draws, and some that try the arithmetic.
SHAPES = {
    "square": [[0, 0], [4, 0], [4, 3], [0, 3]],
    "aslant": [[0, 0], [2.8, 2.8], [0.7, 4.9], [-2.1, 2.1]],
    "round": _oval(2, 2, 4, 4),
    "an L": [[0, 0], [5, 0], [5, 2], [2, 2], [2, 4], [0, 4]],
    "a long path": [[0, 0], [1.1, 0], [1.1, 12], [0, 12]],
    "tiny": [[0, 0], [0.9, 0], [0.9, 0.7], [0, 0.7]],
}


@skip_without_node
class HowTheGroundLies(unittest.TestCase):

    BED = {"kind": "bed", "ring": [[0, 0], [6, 0], [6, 3], [0, 3]], "mound_m": 0.1, "bank_m": 0.6}

    def _heights(self, scene, places):
        return _run("setSiteShapes(%s);\nout.at = %s.map(([x, y]) => siteShapeAt(x, y));"
                    % (json.dumps(scene), json.dumps(places)))["at"]

    def test_a_heap_ends_where_the_bed_does(self):
        edge, out, in_, middle = self._heights({"surfaces": [self.BED]}, [[0, 1.5], [-0.2, 1.5], [0.1, 1.5], [3, 1.5]])
        self.assertAlmostEqual(edge, 0, places=6)
        self.assertEqual(out, 0)
        self.assertTrue(0 < in_ < 0.02, in_)
        self.assertAlmostEqual(middle, 0.1, places=6)

    def test_a_path_goes_through_it_and_not_over(self):
        """So does what stands in it: a raised bed's frame, a pond's stones."""
        for name, laid in {"a path": {"kind": "gravel"}, "a frame": {"kind": "bed", "lift_m": 0.45},
                           "a pond": {"kind": "water", "shore_m": 0.3}}.items():
            across = dict(laid, ring=[[2.5, -1], [3.5, -1], [3.5, 4], [2.5, 4]])
            on, beside, near, away = self._heights({"surfaces": [self.BED, across]},
                                                   [[3, 1.5], [2.45, 1.5], [2.2, 1.5], [1.2, 1.5]])
            with self.subTest(name):
                self.assertEqual(on, 0)
                self.assertTrue(0 < beside < 0.01, "a step at its edge")
                self.assertTrue(0.01 < near < 0.09, near)
                self.assertAlmostEqual(away, 0.1, places=6)

    def test_rocks_lie_on_the_heap_and_a_dip_is_not_filled_by_a_path(self):
        rocks = {"kind": "rock", "ring": _oval(0, 0, 4, 4), "mound_m": 0.25, "bank_m": 1.0}
        dip = {"kind": "rain", "ring": _oval(9, 0, 4, 4), "sunk_m": 0.2, "bank_m": 1.0}
        path = {"kind": "gravel", "ring": [[8.5, -3], [9.5, -3], [9.5, 3], [8.5, 3]]}
        up, down = self._heights({"surfaces": [rocks, dip, path]}, [[0, 0], [9, 0]])
        self.assertAlmostEqual(up, 0.25, places=6)
        self.assertAlmostEqual(down, -0.2, places=6)

    def test_two_heaps_that_overlap_are_not_one_on_the_other(self):
        other = dict(self.BED, ring=[[3, 0], [9, 0], [9, 3], [3, 3]])
        self.assertAlmostEqual(self._heights({"surfaces": [self.BED, other]}, [[4.5, 1.5]])[0], 0.1, places=6)

    def test_level_ground_costs_nothing(self):
        got = _run("""const lines = [0, 1, 2, 3]; setSiteShapes({ surfaces: [{ kind: 'lawn', ring: [[0, 0], [3, 0], [3, 3]] }] });
out.same = shapedLines(lines, 'x') === lines; out.shapes = SITE_SHAPES.length; out.under = shapesUnder([[0, 0], [1, 0], [1, 1]]);""")
        self.assertEqual(got, {"same": True, "shapes": 0, "under": False})

    def test_what_is_asked_by_the_metre_is_what_the_plain_sum_says(self):
        """A park asks how it lies half a million times a month, with a hundred
        beds and eighty paths through them: 4 s of it, until only what reaches
        a place's own metre was asked. The plain sum, over all of them, is here."""
        import random
        chance = random.Random(12)
        ring = lambda x, y, r, n: [[x + r * (0.5 + chance.random()) * math.cos(2 * math.pi * i / n), y + r * (0.5 + chance.random()) * math.sin(2 * math.pi * i / n)] for i in range(n)]      # noqa: E731
        spot = lambda: chance.uniform(-12, 12)                                              # noqa: E731
        beds = [{"kind": "bed", "ring": ring(spot(), spot(), chance.uniform(0.6, 4), 3 + i % 9), "mound_m": 0.1, "bank_m": chance.uniform(0.2, 0.7)} for i in range(24)]
        dips = [{"kind": "rain_garden", "ring": ring(spot(), spot(), 3, 7), "sunk_m": 0.2, "bank_m": 0.9} for _ in range(3)]
        laid = [{"kind": "gravel", "ring": ring(spot(), spot(), 2, 3 + i % 6)} for i in range(20)] + [{"kind": "bed", "lift_m": 0.4, "ring": ring(spot(), spot(), 1.5, 4)} for _ in range(4)]
        swale = {"kind": "strip", "look": "swale", "points": [[-11.0, -9.0], [-3.2, -8.1], [4.0, -10.5], [11.3, -7.0]], "width_m": 2.2, "sunk_m": 0.24, "bank_m": 1.0}
        places = [[spot(), spot()] for _ in range(1500)] + [[float(i), spot()] for i in range(-12, 13)] + [[spot(), float(i)] for i in range(-12, 13)]
        got = self._heights({"surfaces": beds + dips + laid, "lines": [swale]}, places)

        def height(x, y):
            up = down = 0.0
            for s in beds + dips:
                d = _off(x, y, s["ring"]) if in_ring(x, y, s["ring"]) else 0.0
                for c in laid if s.get("mound_m") else ():
                    d = 0.0 if in_ring(x, y, c["ring"]) else min(d, _off(x, y, c["ring"]))
                t = min(1.0, d / s["bank_m"])
                z = (s.get("mound_m", 0) - s.get("sunk_m", 0)) * t * t * (3 - 2 * t)
                up, down = max(up, z), min(down, z)
            off = min(_off(x, y, [a, b]) for a, b in zip(swale["points"], swale["points"][1:]))
            t = min(1.0, max(0.0, 1.1 - off) / swale["bank_m"])
            return up + min(down, -0.24 * t * t * (3 - 2 * t))
        wrong = [(p, g, height(*p)) for p, g in zip(places, got) if abs(g - height(*p)) > 1e-9]
        self.assertEqual(wrong[:3], [])
        self.assertGreater(sum(1 for g in got if g > 0.01), 100)
        self.assertGreater(sum(1 for g in got if g < -0.01), 100)

    def test_a_month_finds_what_the_last_one_worked_out(self):
        """And its own copy of it; and another yard's month finds none of it."""
        path = {"kind": "gravel", "ring": [[8, 0], [9, 0], [9, 5], [8, 5]]}
        got = _run("""const sc = (more) => Object.assign({ surfaces: [%s], structures: [] }, more); let made = 0;
const make = () => { made++; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([1, 2, 3], 3)); return g; };
setSiteShapes(sc({ month: 7, plants: [1] })); const mine = SITE_SHAPES, a = lieKept('it', make); a.attributes.position.array[0] = 9;
setSiteShapes(sc({ month: 1, plants: [2, 3] })); const b = lieKept('it', make); out.same = [made, SITE_SHAPES === mine, b !== a, b.attributes.position.array[0]];
setSiteShapes(sc({ surfaces: [%s, %s] })); lieKept('it', make); out.changed = [made, SITE_SHAPES !== mine];
SITE_SHAPES = mine; lieKept('it', make); out.back = made; SITE_SHAPES = []; lieKept('it', make); out.none = made;"""
                   % ((json.dumps(self.BED),) * 2 + (json.dumps(path),)))
        self.assertEqual(got["same"], [1, True, True, 1], "another month of the same yard")
        self.assertEqual(got["changed"], [2, True], "a path was laid")
        self.assertEqual(got["back"], 2, "the first yard's month, still being put together, took the other's")
        self.assertEqual(got["none"], 3)

    def test_a_park_of_beds_does_not_cut_the_ground_to_pieces(self):
        """The example park has over a hundred areas. The ground's mesh is cut
        finer along each: the squares are the lines one way times the other."""
        beds = [dict(self.BED, ring=[[x + dx, y + dy] for dx, dy in ((0, 0), (4, 0), (4, 2.5), (0, 2.5))])
                for x in range(0, 100, 10) for y in range(0, 100, 10)]
        got = _run("""setSiteShapes(%s); const own = Array.from({ length: 41 }, (_, i) => i * 2.5);
const all = shapedLines(own, 'x'); out.many = all.length; out.kept = own.every((v) => all.includes(v));
out.rising = all.every((v, i) => !i || v > all[i - 1]);""" % json.dumps({"surfaces": beds}))
        self.assertTrue(got["kept"], "the ground lost a line of its own")
        self.assertTrue(got["rising"])
        self.assertLess(got["many"], 420)


@skip_without_node
class WhatReachesFromBedToBed(unittest.TestCase):
    """A hand's breadth between two heaped beds is soil (``src/scene_seams.py``). It
    was laid on the level, as the lawn is, and in a yard as large as the example
    park the ground's own squares are wide enough to go from the one heap to the
    other: the grass of outside stood through it, up to 8 cm (V5.32, F564)."""

    def _laid(self, gap, terrain):
        """How far the ground's own mesh stands over what is painted on it, at the least and at the most."""
        from src import scene_seams
        way = math.radians(24)            # aslant, as most beds are: the ground's lines run along the sides of one that is not
        box = lambda x0, y0, x1, y1: [[x * math.cos(way) - y * math.sin(way), x * math.sin(way) + y * math.cos(way)]      # noqa: E731
                                      for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        yard = box(-24, -32, 24, 32)
        rows = [{"kind": "lawn", "ring": yard, "base": True}]
        beds = [{"kind": "bed", "mound_m": 0.12, "bank_m": 0.42, "ring": box(x, y, x + 22 - gap, y + 20 - gap)}
                for x in (-22, 0) for y in (-30, -10, 10)]
        seams = scene_seams.seams(rows + beds, yard)
        self.assertTrue(seams and all(s["kind"] == "bed" for s in seams))
        site = "\n".join(re.search(r"^function\*? " + n + r"\(.*?^\}", _text(c), re.S | re.M).group(0)
                         for n, c in (("siteSteps", "02c-site.js"), ("layAs", "02c-site.js"), ("_surfaceMesh", "02c-site.js"), ("drapedShape", "02c-site.js"),
                                      ("_groundLines", "02-plants.js"), ("_groundLaid", "02-plants.js")))
        return _run("""const SITE_ORDER = -10, _SITE_UP = 8, _GROUND_TILE_M = 9, _GROUND_REACH_M = 60; let _streetRun = 0;
const nothing = () => {}, none = function* () {}, setSiteRises = nothing, setSeedbed = nothing, buried = nothing, buildLines = nothing, surfacesJoined = nothing, kindExtrasSteps = none;
const siteMat = () => new THREE.MeshBasicMaterial(); groundShadeSteps = none; buildFringe = nothing;
%s
const sc = { month: 7, terrain: %s, surfaces: %s }, group = new THREE.Group();
setSiteShapes(sc); SITE_LINES = { xs: shapedLines(_groundLines(0, -40, 40, 12), 'x'), ys: shapedLines(_groundLines(0, -40, 40, 12), 'y') };
for (const _ of siteSteps(group, sc));
const { xs, ys } = SITE_LINES, P = _groundLaid(xs, ys, sc.terrain).attributes.position, w = xs.length, n = ys.length;
const cell = (all, v) => { let i = 0, j = all.length - 1; while (j - i > 1) { const k = (i + j) >> 1; if (all[k] <= v) i = k; else j = k; } return i; }, h = (i, j) => P.getY((n - 1 - j) * w + i);
const mesh = (x, y) => { const i = cell(xs, x), j = cell(ys, y), u = (x - xs[i]) / (xs[i + 1] - xs[i]), v = (y - ys[j]) / (ys[j + 1] - ys[j]); return u > v ? h(i, j) + u * (h(i + 1, j) - h(i, j)) + v * (h(i + 1, j + 1) - h(i + 1, j)) : h(i, j) + v * (h(i, j + 1) - h(i, j)) + u * (h(i + 1, j + 1) - h(i, j + 1)); };
out.laid = group.children.map((m) => {
  const q = m.geometry.attributes.position, ix = m.geometry.index.array; let low = 1e9, high = -1e9, top = -1e9;
  for (let i = 0, each = 3 * Math.ceil(ix.length / 12000); i < ix.length; i += each) for (let a = 0; a <= 6; a++) for (let b = 0; a + b <= 6; b++) {
    const s = a / 6, t = b / 6, at = [0, 1, 2].map((k) => q.getComponent(ix[i], k) * (1 - s - t) + q.getComponent(ix[i + 1], k) * s + q.getComponent(ix[i + 2], k) * t);
    const over = mesh(at[0], -at[2]) - at[1]; low = Math.min(low, over); high = Math.max(high, over); top = Math.max(top, at[1]);
  }
  return { base: m.renderOrder === group.userData.lawn, low, high, top };
});""" % (site, json.dumps(terrain), json.dumps(rows + seams + beds)))["laid"], len(seams)

    def test_none_of_the_ground_stands_through_it(self):
        for gap in (0.03, 0.15):
            for terrain in (None, {}):            # level ground, and ground whose heights were read
                with self.subTest(gap=gap, terrain=terrain):
                    (lawn, *soil), seams = self._laid(gap, terrain)
                    self.assertEqual(len(soil), seams + 6)
                    for what, of in (("between two beds", soil[:seams]), ("in a bed", soil[seams:])):
                        self.assertLess(max(o["high"] for o in of), -0.03, "the ground stands through the soil " + what)
                        self.assertGreater(min(o["low"] for o in of), -0.045, "the soil hangs over the ground " + what)
                    # The lawn runs on level under all of it, and a swale is painted straight after the lawn.
                    self.assertLess(lawn["top"], 0.01)
                    self.assertEqual([o["base"] for o in [lawn] + soil], [True] + [False] * len(soil))


@skip_without_node
class WhatIsLaid(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        big = {"big": [[0, 0], [30, 0], [30, 24], [0, 24]]}
        cls.got = _run("""const P = %s;
for (const k in P) {
  const b = boardsIn(P[k]); let area = 0;
  for (const r of b.rows) for (const [p, q] of r.pieces) area += (p[2] - p[1] + q[2] - q[1]) / 2 * (q[0] - p[0]);
  out[k] = { flags: flagsIn(P[k]), again: JSON.stringify(flagsIn(P[k].map((p) => p.slice()))) === JSON.stringify(flagsIn(P[k])),
    boards: { area, wide: b.rows[0].v1 - b.rows[0].v0, rows: b.rows.map((r) => ({ v: [r.v0, r.v1], joints: [...new Set(r.pieces.flatMap((p) => [p[2], p[3]]).filter((u) => u !== null))].sort((x, y) => x - y) })),
      in_: b.rows.flatMap((r) => r.pieces.flatMap(([p, q]) => [p, q].flatMap(([v, a, c]) => [[a, v], [c, v]].map(([u, w]) => [b.from[0] + u * b.way[0] - w * b.way[1], b.from[1] + u * b.way[1] + w * b.way[0]])))) },
    joist: BOARD.joist, at: b.at };
}""" % json.dumps({**SHAPES, **big}), "02t-laid.js")
        cls.rings = {**SHAPES, **big}

    def test_a_paths_stones_fill_it_and_stay_in_it(self):
        for name, ring in self.rings.items():
            stones, whole = self.got[name]["flags"], _area(ring)
            with self.subTest(name, stones=len(stones)):
                self.assertTrue(0.72 * whole < sum(map(_area, stones)) < whole, sum(map(_area, stones)) / whole)
                far = max((_off(x, y, ring) for s in stones for x, y in s if not in_ring(x, y, ring)), default=0)
                self.assertLess(far, 0.1, "a stone lies out on the lawn")
                self.assertTrue(self.got[name]["again"], "the same path is laid another way the second time")
                self.assertLess(len(stones), 1250)

    def test_no_stone_lies_on_another(self):
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
        for name in ("square", "aslant", "round", "an L", "a long path"):
            stones = [Polygon(s) for s in self.got[name]["flags"]]
            with self.subTest(name):
                self.assertTrue(all(s.is_valid for s in stones))
                self.assertAlmostEqual(unary_union(stones).area, sum(s.area for s in stones), delta=0.002 * _area(self.rings[name]))

    def test_a_decks_boards_cover_all_of_it_whatever_its_shape(self):
        for name, ring in self.rings.items():
            boards = self.got[name]["boards"]
            with self.subTest(name):
                self.assertAlmostEqual(boards["area"], _area(ring), delta=0.004 * _area(ring))
                self.assertLess(max((_off(x, y, ring) for x, y in boards["in_"] if not in_ring(x, y, ring)), default=0), 0.002)
                self.assertTrue(0.1 < boards["wide"] < 0.19, boards["wide"])

    def test_a_joint_is_on_a_joist_and_not_beside_another(self):
        joints = 0
        for name in ("square", "an L", "big"):
            got, was = self.got[name], []
            for row in got["boards"]["rows"]:
                for u in row["joints"]:
                    k = (u - got["at"]) / got["joist"]
                    self.assertAlmostEqual(k, round(k), places=5, msg="a board ends in the air")
                    self.assertGreater(min((abs(u - w) for w in was), default=9), 0.1, "two joints side by side")
                    joints += 1
                was = row["joints"]
        self.assertGreater(joints, 100)

    def test_a_patios_corner_is_laid_as_a_mason_lays_it(self):
        """Cut to meet along a slant, the last bricks of both rows were
        slivers. One row runs on to the end; the other begins beside it."""
        got = _run("""for (const [k, ring] of Object.entries(%s)) {
  const all = [], group = { add: (m) => all.push(m) }; courseLaid(group, { kind: 'pavers', ring }, null, 7);
  const p = all[0].geometry.attributes.position, ix = all[0].geometry.index.array, at = (i) => [p.getX(i), -p.getZ(i)]; let area = 0; const tris = [];
  for (let i = 0; i < ix.length; i += 3) tris.push([at(ix[i]), at(ix[i + 1]), at(ix[i + 2])]);
  out[k] = tris;
}""" % json.dumps({"square": SHAPES["square"], "an L": SHAPES["an L"], "the other way about": SHAPES["square"][::-1]}), "02t-laid.js")
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
        for name, tris in got.items():
            ring = SHAPES["an L" if name == "an L" else "square"]
            rows = [Polygon(t) for t in tris]
            want = Polygon(ring).difference(Polygon(ring).buffer(-0.2, join_style=2))
            with self.subTest(name):
                self.assertAlmostEqual(unary_union(rows).area, sum(r.area for r in rows), delta=1e-6, msg="one row lies on another")
                self.assertAlmostEqual(unary_union(rows).symmetric_difference(want).area, 0, delta=0.03)
        # No brick is cut aslant: every piece of a row (two of the triangles) has only the directions of the sides.
        for name, tris in got.items():
            for (a, d, b), (_b, _d, c) in zip(tris[::2], tris[1::2]):
                for (x0, y0), (x1, y1) in ((a, b), (b, c), (c, d), (d, a)):
                    self.assertLess(min(abs(x0 - x1), abs(y0 - y1)), 1e-6, name)


@skip_without_node
class GrassWhereNoMowerGoes(unittest.TestCase):

    LAWN = {"kind": "lawn", "ring": [[-20, -20], [20, -20], [20, 20], [-20, 20]]}
    PATIO = {"kind": "pavers", "ring": [[0, 0], [4, 0], [4, 3], [0, 3]]}
    MEADOW = {"kind": "meadow", "ring": _oval(-8, -8, 7, 6)}

    def _feet(self, scene):
        return _run("const sc = %s; const thingFor = () => []; setSiteShapes(sc);\n"
                    "globalThis.thingFor = thingFor; out.feet = tuftsAtFeet(sc);" % json.dumps(scene))["feet"]

    def test_it_stands_along_what_is_laid_and_leans_over_the_edge(self):
        ring = self.PATIO["ring"]
        feet = self._feet({"month": 7, "surfaces": [self.LAWN, self.PATIO]})
        self.assertGreater(len(feet), 100)
        for x, y, tall in feet:
            self.assertLess(_off(x, y, ring), 0.03)
            self.assertTrue(0.02 < tall < 0.11, tall)

    def test_only_a_lawn_is_mown(self):
        """A patio in a bed, or in a yard with no lawn drawn, has none."""
        self.assertEqual(self._feet({"month": 7, "surfaces": [self.PATIO]}), [])
        bed = {"kind": "bed", "ring": [[-2, -2], [6, -2], [6, 5], [-2, 5]]}
        self.assertEqual(self._feet({"month": 7, "surfaces": [self.LAWN, bed, self.PATIO]}), [])

    def test_every_post_has_some_and_a_fire_none_near_it(self):
        fence = {"kind": "fence", "points": [[-10, 5], [-2.8, 5]], "width_m": 0.1, "height_m": 1.2}
        feet = self._feet({"month": 7, "surfaces": [self.LAWN], "lines": [fence],
                           "structures": [{"struct_id": "fire_pit", "x": 10, "y": 10, "size_m": 1.2}]})
        for i in range(4):
            x = -10 + 2.4 * i
            near = [f for f in feet if math.hypot(f[0] - x, f[1] - 5) < 0.12]
            self.assertGreater(len(near), 8, f"the post at {x}")
        # Its ring is half as wide as the room it is given (tools/yard_things).
        self.assertGreater(min(math.hypot(x - 10, y - 10) for x, y, _t in feet), 0.3, "grass grows in the fire")

    def test_a_big_yard_is_given_no_more_than_so_much(self):
        many = [{"kind": "pavers", "ring": [[x, y], [x + 6, y], [x + 6, y + 4], [x, y + 4]]}
                for x in range(-150, 150, 12) for y in range(-150, 150, 12)]
        lawn = {"kind": "lawn", "ring": [[-200, -200], [200, -200], [200, 200], [-200, 200]]}
        feet = self._feet({"month": 7, "surfaces": [lawn, *many]})
        self.assertLess(len(feet), 8001)
        self.assertGreater(len(feet), 1000)

    def test_wild_grass_thins_out_past_its_line_and_does_not_grow_on_a_path(self):
        path = {"kind": "gravel", "ring": [[-8.5, -13], [-7.5, -13], [-7.5, -3], [-8.5, -3]]}
        got = _run("""for (const m of [7, 10]) { const sc = { month: m, surfaces: %s }; out[m] = tuftsIn(sc, sc.surfaces[1], 1).map((t) => t.slice(0, 3)); }
out.past = TUFTS.meadow.past;""" % json.dumps([self.LAWN, self.MEADOW, path]))
        ring = self.MEADOW["ring"]
        far = {}
        for month in ("7", "10"):
            tufts = got[month]
            self.assertGreater(len(tufts), 300)
            self.assertFalse([t for t in tufts if in_ring(t[0], t[1], path["ring"])], "grass grows on the path")
            out = [_off(x, y, ring) for x, y, _t in tufts if not in_ring(x, y, ring)]
            # One to a metre of its line and more, or it is ruled; asleep, half as far out and half as many.
            line = sum(math.dist(p, q) for p, q in zip(ring, ring[1:] + ring[:1]))
            self.assertGreater(len(out), line * (1 if month == "7" else 0.5), "it ends at its line")
            far[month] = max(out)
            near, last = (sum(1 for d in out if a <= d < a + far[month] / 3) for a in (0, 2 * far[month] / 3))
            self.assertGreater(near, last, "it does not thin out")
            inner = [t for x, y, t in tufts if in_ring(x, y, ring) and _off(x, y, ring) > 0.8]
            edge = [t for x, y, t in tufts if not in_ring(x, y, ring)]
            self.assertGreater(sum(inner) / len(inner), 1.4 * sum(edge) / len(edge), "as tall at its edge as in it")
        self.assertLessEqual(far["7"], got["past"])
        self.assertLess(got["past"], 0.2, "where a mower goes, tufts stand about on the lawn")
        self.assertLess(far["10"], 0.75 * far["7"], "asleep it stands as far out as in July")


@skip_without_node
class WhatLiesLoose(unittest.TestCase):

    def test_only_what_shows_is_drawn_and_there_is_an_end_to_it(self):
        """A park's gravel had 17,000 pebbles, each drawn in every frame from
        wherever the eye was: two thirds as much again as all its plants."""
        paths = [{"kind": "gravel", "ring": [[x, y], [x + 9, y], [x + 9, y + 1.2], [x, y + 1.2]]}
                 for x in range(-60, 60, 24) for y in range(-60, 60, 6)]
        lawn = {"kind": "lawn", "ring": [[-70, -70], [70, -70], [70, 70], [-70, 70]]}
        got = _run("""globalThis.camera = { position: new THREE.Vector3(), fov: 50 }; globalThis.renderer = { getDrawingBufferSize: () => ({ x: 1280, y: 760 }) };
const sc = %s, group = { add: () => {} }; setSiteShapes(sc); out.laid = buildLoose(group, sc); out.most = LOOSE.most[QUALITY]; out.all = LOOSE.all;
const from = (name, x, y, up) => {
  camera.position.set(x, up, -y); stepLoose(); const { mesh, of } = _loose.all[0], on = new Set(), size = (at, i) => Math.sqrt(of.long[i]) / Math.hypot(at[i * 16 + 12] - x, at[i * 16 + 13] - up, at[i * 16 + 14] + y);
  for (let i = 0; i < mesh.count; i++) on.add([12, 13, 14].map((k) => mesh.instanceMatrix.array[i * 16 + k]).join());
  let least = 9, left = 0; for (let i = 0; i < of.count; i++) { const s = size(of.at, i); if (on.has([12, 13, 14].map((k) => of.at[i * 16 + k]).join())) least = Math.min(least, s); else left = Math.max(left, s); }
  out[name] = { drawn: mesh.count, seen: mesh.visible, least, left, shows: LOOSE.dot * 2 * Math.tan(Math.PI * 25 / 180) / 760 };
};
from('standing', 0, 0.5, 1.62); from('overhead', 0, 0, 60); from('a step on', 0.1, 0, 60);
sc.month = 1; buildLoose(group, sc); out.snow = _loose;""" % json.dumps({"month": 7, "surfaces": [lawn, *paths]}), "02s-loose.js")
        self.assertGreater(got["laid"], got["most"])
        self.assertLessEqual(got["laid"], 1.2 * got["all"])
        near, over = got["standing"], got["overhead"]
        self.assertTrue(100 < near["drawn"] <= got["most"], near)
        self.assertGreaterEqual(near["least"], 0.999 * near["left"], "one that looks longer was left out")
        self.assertGreaterEqual(near["least"], 0.999 * near["shows"], "less than a dot of the picture, and drawn")
        self.assertEqual((over["drawn"], over["seen"]), (0, False))
        self.assertIsNone(got["snow"])


if __name__ == "__main__":
    unittest.main()
