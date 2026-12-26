"""
tests/test_bench.py — a bench that is sat on, and the view from it (V4.98,
F406; html/scene3d/20d-bench.js, 20b-gardener.js).

The owner, 26 December 2026: "being able to sit on a bench and see that point of
view would be cool". What could go wrong, and is held here:

* a click that is somebody else's: a flower's in front of the bench, a trowel's;
* a man who sits beside the bench, or through it, or looks at its back;
* a way there through the fire pit or a wall, or none, and he stands for ever;
* a view that is not his: with his own hat in it, or from where he stood;
* a bench he cannot get up from, or one that is gone and he sits on in the air.

The geometry runs under Node; the rest is the viewer itself, walked by hand.
How it looks is read off pictures (docs/plans/V4.98-a-person-and-a-bench.md).
"""

from __future__ import annotations

import json
import math
import pathlib
import unittest

from tests._support import run_node, skip_without_node, slow
from tests.test_quick_scene import _BUILT, _PAGE, _js, live_yard

_THREE = (pathlib.Path(__file__).resolve().parent.parent / "html" / "vendor" / "three" / "three.core.js").as_uri()


def _bench(x, y, bearing, **more):
    return dict({"struct_id": "bench", "x": x, "y": y, "size_m": 1.8, "width_m": 0.6, "bearing_deg": bearing}, **more)


def _node(structures, tail, buildings=()):
    """The bench chunk itself under Node, with a camera and no viewer."""
    before = """
      var lastSceneObj = %s, lastTerrain = null, beeMode = false, cinematic = null, window = {}, walkObstacles = [], walkMode = true;
      var _WALKER_R = 0.35, _ptr = new THREE.Vector2(), _ray = new THREE.Raycaster(), camera = new THREE.PerspectiveCamera(50, 1.5, 0.05, 900);
      var renderer = { domElement: { getBoundingClientRect: () => ({ left: 0, top: 0, width: 600, height: 400 }) } };
      var walkAvatar = { position: new THREE.Vector3(), rotation: {}, userData: {} }, walkFacing = 0;
      function terrainHeightAt() { return 0; } function addEventListener() {} function flySolids() { return %s; } function roofAt() { return 1e9; }
    """ % (json.dumps({"structures": structures}), json.dumps(list(buildings)))
    furniture = _js("02e-furniture.js")
    furniture = furniture[furniture.index("const FURNITURE = {"):furniture.index("// One solid, its shadows on")]
    modes = _js("08-modes.js")
    ring = modes[modes.index("function ringNearest("):]
    ring = ring[:ring.index("\n}\n") + 3]
    code = "\n".join([before, furniture, ring, _js("20d-bench.js"), """
      const look = (from, to) => { camera.position.set(...from); camera.lookAt(...to); camera.updateMatrixWorld(); camera.updateProjectionMatrix(); };
    """, tail])
    return run_node("(async () => { globalThis.THREE = await import(%s); (0, eval)(%s); })();" % (json.dumps(_THREE), json.dumps(code)))


