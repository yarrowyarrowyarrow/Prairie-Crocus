"""
tests/test_lamplight.py: a lamp on behind some of a house's windows by night, and the
light that falls out of them on the yard (V5.49, F591; docs/plans/V5.49-the-yard-at-night.md).

* **Which are lit** is a rule of ``_hsLamps`` (``html/scene3d/02q-house.js``): of several in
  one wall never none and never all, the same ones every time, and never a shed's.
* **They come on as the sun goes**, one after another, and by day there is nothing of it: the
  picture is the one it was, dot for dot.
* **What falls out** (``html/scene3d/06f-lamplight.js``) is a sum in every surface that is lit. It
  lies where it lies whoever looks and from wherever, goes out with the distance, is not
  thrown back along the window's own wall, and is not on the ground under a raised deck. It costs no
  drawing and is in no picture but the eye's own.
"""

import json
import pathlib
import sys
import unittest
from datetime import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from tests import _houses as made  # noqa: E402
from tests._support import run_node, skip_without_node, slow, viewer_function  # noqa: E402
from tests.test_quick_scene import _BUILT, _PAGE, live_yard  # noqa: E402


@skip_without_node
class WhichAreLit(unittest.TestCase):

    def test_some_of_a_walls_windows_and_never_all(self):
        """A thousand walls of one to six windows, four to a house."""
        got = run_node(
            viewer_function("_hsOwn", "02q-house.js") + viewer_function("_hsLamps", "02q-house.js") + r"""
const out = { walls: {}, low: 1, high: 0, moved: 0 };
for (let h = 0; h < 250; h++) {
  const X = h * 7.31, Y = h * 3.17, turn = h * 0.37, house = [];
  for (let k = 0; k < 4; k++) { const a = turn + k * Math.PI / 2, n = 1 + (h + k) % 6; for (let i = 0; i < n; i++) house.push([X + 6 * Math.cos(a) - 3 * i * Math.sin(a), Y + 6 * Math.sin(a) + 3 * i * Math.cos(a), Math.cos(a), Math.sin(a), 1.2, 1.2, 2.4, k, n]); }
  const on = _hsLamps(house), again = _hsLamps(house); if (JSON.stringify(on) !== JSON.stringify(again)) out.moved++;
  for (let k = 0; k < 4; k++) { const w = on.filter((v, i) => house[i][7] === k), n = w.length, lit = w.filter((v) => v > 0); (out.walls[n] = out.walls[n] || []).push(lit.length); for (const v of lit) { out.low = Math.min(out.low, v); out.high = Math.max(out.high, v); } }
}
console.log(JSON.stringify(out));""")
        self.assertEqual(got["moved"], 0)
        every = lit = 0
        for n, walls in got["walls"].items():
            n = int(n)
            every, lit = every + n * len(walls), lit + sum(walls)
            with self.subTest(windows=n):
                self.assertGreater(len(walls), 100)
                if n == 1:
                    self.assertTrue(0.4 < sum(walls) / len(walls) < 0.75, "one by itself: as often as any")
                    continue
                self.assertGreaterEqual(min(walls), 1, "a wall of several is never dark")
                self.assertLess(max(walls), n, "and never lit from end to end")
        self.assertTrue(0.45 < lit / every < 0.65, lit / every)
        # The first comes on while the sun is up, the last before it is a degree under (`houseLamps`).
        self.assertTrue(0.1 < got["low"] < 0.6 and got["high"] <= 1, got)


