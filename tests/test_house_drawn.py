"""
tests/test_house_drawn.py: a garage, a porch and a front door as the viewer has
them (V5.36, F579 and F580; ``html/scene3d/02qa-doors.js``).

What a house's parts and doors are is decided in Python (``test_house_parts``,
``test_house_doors``). What went wrong in drawing them, or could, is held here:

* a gable of a low part with four or five corners was handed on as one
  triangle, and every wall after it came out as shards;
* a garage door half in the ground where a yard runs across, a step too high
  to go up, a door in the air;
* the boards at a house's corners let down through its own garage's roof;
* an animal going round each part of a house by itself, into the next one;
* a porch nobody can walk up onto, and a view of somebody on it from above its
  roof or through the back of the door behind him.
"""

import json
import math
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from src.geometry import in_ring  # noqa: E402
from tests import _houses as made  # noqa: E402
from tests._support import run_node, skip_without_node, slow, viewer_function  # noqa: E402
from tests.test_quick_scene import _BUILT, _PAGE, live_yard  # noqa: E402

_JS = pathlib.Path(__file__).resolve().parent.parent / "html"

#: The viewer's own words under Node, on ground that falls as it is told to.
_VIEWER = "\n".join([
    "let FALLS = [0, 0]; const groundHeightAt = (x, y) => x * FALLS[0] + y * FALLS[1];",
    "let lastSceneObj = null, lastTerrain = null;",
    viewer_function("houseLevel", "02c-site.js"),
    viewer_function("houseCorner", "02c-site.js"),
    viewer_function("_inRing", "02d-kinds.js"),
    viewer_function("ringNearest", "08-modes.js"),
    "const SITE_RISES = [];",                    # no deck is before these doors
    *((_JS / "scene3d" / name).read_text(encoding="utf-8")
      for name in ("02qa-doors.js", "02ya-deck.js")),
])


def _node(body, *told):
    """What ``body`` says, in which ``told`` are ``A``, ``B`` and so on."""
    names = "".join("const %s = %s;\n" % (chr(65 + i), json.dumps(t))
                    for i, t in enumerate(told))
    return run_node(_VIEWER + "\n" + names + body)


def _mine(project):
    return [b for b in made.scene(project)["buildings"] if b.get("own")]


@skip_without_node
class ItsWalls(unittest.TestCase):

    def test_a_gable_of_more_than_three_corners_is_whole(self):
        """Seen on one of some 400 real houses, and on none that was made up."""
        for end in ([[0, 0, 0], [6, 0, 0], [3, 0, 1.7]],
                    [[0, 0, 0], [6, 0, 0], [6, 0, 0.6], [3, 0, 1.7]],
                    [[0, 0, 0], [6, 0, 0], [6, 0, 0.6], [3, 0, 1.7],
                     [0, 0, 0.3]]):
            roof = {"rise_m": 1.7, "eave_m": -0.2, "eaves": [], "ends": [end],
                    "faces": [[[0, 0, 0], [3, 0, 1.7], [3, 4, 1.7], [0, 4, 0]]]}
            got = run_node(
                "const _EAVES = [], _TROUGH = 0.12, _DRIP = 0.05,"
                " _faces = (t) => t;\n"
                + viewer_function("_roofLaid", "02c-site.js")
                + "const walls = []; _roofLaid(%s, 3, walls, [], []);"
                  "console.log(JSON.stringify(walls));" % json.dumps(roof))
            with self.subTest(corners=len(end)):
                (gable,) = got
                self.assertEqual(len(gable), len(end) - 2)
                drawn = 0.0
                for a, b, c in gable:          # a triangle: three corners each
                    drawn += ((b[0] - a[0]) * (c[1] - a[1])
                              - (c[0] - a[0]) * (b[1] - a[1])) / 2
                flat = [(x, h) for x, _y, h in end]
                self.assertAlmostEqual(drawn, made.size(flat), places=9)
                self.assertEqual(min(p[1] for t in gable for p in t), 3)

    def test_a_corner_over_a_low_roof_starts_there(self):
        """And none is let down through it, or stands where two parts meet."""
        main, garage = _mine(made.yard(made.front_garage()))[:2]
        got = _node("""
          const of = (b) => { const h = { ring: b.ring, hi: 0, corners: b.corners, wallTop: b.height_m - b.roof.rise_m };
            return b.ring.map((_p, i) => houseCorner(h, i, -0.2)); };
          console.log(JSON.stringify([of(A), of(B)]));""", main, garage)
        ours, theirs = got
        for (x, y), low in zip(main["ring"], ours):
            if x < 0 and y < 0:              # at the garage: over its eave
                self.assertGreater(low, 2.6)
                self.assertLess(low, 3.2)
            else:                            # at the back, and under the porch
                self.assertEqual(low, -0.2, "not down to the ground")
        self.assertEqual([low is None for low in theirs],
                         [y > -5 for _x, y in garage["ring"]])

    def test_all_its_parts_stand_on_one_level(self):
        """The highest ground round all of it, not round each of them."""
        parts = _mine(made.yard(made.front_garage()))
        for falls in ([0, 0], [0.06, 0.02], [0, -0.1]):
            got = _node("FALLS = C; console.log(JSON.stringify(A.map((b) =>"
                        " houseLevel(b, null))));", parts, None, falls)
            highest = max(x * falls[0] + y * falls[1] for x, y in made.FRONT)
            for level in got:
                self.assertAlmostEqual(level, highest, places=6)


