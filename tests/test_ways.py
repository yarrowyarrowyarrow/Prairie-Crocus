"""
tests/test_ways.py — an animal finds its way past a house (V5.30, F569;
docs/plans/V5.30-insects-with-bodies-of-their-own.md).

An animal goes round the plants that feed it, and between the front bed and the back one
stands the house. Until V5.30 a house was a circle about its corners that pushed whoever came
into it out again. Two neighbours' circles overlap, and whoever came into the notch between
them flew on the spot there for good: 7 of the 22 animals of the example yard in July, within
a minute. And whoever's plant stood by the wall went through the house to get to it.

``html/scene3d/18b-ways.js`` looks for the way before it sets off: round the corners, or over
the roof. Its sums are run here under Node, on houses made for it and on two hundred yards made
by chance; with ``--all`` a narrow lot between two houses is put into the real viewer, and its
animals are watched for ten minutes of their own time.
"""

import json
import os
import pathlib
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from tests._support import (run_node, skip_without_node, slow,  # noqa: E402
                            viewer_function)

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"

#: A yard for the sums: metres, x to the east and z to the south.
_YARD = (_S3D / "18b-ways.js").read_text(encoding="utf-8") + """
const box = (x0, z0, x1, z1) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
const house = (ring, top) => ({ ring, top: top === undefined ? 7 : top });
const at = (x, y, z) => ({ x, y, z }), flat = () => 0, off = (ring, p) => { let d = 9e9; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
  const [ax, az] = ring[j], [bx, bz] = ring[i], ex = bx - ax, ez = bz - az, t = Math.max(0, Math.min(1, ((p.x - ax) * ex + (p.z - az) * ez) / (ex * ex + ez * ez))); d = Math.min(d, Math.hypot(p.x - ax - t * ex, p.z - az - t * ez)); } return d; };
const way = (a, b, houses, lines, climbs) => wayPast(a, b, { houses: houses || [], lines: lines || [] }, climbs === undefined ? WAYS.climbs.insect : climbs, flat);
const long = (a, by, b) => [...by, b].reduce(([s, p], q) => [s + Math.hypot(q.x - p.x, q.z - p.z), q], [0, a])[0];
// Whether a way goes through a house: lower than its roof, on any of its legs.
const through = (a, by, b, houses) => { const all = [a, ...by, b]; return houses.some((h) => all.some((q, i) => { if (!i) return false; const p = all[i - 1], t = wayThrough(h.ring, p, q);
  return t && Math.min(p.y + (q.y - p.y) * t[0], p.y + (q.y - p.y) * t[1]) < h.top; })); };
const out = {};
"""


def _ways(script: str):
    return run_node(_YARD + script + "\nconsole.log(JSON.stringify(out));")