_LAMPS = _BUILT + r"""
const out = {}, W = 360, H = 240, gl = renderer.getContext(), V = (x, y, z) => new THREE.Vector3(x, y, z);
_bridge = { sceneShown: () => {}, sceneForeseen: () => {} };
permaAdaptHold(); renderer.setAnimationLoop(null); renderer.setPixelRatio(1); renderer.setSize(W, H, false); camera.aspect = W / H; windUniforms.uWindAmp.value = 0;
const stand = async (name) => { permaSetScene(await get(name)); await until(() => permaModelsReady(), 'its models'); if (typeof thingsNow === 'function') thingsNow(); };
const look = (from, to, fov = 50) => { camera.fov = fov; camera.near = 0.05; camera.position.set(...from); camera.lookAt(...to); camera.updateProjectionMatrix(); camera.updateMatrixWorld(true); };
const px = () => { const p = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, p); return p; }, frame = () => { renderer.render(scene, camera); return px(); };
const differ = (a, b) => { let n = 0; for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) n++; return n; };
const middle = (p, r = 6) => { let v = 0, n = 0; for (let y = H / 2 - r; y < H / 2 + r; y++) for (let x = W / 2 - r; x < W / 2 + r; x++) { const o = 4 * (y * W + x); v += p[o] + p[o + 1] + p[o + 2]; n += 3; } return v / n / 255; };
permaSetQuality(1); await stand('night'); await until(() => THINGS.told && THINGS.made.get('door'), 'the door'); await stand('night');
// Every pane there is: where its middle is, which way it looks, its lamp and how bright it is, seen from a metre and a half before it.
const panes = (name) => { const got = []; designGroup.traverse((o) => { if (!o.isMesh || o.name !== name) return; const g = o.geometry, a = g.attributes.aPane; const P = g.attributes.position, N = g.attributes.normal, seen = new Map(), idx = g.index;
  const n = idx ? idx.count : P.count; for (let k = 0; k < n; k++) { const i = idx ? idx.getX(k) : k, key = a ? [0, 1, 2, 3].map((q) => a.array[4 * i + q].toFixed(4)).join() : '-'; if (!seen.has(key)) seen.set(key, { at: V(), n: 0, out: V(), lamp: a ? a.array[4 * i + 3] : null }); const s = seen.get(key); s.at.add(V(P.getX(i), P.getY(i), P.getZ(i))); s.out.add(V(N.getX(i), N.getY(i), N.getZ(i))); s.n++; }
  for (const s of seen.values()) { s.at.divideScalar(s.n); s.out.normalize(); got.push(s); } }); return got; };
const bright = (list) => list.map((s) => { const e = s.at.clone().addScaledVector(s.out, 1.5).add(V(0.12, 0.05, 0.12)), t = s.at.clone().add(V(0.12, 0.05, 0.12)); look(e.toArray(), t.toArray(), 12); return [s.lamp, middle(frame(), 60)]; });
// (Two windows of one number would be one here: there are none.)
out.windows = bright(panes('windows')); out.door = panes('thing:glass').map((s) => s.lamp); out.quiet = bright(panes('windows-quiet').slice(0, 1)).map((v) => v[1]); out.lamps = designGroup.userData.lamps.length;
// The shed: how many windows it has, how many of them a house would have lit, and how many lamps there are about it.
{ const size = (b) => { const x = b.ring.map((p) => p[0]), y = b.ring.map((p) => p[1]); return [Math.min(...x) - 0.4, Math.max(...x) + 0.4, Math.min(...y) - 0.4, Math.max(...y) + 0.4]; }, area = (q) => (q[1] - q[0]) * (q[3] - q[2]), shed = lastSceneObj.buildings.filter((b) => b.own && !b.part).sort((a, b) => area(size(a)) - area(size(b)))[0], [x0, x1, y0, y1] = size(shed);
  out.shed = [(shed.windows || []).length, _hsLamps(shed.windows || []).filter((v) => v > 0).length, designGroup.userData.lamps.filter((w) => w.x > x0 && w.x < x1 && -w.z > y0 && -w.z < y1).length, area(size(shed))]; }

// ── what falls out ──
const lamps = designGroup.userData.lamps, all = lamps.slice(), deckDoor = all.find((w) => w.deck && w.at === DOORS.lamp); out.garden = panes('windows').filter((s) => Math.hypot(s.at.x - deckDoor.x, s.at.z - deckDoor.z) < 0.4).map((s) => +s.lamp.toFixed(3)); let one = all.filter((w) => !w.deck).sort((a, b) => b.strong - a.strong)[0];
const sheet = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, side: THREE.DoubleSide })); scene.add(sheet);
const hid = []; scene.traverse((o) => { if (o.isMesh && o !== sheet) { hid.push([o, o.visible]); o.visible = false; } }); const tone = renderer.toneMapping, bg = scene.background, fog = scene.fog; renderer.toneMapping = THREE.NoToneMapping; scene.fog = null; sun.intensity = hemi.intensity = 0; lamps.length = 0; lamps.push(one);
const lin = (v) => v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
// A white sheet `far` metres out from the window and `side` along the wall, `up` from it, facing `n`: its light as `eye` sees it.
const sheetAt = (far, side, up, n, eye) => { sheet.position.set(one.x + one.nx * far - one.nz * side, one.y + up, one.z + one.nz * far + one.nx * side); sheet.quaternion.setFromUnitVectors(V(0, 0, 1), V(...n).normalize()); sheet.updateMatrixWorld(true); look(sheet.position.clone().add(V(...eye)).toArray(), sheet.position.toArray(), 12); const p = frame(), o = 4 * (H / 2 * W + W / 2); return [0, 1, 2].map((k) => lin(p[o + k] / 255)); };
const back = [-one.nx, 0, -one.nz], UP = [0, 1, 0.0001];
out.far = [0.7, 1.5, 3, 5, 8, 9, 11].map((f) => sheetAt(f, 0, 0, back, [0.3 * back[0], 1.5, 0.3 * back[2]].map((v, i) => i === 1 ? v : v + 2 * back[i]))[0]);
out.ground = [0.6, 1.5, 3, 6].map((f) => sheetAt(f, 0, -1.5, UP, [0.4, 2, 0.3])[0]);
out.eyes = [[1.5, 1.2, 0.4], [-0.3, 2.5, 1.9], [0.2, 0.9, -3]].map((e) => sheetAt(1.5, 0.6, -1.3, UP, e));
out.behind = sheetAt(-0.6, 0, 0, [one.nx, 0, one.nz], [one.nx * 2, 0.5, one.nz * 2])[0]; out.wall = sheetAt(0.0, 1.5, 0, [one.nx, 0, one.nz], [one.nx * 2, 0.5, one.nz * 2])[0]; out.away = sheetAt(1.5, 0, 0, [one.nx, 0, one.nz], [one.nx * 2, 0.5, one.nz * 2])[0];
// The deck before its glass door: its floor; under it; past its edge, near and low and then from far enough to see out under the railing; and beside it.
out.decks = all.filter((w) => w.deck).map((w) => [w.x, ...w.deck]);
{ const was = one; one = deckDoor; lamps[0] = one; const [h, out_, left, right] = one.deck, low = -h - 0.45, e = [0.3, 1.2, 0.3]; out.deck = { at: one.deck, floor: sheetAt(1.2, 0, 0.1 - h, UP, e)[0], under: [[0.4, 0], [1.2, 0.5], [out_ - 0.2, -1]].map(([f, d]) => sheetAt(f, d, low, UP, [0.1, 0.25, 0.1])[0]), past: null };
  const past = () => [[out_ + 0.3, 0], [out_ + 1, 0], [out_ + 2, 0], [out_ + 3.5, 0], [1.2, left + 0.3], [1.2, left + 2.5]].map(([f, d]) => sheetAt(f, d, low, UP, e)[0]), keep = one.deck, with_ = past(); one.deck = null; const bare = past(); out.deck.without = sheetAt(1.2, 0.5, low, UP, [0.1, 0.25, 0.1])[0]; out.deck.past = with_.map((v, i) => v / bare[i]); one.deck = keep;
  // The window to its left looks over the same deck, of which a metre is to its left and six to its right (`side` is to the right of who looks out).
  one = all.find((w) => w.deck && w.deck[2] < 1.5); lamps[0] = one; out.deck.off = [-2.6, 2.6].map((side) => sheetAt(1.2, side, -one.deck[0] - 0.45, UP, [0.1, 0.25, 0.1])[0]); one = was; lamps[0] = one; }
{ const at = () => sheetAt(1.5, 0, 0, back, [2 * back[0], 1, 2 * back[2]]), on = at(); out.left = _llU[3]; LAMPLIGHT.on = false; frame(); out.off = middle(frame()); LAMPLIGHT.on = true; out.warm = on;
  // A second lamp beside it, and then the one alone again: nothing of the second is left.
  lamps.push(Object.assign({}, one)); out.two = [on[0], at()[0]]; lamps.length = 1; out.two.push(at()[0]); const seen = [], other = camera.clone(false); other.updateMatrixWorld(true); scene.add(other); sheet.onBeforeRender = () => seen.push(_llU[3] > 0); renderer.render(scene, other); frame(); delete sheet.onBeforeRender; scene.remove(other); out.who = seen; }
scene.remove(sheet); for (const [o, v] of hid) o.visible = v; renderer.toneMapping = tone; scene.fog = fog; lamps.length = 0; lamps.push(...all); setNight();

// ── what it costs, and who reads it ──
look([2, 1.7, 24], [0, 1.5, 6]); frame(); const on = frame(), calls = renderer.info.render.calls; LAMPLIGHT.on = false; const off = frame(); out.cost = [calls - renderer.info.render.calls, differ(on, off)]; LAMPLIGHT.on = true;
{ let n = 0; const without = []; scene.traverse((o) => { for (const m of [].concat(o.material || [])) { const q = m && renderer.properties.get(m); if (!q || !q.uniforms || !q.uniforms.directionalLights) continue; n++; if (!q.uniforms.uLamplight || q.uniforms.uLamplight.value !== _llU) without.push(m.type + ' ' + (m.name || o.name || o.type)); } }); out.looks = { n, without }; }
// Round a house of many lamps: whose is how strong at each step of a hand's breadth. None comes or goes at once.
{ const many = Array.from({ length: 22 }, (_, i) => { const a = i / 22 * 2 * Math.PI; return { x: 8 * Math.cos(a), y: 2 + 2.7 * (i % 2), z: 8 * Math.sin(a), nx: Math.cos(a), nz: Math.sin(a), at: 0.5, strong: 1 }; }), kept = designGroup.userData.lamps; designGroup.userData.lamps = many; let was = null, most = 0, least = 99; const e = new THREE.Matrix4();
  for (let s = 0; s < 1200; s++) { const a = s * 0.1 / 14; look([14 * Math.cos(a), 1.7, 14 * Math.sin(a)], [0, 1.7, 0]); lamplightFor(camera); const now = new Map(), v = V(); let n = 0; for (let i = 0; i < LAMPLIGHT.most && _llU[12 * i + 3] > 0; i++) { v.set(_llU[12 * i], _llU[12 * i + 1], _llU[12 * i + 2]).applyMatrix4(camera.matrixWorld); now.set(many.findIndex((w) => Math.hypot(w.x - v.x, w.y - v.y, w.z - v.z) < 1e-3), _llU[12 * i + 3] / LAMPLIGHT.out); n++; } if (was) for (const k of new Set([...was.keys(), ...now.keys()])) most = Math.max(most, Math.abs((was.get(k) || 0) - (now.get(k) || 0))); was = now; least = Math.min(least, n); if (now.has(-1)) out.lost = true; }
  designGroup.userData.lamps = kept; _llU[3] = 0; out.round = { most, least }; }

// ── by day, at dusk, in January ──
await stand('day'); look([2, 1.7, 24], [0, 1.5, 6]); frame(); const noon = frame(); out.noon = houseLamps.value; designGroup.traverse((o) => { const a = o.isMesh && o.geometry.attributes.aPane; if (a) { for (let i = 3; i < a.array.length; i += 4) a.array[i] = 0; a.needsUpdate = true; } }); designGroup.userData.lamps.length = 0; out.day = differ(noon, frame());
await stand('day'); out.dusk = [20, 6, 4, 2, 0, -1].map((alt) => { setSun(300, alt); return [alt, designGroup.userData.lamps.filter((w) => lampOn(w.at) > 0.5).length]; }); setNight(); out.dusk.push([null, designGroup.userData.lamps.filter((w) => lampOn(w.at) > 0.5).length]);
out.panes = lastSceneObj.buildings.filter((b) => b.own).reduce((n, b) => n + (b.windows || []).length, 0);
const boards = () => { let n = 0; designGroup.traverse((o) => { if (o.isMesh && o.name === 'window-trim') n += o.geometry.attributes.position.count; }); return n; }; out.boards = boards();
await stand('january'); out.boards = [out.boards, boards()]; { let dry = 255, n = 0; designGroup.traverse((o) => { if (o.isMesh && o.name === 'window-trim') { const a = o.geometry.attributes.aDry; n += o.geometry.attributes.position.count; if (!a || a.count !== o.geometry.attributes.position.count) dry = -1; else for (const v of a.array) dry = Math.min(dry, v); } }); out.january = { dry, n, bad: [] }; designGroup.traverse((o) => { if (o.isMesh && /window|glass/.test(o.name)) for (const [k, a] of Object.entries(o.geometry.attributes)) if ([...a.array].some((v) => !Number.isFinite(v))) out.january.bad.push([o.name, k]); }); }
out.errors = gl.getError(); out.refused = renderer.info.programs.filter((p) => !gl.getProgramParameter(p.program, gl.LINK_STATUS)).map((p) => p.name);
return out;
"""