@skip_without_node
class ItsDoorsOnTheGround(unittest.TestCase):

    def test_steps_nobody_trips_on(self):
        """As many as the ground before it asks for, each of one height."""
        for falls, up in (([0, 0], 0.3), ([0, 0.1], 0.3), ([0, 0.25], 0.3),
                          ([0, 0], 1.1)):
            rows = _node("""FALLS = A; console.log(JSON.stringify(
              doorStairs([0, 0, 0, -1], 0.7, B, 0.9, null)));""", falls, up)
            with self.subTest(falls=falls, up=up):
                self.assertEqual(rows[0], [0, 0.9, up], "what one stands on")
                tops = [row[2] for row in rows]
                for a, b in zip(rows, rows[1:]):
                    self.assertAlmostEqual(b[0], a[1])
                steps = [a - b for a, b in zip(tops, tops[1:])]
                end = rows[-1][1]
                steps.append(tops[-1] - -end * falls[1])      # and to the lawn
                self.assertLessEqual(max(steps), 0.23)
                self.assertGreater(min(steps), -0.01)

    def test_a_garage_door_is_out_of_the_ground(self):
        """Where the yard runs across, its foot is at the higher end and the
        floor shows under the other; never more than a block of concrete."""
        d = {"at": [0, 0, 0, -1], "w": 4.9, "h": 2.1}
        for across, foot in ((0, 0), (0.06, 2.45 * 0.06), (0.2, None)):
            got, high = _node("FALLS = [B, 0]; console.log(JSON.stringify("
                              "_drGarage(A, { wallTop: 2.8 }, null)));",
                              d, across)
            low = -2.45 * across
            with self.subTest(across=across):
                self.assertAlmostEqual(got, low + 0.45 if foot is None
                                       else foot, places=6)
                self.assertTrue(1.6 <= high <= 2.1)
                self.assertLessEqual(got + high, max(2.8 - 0.14, got + 1.6))

    def test_what_is_kept_clear_of_snow(self):
        """Before each of your own doors, and no neighbour's."""
        project = made.yard(made.front_garage(building="house"),
                            made.front_garage(-20), made.STREET)
        rings = _node("console.log(JSON.stringify(doorwaysKept(A)));",
                      made.scene(project))
        self.assertEqual(len(rings), 2)
        garage, step = rings
        self.assertTrue(in_ring(-2.95, -10.5, garage))
        self.assertTrue(in_ring(1.55, -6.3, step), "at the porch's own step")
        for ring in rings:
            self.assertGreater(min(x for x, _y in ring), -9)

    def test_an_animal_goes_round_the_whole_house(self):
        project = made.yard(made.front_garage(), made.bungalow(20),
                            made.STREET)
        got = _node("console.log(JSON.stringify(wholeHouses(A)));",
                    made.scene(project))
        self.assertEqual(len(got), 2)
        for (x, y), (a, b) in zip(got[0]["ring"], made.FRONT):
            self.assertAlmostEqual(math.hypot(x - a, y - b), 0, places=1)
        self.assertEqual([b["height_m"] for b in got], [7.9, 4.6])

    def test_a_door_on_a_house_has_no_back(self):
        """Its leaf and its lock: who stands before it is seen from inside."""
        # A leaf: one triangle to the street, one to the hall and one aside.
        leaf = {"look": "paint", "group": "leaf", "idx": list(range(9)),
                "pos": [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0,
                        0, 0, 0, 0, 1, 0, 0, 0, -1]}
        casing = dict(leaf, group="casing")
        got = _node("""
          const made = A.map((p) => Object.assign({}, p, { pos: new Float32Array(p.pos), idx: new Uint32Array(p.idx) }));
          const out = doorFaces(made), again = doorFaces(made);
          console.log(JSON.stringify([out.map((p) => [...p.idx]), out[0] === again[0], out[1] === made[1]]));""",
                    [leaf, casing])
        self.assertEqual(got, [[[0, 1, 2, 6, 7, 8], list(range(9))],
                               True, True])


