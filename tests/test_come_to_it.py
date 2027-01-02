"""
tests/test_come_to_it.py — an animal chosen by its name is come near to (V5.30, F568;
docs/plans/V5.30-insects-with-bodies-of-their-own.md).

The window opens at the street, where a bee is three dots tall, and a click on its name in a
list only held the picture to it from there. Now the eye goes to it, until it is a ninth of
the picture's height, from a side on which nothing stands before it
(``html/scene3d/10d-cometo.js``). What could go wrong, and is held here:

* **The side.** Houses, fences and crowns are known from the scene. Which leaf is before a
  bee only the picture knows, so it is looked at in pictures 24 dots wide before the eye goes
  anywhere. The choice is run under Node on sides made for it.
* **The following.** A bee that flies stays in the picture; a hand on the camera keeps the
  angle; an animal clicked in the picture is followed from where the person stands, as it was
  (``tests/test_creature_rounds.py``).
* **How near.** Since V5.31 (F571) an insect is as large as it is from close by, so the eye
  comes to a hand's breadth of a small one, and draws back while it flies.
* **The small pictures.** They are drawn with the viewer's own renderer after a frame. With
  ``--all`` the example yard is put into the real viewer, and every picture before and after
  a look must be the same to the last dot, its shadows kept and no program asked for.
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

from tests._support import (run_node, skip_without_node, slow,  # noqa: E402
                            viewer_function)

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"
_CORE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.core.js"

#: What the two chunks read from the others, as little as they need: flat ground at 0, and a
#: scene that a test fills.
_STUBS = """
let wildlifeCritters = [], selection = null, wildlifeGroup = { visible: true }, scene = undefined, lastSceneObj = { plants: [], buildings: [], lines: [] };
let beeMode = false, walkMode = false, cinematic = false, _presetHome = null, _camMove = 0;
const lastTerrain = null, terrainHeightAt = () => 0, standing = (p) => !p.gone, bodyHeightOf = (p) => p.height_m, _WALK_LINES = new Set(['fence', 'wall', 'hedge']);
const drawnSizeOf = () => 0.03, seatNow = (s, P, U) => { P.set(s.x, s.y, s.z); U.set(...(s.up || [0, 1, 0])); };
const controls = { target: new THREE.Vector3(0, 0, 0) }, camera = { position: new THREE.Vector3(0, 5, 10), fov: 50, near: 0.1, lookAt() {} };
const out = {};
"""


#: How near the eye sees and how low it stands (V5.31): three functions that stand together, the first two on a line each.
_EYE = viewer_function("eyeSees", "01-core.js")
#: How large an insect is drawn from so far off.
_SIZES = ("const CRITTER_LIFE_SIZE = false;\n" + re.search(r"^const CRITTER_COMES = .*?;", (_S3D / "07-wildlife.js").read_text(encoding="utf-8"), re.M).group(0)
          + "\n" + viewer_function("critterSizeAt", "07-wildlife.js"))


def _run(scenario: str):
    code = (_EYE + viewer_function("ringNearest", "08-modes.js")
            + (_S3D / "10c-rounds.js").read_text(encoding="utf-8")
            + (_S3D / "10d-cometo.js").read_text(encoding="utf-8"))
    return run_node(
        "const module = undefined;\n(async () => {\nconst THREE = await import(%s);\n%s\n%s\n%s\n"
        "console.log(JSON.stringify(out));\n})().catch((e) => { console.error(e); process.exit(1); });"
        % (json.dumps(_CORE.as_uri()), _STUBS, code, scenario))


@skip_without_node
class FromWhichSide(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.out = _run("""
const len = (o) => Math.hypot(o.x, o.y, o.z), round = (bodies, walls) => ({ bodies: bodies || [], walls: walls || [] });
// Round the thing looked at, and never through it.
const a = { x: 0, y: 0.5, z: 2 }, b = { x: 0.3, y: 0.5, z: -2 };
out.way = [0, 0.25, 0.5, 0.75, 1].map((k) => comeBetween(a, b, k)).map((p) => [p.x, p.y, p.z, len(p)]);
const east = comeBetween({ x: Math.sin(3), y: 0, z: Math.cos(3) }, { x: Math.sin(-3), y: 0, z: Math.cos(-3) }, 0.5); out.short = Math.abs(Math.atan2(east.x, east.z));
// What stands between: a crown before it, behind it, and round the eye.
const at = { x: 0, y: 1, z: 0 }, eye = { x: 0, y: 0.4, z: 2 }, crown = (z, r) => ({ x: 0, z, r, y: 0, h: 4, from: 0.1, w: 0.3 });
out.crown = [comeHidden(at, eye, round()), comeHidden(at, eye, round([crown(1, 0.4)])), comeHidden(at, eye, round([crown(-1, 0.4)])), comeHidden(at, eye, round([crown(2, 0.4)]))];
// A wall before it, behind it, and one that the eye looks over.
const wall = (z, top) => [[-5, z, 5, z, top]];
out.wall = [comeHidden(at, eye, round([], wall(1, 6))), comeHidden(at, eye, round([], wall(-1, 6))), comeHidden(at, eye, round([], wall(1, 1)))];
// The sides: nothing in the way, and the person stands to the south.
const up = { x: 0, y: 1, z: 0 }, flat = () => 0, o = { x: 0, y: 4, z: 9 }, sides = (r, stays, was, faces) => comeSides(at, faces || up, was || o, 0.5, r, flat, stays);
const open = sides(round()); out.open = { first: open[0], far: open.map(len), low: Math.min(...open.map((q) => q.y)), sorted: open.every((q, i) => !i || q.cost >= open[i - 1].cost), n: open.length };
// A house stands on that side of it; and the flower faces away.
out.house = sides(round([], wall(0.2, 6)))[0]; out.faces = sides(round(), false, o, { x: 0, y: 0.1, z: -1 })[0];
// A bird on its perch, that looks to the eye, away from it and to either side: so far from the way it looks it is seen, in degrees, and from so high.
out.bird = [[0, 1], [0, -1], [1, 0], [-1, 0]].map(([x, z]) => { const q = comeSides(at, { x, y: 0, z }, { x: 0, y: 4, z: 9 }, 1.2, round(), flat, false, _COME_BIRD, COMES.bird)[0]; return [Math.acos((q.x * x + q.z * z) / Math.hypot(q.x, q.z)) * 180 / Math.PI, Math.asin(q.y / 1.2)]; });
// From where it is, whatever that is.
const was = { x: 0.3, y: 0.1, z: -0.4 }; out.stays = [sides(round(), true, was)[0], len(was)];
// Near the ground the eye stays over it, and the higher, the farther it is from what it looks at.
out.low = [0.1, 0.3, 1].map((d) => 0.05 + Math.min(...comeSides({ x: 0, y: 0.05, z: 0 }, up, o, d, round(), flat, false).map((q) => q.y)));
// What the scene says stands there: no plant that is gone, a house by its walls, a fence, a bed's line not.
lastSceneObj = { plants: [{ x: 0.5, y: 0, canopy_m: 0.4, height_m: 0.6, plant_type: 'forb' }, { x: 0.5, y: 0, canopy_m: 0.4, height_m: 0.6, plant_type: 'forb', gone: 'shade' }, { x: 1.5, y: 0, canopy_m: 3, height_m: 5, crown_clear: 0.3, plant_type: 'tree' }, { x: 30, y: 0, canopy_m: 1, height_m: 1, plant_type: 'shrub' }],
  buildings: [{ kind: 'building', height_m: 6, ring: [[-9, 0.5], [9, 0.5], [9, 9], [-9, 9]] }, { kind: 'canopy', height_m: 7, ring: [[-1.5, -1.5], [-0.5, -1.5], [-0.5, -0.5], [-1.5, -0.5]] }],
  lines: [{ kind: 'fence', height_m: 1.8, points: [[-9, -0.6], [9, -0.6]] }, { kind: 'swale', height_m: 0, points: [[-9, 0.1], [9, 0.1]] }] };