@skip_without_node
class WhereABenchIs(unittest.TestCase):

    def test_he_looks_the_way_the_bench_does(self):
        """furnitureFor (02e-furniture.js) turns a bench by its bearing, its
        front on its own +z; a heading is a bearing whose way is (sin, −cos)."""
        for bearing in (0, 47, 137, 202.2, 292.2, None):
            got = _node([_bench(3, 4, bearing)], """
              const b = benches()[0], o = new THREE.Object3D(); o.rotation.y = %s; o.updateMatrixWorld();
              const front = new THREE.Vector3(0, 0, 1).applyQuaternion(o.quaternion), side = new THREE.Vector3(1, 0, 0).applyQuaternion(o.quaternion), h = _bnHeading(b);
              console.log(JSON.stringify([[b.x, b.z], b.front, [front.x, front.z], b.side, [side.x, side.z], [Math.sin(h), -Math.cos(h)]]));
            """ % ("0" if bearing is None else "(90 - %r) * Math.PI / 180" % bearing))
            with self.subTest(bearing=bearing):
                self.assertEqual(got[0], [3, -4])
                for mine, drawn in ((got[1], got[2]), (got[3], got[4]), (got[5], got[2])):
                    for a, b in zip(mine, drawn):
                        self.assertAlmostEqual(a, b, places=9)

    def test_he_sits_between_its_arms(self):
        got = _node([_bench(0, 0, 90)], "console.log(JSON.stringify([5, -5, 0.3].map((v) => _bnAlong(benches()[0], v))));")
        self.assertAlmostEqual(got[0], 0.9 - 0.38)
        self.assertAlmostEqual(got[1], -(0.9 - 0.38))
        self.assertAlmostEqual(got[2], 0.3)

    def test_it_is_in_his_way_along_its_whole_length(self):
        wall, = _node([_bench(0, 0, 90)], "console.log(JSON.stringify(benchWalls()));")
        self.assertAlmostEqual(math.dist(wall["seg"][:2], wall["seg"][2:]), 1.8)


@skip_without_node
class WhoseClickItIs(unittest.TestCase):

    FROM = "look([0, 1.6, 6], [0, 0.45, 0]);"

    def _under(self, hit="null", before="", at=(300, 200), buildings=()):
        """The bench faces the eye, six metres off, in the middle of the picture."""
        return _node([_bench(0, 0, 90)], "%s %s const at = benchUnder(%d, %d, %s); console.log(JSON.stringify(at && { d: at.d, along: at.along }));"
                     % (self.FROM, before, *at, hit), buildings)

    def test_the_bench_under_the_pointer(self):
        got = self._under()
        self.assertAlmostEqual(got["d"], 5.8, delta=0.35)
        self.assertAlmostEqual(got["along"], 0, places=6)

    def test_where_on_it_he_clicked(self):
        self.assertGreater(self._under(at=(340, 200))["along"], 0.3)
        self.assertLess(self._under(at=(260, 200))["along"], -0.3)

    def test_beside_it_or_over_it_there_is_none(self):
        self.assertIsNone(self._under(at=(520, 200)))
        self.assertIsNone(self._under(at=(300, 60)))

    def test_a_flower_in_front_of_it_goes_first(self):
        self.assertIsNone(self._under(hit="{ type: 'plant', exact: true, d: 3 }"))
        self.assertIsNotNone(self._under(hit="{ type: 'plant', exact: true, d: 9 }"), "that one is behind the bench")
        self.assertIsNotNone(self._under(hit="{ type: 'plant', exact: false, d: 3 }"), "and that one only near the pointer")

    def test_an_animal_goes_first_wherever_it_is(self):
        self.assertIsNone(self._under(hit="{ type: 'fauna', exact: true, d: 9 }"))

    def test_a_tool_in_the_hand_or_a_flight_goes_first(self):
        for before in ("window.__permaEditMode = true;", "beeMode = true;", "cinematic = {};"):
            with self.subTest(before):
                self.assertIsNone(self._under(before=before))

    def test_not_through_a_house(self):
        house = {"top": 6, "ring": [[-3, -4], [3, -4], [3, -2], [-3, -2]]}
        self.assertIsNone(self._under(buildings=[house]))