@skip_without_node
class TheWayPastAHouse(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.out = _ways("""
const H = house(box(0, 0, 10, 8));
out.through = [wayThrough(H.ring, at(-5, 1, 4), at(15, 1, 4)), wayThrough(H.ring, at(-5, 1, 9), at(15, 1, 9)), wayThrough(H.ring, at(-5, 1, 4), at(-1, 1, 4))];
out.inside = [wayInside(H.ring, 5, 4), wayInside(H.ring, 11, 4), wayInside(H.ring, 5, -0.1)];
// Its corners, drawn one way round and the other; and a house with a wing, whose inner corner is none to go round.
const bent = [[0, 0], [10, 0], [10, 4], [6, 4], [6, 8], [0, 8]];
out.corners = [H.ring, [...H.ring].reverse(), bent, [...bent].reverse()].map((ring) => wayCorners(ring, 0.4).map((p) => [+off(ring, p).toFixed(3), wayInside(ring, p.x, p.z)]));
// A narrow spike of a corner is not gone round metres off.
out.spike = Math.max(...wayCorners([[0, 0], [10, 0.05], [0, 0.1]], 0.4).map((p) => Math.min(Math.hypot(p.x, p.z), Math.hypot(p.x - 10, p.z - 0.05), Math.hypot(p.x, p.z - 0.1))));
// Nothing between the two; and round the house for one that flies low.
out.free = way(at(-5, 1, -3), at(15, 1, -3), [H]);
const a = at(5, 0.6, -3), b = at(4, 0.6, 11), round = way(a, b, [H]);
out.round = { by: round.length, over: round.some((p) => p.over), through: through(a, round, b, [H]), long: long(a, round, b), low: Math.min(...round.map((p) => p.y)) };
// Over a shed, which is lower than the way round it is long; and a bird goes over more than a bee does.
const shed = house(box(0, 0, 14, 2), 2.2), up = way(at(7, 0.8, -2), at(7, 0.8, 4), [shed]);
out.over = { by: up.length, all: up.every((p) => p.over), y: up.map((p) => p.y), z: up.map((p) => p.z) };
const wide = house(box(-8, 0, 8, 8), 5);
out.bird = [WAYS.climbs.insect, WAYS.climbs.perch].map((c) => way(at(0, 1.5, -3), at(0, 1.5, 11), [wide], [], c).some((p) => p.over));
// High over the roof already.
out.high = way(at(5, 9, -3), at(5, 9, 11), [H]);
// Two houses wall to wall are one: no way between them.
const row = [house(box(-10, 0, 0, 8)), house(box(0, 0, 10, 8))], c = at(-2, 0.6, -3), d = at(-1, 0.6, 11), past = way(c, d, row);
out.row = { by: past.length, through: through(c, past, d, row), x: past.map((p) => p.x) };
// Shut in by four houses there is no way round, and it goes over.
const yard = [box(-9, -9, 9, -6), box(-9, 6, 9, 9), box(-9, -6, -6, 6), box(6, -6, 9, 6)].map((r) => house(r, 6)), shut = way(at(0, 1, 0), at(0, 1, 20), yard);
out.shut = { by: shut.length, over: shut.every((p) => p.over) };
// Whoever does not fly has no way out of it, and is told so by none.
out.walks = way(at(0, 0, 0), at(0, 0, 20), yard, [], 0);
// A plant that stands a little way inside an outline: that house is no wall to who goes there. Its other wing is.
out.within = way(at(5, 1, -3), at(5, 1, 0.1), [H]);
const L = house([[0, 0], [10, 0], [10, 3], [3, 3], [3, 8], [0, 8]]), e = at(8, 0.6, -2), f = at(2.9, 0.6, 7), by = way(e, f, [L]); out.wing = { by: by.length, legs: [e, ...by, f].map((q, i, all) => i && wayThrough(L.ring, all[i - 1], q)) };
""")

    def test_where_a_way_goes_through(self):
        through, beside, short = self.out["through"]
        self.assertAlmostEqual(through[0], 0.25)
        self.assertAlmostEqual(through[1], 0.75)
        self.assertEqual((beside, short), (None, None))
        self.assertEqual(self.out["inside"], [True, False, False])

    def test_the_corners_it_goes_round_by(self):
        square, other, bent, bent_too = self.out["corners"]
        for corners, n in ((square, 4), (other, 4), (bent, 5), (bent_too, 5)):
            self.assertEqual(corners, [[0.566, False]] * n, "0.4 m off both of its walls")
        self.assertLess(self.out["spike"], 0.9)

    def test_nothing_in_the_way(self):
        self.assertEqual(self.out["free"], [])
        self.assertEqual(self.out["high"], [], "it is over the roof already")
        self.assertEqual(self.out["within"], [], "its plant stands by the wall")
        self.assertGreater(self.out["wing"]["by"], 0)
        self.assertEqual(self.out["wing"]["legs"], [0] + [None] * (self.out["wing"]["by"] + 1), "through the other wing of that house")

    def test_round_the_house(self):
        way = self.out["round"]
        self.assertEqual((way["by"], way["over"], way["through"]), (2, False, False))
        # The shorter side: 0 is nearer to both than 10.
        self.assertLess(way["long"], 21.5)
        self.assertGreaterEqual(way["low"], 0.5)

    def test_over_a_shed_and_a_bird_over_a_roof(self):
        over = self.out["over"]
        self.assertEqual((over["by"], over["all"]), (2, True))
        self.assertEqual([round(y, 3) for y in over["y"]], [2.55, 2.55])
        self.assertLess(over["z"][0], 0)
        self.assertGreater(over["z"][1], 2)
        self.assertEqual(self.out["bird"], [False, True])

    def test_two_houses_side_by_side_are_one(self):
        """This is where they were caught."""
        row = self.out["row"]
        self.assertEqual((row["by"], row["through"]), (2, False))
        self.assertTrue(all(x < -10 or x > 10 for x in row["x"]), row)

    def test_shut_in(self):
        self.assertTrue(self.out["shut"]["by"] and self.out["shut"]["over"])
        self.assertEqual(self.out["walks"], [])

    def test_over_a_fence_and_not_through_it(self):
        got = _ways("""
const fence = [[-20, 3, 20, 3, 1.8]], low = way(at(0, 0.5, 0), at(1, 0.5, 6), [], fence);
out.low = low.map((p) => [p.x, p.y, p.z, !!p.over]);
out.high = way(at(0, 2.5, 0), at(1, 2.5, 6), [], fence).length;
out.beside = way(at(0, 0.5, 0), at(1, 0.5, 2), [], fence).length;
// Round the house first and then over the fence behind it, in that order.
const H = house(box(0, 0, 10, 8)), a = at(5, 0.6, -3), b = at(5, 0.6, 14), both = way(a, b, [H], [[-20, 11, 20, 11, 1.8]]);
out.both = both.map((p) => !!p.over);
const two = way(at(0, 0.5, 0), at(0, 0.5, 6), [], [[-20, 3, 20, 3, 1.8], [-20, 3.2, 20, 3.2, 2.2]]); out.two = two.map((p) => p.z); out.tall = [...new Set(two.map((p) => +p.y.toFixed(3)))];
// One that walks is let through, as the walker is.
out.walks = way(at(0, 0, 0), at(1, 0, 6), [], fence, 0).length;
""")
        # Up before the boards, and down when they are behind it.
        self.assertEqual([(round(y, 3), over) for _, y, _, over in got["low"]], [(2.15, True)] * 2)
        before, behind = [z for _, _, z, _ in got["low"]]
        self.assertTrue(2.4 < before < 2.6 and 3.4 < behind < 3.6, got["low"])
        self.assertEqual((got["high"], got["beside"], got["walks"]), (0, 0, 0))
        self.assertEqual(got["both"], [False, False, True, True])
        # Two fences a hand apart are gone over in one: never a step back.
        self.assertEqual(got["two"], sorted(got["two"]))
        self.assertEqual((len(got["two"]), got["tall"]), (4, [2.55]))

    def test_two_hundred_yards_by_chance(self):
        """Wherever two plants stand, the way from one to the other goes through no house."""
        got = _ways("""
let r = 7; const chance = () => (r = (r * 16807) % 2147483647) / 2147483647;
out.n = 0; out.through = 0; out.none = 0; out.longest = 0;
for (let k = 0; k < 200; k++) {
  const houses = [];
  for (let i = 0; i < 4; i++) { const x = -18 + 36 * chance(), z = -18 + 36 * chance(), w = 2 + 9 * chance(), l = 2 + 9 * chance(), a = chance() * 3.2, cs = Math.cos(a), sn = Math.sin(a);
    const ring = box(-w / 2, -l / 2, w / 2, l / 2).map(([p, q]) => [x + cs * p - sn * q, z + sn * p + cs * q]); houses.push(house(chance() < 0.5 ? ring : ring.reverse(), 3 + 6 * chance())); }
  const spot = () => { for (;;) { const p = at(-25 + 50 * chance(), 0.3 + 1.2 * chance(), -25 + 50 * chance()); if (!houses.some((h) => wayInside(h.ring, p.x, p.z))) return p; } };
  for (let i = 0; i < 10; i++) { const a = spot(), b = spot(), by = way(a, b, houses, [], [2.2, 0.5, 0][i % 3]), straight = Math.hypot(a.x - b.x, a.z - b.z); out.n++;
    if (through(a, by, b, houses)) { out.through++; if (!by.length && i % 3 === 2) out.none++; } out.longest = Math.max(out.longest, long(a, by, b) - straight); }
}
""")
        self.assertEqual(got["n"], 2000)
        # A walker who is shut in between walls that cross has no way at all, and says so by giving none.
        self.assertEqual(got["through"] - got["none"], 0, got)
        self.assertLessEqual(got["none"], 20, got)
        self.assertLess(got["longest"], 60, got)


_AIMS = """
const _WALK_LINES = new Set(['fence', 'wall', 'hedge']), lastTerrain = null, terrainHeightAt = () => 0;
const _WILD_MOVE = { flier: { spd: 1.2 }, perch: { spd: 3 } };
let lastSceneObj = { lines: [] }, critterObstacles = [];
const goes = (c, to, secs) => { const was = { inside: 0, secs: 0, up: 0 }; for (let t = 0; t < secs; t += 0.033) {
  const q = critterAim(c, to, 0.033); if (!q) { was.up++; return Object.assign(was, { gave: +t.toFixed(0) }); }
  const d = Math.hypot(q.x - c.pos.x, q.z - c.pos.z), s = Math.min(d, 1.2 * 0.033) / (d || 1);
  if (!c.caught) { c.pos.x += (q.x - c.pos.x) * s; c.pos.z += (q.z - c.pos.z) * s; } c.pos.y += (q.y - c.pos.y) * 0.08;
  if (critterObstacles.some((o) => o.ring && c.pos.y < o.top && wayInside(o.ring, c.pos.x, c.pos.z))) was.inside++;
  if (q === to && d < 0.25) return Object.assign(was, { secs: +t.toFixed(0) }); } return was; };
"""


@skip_without_node
class WhereItHeadsFor(unittest.TestCase):

    def test_it_gets_there_by_the_corners(self):
        got = _ways(_AIMS + """
critterObstacles = [house(box(-10, 0, 0, 8)), house(box(1.2, 0, 10, 8)), { x: 3, z: -2, r: 0.3, top: 5 }];
const bee = { pos: at(-2, 0.6, -3), ri: 1, anim: 'flier', speed: 1, goes: {} };
out.bee = goes(bee, at(-1, 0.5, 11), 90); out.at = [bee.pos.x, bee.pos.z]; out.kept = bee.way.by.length;
// The next plant of its round is another way, and another yard has other walls.
const first = bee.way; bee.ri = 2; critterAim(bee, at(-2, 0.6, -3), 0.033); out.anew = bee.way !== first;
const second = bee.way; critterObstacles = [...critterObstacles]; critterAim(bee, at(-2, 0.6, -3), 0.033); out.yard = bee.way !== second;
""")
        self.assertEqual(got["bee"]["inside"], 0)
        self.assertTrue(8 < got["bee"]["secs"] < 25, got)           # (through the gap of 1.2 m between the two)
        self.assertEqual(got["kept"], 0)
        self.assertEqual((got["anew"], got["yard"]), (True, True))

    def test_what_does_not_get_there_goes_somewhere_else(self):
        """Something holds it that the walls do not know of: it looks for the way again, and
        then lets this plant be."""
        got = _ways(_AIMS + """
critterObstacles = [house(box(0, 0, 10, 8))];
out.held = goes({ pos: at(5, 0.6, -3), ri: 1, anim: 'flier', speed: 1, goes: {}, caught: true }, at(5, 0.6, 11), 600);
""")
        self.assertEqual(got["held"]["up"], 1)
        self.assertTrue(60 < got["held"]["gave"] < 250, got)

    def test_it_does_not_go_on_over_the_fence_before_it_is_up(self):
        got = _ways(_AIMS + """
lastSceneObj = { lines: [{ kind: 'fence', height_m: 1.8, points: [[-20, -3], [20, -3]] }, { kind: 'swale', height_m: 0, points: [[-20, -4], [20, -4]] }] };
const bee = { pos: at(0, 0.5, 0), ri: 1, anim: 'flier', speed: 1, goes: {} }, to = at(1, 0.5, 6); let y = null, was = 0;
for (let i = 0; i < 900; i++) { const q = critterAim(bee, to, 0.033), d = Math.hypot(q.x - bee.pos.x, q.z - bee.pos.z), s = Math.min(d, 0.04) / (d || 1); was = bee.pos.z;
  bee.pos.x += (q.x - bee.pos.x) * s; bee.pos.z += (q.z - bee.pos.z) * s; bee.pos.y += (q.y - bee.pos.y) * 0.08; if (was < 3.1 && bee.pos.z >= 3.1) y = bee.pos.y; }
out.y = y; out.lines = waysNow().lines.length; out.there = Math.hypot(bee.pos.x - 1, bee.pos.z - 6);
""")
        self.assertEqual(got["lines"], 1)
        self.assertGreater(got["y"], 1.8)
        self.assertLess(got["there"], 0.1)


@skip_without_node
class RoundAStem(unittest.TestCase):
    """What walks into a stem is sent straight back out of it, and of a step into its middle that
    leaves nothing. Until V5.41 the grouse of the first example park stood with its breast to a
    dogwood for seconds at a time, and before a hedge it would have stood until it gave up."""

    @classmethod
    def setUpClass(cls):
        cls.got = _ways(viewer_function("ringNearest", "08-modes.js") + viewer_function("resolveCritterCollision", "08-modes.js") + """
let critterObstacles = [];
const R = 0.3, dt = 1 / 30, unit = () => ({ x: 0, y: 0, z: 0, set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; } });
// From south to north at 0.45 m/s through these stems: [x, z]. `old`: as it went before. Or from there, so fast, and so wide.
const walk = (stems, to, old, from = at(0, 0, 4), V = 0.45, B = 0.12) => {
  critterObstacles = stems.map(([x, z]) => ({ x, z, r: R, top: 2 }));
  const c = { pos: at(from.x, 0, from.z), bodyR: B, seed: 4 }, way = unit(), was = { secs: null, slow: 9, deep: 0, most: 0, hands: [], far: 0, askew: 0 }, lately = [];
  for (let t = 0; t < 120; t += dt) {
    const x = c.pos.x, z = c.pos.z, dx = to.x - x, dz = to.z - z, d = Math.hypot(dx, dz), step = Math.min(d, V * dt);
    if (d < 0.25) { was.secs = +t.toFixed(1); break; }
    way.set(dx / d, 0, dz / d); c.pos.x += step * way.x; c.pos.z += step * way.z; resolveCritterCollision(c.pos, B, to);
    const aside = old ? false : wayRound(c, x, z, step, to, dt, way), gone = Math.hypot(c.pos.x - x, c.pos.z - z);
    if (aside) { was.hands.push(c.hand); was.askew = Math.max(was.askew, Math.hypot(c.pos.x - x - gone * way.x, c.pos.z - z - gone * way.z)); }
    was.far += gone; was.most = Math.max(was.most, gone / step); lately.push(gone / step); if (lately.length > 15) lately.shift(); if (lately.length === 15) was.slow = Math.min(was.slow, lately.reduce((a, b) => a + b) / 15);
    for (const o of critterObstacles) was.deep = Math.max(was.deep, R + B - Math.hypot(c.pos.x - o.x, c.pos.z - o.z));
  }
  was.hands = [...new Set(was.hands)].length; was.still = c.hand || 0; return was;
};
const hedge = Array.from({ length: 9 }, (_, i) => [-2.4 + 0.6 * i, 0]), pocket = [...hedge, [-2.4, 0.6], [-2.4, 1.2], [2.4, 0.6], [2.4, 1.2]], north = at(0, 0, -4);
for (const [name, stems] of Object.entries({ none: [], one: [[0, 0]], two: [[-0.38, 0], [0.38, 0]], hedge, pocket })) out[name] = [walk(stems, north), walk(stems, north, true)];
out.its = walk([[0, -4]], north);        // the plant it is going to is not in its way
out.hawk = [false, true].map((old) => walk([[0, 0]], north, old, at(0, 0, 4), 2.86, 0.6));        // in the air
out.within = [false, true].map((old) => walk([[0.1, 4.05]], north, old));                         // it begins in the middle of one
""")

    def test_it_gets_past(self):
        straight = self.got["none"][0]["secs"]
        self.assertLess(abs(straight - 7.75 / 0.45), 0.2)
        for what, most in (("one", 1.1), ("two", 1.2), ("hedge", 1.6)):
            now, before = self.got[what]
            self.assertIsNotNone(now["secs"], what)
            self.assertLess(now["secs"], most * straight, what)
            # … which it did not (or this proves nothing).
            self.assertIsNone(before["secs"], what)
            self.assertLess(before["slow"], 0.1, what)

    def test_it_walks_all_the_way_and_through_nothing(self):
        """In a pocket of stems too, which it does not find the way out of: it goes up and down in
        it until critterAim sends it to its next plant."""
        for what in ("none", "one", "two", "hedge", "pocket"):
            now = self.got[what][0]
            self.assertGreater(now["slow"], 0.7, f"{what}: it stands before a stem")
            self.assertLess(now["most"], 1.5, f"{what}: it is thrown aside")
            self.assertLess(now["deep"], 0.01, f"{what}: it goes through a stem")
            self.assertLess(now["askew"], 1e-6, f"{what}: it does not look where it goes")

    def test_by_one_hand_and_then_by_none(self):
        """Two stems side by side would send it from the one to the other and back."""
        for what in ("one", "two", "hedge"):
            self.assertEqual((self.got[what][0]["hands"], self.got[what][0]["still"]), (1, 0), what)

    def test_a_hawk_in_the_air(self):
        """It hung before the stem of a poplar for fifty seconds, in the second example park at Stylised."""
        now, before = self.got["hawk"]
        self.assertLess(now["secs"], 1.3 * 7.75 / 2.86)
        self.assertGreater(now["slow"], 0.7)
        self.assertIsNone(before["secs"])
        loop = (pathlib.Path(ROOT) / "html" / "scene3d" / "07-wildlife.js").read_text(encoding="utf-8")
        self.assertEqual(loop.count("wayRound(c, fx, fz, step, tgt, dt, _WV)"), 2, "one who flies, and one who walks")

    def test_out_of_a_stem_no_faster_than_it_goes(self):
        """Who sat or stood in one was beside it in the next frame, a hawk 0.9 m."""
        now, before = self.got["within"]
        self.assertGreater(before["most"], 10, "it was not in one: this proves nothing")
        self.assertLess(now["most"], 1.5)
        self.assertIsNotNone(now["secs"])

    def test_the_plant_it_goes_to_is_not_in_its_way(self):
        self.assertLess(abs(self.got["its"]["secs"] - self.got["none"][0]["secs"]), 0.1)


@skip_without_node
class AHouseIsItsWalls(unittest.TestCase):
    """08-modes.js: what pushes an animal off a wall, and what stands in a yard to it."""

    _ROUND = """
const lastTerrain = null, terrainHeightAt = () => 0.5, standing = () => true;
"""

    def _push(self, script):
        names = ("ringNearest", "buildCritterObstacles", "resolveCritterCollision")
        return run_node(self._ROUND + "let critterObstacles = [], lastSceneObj = null;\n"
                        + "".join(viewer_function(n, "08-modes.js") for n in names)
                        + "const out = {};" + script + "\nconsole.log(JSON.stringify(out));")

    def test_what_stands_there(self):
        got = self._push("""
lastSceneObj = { plants: [{ x: 1, y: 2, height_m: 6, plant_type: 'tree' }, { x: 1, y: 2, height_m: 2, plant_type: 'shrub' }, { x: 1, y: 2, height_m: 0.6, plant_type: 'forb' }],
  buildings: [{ kind: 'building', height_m: 7, ring: [[0, 0], [10, 0], [10, 8], [0, 8]] }, { kind: 'canopy', height_m: 9, ring: [[20, 0], [24, 0], [24, 4], [20, 4]] }] };
buildCritterObstacles(); out.all = critterObstacles;
""")["all"]
        self.assertEqual(len(got), 4)
        tree, shrub, house, crown = got
        self.assertEqual((tree["r"], tree["top"], shrub["top"]), (0.32, 6.5, 2.5))
        self.assertEqual(house["ring"], [[0, 0], [10, 0], [10, -8], [0, -8]])
        self.assertEqual((house["top"], crown.get("ring"), crown["r"]), (7.5, None, 0.32))

    def test_off_a_wall_by_a_hand(self):
        got = self._push("""
critterObstacles = [{ x: 5, z: 4, r: 6.5, top: 7, ring: [[0, 0], [10, 0], [10, 8], [0, 8]] }];
const push = (x, y, z, to) => { const p = { x, y, z }; resolveCritterCollision(p, 0.05, to); return [+p.x.toFixed(3), +p.z.toFixed(3)]; };
out.inside = push(0.3, 1, 4); out.near = push(-0.1, 1, 4); out.far = push(-0.4, 1, 4); out.over = push(5, 8, 4);
// The notch of the two circles that were there: in front of the gap between two houses nothing holds it.
critterObstacles.push({ x: 16.2, z: 4, r: 6.5, top: 7, ring: [[11.2, 0], [21.2, 0], [21.2, 8], [11.2, 8]] });
out.gap = push(10.6, 1, -1.5); out.between = push(10.6, 1, 4);
// To a flower at the wall it may go as near as that is, and where the plant stands inside, in.
out.flower = push(-0.06, 1, 4, { x: -0.06, y: 1, z: 4 }); out.within = push(0.1, 1, 4, { x: 0.1, y: 1, z: 4 });
""")
        self.assertEqual(got["inside"], [-0.25, 4])
        self.assertEqual(got["near"], [-0.25, 4])
        self.assertEqual((got["far"], got["over"]), ([-0.4, 4], [5, 4]))
        self.assertEqual(got["gap"], [10.6, -1.5])
        self.assertTrue(10.25 <= got["between"][0] <= 10.95, got)
        self.assertEqual(got["flower"], [-0.11, 4])
        self.assertEqual(got["within"], [0.1, 4])


# ── a yard between two houses, in the real viewer ────────────────────────────

_TEN_MINUTES = """
permaSetQuality(0.5); permaAdaptHold(); renderer.setAnimationLoop(null);
const sc = await get('yard'); permaSetScene(sc); await until(() => permaModelsReady(), 'its plants');
const houses = sc.buildings.filter((b) => b.kind !== 'canopy').map((b) => ({ ring: b.ring.map((p) => [p[0], -p[1]]), top: b.height_m }));
const inside = (ring, x, z) => { let is = false; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) { const [ax, az] = ring[j], [bx, bz] = ring[i]; if ((az > z) !== (bz > z) && x < (bx - ax) * (z - az) / (bz - az) + ax) is = !is; } return is; };
const fences = sc.lines.filter((l) => ['fence', 'wall', 'hedge'].includes(l.kind)).flatMap((l) => l.points.slice(1).map((q, i) => [l.points[i][0], -l.points[i][1], q[0], -q[1], l.height_m]));
const over = (f, p, q) => { const dx = q.x - p.x, dz = q.z - p.z, ex = f[2] - f[0], ez = f[3] - f[1], D = dx * ez - dz * ex; if (Math.abs(D) < 1e-12) return false;
  const s = ((f[0] - p.x) * ez - (f[1] - p.z) * ex) / D, t = ((f[0] - p.x) * dz - (f[1] - p.z) * dx) / D; return s > 0 && s <= 1 && t >= 0 && t <= 1; };
// Ten minutes of the yard's own time, thirty frames a second: who is under way for how long, and where.
const watch = (animals) => {
  permaSetWildlife(animals, null); let t = performance.now() + 1e6;
  const S = wildlifeCritters.map((c) => ({ name: c.obj.userData.critterInfo.name, anim: c.anim, away: 0, inside: 0, low: 0, over: 0, trips: 0, was: c.obj.position.clone(), turn: 0, faced: null }));
  for (let i = 0; i < 18000; i++) {
    animateWildlife(t += 33.34);
    wildlifeCritters.forEach((c, k) => {
      const s = S[k], p = c.obj.position, y = p.y - terrainHeightAt(p.x, -p.z, lastTerrain);
      if (c.dwell > 0) { if (s.away) s.trips++; s.away = 0; } else s.away += 0.03334;
      if (houses.some((h) => y < h.top - 0.3 && inside(h.ring, p.x, p.z))) s.inside++;
      if (i) for (const f of fences) if (over(f, s.was, p)) { s.over++; if (y < f[4]) s.low++; }      // (at first it is set down)
      if (s.faced) s.turn = Math.max(s.turn, 2 * Math.acos(Math.min(1, Math.abs(s.faced.dot(c.obj.quaternion)))));
      if (i) s.faced = c.obj.quaternion.clone();                       // (where it faces at first it is set down)
      s.was.copy(p);
    });
  }
  return S.map(({ was, faced, ...s }) => ({ ...s, away: Math.round(s.away) }));
};
const out = { houses: houses.length, fences: fences.length, now: watch(sc.animals) };
// The same yard, where nobody looks for a way: this is what would be seen if it went wrong.
const aim = critterAim; critterAim = (c, to) => to; out.blind = watch(sc.animals); critterAim = aim;
// Who walks: its plants are in the house, and it stands beside it.
const h = houses[0].ring, x = h.reduce((n, p) => n + p[0], 0) / h.length, z = h.reduce((n, p) => n + p[1], 0) / h.length;
permaSetWildlife([Object.assign({}, sc.grouse, { route: [[x, -z, 0.3], [x + 0.5, -z, 0.3]], x, y: -z })], null);
{ const c = wildlifeCritters[0]; out.walker = { anim: c.anim, stops: c.route.map((p) => inside(h, p.x, p.z)), at: inside(h, c.obj.position.x, c.obj.position.z) }; }
return out;
"""


@slow("the example yard in the real viewer")
class TestTenMinutesOfAYard(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.test_quick_scene import _BUILT, _PAGE
        import datetime
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        ry.use_throwaway_database()
        from src import bird_body_plan, onboarding, scene_wildlife
        from src.scene_contract import build_scene
        project, _ = onboarding.build_example_project()
        scene = build_scene(project, year=5, when=datetime.datetime(2026, 7, 15, 15, 0))
        # A fence between the house and the back garden, farther from every flower than a plant is wide: the yard's own two are crossed by nobody.
        scene["lines"].append(dict(next(one for one in scene["lines"] if one["kind"] == "fence"), points=[[-2.8, -7.6], [-2.8, 7.6]]))
        scene["animals"] = scene_wildlife.wildlife_for_scene(scene)
        scene["grouse"] = {"kind": "bird", "app": dict(bird_body_plan.appearance("Ruffed Grouse", "Bonasa umbellus"), anim="walk"), "name": "Ruffed Grouse",
                           "size": {"m": 0.56, "true_m": 0.45, "axis": "z", "boost": 1.2}, "seed": 5, "h": 0.3, "on": "", "on_id": 0, "rel": "cover", "stops": []}
        srv = ry.Server({"/__yard/yard.json": scene, "/__yard/ways.js": (_BUILT + _TEN_MINUTES).encode(), "/__ways.html": (_PAGE % ("", "ways")).encode()})
        try:
            cls.said = ry.run_live(srv, "__ways.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_nobody_is_caught_and_nobody_goes_through_a_house(self):
        self.assertGreaterEqual(self.got["houses"], 3)
        self.assertGreater(len(self.got["now"]), 15)
        for s in self.got["now"]:
            with self.subTest(s["name"]):
                self.assertLess(s["away"], 60, "it has been on its way for a minute")
                self.assertEqual(s["inside"], 0)

    def test_they_go_their_rounds(self):
        """Standing still beside a wall would pass the test above."""
        self.assertGreater(sum(s["trips"] for s in self.got["now"]) / len(self.got["now"]), 10)

    def test_this_yard_is_one_where_it_matters(self):
        """Without the way past a house some of them are caught, or go through one."""
        self.assertGreater(len([s for s in self.got["blind"] if s["away"] >= 60 or s["inside"]]), 2)

    def test_over_a_fence(self):
        self.assertGreater(sum(s["over"] for s in self.got["now"]), 20)
        self.assertEqual([(s["name"], s["low"]) for s in self.got["now"] if s["low"]], [])

    def test_nobody_snaps_round(self):
        for s in self.got["now"]:
            with self.subTest(s["name"]):
                self.assertLess(s["turn"], 0.9, "turned about in one frame")

    def test_who_walks_does_not_stand_in_the_garage(self):
        self.assertEqual(self.got["walker"], {"anim": "walk", "stops": [False, False], "at": False})


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()