out.stands = standsRound(at, 1);
""")

    def test_round_and_not_through(self):
        way = self.out["way"]
        for got, want in ((way[0], (0, 0.5, 2)), (way[-1], (0.3, 0.5, -2))):
            for g, w in zip(got, want):
                self.assertAlmostEqual(g, w, places=6)
        for *_, far in way:
            self.assertAlmostEqual(far, 2.06, delta=0.03)
        self.assertGreater(self.out["short"], 3.0, "the long way round")

    def test_what_stands_between(self):
        free, before, behind, among = self.out["crown"]
        self.assertEqual((free, behind), (0, 0))
        self.assertGreater(before, 0.1)
        self.assertGreater(among, before, "with the eye among the leaves there is nothing else")
        before, behind, over = self.out["wall"]
        self.assertGreaterEqual(before, 50)
        self.assertEqual((behind, over), (0, 0))

    def test_the_persons_own_side_if_that_is_open(self):
        got = self.out["open"]
        self.assertTrue(got["sorted"])
        self.assertGreaterEqual(got["n"], 15)
        first = got["first"]
        self.assertAlmostEqual(first["x"], 0, places=6)
        self.assertGreater(first["z"], 0.3)
        self.assertGreater(first["y"], 0.2)
        for far in got["far"]:
            self.assertAlmostEqual(far, 0.5, places=6)

    def test_not_through_a_wall_and_the_flowers_face(self):
        house = self.out["house"]
        self.assertLess(house["z"], 0.2, "a wall is between the two")
        self.assertLess(house["cost"], 5)
        self.assertLess(self.out["faces"]["z"], 0, "it looks at the back of the flower")

    def test_a_bird_from_its_side_and_a_little_from_in_front(self):
        """And from beside it: through a crown one does not see down (V5.41)."""
        for turned, high in self.out["bird"]:
            self.assertTrue(30 < turned < 95, self.out["bird"])
            self.assertLess(high, 0.3)

    def test_staying_is_one_of_them(self):
        here, far = self.out["stays"]
        for k, want in (("x", 0.3), ("y", 0.1), ("z", -0.4)):
            self.assertAlmostEqual(here[k], want * 0.5 / far, places=6)

    def test_not_under_the_ground(self):
        for low, want in zip(self.out["low"], (0.11, 0.23, 0.5)):
            self.assertAlmostEqual(low, want, places=6)

    def test_what_the_scene_says(self):
        stands = self.out["stands"]
        self.assertEqual([b["h"] for b in stands["bodies"]], [0.6, 5, 7])
        self.assertEqual([b["from"] for b in stands["bodies"]], [0, 0.3, 0.3])
        # One wall of the house (the others are farther off), and the fence.
        self.assertEqual([w[4] for w in stands["walls"]], [6, 1.8])


@skip_without_node
class TheChoice(unittest.TestCase):
    """Which side, as far as they have been looked at."""

    def choose(self, costs, seen, stays=False, now=False, want="COMES"):
        return _run("""