class WhereItIsAsked(unittest.TestCase):

    def test_walk_asks_it_first(self):
        modes = _js("08-modes.js")
        step = modes[modes.index("function walkStep(t)"):]
        self.assertLess(step.index("if (typeof benchStep === 'function' && benchStep(t, dt)) return;"), step.index("const fwd ="))
        for call in ("typeof benchWay === 'function'", "typeof benchLeave === 'function'", "typeof benchEnter === 'function'",
                     "typeof benchDrag === 'function'", "typeof benchWheel === 'function'", "typeof benchHint === 'function'"):
            self.assertIn(call, modes)

    def test_a_bench_clicked_in_look_opens_the_walk_door(self):
        """The door is the window's to open (its rows go with it), so the page asks."""
        root = pathlib.Path(__file__).resolve().parent.parent / "src"
        self.assertIn("_bridge.walkAsked()", _js("20d-bench.js"))
        self.assertIn("def walkAsked(self):", (root / "map3d_widget.py").read_text(encoding="utf-8"))
        self.assertIn('walk_asked.connect(lambda: doors_flow.enter(self, "walk"))', (root / "scene3d_window.py").read_text(encoding="utf-8"))


_SITS = _BUILT + """
const out = {}, said = { inspected: 0, walk: 0 };
_bridge = { sceneShown: () => {}, sceneForeseen: () => {}, inspected: () => { said.inspected++; }, walkAsked: () => { said.walk++; } };
permaAdaptHold(); renderer.setAnimationLoop(null); permaSetQuality(0);
const things = (list) => list.map(([id, x, y, turn, size]) => ({ struct_id: id, name: id, x: x, y: y, size_m: size || 1.8, height_m: 1, width_m: 0.6, bearing_deg: turn }));
const july = await get('july'), august = await get('august'), yard = [['bench', 0, 0, 90], ['fire_pit', 0, -3.2, 0, 2.0], ['bench', 0, -6.4, 270], ['bench', 30, 6, 0]];
const HOUSE = { kind: 'building', height_m: 5, ring: [[24, 2], [36, 2], [36, 4], [24, 4]] };
for (const sc of [july, august]) { sc.plants = []; sc.lines = []; sc.buildings = [HOUSE]; sc.structures = things(yard); sc.terrain = null; }
permaSetScene(july);
let T = 1000;
const go = (secs, each) => { for (let i = 0; i < Math.round(secs * 50); i++) { T += 20; walkStep(T); if (each && each() === false) return i / 50; } return secs; };
const stage = () => _bn.phase, him = () => [walkAvatar.position.x, -walkAvatar.position.z], look = () => camera.getWorldDirection(new THREE.Vector3()).toArray();
const put = (x, y, heading) => { benchLeave(); walkAvatar.position.set(x, 0, -y); walkFacing = walkYaw = heading; walkPitch = 0.3; _walkDist = 5; go(0.4); };
// A real click: on the middle of the bench as the camera has it now.
const click = (b, button) => { camera.updateMatrixWorld(); const r = renderer.domElement.getBoundingClientRect(), v = new THREE.Vector3(b.x, 0.45, b.z).project(camera), x = r.left + (v.x + 1) / 2 * r.width, y = r.top + (1 - v.y) / 2 * r.height;
  for (const type of ['pointerdown', 'pointerup']) renderer.domElement.dispatchEvent(new PointerEvent(type, { clientX: x, clientY: y, button: button || 0, bubbles: true, isPrimary: true, pointerId: 1 })); return [v.x, v.y]; };
const key = (code, down) => dispatchEvent(new KeyboardEvent(down === false ? 'keyup' : 'keydown', { code: code, key: code.slice(-1).toLowerCase(), bubbles: true }));
const wheel = (by) => renderer.domElement.dispatchEvent(new WheelEvent('wheel', { deltaY: by, bubbles: true, cancelable: true }));
const hint = () => document.getElementById('bee-hint').textContent;
const eyes = () => manEyes(walkAvatar.userData.man, new THREE.Vector3()).toArray();
const bone = (n) => new THREE.Vector3().setFromMatrixPosition(walkAvatar.userData.man.bones[n].matrixWorld);

permaSetWalkMode(true); await until(() => walkAvatar.userData.man, 'the walker'); out.hint = hint();
const [first, , far] = benches();

// 1. From across the fire pit, by a click. It faces south, (0, -1) on the map.
put(0.02, -5.6, 0); let least = 9; out.clicked = click(first);
out.went = { phase: stage(), at: him() };
const watch = () => { const p = him(); least = Math.min(least, Math.hypot(p[0], p[1] + 3.2)); return stage() !== 'sit'; };
out.sat = { after: go(20, watch), least: least }; go(3);
walkAvatar.updateMatrixWorld(true); const hips = bone('Hips'), feet = [bone('L_Foot'), bone('R_Foot')];
Object.assign(out.sat, { phase: stage(), at: him(), look: look(), off: camera.position.distanceTo(new THREE.Vector3(...eyes())), high: camera.position.y, near: camera.near, head: walkAvatar.userData.man.head.layers.mask === 1 << CASTS_ONLY, body: walkAvatar.userData.man.body.layers.mask,
  hips: [hips.x, hips.y, -hips.z], feet: feet.map((f) => [f.y, -f.z]), hint: hint(), said: Object.assign({}, said) });

// 2. He looks about, as far as a neck and a back go; the wheel goes out of him and in again.
const drag = (dx, dy) => { const at = { button: 2, bubbles: true, pointerId: 1 }; renderer.domElement.dispatchEvent(new PointerEvent('pointerdown', Object.assign({ clientX: 100, clientY: 100 }, at)));
  renderer.domElement.dispatchEvent(new PointerEvent('pointermove', Object.assign({ clientX: 100 + dx, clientY: 100 + dy }, at))); dispatchEvent(new PointerEvent('pointerup', Object.assign({ clientX: 100 + dx, clientY: 100 + dy }, at))); go(0.1); return look(); };
out.turned = drag(200, 0); drag(-200, 0); out.far = drag(5000, 0); drag(-5000, 0); drag(5000, 0); out.down = drag(0, 5000);
wheel(100); go(2); out.outside = { dist: camera.position.distanceTo(new THREE.Vector3(...eyes())), head: walkAvatar.userData.man.head.layers.mask, near: camera.near, hint: hint() };
for (let i = 0; i < 40 && _bn.out; i++) { wheel(-100); go(0.1); } go(2.5); out.inside = [camera.position.distanceTo(new THREE.Vector3(...eyes())), walkAvatar.userData.man.head.layers.mask];

// 3. A month goes by while he sits; the net is put away; then the bench is taken away.
permaSetEditMode('net'); out.net = [walkAvatar.userData.net.visible]; permaSetScene(august); go(0.3); out.august = [stage(), camera.position.distanceTo(new THREE.Vector3(...eyes())), benches().length];
const without = Object.assign({}, august, { structures: things(yard.slice(1)) }); permaSetScene(without); go(0.5); out.gone = [stage(), walkAvatar.userData.man.head.layers.mask, camera.near, him(), hint()];
out.net.push(walkAvatar.userData.net.visible); permaSetEditMode(''); permaSetScene(july);

// 4. Up again: by E, by walking off, and before he has sat down.
const sit = () => { put(0.3, -1, 0.4); key('KeyE'); key('KeyE', false); go(20, () => stage() !== 'sit'); return stage(); };
out.up = {}; out.up.sits = sit(); key('KeyE'); key('KeyE', false); out.up.goes = stage(); go(3); out.up.e = [stage(), him(), camera.near];
out.up.again = sit(); key('KeyW'); const before = him(); go(4); key('KeyW', false); out.up.walked = [stage(), Math.hypot(him()[0] - before[0], him()[1] - before[1])];
put(0.3, -2, 0); key('KeyE'); go(0.3); key('KeyE', false); out.up.none = stage();                    // (too far from it for E)
put(0.3, -1, 0.4); key('KeyE'); key('KeyE', false); go(20, () => stage() !== 'down'); go(1.2); key('KeyW'); go(0.1); out.up.half = stage(); go(3); key('KeyW', false); out.up.stands = stage();

// 5. From behind it; and one with a house between, that he cannot walk to.
put(0.2, 1.6, Math.PI); let through = 9; benchGo(first, 0); go(12, () => { const p = him(); if (Math.abs(p[0]) < 0.9) through = Math.min(through, Math.abs(p[1])); return stage() !== 'sit'; }); out.behind = [stage(), him(), through];
put(30, 0.5, 0); benchGo(far, 0); out.walled = [stage(), go(6, () => stage() !== 'sit'), him()];

// 6. Out by the door from where he sits, and in by another bench's click in Look.
permaSetWalkMode(false); renderer.render(scene, camera); out.left = [stage(), walkAvatar.visible, camera.near, walkAvatar.userData.man.head.layers.mask];
moveCamera(() => {}, false); camera.position.set(0, 3, 8); controls.target.set(0, 0.4, 0); camera.lookAt(0, 0.4, 0); camera.updateMatrixWorld();
said.walk = 0; const inspected = said.inspected; out.in_look = [click(first), said.walk, said.inspected - inspected, stage()]; permaSetWalkMode(true); out.entered = [stage(), him()]; go(5); out.entered.push(camera.position.distanceTo(new THREE.Vector3(...eyes())));
permaSetWalkMode(false); said.walk = 0; permaSetWalkMode(true); out.plainly = stage(); permaSetWalkMode(false);

// 7. His file cannot be read: a yard is walked all the same, and a bench sat on.
const warn = console.warn; const warned = []; console.warn = (s) => warned.push(String(s)); MAN.file = './assets/people/nobody.glb'; _manNext = null; scene.remove(walkAvatar); walkAvatar = null;
permaSetWalkMode(true); await until(() => warned.length, 'the failure'); put(3, -1, 0); const from = him(); key('KeyW'); go(1); key('KeyW', false); out.nobody = { walked: Math.hypot(him()[0] - from[0], him()[1] - from[1]), said: warned[0] };
benchTake(benches()[0], 0); go(5); out.nobody.sits = [stage(), camera.position.y, look()]; console.warn = warn;
return out;
"""


