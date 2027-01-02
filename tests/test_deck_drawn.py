"""
tests/test_deck_drawn.py: a deck that stands at a height, in the real viewer
(V5.42, F344; ``html/scene3d/02ya-deck.js``).

The sums are ``tests/test_decks.py``'s. Here the deck is put together as it is
in the app, and somebody walks up to it: up its stairs and to the door, against
its railing from both sides, and off an edge without one.
"""

import json
import pathlib
import sys
import unittest
from datetime import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from tests import _houses as made  # noqa: E402
from tests._support import slow  # noqa: E402
from tests.test_quick_scene import _BUILT, _PAGE, live_yard  # noqa: E402

#: The deck of every yard here: 6 m along the back of a house and 4 m deep.
#: Its stairs come down at (1.4, 10), to the north.
DECK = made.box(-4, 6, 2, 10)


def deck(high_cm, points=DECK):
    return made.area("deck", points, deck_cm=high_cm)


def thing(kind, x, y, **props):
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": list(made.ll(x, y))},
            "properties": dict({"element_type": "structure",
                                "struct_id": kind, "label": kind}, **props)}


def falling(metres):
    """Ground that falls that far from the house to the end of the lot, and
    half as far from east to west."""
    (west, south), (east, north) = made.ll(-30, -30), made.ll(30, 30)
    at = lambda x, y: (20 - metres * max(0, min(1, (y - 2) / 14))    # noqa: E731
                       + metres * x / 36)
    return {"grid": [[at(-30 + c, 30 - r) for c in range(61)]
                     for r in range(61)],
            "bbox": {"south": south, "west": west, "north": north,
                     "east": east}}


_DECK = _BUILT + """
const out = {};
_bridge = { sceneShown: () => {}, sceneForeseen: () => {}, inspected: () => {}, walkAsked: () => {} };
permaAdaptHold(); renderer.setAnimationLoop(null);
const whole = () => {
  const bad = [], has = {}, v = new THREE.Vector3(), t = lastTerrain; designGroup.updateMatrixWorld(true);
  designGroup.traverse((m) => {
    if (!m.isMesh || m.isInstancedMesh || !/deck|surface:|build|window|wood|snow/.test(m.name)) return;
    const g = m.geometry, p = g.attributes.position, n = g.index ? g.index.count : p.count; has[m.name] = (has[m.name] || 0) + n / 3;
    if (n % 3 || !n) bad.push([m.name, 'count', n]);
    for (const [name, a] of Object.entries(g.attributes)) { const q = a.array || a.data.array; if (a.count !== p.count) bad.push([m.name, name, a.count, p.count]); for (let i = 0; i < q.length; i++) if (!Number.isFinite(q[i])) { bad.push([m.name, name, i, 'is no number']); break; } }
    for (let i = 0; i < n; i++) { v.fromBufferAttribute(p, g.index ? g.index.getX(i) : i).applyMatrix4(m.matrixWorld); if (/deck/.test(m.name) && !(Math.abs(v.x) < 8 && v.z > -16 && v.z < -5 && v.y - groundHeightAt(v.x, -v.z, t) > -0.3 && v.y - groundHeightAt(v.x, -v.z, t) < 4)) { bad.push([m.name, i, v.toArray()]); break; } }
  });
  return { bad, has };
};
const stand = async (name, detail) => { permaSetQuality(detail); const sc = await get(name); permaSetScene(sc); if (typeof thingsNow === 'function') thingsNow(); return sc; };
await stand('back', 2); await until(() => THINGS.told && THINGS.made.get('bench'), 'the bench');
for (const name of ['back', 'slope', 'low', 'january']) { await stand(name, 2); out[name] = whole(); }
await stand('slope', 0); out.plain = whole();

let T = 1000;
const go = (secs, each) => { for (let i = 0; i < Math.round(secs * 50); i++) { T += 20; walkStep(T); if (each) each(); } };
const high = (x, y) => groundHeightAt(x, y, lastTerrain), him = () => [walkAvatar.position.x, -walkAvatar.position.z, walkAvatar.position.y - high(walkAvatar.position.x, -walkAvatar.position.z)];
const key = (code, down) => dispatchEvent(new KeyboardEvent(down === false ? 'keyup' : 'keydown', { code: code, key: code.slice(-1).toLowerCase(), bubbles: true }));
// From (x, y), on whatever one stands on there, straight on for so long: where he is then, how far he rose or fell in one fiftieth of a second, and whether the view was ever under the boards.
const walk = (x, y, heading, secs) => {
  benchLeave(); walkAvatar.position.set(x, groundAt(x, -y), -y); walkFacing = walkYaw = heading; walkPitch = 0.25; _walkDist = 4; go(1);
  let was = walkAvatar.position.y, most = 0, under = 0; key('KeyW');
  go(secs, () => { const h = walkAvatar.position.y; most = Math.max(most, Math.abs(h - was)); was = h; if (camera.position.y < groundAt(camera.position.x, camera.position.z)) under++; }); key('KeyW', false); go(1);
  return { at: him(), most, under };
};
const S = Math.PI, N = 0;
permaSetWalkMode(true); await until(() => walkAvatar.userData.man, 'the walker');
await stand('back', 0);
out.floor = deckFloorAt([-1, 6, 0, 1], lastTerrain);
out.up = walk(1.4, 14, S, 6);                     // up its stairs, over it and to the wall
out.down = walk(1.4, 8, N, 4);                    // and down them
out.outside = walk(-2, 13, S, 4);                 // at its railing, from the lawn
out.inside = walk(-2, 8, N, 3);                   // and from the floor
out.beside = walk(3.2, 10.7, -Math.PI / 2, 3);    // at its stairs, from the side: a handrail
await stand('slope', 0);
out.slope_floor = deckFloorAt([-1, 6, 0, 1], lastTerrain) - high(-1, 6.3); out.slope_up = walk(1.4, 15, S, 7);
await stand('low', 0);
out.low_up = walk(1.4, 14, S, 6); out.low_outside = walk(-2, 13, S, 4); out.low_inside = walk(-2, 8, N, 3);
await stand('two', 0);
out.two = walk(-2, 13, S, 4);
permaSetWalkMode(false);
// What stands on it stands on its floor; an animal's way goes round it, and over it from above.
await stand('back', 2);
out.bench = (() => { const b = new THREE.Box3(); let y = Infinity; designGroup.updateMatrixWorld(true); designGroup.traverse((m) => { if (m.isMesh && /thing:/.test(m.name)) { const p = m.geometry.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); if (v.x > -3.9 && v.x < -2.1 && v.z < -7.4 && v.z > -8.6) y = Math.min(y, v.y); } } }); return y; })();
const way = (up) => wayPast({ x: -2, y: up, z: -12 }, { x: 6, y: up, z: -7 }, waysNow(), 2.2, (x, z) => terrainHeightAt(x, -z, lastTerrain)).map((p) => [p.x, -p.z, p.y]);
out.low_way = way(0.5); out.high_way = way(1.6);
const at = new THREE.Vector3(-1, 0.96, -9.8); resolveCritterCollision(at, 0.05, null); out.pushed = [at.x, -at.z];
return out;
"""