out.i = comeChosen(%s.map((cost) => ({ cost })), %s.map((v) => (v === null ? undefined : v)), %s, %s, %s);
""" % (json.dumps(costs), json.dumps(seen), json.dumps(stays), json.dumps(now), want))["i"]

    def test_nobody_has_looked(self):
        self.assertIsNone(self.choose([0, 1, 2], [None, None, None]))
        self.assertEqual(self.choose([0, 1, 2], [None, None, None], now=True), 0,
                         "the one that is most open as far as the scene says")

    def test_the_first_is_open(self):
        self.assertEqual(self.choose([0, 0.3, 2], [0.9, None, None]), 0)

    def test_the_first_is_behind_a_leaf(self):
        self.assertIsNone(self.choose([0, 0.3, 2], [0.1, None, None]), "the next could be better")
        self.assertEqual(self.choose([0, 0.3, 2], [0.1, 0.9, None]), 1)

    def test_all_are_behind_something(self):
        """The least hidden one, however far round it is."""
        self.assertEqual(self.choose([0, 0.3, 0.9], [0.1, 0.2, 0.5]), 2)

    def test_it_stays_where_it_sees_enough(self):
        self.assertEqual(self.choose([0.2, 0, 0], [0.65, None, None], stays=True), 0)

    def test_all_of_a_bird(self):
        """A bee's feet are in its flower, and the rest of it is all there is to see; a bird
        on its perch is seen whole from somewhere, and that is worth going round for."""
        self.assertEqual(self.choose([0, 0.6], [0.86, 1]), 0)
        self.assertEqual(self.choose([0, 0.6], [0.86, 1], want="COMES.bird"), 1)
        self.assertIsNone(self.choose([0, 0.6], [0.65, None], stays=True, want="COMES.bird"))

    def test_it_does_not_turn_for_a_little(self):
        self.assertEqual(self.choose([0, 0.1, 0.1], [0.5, 0.58, 0.55], stays=True), 0)
        self.assertEqual(self.choose([0, 0.1, 0.1], [0.3, 0.85, 0.2], stays=True), 1)

    def test_there_is_no_time_left(self):
        self.assertEqual(self.choose([0, 0.3, 0.9], [0.1, 0.8, None], now=True), 1)


#: A bee on a flower 4 m east of the middle and a metre up, and the eye at the street.
_BEE = """
const bee = { ri: 0, dwell: 0, route: [new THREE.Vector3(4, 1, -2), new THREE.Vector3(7, 0.8, -6)], goes: { at: 'sit', n: 1, seat: { x: 4, y: 1, z: -2 } },
              obj: { userData: { critterInfo: { name: 'Bee', kind: 'bee', stops: [] } }, at: new THREE.Vector3(4, 1, -2), getWorldPosition(v) { return v.copy(this.at); } } };
wildlifeCritters = [bee]; const T = controls.target, E = camera.position; let clock = 1000;
const step = (secs, each) => { for (let t = 0; t < secs; t += 0.033) { if (each) each(0.033); stepRounds(clock += 33); } };
const see = () => ({ far: +E.distanceTo(bee.obj.at).toFixed(3), off: +T.distanceTo(bee.obj.at).toFixed(3), eye: E.toArray().map((v) => +v.toFixed(3)), up: +(E.y - T.y).toFixed(3) });
const click = (name) => { selection = { type: 'fauna', key: 'Bee' }; if (name) comeToIt('Bee'); };
"""


@skip_without_node
class ComingToIt(unittest.TestCase):

    def test_a_name_brings_the_eye_to_it(self):
        got = _run(_BEE + """
step(0.1); click(true); step(0.3); out.soon = see(); step(2.7); out.there = see(); out.comes = COMES;
out.ninth = 0.03 / (2 * out.there.far * Math.tan(25 * Math.PI / 180));
step(5); out.later = see();
""")
        self.assertGreater(got["soon"]["far"], 1, "it cut instead of moving")
        self.assertAlmostEqual(got["ninth"], 1 / 9, delta=0.006)
        self.assertLess(got["there"]["off"], 0.005)
        self.assertGreater(got["there"]["up"], 0.1, "from above it")
        self.assertEqual(got["later"]["eye"], got["there"]["eye"], "nothing moved, and the eye went on")

    def test_it_waits_for_the_pictures_and_not_for_long(self):
        """A renderer that never answers."""
        got = _run(_BEE + """
globalThis.renderer = { readRenderTargetPixelsAsync() {} }; const was = E.toArray();
click(true); step(0.5); out.waits = E.toArray().every((v, i) => v === was[i]); step(3); out.there = see();
""")
        self.assertTrue(got["waits"], "it set out before it knew where to")
        self.assertLess(got["there"]["far"], 0.4)

    def test_it_goes_round_to_where_it_is_to_be_seen(self):
        """The side it came from is behind a leaf (the pictures say so here), and after that the one it went to."""
        got = _run(_BEE + """