@slow("a man walked to a bench and sat down on it in the viewer, about 25 s")
class HeSitsDown(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15), ("august", 8, 15)))
        routes["/__yard/sits.js"] = _SITS.encode()
        routes["/__sits.html"] = (_PAGE % ("?memory=15.7", "sits")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__sits.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def _near(self, a, b, delta):
        self.assertLess(math.dist(a, b), delta, f"{a} is not {b}")

    def test_a_click_takes_him_round_the_fire_and_sits_him_down(self):
        self.assertEqual(self.got["went"]["phase"], "go")
        sat = self.got["sat"]
        self.assertEqual(sat["phase"], "sit")
        self.assertLess(sat["after"], 12)
        self.assertGreater(sat["least"], 0.56 + 0.33, "he waded through the fire")
        self.assertEqual(sat["said"], {"inspected": 0, "walk": 0}, "the click was a card's as well")

    def test_he_sits_on_it_and_not_in_it(self):
        sat = self.got["sat"]
        x, high, y = sat["hips"]
        self.assertAlmostEqual(x, 0, delta=0.1)
        self.assertTrue(-0.12 < -y < 0.2, f"his hips are {-y:.2f} m in front of the bench's middle")       # (the seat goes from -0.15 to 0.27)
        self.assertTrue(0.5 < high < 0.66, high)
        for foot, before in sat["feet"]:
            self.assertLess(foot, 0.2, "a foot in the air")
            self.assertGreater(-before, 0.2, "a foot under the seat")

    def test_the_view_is_from_his_own_eyes(self):
        sat = self.got["sat"]
        self.assertLess(sat["off"], 0.05)
        self.assertTrue(1.1 < sat["high"] < 1.35, sat["high"])
        self.assertTrue(sat["head"], "his own hat is in the picture")
        self.assertEqual(sat["body"], 1, "looking down, he is not there")
        self.assertLess(sat["near"], 0.06)
        x, y, z = sat["look"]
        self.assertGreater(z, 0.99, "he does not look where the bench does")
        self.assertIn("On the bench", sat["hint"])
        self.assertIn("click a bench", self.got["hint"])

    def test_he_looks_about(self):
        self.assertGreater(abs(self.got["turned"][0]), 0.6)
        x, y, z = self.got["far"]
        self.assertLess(math.degrees(math.acos(max(-1, min(1, z / math.hypot(x, z))))), 134, "his head goes all the way round")
        self.assertLess(self.got["down"][1], -0.85, "he cannot look at his own knees")

    def test_the_wheel_goes_out_of_him_and_in_again(self):
        out = self.got["outside"]
        self.assertGreater(out["dist"], 2)
        self.assertEqual(out["head"], 1, "a man without a head")
        self.assertGreater(out["near"], 0.06)
        self.assertIn("out of his eyes", out["hint"])
        off, head = self.got["inside"]
        self.assertLess(off, 0.05)
        self.assertNotEqual(head, 1)

    def test_a_month_goes_by_while_he_sits(self):
        phase, off, benches = self.got["august"]
        self.assertEqual((phase, benches), ("sit", 3))
        self.assertLess(off, 0.05)

    def test_a_bench_that_is_taken_away(self):
        phase, head, near, at, hint = self.got["gone"]
        self.assertEqual((phase, head), ("", 1))
        self.assertGreater(near, 0.06)
        self._near(at, (0, -0.4), 0.3)
        self.assertNotIn("On the bench", hint)

    def test_the_net_waits_until_he_is_up(self):
        self.assertEqual(self.got["net"], [False, True])

    def test_he_gets_up(self):
        up = self.got["up"]
        self.assertEqual((up["sits"], up["goes"], up["again"]), ("sit", "up", "sit"))
        self.assertEqual(up["e"][0], "")
        self._near(up["e"][1], (0.3, -0.4), 0.12)
        self.assertGreater(up["e"][2], 0.06)
        self.assertEqual(up["walked"][0], "")
        self.assertGreater(up["walked"][1], 1.5, "he got up and did not go where he was told to")
        self.assertEqual(up["none"], "", "E sits him on a bench that he is not beside")
        self.assertEqual((up["half"], up["stands"]), ("up", ""))

    def test_from_behind_he_goes_round_its_end(self):
        phase, at, through = self.got["behind"]
        self.assertEqual(phase, "sit")
        self._near(at, (0, -0.4), 0.1)
        self.assertGreater(through, 0.3, "he walked through its back")

    def test_what_he_cannot_walk_to_he_is_sitting_on(self):
        phase, after, at = self.got["walled"]
        self.assertEqual(phase, "go")
        self.assertLess(after, 5, "he stands at a wall")
        self.assertGreater(at[1], 5, "he is on this side of the house yet")

    def test_the_door_is_left_and_entered(self):
        phase, seen, near, head = self.got["left"]
        self.assertEqual((phase, seen, head), ("", False, 1))
        self.assertGreater(near, 0.06)
        _where, asked, inspected, phase = self.got["in_look"]
        self.assertEqual((asked, inspected, phase), (1, 0, ""))
        phase, at, off = self.got["entered"]
        self.assertEqual(phase, "sit")
        self._near(at, (0, -0.4), 0.1)
        self.assertLess(off, 0.05)
        self.assertEqual(self.got["plainly"], "", "whoever opens the door the next time sits as well")

    def test_without_his_file_a_yard_is_walked_all_the_same(self):
        nobody = self.got["nobody"]
        self.assertGreater(nobody["walked"], 1.5)
        self.assertIn("nobody to walk the yard", nobody["said"])
        phase, high, look = nobody["sits"]
        self.assertEqual(phase, "sit")
        self.assertTrue(1.1 < high < 1.35)
        self.assertGreater(look[2], 0.99)


if __name__ == "__main__":
    unittest.main()