@slow("a deck put together at every height it may have and walked upon, in "
      "the viewer: about 10 s")
class InTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard(())
        house = made.bungalow(height_m=6.2)
        bench = thing("bench", -3, 8, size_m=1.5, width_m=0.6, height_m=0.8)
        for name, high_cm, month, more in (
                ("back", 95, 7, {}), ("low", 55, 7, {}), ("two", 35, 7, {}),
                ("january", 95, 1, {}),
                ("slope", 75, 7, {"elevation": falling(1.4)})):
            project = made.yard(house, deck(high_cm), bench, made.STREET)
            routes[f"/__yard/{name}.json"] = json.dumps(made.scene(
                project, when=datetime(2027, month, 15, 12), **more)).encode()
        routes["/__yard/deck.js"] = _DECK.encode()
        routes["/__deck.html"] = (_PAGE % ("?memory=15.7", "deck")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__deck.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")),
                         (None, []))

    def test_every_board_of_it_is_whole_and_in_its_place(self):
        for name in ("back", "slope", "low", "january", "plain"):
            with self.subTest(name):
                self.assertEqual(self.got[name]["bad"], [])
                self.assertGreater(self.got[name]["has"]["deck_edge"], 200)

    def test_up_its_stairs_and_over_it_to_the_wall(self):
        x, y, up = self.got["up"]["at"]
        self.assertAlmostEqual(x, 1.4, delta=0.1)
        self.assertAlmostEqual(y, 6.35, delta=0.1)
        self.assertAlmostEqual(up, self.got["floor"], places=3)
        self.assertAlmostEqual(self.got["floor"], 0.95, delta=0.06)
        # A step in a few frames of the picture, and not in one.
        self.assertLess(self.got["up"]["most"], 0.085)
        self.assertEqual(self.got["up"]["under"], 0)

    def test_and_down_them_again(self):
        x, y, up = self.got["down"]["at"]
        self.assertGreater(y, 13)
        self.assertAlmostEqual(up, 0, places=3)

    def test_its_railing_stops_him_from_either_side(self):
        _x, y, up = self.got["outside"]["at"]
        self.assertTrue(10.2 < y < 10.5, y)
        self.assertAlmostEqual(up, 0, places=3)
        _x, y, up = self.got["inside"]["at"]
        self.assertTrue(9.3 < y < 9.7, y)
        self.assertAlmostEqual(up, self.got["floor"], places=3)
        x, _y, _up = self.got["beside"]["at"]
        self.assertGreater(x, 2.2, "through a handrail")

    def test_on_a_slope_it_is_level_and_gone_up_to_as_well(self):
        x, y, up = self.got["slope_up"]["at"]
        self.assertAlmostEqual(y, 6.35, delta=0.1)
        self.assertGreater(up, 0.3)
        self.assertLess(self.got["slope_up"]["most"], 0.085)

    def test_half_a_metre_is_gone_up_by_the_stairs(self):
        """It has no railing. Until he was held at its edge he came up it, and
        off it, in one step."""
        self.assertAlmostEqual(self.got["low_up"]["at"][1], 6.35, delta=0.1)
        self.assertGreater(self.got["low_up"]["at"][2], 0.5)
        _x, y, up = self.got["low_outside"]["at"]
        self.assertTrue(y > 10.3 and up < 0.01, (y, up))
        _x, y, up = self.got["low_inside"]["at"]
        self.assertTrue(y < 9.8 and up > 0.5, (y, up))

    def test_two_steps_he_goes_up_anywhere(self):
        _x, y, up = self.got["two"]["at"]
        self.assertLess(y, 6.5)
        self.assertAlmostEqual(up, 0.35, delta=0.06)

    def test_a_bench_stands_on_its_floor(self):
        self.assertAlmostEqual(self.got["bench"], self.got["floor"],
                               delta=0.03)

    def test_an_animal_goes_round_it_or_over_it(self):
        low, high = self.got["low_way"], self.got["high_way"]
        self.assertTrue(low, "through its boards")
        self.assertTrue(all(x > 2 or y > 10 for x, y, _up in low), low)
        self.assertEqual(high, [], "nothing is in the way above its floor")
        x, y = self.got["pushed"]
        self.assertTrue(y > 10, "somebody small walks up through its edge")


if __name__ == "__main__":
    unittest.main()