globalThis.renderer = { readRenderTargetPixelsAsync() {} }; const answer = (f) => { const a = _coming && _coming.near && _coming.near.asks; if (a) a.sides.forEach((q, i) => { a.seen[i] = f(q); }); };
click(true); step(3, () => answer((q) => (q.z < 0 ? 0.9 : 0.1))); out.there = see(); out.z = +(E.z - T.z).toFixed(3); out.turns = [];
step(6, () => { answer((q) => (q.z < 0 ? 0.9 : 0.1)); out.turns.push(E.x, E.y, E.z); }); out.still = Math.max(...out.turns.slice(0, 3).map((v, i) => Math.abs(v - out.turns[out.turns.length - 3 + i])));
// A leaf comes before it: it goes round, and no more often than so about one place.
let n = 0, last = null; step(30, () => { answer((q) => (q.z < 0 ? 0.1 : 0.9)); const near = _coming.near; if (near.to !== last) { n++; last = near.to; } }); out.z2 = +(E.z - T.z).toFixed(3); out.n = n;
// … not even where it is hidden wherever it goes. At the next flower it may again.
const hidden = () => { let m = 0; const q = () => { const a = _coming.near.asks; if (a) a.sides.forEach((_, i) => { a.seen[i] = a.stays && i ? 0.9 : 0.1; }); }; step(30, () => { q(); const near = _coming.near; if (near.to !== last) { m++; last = near.to; } }); return m; };
out.m = hidden(); bee.goes.n = 2; out.next = hidden(); out.most = COMES.most; delete out.turns;
""")
        self.assertLess(got["z"], 0)
        self.assertLess(got["still"], 1e-4, "it went on turning")
        self.assertGreater(got["z2"], 0)
        self.assertLessEqual(got["n"] + got["m"], got["most"] + 1)
        self.assertTrue(1 <= got["next"] <= got["most"], got)

    def test_a_bee_that_flies_stays_in_the_picture(self):
        got = _run(_BEE + """
click(true); step(3); bee.goes.at = 'air'; bee.goes.seat = null; bee.ri = 1; let most = 0, d = 0;
// 1.4 m a second, there and on
step(3, (dt) => { bee.obj.at.x += 1.1 * dt; bee.obj.at.z -= 0.85 * dt; const o = E.distanceTo(T); most = Math.max(most, T.distanceTo(bee.obj.at) / (o * Math.tan(25 * Math.PI / 180))); d = Math.max(d, o); });
out.most = most; out.far = d;
""")
        self.assertLess(got["most"], 0.95, "out of the picture")
        self.assertLess(got["far"], 0.6)

    def test_one_that_is_smaller_from_near_by(self):
        """V5.31: a bee of a centimetre from a hand's breadth, a monarch from where she is a ninth of the picture, and a
        bird, which is as large from anywhere, as it was. The sum knows that each is the smaller, the nearer the eye."""
        for size, far in (({"m": 0.0335, "near_m": 0.01, "true_m": 0.01}, 0.1), ({"m": 0.0322, "near_m": 0.0086, "true_m": 0.003}, 0.1),
                          ({"m": 0.1, "near_m": 0.095, "true_m": 0.095}, 0.924), ({"m": 0.03, "true_m": 0.03}, 0.29)):
            with self.subTest(size):
                got = _run(_SIZES + _BEE + "bee.obj.userData.lifeSize = %s; click(true); step(4); out.there = see();" % json.dumps(size))
                self.assertAlmostEqual(got["there"]["far"], far, delta=0.02 * far)

    def test_it_draws_back_while_a_small_one_flies(self):
        """From a hand's breadth a bee would be out of the picture before it had turned. It comes in again as she sits."""
        got = _run(_SIZES + _BEE + """
bee.obj.userData.lifeSize = { m: 0.0335, near_m: 0.01, true_m: 0.01 }; click(true); step(4); out.there = see();
bee.goes.at = 'air'; bee.goes.seat = null; bee.ri = 1; let most = 0, d = 0, was = E.distanceTo(T), pace = 0;
const look = () => { const o = E.distanceTo(T); pace = Math.max(pace, Math.abs(o - was)); was = o; d = Math.max(d, o); most = Math.max(most, T.distanceTo(bee.obj.at) / (o * Math.tan(25 * Math.PI / 180))); };
// As fast as they fly: 1.1 m a second, and it gathers that in half a second.
let v = 0; step(3, (dt) => { v = Math.min(1.1, v + 2.2 * dt); bee.obj.at.x += 0.79 * v * dt; bee.obj.at.z -= 0.61 * v * dt; look(); }); out.most = most; out.far = d;
bee.goes.at = 'sit'; bee.goes.n = 2; bee.goes.seat = { x: bee.obj.at.x, y: bee.obj.at.y, z: bee.obj.at.z }; step(4, look); out.again = see(); out.pace = pace;
// A hop to the next flower of the same plant is no flight: it stays as near as it is.
bee.goes.at = 'land'; d = 0; step(1, (dt) => { bee.obj.at.x += 0.1 * dt; look(); }); out.hop = d;
""")
        self.assertAlmostEqual(got["there"]["far"], 0.1, delta=0.002)
        self.assertTrue(0.3 < got["far"] < 0.34, got["far"])
        self.assertLess(got["most"], 0.95, "out of the picture")
        self.assertAlmostEqual(got["again"]["far"], 0.1, delta=0.004)
        self.assertLess(got["pace"], 0.03, "it jumped back, or in again")
        self.assertLess(got["hop"], 0.12)

    def test_a_hand_on_the_camera_keeps_what_the_person_chose(self):
        got = _run(_BEE + """
click(true); step(3); _camMove++; const o = [0.4, 0.5, 0.6]; E.set(T.x + o[0], T.y + o[1], T.z + o[2]); step(4);
out.o = [E.x - T.x, E.y - T.y, E.z - T.z].map((v) => +v.toFixed(6));
// The bee goes to its next flower: the same angle and the same distance from there.
bee.obj.at.set(5, 1.1, -2.5); bee.goes.n = 2; bee.goes.seat = { x: 5, y: 1.1, z: -2.5 }; step(3); out.next = [E.x - T.x, E.y - T.y, E.z - T.z].map((v) => +v.toFixed(6)); out.off = T.distanceTo(bee.obj.at);
// The wheel, as near as it goes: not through it.
E.set(T.x + 0.01, T.y + 0.02, T.z + 0.01); _camMove++; step(0.1); out.least = E.distanceTo(T);
// Its name again: it is come to anew.
E.set(0, 5, 10); _camMove++; step(1); out.away = E.distanceTo(bee.obj.at); comeToIt('Bee'); step(3); out.again = E.distanceTo(bee.obj.at);
""")
        self.assertEqual(got["o"], [0.4, 0.5, 0.6])
        self.assertEqual(got["next"], [0.4, 0.5, 0.6])
        self.assertLess(got["off"], 0.01)
        self.assertAlmostEqual(got["least"], 0.8 * 0.03 + 2.5 * 0.03, places=6)
        self.assertGreater(got["away"], 5)
        self.assertLess(got["again"], 0.4)

    def test_another_month_sets_it_somewhere_else(self):
        """A push re-places the animals: still with it, it is come to there."""
        got = _run(_BEE + """
click(true); step(3); bee.obj.at.set(-9, 0.7, 8); bee.goes.seat = { x: -9, y: 0.7, z: 8 }; step(0.066); out.soon = see(); step(3); out.there = see();
""")
        self.assertGreater(got["soon"]["far"], 5, "it cut")
        self.assertLess(got["there"]["far"], 0.4)
        self.assertLess(got["there"]["off"], 0.005)

    def test_what_lets_go_of_it(self):
        got = _run(_BEE + """
click(true); step(3); stopFollowing(); const was = E.toArray(); bee.obj.at.set(5, 1.1, -2.5); step(2); out.stopped = E.toArray().every((v, i) => v === was[i]);
comeToIt('Bee'); step(3); out.again = E.distanceTo(bee.obj.at); out.with = !!comeEye(bee);
_presetHome = { it: 1 }; out.taken = [following(), comeEye(bee)]; _presetHome = null; walkMode = true; out.walks = following();
""")
        self.assertTrue(got["stopped"])
        self.assertLess(got["again"], 0.4, "a name that is clicked is a name that is clicked")
        self.assertTrue(got["with"])
        self.assertEqual(got["taken"], [False, None])
        self.assertFalse(got["walks"])