@slow("a house by night, its windows one by one and what falls out of them, drawn in software: about 15 s")
class InTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard(())
        # A house with a garage built on, a shed and a neighbour, and a glass door on a deck behind.
        project = made.yard(made.front_garage(), made.building(made.box(0.2, 14.8, 8.6, 16.6), 3.4),
                            made.bungalow(x=18.0, y=-5.0), made.area("deck", made.box(-4.5, 10, 3, 13.5), deck_cm=55), made.STREET)
        for name, month, hour in (("night", 7, 23), ("day", 7, 12), ("january", 1, 12)):
            routes[f"/__yard/{name}.json"] = json.dumps(made.scene(project, when=datetime(2027, month, 15, hour))).encode()
        routes["/__yard/lamps.js"] = _LAMPS.encode()
        routes["/__lamps.html"] = (_PAGE % ("?memory=15.7", "lamps")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__lamps.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_a_lamp_is_seen_and_a_dark_window_is_dark(self):
        """Each pane from a metre and a half before it. The garage's lights and the shed's window have none."""
        lit = [v for lamp, v in self.got["windows"] if lamp > 0]
        dark = [v for lamp, v in self.got["windows"] if lamp == 0]
        self.assertGreater(len(lit), 5)
        self.assertGreater(len(dark), 5)
        self.assertGreater(min(lit), 0.25)
        self.assertLess(max(dark), 0.2)
        self.assertLess(max(self.got["quiet"]), 0.3, "a neighbour's stays quiet")
        self.assertTrue(all(lamp > 0 for lamp in self.got["door"]) and self.got["door"], "a hall has its lamp on")
        self.assertEqual(self.got["garden"], [0.3], "and so has the room behind a glass door")
        self.assertGreater(self.got["lamps"], 5)

    def test_a_shed_is_dark(self):
        windows, as_a_house, lit, size = self.got["shed"]
        self.assertLess(size, 45, "that is the shed")
        self.assertGreater(windows, 1)
        self.assertGreater(as_a_house, 0, "the house's rule would light one of these: the test asks nothing")
        self.assertEqual(lit, 0)

    def test_it_goes_out_with_the_distance(self):
        far = self.got["far"]
        self.assertEqual(far[:-1], sorted(far[:-1], reverse=True))
        self.assertGreater(far[0], 0.2)
        self.assertGreater(far[0], 2.5 * far[3])
        self.assertGreater(far[0], 20 * far[4])
        self.assertLess(far[-1], 0.0005, "and there is nothing of it past nine metres and a half")
        ground = self.got["ground"]
        self.assertGreater(ground[1], 0.1)
        self.assertGreater(ground[1], 8 * ground[3])

    def test_it_lies_where_it_lies_whoever_looks(self):
        """It is worked out in the eye's own frame: one spot of the ground, from three sides."""
        one, *rest = self.got["eyes"]
        self.assertGreater(one[0], 0.02)
        for other in rest:
            for a, b in zip(one, other):
                self.assertAlmostEqual(a, b, delta=0.006)
        red, green, blue = self.got["warm"]
        self.assertTrue(red > green > blue, self.got["warm"])

    def test_it_looks_one_way(self):
        """Not behind its own wall, nor along it, nor on a face that is turned away."""
        self.assertEqual((self.got["behind"], self.got["wall"], self.got["away"]), (0, 0, 0))

    def test_a_decks_floor_keeps_it_off_the_ground_under_it(self):
        """The glass door of a raised deck: its boards are lit, the ground under them is not, and past the edge the light
        comes back little by little, as more of the door is seen over it. Beside it likewise."""
        deck = self.got["deck"]
        high, out, left, right = deck["at"]
        self.assertTrue(0.9 < high < 1.2 and abs(out - 3.5) < 0.25 and abs(left + right - 7.5) < 0.3, deck["at"])
        # Each window over it knows its own two sides of it: to the west and to the east, for this wall looks north.
        self.assertGreater(len(self.got["decks"]), 2)
        for x, _high, _out, left, right in self.got["decks"]:
            self.assertAlmostEqual(x - left, -4.5, delta=0.15)
            self.assertAlmostEqual(x + right, 3, delta=0.15)
        west, east = deck["off"]
        self.assertGreater(west, 0.01, "past its end")
        self.assertEqual(east, 0, "under it")
        self.assertGreater(deck["floor"], 0.15)
        self.assertEqual(deck["under"], [0, 0, 0])
        self.assertGreater(deck["without"], 0.1, "with no deck there it is lit: or this proves nothing")
        # What is left of the light there would be without a deck: 30 cm, a metre, two and three and a half past its edge …
        *past, near, beside = deck["past"]
        self.assertEqual(past, sorted(past))
        self.assertLess(past[0], 0.05, "in the shade of its edge")
        self.assertTrue(0.15 < past[1] < 0.75 < past[3], past)
        # … and 30 cm and two metres and a half to its left.
        self.assertTrue(near < 0.1 < 0.5 < beside, (near, beside))

    def test_it_is_in_the_eyes_picture_alone_and_costs_no_drawing(self):
        self.assertEqual(self.got["off"], 0)
        self.assertEqual((self.got["left"], self.got["who"]), (0, [False, True]))
        alone, with_another, alone_again = self.got["two"]
        self.assertGreater(with_another, 1.05 * alone)
        self.assertEqual(alone_again, alone, "a lamp that is no longer near still shines")
        calls, dots = self.got["cost"]
        self.assertEqual(calls, 0)
        self.assertGreater(dots, 500)

    def test_everything_that_is_lit_knows_of_it(self):
        self.assertGreater(self.got["looks"]["n"], 8)
        self.assertEqual(self.got["looks"]["without"], [])

    def test_no_lamp_comes_or_goes_at_once(self):
        """Eight are worked out at a time. Round a house of twenty-two the others take over little by little."""
        self.assertNotIn("lost", self.got)
        self.assertGreaterEqual(self.got["round"]["least"], 7)
        self.assertLess(self.got["round"]["most"], 0.25, "in a step of 10 cm")

    def test_by_day_there_is_nothing_of_it(self):
        self.assertEqual((self.got["noon"], self.got["day"]), (0, 0))

    def test_they_come_on_as_the_sun_goes(self):
        dusk = [n for _alt, n in self.got["dusk"]]
        self.assertEqual(dusk, sorted(dusk))
        self.assertEqual(dusk[:2], [0, 0])
        self.assertTrue(0 < dusk[2] < dusk[4] < dusk[5] + 1, dusk)
        self.assertEqual(dusk[-1], self.got["lamps"])
        self.assertEqual(dusk[-1], dusk[-2], "all of them by the time it is down")

    def test_no_snow_hangs_over_a_sill(self):
        """The things' own snow lifts what looks up, and a board's top is a sheet of its own: it hung in the air over every
        sill from V5.12 on. The boards are dry now, and a sill has a bank of snow (``_hsBank``), of which what nobody sees is
        left out."""
        self.assertEqual(self.got["january"]["dry"], 255)
        self.assertEqual(self.got["january"]["bad"], [])
        july, january = self.got["boards"]
        self.assertEqual((january - july) % 180, 0, "a bank is 60 triangles")
        banks = (january - july) / 180
        self.assertEqual(banks, 2 * self.got["panes"], "one on each window's sill and one on its head")

    def test_no_shader_is_refused(self):
        self.assertEqual((self.got["errors"], self.got["refused"]), (0, []))


if __name__ == "__main__":
    unittest.main()