@skip_without_node
class ItsPorch(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.scene = made.scene(made.yard(made.front_garage(), made.STREET))

    def test_one_stands_on_its_floor_and_on_each_step(self):
        for falls in ([0, 0], [0.05, 0.03]):
            got = _node("""FALLS = B; const floors = porchFloors(A);
              const up = (x, y) => Math.max(0, ...floors.filter((f) => _inRing(x, y, f.ring)).map((f) => f.floor(x, y)));
              const out = []; for (let y = -8.5; y < -4.05; y += 0.05) out.push([y, groundHeightAt(1.55, y) + up(1.55, y)]);
              console.log(JSON.stringify(out));""", self.scene, falls)
            at = [h for y, h in got if y > -5.9]
            self.assertAlmostEqual(max(at) - min(at), 0, places=6,
                                   msg="its floor is not level")
            most = max(b - a for (_y, a), (_z, b) in zip(got, got[1:]))
            self.assertLess(most, 0.24, "a step too high to go up")
            self.assertGreater(at[0] - got[0][1], 0.1)

    def test_its_posts_stand_beside_the_way_in(self):
        posts = _node("console.log(JSON.stringify(porchPosts(A)));",
                      self.scene)
        self.assertGreaterEqual(len(posts), 2)
        for post in posts:
            self.assertGreater(abs(post["x"] - 1.55), 1.0)
            self.assertAlmostEqual(-post["z"], -5.88, places=2)

    def test_the_view_of_him_stays_under_its_roof(self):
        """Until it is out past the eaves: from there nothing is between."""
        got = _node("""lastSceneObj = A;
          const of = (x, y, up) => { const n = Math.hypot(x, y, up), way = { x: x / n, y: up / n, z: -y / n };
            const d = porchClear({ x: 1.6, y: 1.6, z: 5 }, way, 6); return [d, 1.6 + d * way.y, -5 + d * y / n]; };
          console.log(JSON.stringify([of(0, 1, 0.5), of(0, -1, 2), of(0, -1, 0.15), of(0, 1, 0), of(0, 1, -0.3)]));""",
                    self.scene)
        inside, over, out, level, down = got
        ceiling = 3.5 - 0.8 - 0.2
        self.assertLess(inside[1], ceiling, "it looks down on the roof")
        self.assertLess(over[1], ceiling)
        for row in (out, level, down):
            self.assertEqual(row[0], 6, "cut short with nothing in between")


_HOUSE = _BUILT + """
const out = {};
_bridge = { sceneShown: () => {}, sceneForeseen: () => {}, inspected: () => {}, walkAsked: () => {} };
permaAdaptHold(); renderer.setAnimationLoop(null);
// 1. All that the house is drawn as is whole: near (your own, dressed), and plain.
const whole = () => {
  const bad = [], has = {}, v = new THREE.Vector3(); designGroup.updateMatrixWorld(true);
  designGroup.traverse((m) => {
    if (!m.isMesh || m.isInstancedMesh || !/build|roof|found|eaves|window|wood|thing:/.test(m.name)) return;
    const g = m.geometry, p = g.attributes.position, n = g.index ? g.index.count : p.count; has[m.name] = (has[m.name] || 0) + n / 3;
    if (n % 3 || !n) bad.push([m.name, 'count', n]);
    for (const [name, a] of Object.entries(g.attributes)) if (a.count !== p.count) bad.push([m.name, name, a.count, p.count]);
    for (let i = 0; i < n; i++) { v.fromBufferAttribute(p, g.index ? g.index.getX(i) : i).applyMatrix4(m.matrixWorld); if (!(Math.abs(v.x) < 30 && Math.abs(v.z) < 30 && v.y > -2 && v.y < 9)) { bad.push([m.name, i, v.toArray()]); break; } }
  });
  return { bad, has };
};
const stand = async (name, detail) => { permaSetQuality(detail); const sc = await get(name); permaSetScene(sc); if (typeof thingsNow === 'function') thingsNow(); return sc; };
await stand('porch', 2); await until(() => THINGS.told && THINGS.made.get('door'), 'the door');
for (const name of ['porch', 'placed', 'january']) { await stand(name, 2); out[name] = whole(); }
await stand('porch', 0); out.plain = whole();

// 2. Somebody walks up its steps to the door, and is looked at from all round.
let T = 1000;
const go = (secs, each) => { for (let i = 0; i < Math.round(secs * 50); i++) { T += 20; walkStep(T); if (each) each(); } };
const high = (x, y) => groundHeightAt(x, y, lastTerrain);
const him = () => [walkAvatar.position.x, -walkAvatar.position.z, walkAvatar.position.y - high(walkAvatar.position.x, -walkAvatar.position.z)];
const eye = () => [camera.position.x, -camera.position.z, camera.position.y];
const key = (code, down) => dispatchEvent(new KeyboardEvent(down === false ? 'keyup' : 'keydown', { code: code, key: code.slice(-1).toLowerCase(), bubbles: true }));
const walk = (x, y, heading, secs) => {
  benchLeave(); walkAvatar.position.set(x, high(x, y), -y); walkFacing = walkYaw = heading; walkPitch = 0.25; _walkDist = 4; go(1);
  let was = him()[2], most = 0; key('KeyW'); go(secs, () => { const h = him()[2]; most = Math.max(most, Math.abs(h - was)); was = h; }); key('KeyW', false); go(1.5);
  return { at: him(), most };
};
const round = () => { const seen = []; for (let i = 0; i < 16; i++) { walkYaw += Math.PI / 8; go(0.8); seen.push(eye()); } return seen; };
permaSetWalkMode(true); await until(() => walkAvatar.userData.man, 'the walker');
out.up = walk(1.55, -9.5, 0, 5); out.seen = round();
out.garage = walk(-2.95, -13, 0, 5);
out.post = walk(3.1, -9.5, 0, 4);
await stand('placed', 0); out.step = walk(0.5, -10, 0, 5);
return out;
"""


@slow("a made-up house drawn near and plain, and somebody walked up to its "
      "door, in the viewer: about 30 s")
class InTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from datetime import datetime
        ry, routes = live_yard(())
        porch = made.yard(made.front_garage(), made.front_garage(18),
                          made.STREET)
        placed = made.yard(made.bungalow(), made.door(0.5, -6, 180),
                           made.STREET)
        for name, project, month in (("porch", porch, 7),
                                     ("placed", placed, 7),
                                     ("january", porch, 1)):
            routes[f"/__yard/{name}.json"] = json.dumps(made.scene(
                project, when=datetime(2027, month, 15, 12))).encode()
        routes["/__yard/house.js"] = _HOUSE.encode()
        routes["/__house.html"] = (_PAGE % ("?memory=15.7", "house")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__house.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")),
                         (None, []))

    def test_every_sheet_of_it_is_whole(self):
        for name in ("porch", "placed", "january", "plain"):
            with self.subTest(name):
                self.assertEqual(self.got[name]["bad"], [])
                self.assertGreater(sum(self.got[name]["has"].values()), 300)

    def test_up_its_steps_to_the_door(self):
        x, y, up = self.got["up"]["at"]
        self.assertAlmostEqual(x, 1.55, delta=0.15)
        self.assertTrue(-5.2 < y < -4.2, "he stands %.2f m out" % (-4 - y))
        self.assertAlmostEqual(up, 0.26, delta=0.03, msg="not on its floor")
        self.assertLess(self.got["up"]["most"], 0.21)

    def test_seen_from_under_its_roof_or_from_past_it(self):
        ceiling = 3.5 - 0.8
        for x, y, up in self.got["seen"]:
            if -6 < y < -4 and 0.2 < x < 6:
                self.assertLess(up, ceiling, "the view is over the porch")

    def test_not_through_the_garage_door_nor_a_post(self):
        self.assertLess(self.got["garage"]["at"][1], -10.2)
        self.assertLess(self.got["garage"]["at"][2], 0.1)
        x, y, _up = self.got["post"]["at"]
        self.assertTrue(y < -5.95 or abs(x - 3.1) > 0.2, (x, y))

    def test_up_the_step_of_a_door_somebody_placed(self):
        x, y, up = self.got["step"]["at"]
        self.assertTrue(-7.0 < y < -6.2, y)
        self.assertAlmostEqual(up, 0.17, delta=0.03, msg="he stands in it")


if __name__ == "__main__":
    unittest.main()