# ── the example yard in the real viewer ──────────────────────────────────────

#: A yard in the viewer with its clock in our hands, a click on a name, and how much of an animal is seen.
_THE_YARD = """
permaSetQuality(1); permaAdaptHold(); renderer.setAnimationLoop(null);
const sc = await get('yard'); permaSetScene(sc); await until(() => permaModelsReady(), 'its plants');
permaSetWildlife(sc.animals, null); permaSetDossier(sc.cards); permaSetGarden(sc.garden);
const gl = renderer.getContext(), W = 480, H = 320, out = { rows: [] }; let t = performance.now() + 1e6;
// What the viewer begins by the computer's clock begins by ours as well: a slow one is at all this for minutes, and no frame came after a view was asked for (V5.30).
const begin = addTween; addTween = (ms, step, done) => { begin(ms, step, done); _tweens[_tweens.length - 1].t0 = t; };
const animal = (name) => wildlifeCritters.find((c) => c.obj.userData.critterInfo.name === name), far = (c) => camera.position.distanceTo(c.obj.position);
// A frame of the viewer's loop, its clock in our hands: all that moves the animals, the eye and the plants near it. What the eye comes near is
// made whole as it goes, where the app's threads have it a few frames later: a flower stands elsewhere then, and whoever sits on it looks again.
let ticks = 0, lag = 0;
const tick = (ms) => { t += ms; windUniforms.uTime.value = t / 1000; controls.update(); keepAboveGround(); eyeRange(); animateWildlife(t); stepBrush(t); stepNearBlooms(t); stepHandModels(t); stepWoodyParts(t); stepThreads(t); stepRounds(t); stepTweens(t);
  if (threadGroup) for (const q of threadGroup.userData.threads) { const p = q.line.geometry.attributes.position; lag = Math.max(lag, Math.hypot(p.getX(0) - q.obj.position.x, p.getY(0) - q.obj.position.y, p.getZ(0) - q.obj.position.z)); }
  if (++ticks % 8 === 0) { handNearNow(); woodyPartsNow(); } };
const draw = () => { renderer.render(scene, camera); _viewNo++; }, wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const corner = () => { renderer.setScissor(0, 0, 8, 8); renderer.setScissorTest(true); draw(); renderer.setScissorTest(false); };      // a frame that nobody looks at
const picture = () => { draw(); const dots = new Uint8Array(4 * W * H); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, dots); return dots; };
const differ = (a, b) => { let n = 0; for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) n++; return n; };
const asks = () => (_coming && _coming.near ? _coming.near.asks : null);
// (The first is answered when all that the yard opened with has been drawn: 6 s here, 43 on a quarter of one core, and GitHub's machine was past the 20 it was given.)
const answered = async () => { const a = asks(); if (a) await until(() => a.failed || a.seen.filter((v) => v !== undefined).length >= a.next, 'a look'); return a; };
const follow = async (secs) => { for (let i = 0; i < secs * 30; i++) { tick(33.4); if (asks()) { corner(); stepLooks(); await answered(); } } };
// As a person does it: 🌼 In this garden, and a click on the name. From the street.
const click = (name) => { clearSelection(); permaShowView('street'); tick(33); permaShowGarden(true); document.querySelector('[data-gtab="animals"]').click();
  [...document.querySelectorAll('#garden [data-open-fauna]')].find((e) => e.getAttribute('data-open-fauna') === name).click(); };
// How the renderer stands, as far as anybody after us goes by it.
const stands = () => { const c = renderer.getClearColor(new THREE.Color()), r = renderer.info.render; return JSON.stringify([c.getHex(), renderer.getClearAlpha(), renderer.autoClear, renderer.getRenderTarget() === null, renderer.shadowMap.autoUpdate, scene.matrixWorldAutoUpdate, scene.overrideMaterial, r.calls, r.triangles, r.points, r.lines, gl.getParameter(gl.PIXEL_PACK_BUFFER_BINDING) === null, gl.getParameter(gl.VIEWPORT).join(), gl.isEnabled(gl.SCISSOR_TEST)]); };
// How much of one is to be seen, without the viewer's own look at it: of the dots that are its own, those where the picture is another without it.
// It is painted one bright colour for that. In its own, one that is as dark as the leaves about it counted as hidden, and since V5.47 it is darker in
// the shade: a bee with nothing before it was seen to nine tenths, and GitHub's machine was a hair under the limit.
const RT = new THREE.WebGLRenderTarget(200, 200), flat = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, fog: false }), bright = new THREE.MeshBasicMaterial({ color: 0xff00ff, side: THREE.DoubleSide, fog: false, toneMapped: false });
const shot = () => { renderer.setRenderTarget(RT); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, camera); const b = new Uint8Array(4 * 200 * 200); renderer.readRenderTargetPixels(RT, 0, 0, 200, 200, b); renderer.setRenderTarget(null); return b; };
const seen = (o) => { const own = []; o.traverse((m) => { if (m.isMesh) { own.push([m, m.material]); m.material = bright; } }); try { return seenOf(o); } finally { for (const [m, look] of own) m.material = look; } };
const seenOf = (o) => {
  const v = o.position.clone().project(camera), x = (v.x + 1) / 2 * 1200, y = (1 - v.y) / 2 * 800, had = scene.children.map((c) => c.visible), all = wildlifeGroup.children.map((c) => c.visible), bg = scene.background, fog = scene.fog;
  camera.setViewOffset(1200, 800, Math.round(x - 100), Math.round(y - 100), 200, 200); for (const g of [trailGroup, threadGroup]) if (g) g.visible = false;
  const a = shot(); o.visible = false; const b = shot(); o.visible = true;
  for (const c of scene.children) c.visible = c === wildlifeGroup; for (const c of wildlifeGroup.children) c.visible = c === o;
  scene.overrideMaterial = flat; scene.background = scene.fog = null; const mask = shot(); scene.overrideMaterial = null; scene.background = bg; scene.fog = fog;
  scene.children.forEach((c, i) => { c.visible = had[i]; }); wildlifeGroup.children.forEach((c, i) => { c.visible = all[i]; }); camera.clearViewOffset();
  let n = 0, s = 0; for (let i = 0; i < mask.length; i += 4) if (mask[i] > 128) { n++; if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 60) s++; } return n ? s / n : 0;
};
"""
_IN_THE_YARD = _THE_YARD + """const WHO = sc.who;

// ── the small pictures leave everything as it was ──
// The yard has to stand first: what has come to rest is one of the still things again a moment later, and its shadow is drawn with theirs (01f-still.js).
click(WHO[0]); tick(33); let before = picture(); out.settled = 0;
for (let now; out.settled < 12; out.settled++) { await wait(900); now = picture(); const n = differ(before, now); before = now; if (!n) break; }
const cast = () => JSON.stringify(_cs.frames), programs = renderer.info.programs.length, same = picture();
{ const a = asks(), c = animal(WHO[0]), was = stands(), shadows = cast(); stepLooks(); const now = stands(), then = cast(), visible = c.obj.visible; await answered();
  out.look = { asked: !!a, sides: a && a.sides.length, next: a && a.next, seen: a && a.seen.slice(), same: now === was, is: [was, now], visible, cast: shadows === then, still: differ(before, same), changed: differ(same, picture()), programs: renderer.info.programs.length - programs, errors: gl.getError() }; }
// … whatever is being looked at, and from wherever: no more programs, and no shadow cast anew for one.
const many = renderer.info.programs.length; let looks = 0;
for (const name of WHO) { click(name); tick(33); draw(); const a = asks(), n = cast(); for (let i = 0; i < 12 && a.next < a.sides.length; i++) { stepLooks(); await answered(); } looks += a.next; if (cast() !== n) out.cast = name; }
out.all = { looks, programs: renderer.info.programs.length - many };

// ── each of them come to, and stayed with ──
for (const name of WHO) {
  click(name); const c = animal(name), from = far(c); await follow(3); draw();
  const v = c.obj.position.clone().project(camera), L = drawnSizeOf(c.obj), row = { name, from, far: far(c), tall: L / (2 * far(c) * Math.tan(camera.fov * Math.PI / 360)), long: L, size: c.obj.userData.lifeSize, says: c.obj.userData.critterInfo.size, near: camera.near, over: camera.position.y - terrainHeightAt(camera.position.x, -camera.position.z, lastTerrain), at: [v.x, v.y], follows: following(), seen: [], out: 0 }, lines = threadGroup && threadGroup.userData.threads;
  row.sits = () => (c.goes ? c.goes.at === 'sit' : c.dwell > 0); lag = 0; row.lines = lines ? lines.length : 0;
  for (let k = 0; k < 6; k++) {
    if (k) await follow(1);
    const q = c.obj.position.clone().project(camera); row.out = Math.max(row.out, Math.abs(q.x), Math.abs(q.y)); if (row.sits()) row.seen.push(seen(c.obj));
  }
  // The lines to its plants: the same ones all along, at it in every frame, nothing of them over it, and none to the plant it is on.
  if (lines) { const here = c.dwell > 0 ? c.route[c.ri] : null, near = (i) => lines.map((q) => { const p = q.line.geometry.attributes.position; return Math.hypot(p.getX(i) - c.obj.position.x, p.getY(i) - c.obj.position.y, p.getZ(i) - c.obj.position.z) / L; });
    Object.assign(row, { kept: threadGroup.userData.threads === lines, lag: lag / L, bare: lines.every((q) => { const a = q.line.geometry.attributes.color; return a.getW(0) === 0 && a.getW(1) === 0 && a.getW(2) === 1; }), none: Math.min(...near(1)), whole: Math.min(...near(2)),
      toHere: here ? lines.filter((q) => q.line.visible && Math.hypot(q.at.x - here.x, q.at.z - here.z) < 0.02).length : 0, drawn: lines.filter((q) => q.line.visible).length }); }
  // The wheel, the pointer beside it: to it, and never away.
  const el = renderer.domElement, box = el.getBoundingClientRect(), q = c.obj.position.clone().project(camera); row.wheel = [far(c)];
  for (let k = 0; k < 4; k++) { _wheel.at = -1e9; for (let i = 0; i < 3; i++) el.dispatchEvent(new WheelEvent('wheel', { deltaY: -100, clientX: box.x + (q.x + 1) / 2 * box.width + 12, clientY: box.y + (1 - q.y) / 2 * box.height - 9, bubbles: true, cancelable: true })); await follow(0.4); row.wheel.push(far(c)); }
  row.still = following(); out.rows.push(row);
}
// Another view is asked for: it is let go of, and the eye glides to where that view has it.
click(WHO[1]); await follow(2); const F = camera.position.clone(); permaShowView('above', true); out.view = { follows: following(), way: [] };
for (let i = 0; i < 40; i++) { tick(33.4); out.view.way.push(camera.position.distanceTo(F)); } const P = camera.position.clone(); permaShowView('above'); out.view.off = P.distanceTo(camera.position); tick(33); out.view.near = camera.near; out.view.long = wildlifeCritters.every((c) => far(c) < 3 || drawnSizeOf(c.obj) === c.obj.userData.lifeSize.m);
// A picture is taken for the before and after, with the card open: the eye is given back to the animal.
click(WHO[1]); await follow(3); const K = camera.position.clone(); permaSetCameraPreset('here'); permaSetCameraPreset('sidewalk'); const S = camera.position.clone(); tick(33); tick(33); out.preset = { away: K.distanceTo(S), kept: S.distanceTo(camera.position) }; permaSetCameraPreset('back'); out.preset.back = K.distanceTo(camera.position);
return out;
"""


@slow("the example yard in the real viewer")
class TestInTheYard(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.test_quick_scene import _BUILT, _PAGE
        import datetime
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        ry.use_throwaway_database()
        from src import garden_list, onboarding, scene_wildlife
        from src.scene_contract import build_scene
        from src.scene_dossier import build_dossier
        project, _ = onboarding.build_example_project()
        scene = build_scene(project, year=5, when=datetime.datetime(2026, 7, 15, 15, 0))
        scene["animals"] = scene_wildlife.wildlife_for_scene(scene)
        scene["cards"], scene["garden"] = build_dossier(scene), garden_list.build(scene)
        # One of each sort that the yard has: a bee, a butterfly, a fly, a beetle, a bird.
        kinds = {}
        for one in scene["animals"]:
            kinds.setdefault(one["kind"], one["name"])
        cls.who = scene["who"] = [kinds[k] for k in ("bee", "butterfly", "fly", "beetle", "bird") if k in kinds]
        srv = ry.Server({"/__yard/yard.json": scene, "/__yard/come.js": (_BUILT + _IN_THE_YARD).encode(), "/__come.html": (_PAGE % ("", "come")).encode()})
        try:
            cls.said = ry.run_live(srv, "__come.html")
        finally:
            srv.stop()
        cls.got, cls.reports = cls.said.get("out") or {}, srv.csp_reports

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_the_page_kept_to_its_policy(self):
        self.assertEqual(self.reports, [])
        self.assertGreaterEqual(len(self.who), 4, self.who)

    def test_a_look_changes_nothing(self):
        look = self.got["look"]
        self.assertTrue(look["asked"])
        self.assertEqual(look["next"], 2, "nobody looked: this proves nothing")
        self.assertTrue(all(0 <= v <= 1 for v in look["seen"]), look["seen"])
        self.assertEqual(look["still"], 0, "two pictures of one moment differ, whatever is done between them")
        self.assertEqual(look["changed"], 0, "dots of the picture that are others after it")
        self.assertTrue(look["same"], look["is"])
        self.assertTrue(look["visible"])
        self.assertEqual(look["errors"], 0)

    def test_it_asks_for_no_program(self):
        """But its own two: every surface of the yard is drawn by the one it has."""
        self.assertLessEqual(self.got["look"]["programs"], 2)
        self.assertGreater(self.got["all"]["looks"], 40)
        self.assertLessEqual(self.got["all"]["programs"], 2)

    def test_it_casts_no_shadow_anew(self):
        """The sun's map is for a frame: a look is no frame, and what it costs is its own two drawings."""
        self.assertTrue(self.got["look"]["cast"])
        self.assertNotIn("cast", self.got)

    def test_each_is_come_to(self):
        for row in self.got["rows"]:
            with self.subTest(row["name"]):
                self.assertTrue(row["follows"])
                self.assertGreater(row["from"], 4)            # the street, or one that flew out to meet it
                self.assertLess(row["far"], row["from"] / 2)
                self.assertLess(row["far"], 3)
                self.assertTrue(0.05 < row["tall"] < 0.2, row["tall"])
                self.assertLess(max(map(abs, row["at"])), 0.5, "not in the middle")
                self.assertLess(row["out"], 1, "it got out of the picture")

    def test_as_large_as_it_is_from_there(self):
        """V5.31: an insect is at its own size when the eye has come to it, and says so; a bird as from anywhere."""
        from src.scene_wildlife import size_sentence
        for row in self.got["rows"]:
            with self.subTest(row["name"]):
                size = row["size"]
                self.assertEqual(row["says"], size_sentence(size, row["long"]))
                self.assertLessEqual(row["near"], 0.1)
                self.assertLess(row["near"], 0.3 * row["far"], "the picture is cut open before it")
                self.assertGreater(row["over"], 0.05, "under the ground")
                if "near_m" not in size:
                    self.assertEqual(row["long"], size["m"])
                elif row["far"] < 0.5:
                    self.assertAlmostEqual(row["long"], size["near_m"], places=6)
        self.assertGreaterEqual(len([1 for row in self.got["rows"] if "near_m" in row["size"] and row["far"] < 0.4]), 2, self.got["rows"])
        self.assertAlmostEqual(self.got["view"]["near"], 0.1, places=6)
        self.assertTrue(self.got["view"]["long"], "one stayed small when the eye had gone away")

    def test_it_is_to_be_seen(self):
        """Of a bee deep among leaves no side shows all. So every second that one of them sits is a look, and of all the looks it is most."""
        rows = {row["name"]: [round(v, 2) for v in row["seen"]] for row in self.got["rows"]}
        seen = sorted(v for looks in rows.values() for v in looks)
        self.assertGreaterEqual(len(seen), 10, rows)
        self.assertGreater(seen[len(seen) // 2], 0.65, rows)
        self.assertLessEqual(len([v for v in seen if v < 0.5]), len(seen) / 3, rows)

    def test_the_lines_to_its_plants(self):
        """They lay over the insect, and hung behind one that flew (V5.30)."""
        for row in self.got["rows"]:
            with self.subTest(row["name"]):
                self.assertGreater(row["lines"], 0)
                self.assertTrue(row["kept"], "made anew with nothing changed")
                self.assertLess(row["lag"], 1e-3)
                self.assertTrue(row["bare"])
                self.assertGreater(row["none"], 0.9, "of its own lengths")
                self.assertGreater(row["whole"], 1.5)
                self.assertEqual(row["toHere"], 0)
        self.assertGreater(sum(row["drawn"] for row in self.got["rows"]), 0)

    def test_the_wheel_goes_to_it(self):
        for row in self.got["rows"]:
            with self.subTest(row["name"]):
                self.assertTrue(row["still"], "it let go")
                self.assertLess(row["wheel"][-1], 0.75 * row["wheel"][0], row["wheel"])
                for near, was in zip(row["wheel"][1:], row["wheel"]):
                    self.assertLess(near, was + 0.1, row["wheel"])

    def test_another_view_lets_go_of_it(self):
        view = self.got["view"]
        self.assertEqual(view["follows"], False)
        self.assertLess(view["off"], 0.01)
        far = view["way"][-1]
        self.assertGreater(far, 5)
        self.assertGreater(len([m for m in view["way"] if 0.01 * far < m < 0.99 * far]), 8, "it cut")

    def test_a_picture_from_the_street_is_from_the_street(self):
        """The before and after pictures, with its card open (V5.30)."""
        preset = self.got["preset"]
        self.assertGreater(preset["away"], 5)
        self.assertLess(preset["kept"], 1e-6)
        self.assertLess(preset["back"], 1e-6)


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()
