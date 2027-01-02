"""
tests/test_soft_background.py: in Fly, the flower ahead sharp and the garden behind it soft
(V5.45, F366; docs/plans/V5.45-a-soft-garden-behind-the-flower.md), in the real viewer.

What is looked at is a yard with a red board a metre before the eye, a thin post beside it
and a chequered wall twelve metres off, whose squares are a few dots wide: what is sharp has
the whole of their black and white from dot to dot, and what is soft has next to none.

* **What one flies at is drawn as it always was**, to the dot, and only what is behind it is not.
* **Its edge is clean**: no seam of the sharp wall along the post.
* **The name, the near lights and the insect one flies as stay sharp**, though they hang before
  the wall; a far light goes soft with the garden.
* **It costs its five sheets and nothing else**: nothing is drawn twice, and no shadow anew.
* **It comes as the flyer slows down**, and is given back with its memory when Fly is left.
* **A card that will not** has the yard as it was.
"""

import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from tests._support import slow  # noqa: E402
from tests.test_one_wind import _scene  # noqa: E402
from tests.test_quick_scene import _BUILT, _PAGE, live_yard  # noqa: E402

_SOFT = _BUILT + r"""
const out = { off: SOFT.on }, W = 640, H = 400, gl = renderer.getContext(), V = (x, y, z) => new THREE.Vector3(x, y, z);
_bridge = { sceneShown: () => {}, sceneForeseen: () => {} };
permaAdaptHold(); renderer.setAnimationLoop(null); renderer.setPixelRatio(1); renderer.setSize(W, H, false);
camera.aspect = W / H; camera.updateProjectionMatrix(); windUniforms.uWindAmp.value = 0;
permaSetQuality(2); const sc = await get('row'); permaSetScene(sc); await until(() => permaModelsReady(), 'its models');
permaSetBeeTargets(sc.plants.map((p) => p.plant_id), 'Tricoloured Bumble Bee', 'bee', [], null, true); permaSetBeeMode(true);
handNearNow(); woodyPartsNow(); nearBloomsNow();
// The card is told of its sheets with all the rest that comes with a door, before anybody waits for them. (One that links beside the page, which this is not.)
{ const has = renderer.extensions.has, there = () => softLooks().map((look) => !!_lnOf(look)), before = there(); renderer.extensions.has = (name) => name === 'KHR_parallel_shader_compile' || has(name);
  _lnFigures = _lnWanted = false; _lnFrom = 0; askFigures(); renderer.extensions.has = has; out.told = { before, after: there() }; }
const EYE = V(0, 1.5, 6), stand = (to) => { beeVel.set(0, 0, 0); camera.position.copy(EYE); camera.lookAt(to || V(0, EYE.y, 0)); camera.updateMatrixWorld(true); };
const read = () => { const px = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); return px; };
let clock = performance.now();
// The eye has had its time to settle on what is ahead.
const settle = () => { _sfAhead.at = -1e9; let by = 0; for (let i = 0; i < 60; i++) by = softBy(clock += 50); return by; };
const plain = () => { renderer.render(scene, camera); const px = read(); return { px, calls: renderer.info.render.calls, tris: renderer.info.render.triangles }; };
const soft = () => { const drew = softFrame(clock += 1), px = read(); return { px, drew, calls: renderer.info.render.calls, tris: renderer.info.render.triangles }; };
// ── the yard of it ──
const flat = (o) => new THREE.MeshBasicMaterial(Object.assign({ toneMapped: false, fog: false }, o)), stage = new THREE.Group(); scene.add(stage);
const squares = new Uint8Array(4 * 256 * 256); for (let j = 0; j < 256; j++) for (let i = 0; i < 256; i++) { const v = (i + j) % 2 ? 235 : 20, o = 4 * (j * 256 + i); squares[o] = squares[o + 1] = squares[o + 2] = v; squares[o + 3] = 255; }
const cloth = new THREE.DataTexture(squares, 256, 256); cloth.magFilter = cloth.minFilter = THREE.NearestFilter; cloth.colorSpace = THREE.SRGBColorSpace; cloth.needsUpdate = true;
const wall = new THREE.Mesh(new THREE.PlaneGeometry(26, 26), flat({ map: cloth })); wall.position.set(0, 1.5, -6); stage.add(wall);
const board = new THREE.Mesh(new THREE.PlaneGeometry(0.24, 0.24), flat({ color: 0xcc2020 })); board.position.set(-0.25, 1.55, 5); stage.add(board);
const post = new THREE.Mesh(new THREE.PlaneGeometry(0.02, 3), flat({ color: 0x205020 })); post.position.set(0.2, 1.5, 5); stage.add(post);
// Where a place in the yard is in the picture, in dots from its left and its foot.
const dots = (v) => { const p = v.clone().project(camera); return [Math.round((p.x + 1) / 2 * W), Math.round((p.y + 1) / 2 * H)]; };
const box = (a, b) => { const p = dots(a), q = dots(b); return [Math.min(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[0], q[0]), Math.max(p[1], q[1])]; };
// … and a stem whose edge is softened by its own cover, as a petal's or a leaf's is (`alphaToCoverage`): half a dot's worth at each side.
const cover = new THREE.DataTexture(new Uint8Array([128, 255, 255, 255, 255, 255, 255, 255, 128].flatMap((v) => [v, v, v, 255])), 9, 1); cover.magFilter = cover.minFilter = THREE.NearestFilter; cover.needsUpdate = true;
const stem = new THREE.Mesh(new THREE.PlaneGeometry(0.02, 3), flat({ color: 0x205020, alphaMap: cover, alphaToCoverage: true })); stem.position.set(0.5, 1.5, 5); stage.add(stem);
// The edges of the post and of the board go through the middle of a dot, and the stem's along the side of one: each is made as wide as that takes.
stand(); const EDGES = (() => { const x = (v) => (V(v, EYE.y, 5).project(camera).x + 1) / 2 * W, zero = x(0), one = x(1) - zero;
  const fit = (mesh, a, b) => { mesh.scale.x = (b - a) / one / mesh.geometry.parameters.width; mesh.position.x = ((a + b) / 2 - zero) / one; mesh.updateMatrixWorld(true); return [Math.floor(a), Math.ceil(b) - 1]; }, mid = (v) => Math.floor(x(v)) + 0.5;
  fit(board, mid(-0.37), mid(-0.13)); return [...fit(post, mid(0.19), mid(0.21)), ...fit(stem, Math.floor(x(0.5)), Math.floor(x(0.5)) + 9)]; })();
// How much one dot differs from the next one up, and how bright the whole is, as light.
const grain = (px, [x0, y0, x1, y1]) => { let d = 0, l = 0, n = 0; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const o = 4 * (y * W + x); d += Math.abs(px[o + 1] - px[o + 4 * W + 1]); l += px[o + 1] * px[o + 1]; n++; } return { rough: d / n, light: l / n }; };
const most = (a, b, [x0, y0, x1, y1]) => { let m = 0; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) for (let k = 0; k < 3; k++) { const o = 4 * (y * W + x) + k; m = Math.max(m, Math.abs(a[o] - b[o])); } return m; };

// ── one flies at the board ──
const mine = [beeAvatar, beeNameSprite, ...beeBursts.map((b) => b.pts)], lights = beaconGroup.getObjectByName('markers'); for (const o of mine) o.visible = false; lights.visible = false;
SOFT.on = true; stand(); beeAuto = { pos: V(-0.25, 1.55, 5) };
out.by = settle(); plain(); const was = plain(), now = soft(), again = soft();
out.drew = now.drew;
const B = box(V(-0.25 - 0.12, 1.55 - 0.12, 5), V(-0.25 + 0.12, 1.55 + 0.12, 5)), P = box(V(0.19, 1.3, 5), V(0.21, 1.7, 5)), FREE = [Math.max(...EDGES) + 20, 40, W - 20, H - 40];
out.board = { dots: (B[2] - B[0]) * (B[3] - B[1]), most: most(was.px, now.px, [B[0] + 2, B[1] + 2, B[2] - 2, B[3] - 2]) };
out.post = { wide: P[2] - P[0], most: most(was.px, now.px, [P[0] + 2, P[1], P[2] - 2, P[3]]) };
out.wall = { was: grain(was.px, FREE), now: grain(now.px, FREE) };
// The dots beside the post and beside the board, up along them: what shows there is the wall, and as soft as it is anywhere.
// … and the dots that either edge goes through the middle of (`halved`), which are part the one and part the other.
out.seam = { post: Math.max(...[1, 2, 3].map((k) => grain(now.px, [P[2] + k, P[1], P[2] + k + 1, P[3]]).rough)), board: Math.max(...[1, 2, 3].map((k) => grain(now.px, [B[0] - k - 1, B[1] + 4, B[0] - k, B[3] - 4]).rough)),
             was: grain(was.px, [P[2] + 2, P[1], P[2] + 3, P[3]]).rough, edges: EDGES.map((x) => [grain(was.px, [x, P[1], x + 1, P[3]]), grain(now.px, [x, P[1], x + 1, P[3]])]).map(([a, b]) => [a.rough, b.rough, Math.sqrt(a.light), Math.sqrt(b.light)]) };
// … and their own colour does not run out over it.
const red = (px, [x0, y0, x1, y1]) => { let m = 0; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const o = 4 * (y * W + x); m = Math.max(m, px[o] - px[o + 1]); } return m; };
out.glow = red(now.px, [B[0] - 30, B[1], B[0] - 1, B[3]]);
out.cost = { calls: again.calls - was.calls, tris: again.tris - was.tris, same: most(now.px, again.px, [0, 0, W, H]) };

// ── what hangs before the wall and belongs to the flight: the name, a light as near as the board, the insect one flies as ──
// (High over the yard, before a wall of one colour, which is the same soft or sharp: so all that differs is theirs.)
{ const UP = 30, cloth = wall.material.map; EYE.y += UP; stage.position.y = UP; stage.updateMatrixWorld(true); beeAuto.pos.y += UP; stand(); settle(); board.visible = post.visible = stem.visible = false;
  wall.material.map = null; wall.material.color.set(0x808080); wall.material.needsUpdate = true; plain();
  const light = (far) => { _mk.all.forEach((b, i) => b.pos.set(i ? 0 : 0.12 * (6 - far), i ? 500 : EYE.y, far)); _mk.from = null; markersNow(0, 0); }, all = [0, 0, W, H - 1];
  const name = beeNameSprite; setSpriteText(name, 'Blanketflower'); name.material.opacity = 1; name.scale.set(0.9, 0.9 / name.userData.aspect, 1); name.position.set(0.9, EYE.y + 0.7, 2); name.updateMatrixWorld(true);
  const bare = plain().px, there = (px) => { let n = 0; for (let i = 0; i < W * H; i++) if (Math.abs(px[4 * i] - bare[4 * i]) + Math.abs(px[4 * i + 1] - bare[4 * i + 1]) + Math.abs(px[4 * i + 2] - bare[4 * i + 2]) > 30) n++; return n; };
  out.flight = { bare: most(bare, soft().px, all) }; light(4.9);
  for (const [what, o] of [['name', name], ['insect', beeAvatar], ['near light', lights]]) { o.visible = true; const a = plain(), b = soft(); out.flight[what] = { dots: there(a.px), most: most(a.px, b.px, all) }; o.visible = false; }
  // (What falls is a white square here. It is between the garden and the eye, and one of the garden's own would go soft.)
  { const flake = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.05), flat({ color: 0xffffff })); flake.position.set(0, EYE.y, 2); scene.add(flake); flake.updateMatrixWorld(true); const a = plain(); out.falls = {};
    for (const how of ['falls', 'stands']) { if (how === 'falls') FALLING.push(flake); const b = soft(); out.falls[how] = most(a.px, b.px, all); if (how === 'falls') FALLING.pop(); } scene.remove(flake);
    const made = FALLING.length, one = fallingDepth({ n: 3, box: [1, 1, 1], size: [0.01, 0.02] }, 1); out.falls.kept = FALLING.includes(one); FALLING.length = made; }
  // (And a light that hangs behind the post is behind it.)
  { post.visible = true; const a = plain().px; lights.visible = true; out.hidden = most(a, soft().px, [P[0] + 2, H / 2 - 6, P[2] - 2, H / 2 + 6]); post.visible = false; }
  { light(-4); const a = plain(), b = soft(), high = (px) => { let m = 0; for (let i = 0; i < W * H; i++) m = Math.max(m, px[4 * i]); return m; }; out.farlight = { was: high(a.px), now: high(b.px), wall: bare[0] }; }
  { light(4.9); for (const o of [name, beeAvatar]) o.visible = true; const a = plain(), b = soft(); out.costflight = b.calls - a.calls;
    // (A shadow is not among a frame's drawings as three.js counts them. One that has been spoilt is drawn in the next frame.)
    const had = Object.assign({}, _cs.frames); for (let i = 0; i < 3; i++) soft(); plain(); out.shadows = { on: renderer.shadowMap.enabled && CASTS.on, afresh: _cs.frames.still - had.still, looked: Object.values(_cs.frames).reduce((m, v) => m + v, 0) - Object.values(had).reduce((m, v) => m + v, 0) }; }
  for (const o of [name, beeAvatar, lights]) o.visible = false; board.visible = post.visible = stem.visible = true; wall.material.map = cloth; wall.material.color.set(0xffffff); wall.material.needsUpdate = true;
  EYE.y -= UP; stage.position.y = 0; stage.updateMatrixWorld(true); beeAuto.pos.y -= UP; stand(); }

// ── when it is, and when it is not ──
const speed = (v) => { beeVel.set(v, 0, 0); return settle(); };
out.speed = { still: speed(0), slow: speed(SOFT.slow[0]), between: speed(2.5), cruise: speed(BEE_SPEED) }; beeVel.set(0, 0, 0);
out.byHowFar = [0.7, 1, 2, 4, 8, 9.5].map((d) => { beeAuto = { pos: V(0, 1.5, 6 - d) }; return settle(); });
beeAuto = null; stage.visible = false;
const at = (x, y, h, to) => { camera.position.set(x, groundHeightAt(x, y, lastTerrain) + h, -y); camera.lookAt(...to); camera.updateMatrixWorld(true); return softAt(); }, one = sc.plants[0], up = 0.8 * bodyHeightOf(one), foot = terrainHeightAt(one.x, one.y, lastTerrain);
out.ahead = { at: at(one.x, one.y - 1, up, [one.x, foot + up, -one.y]), wide: one.canopy_m, past: at(one.x, one.y - 1, up, [one.x, foot + up, -one.y + 50]), ground: at(one.x + 30, one.y - 20, 1.5, [one.x + 30, groundHeightAt(one.x + 30, one.y - 20, lastTerrain), -one.y + 20 - 1.5]), sky: at(one.x, one.y - 1, 3, [one.x, 40, -one.y - 10]) };
out.nothing = (() => { stand(V(0, 30, 0)); settle(); const a = plain(), drew = softFrame(clock += 1); return { by: settle(), drew, kept: softNow() }; })();
stand(); beeAuto = { pos: V(-0.25, 1.55, 5) }; stage.visible = true;
out.detail = [2, 1, 0].map((q) => { QUALITY = q; const by = settle(); return by > 0; }); QUALITY = 2; settle(); soft();
{ const textures = renderer.info.memory.textures; renderer.setSize(480, 300, false); const b = softFrame(clock += 1); out.size = { drew: b, w: _sf.w, h: _sf.h, textures: renderer.info.memory.textures - textures }; renderer.setSize(W, H, false); soft(); }
{ const textures = renderer.info.memory.textures; permaSetBeeMode(false); out.left = { drew: softFrame(clock += 1), kept: softNow(), textures: textures - renderer.info.memory.textures }; permaSetBeeMode(true); for (const o of mine) o.visible = false; }
// The loop draws it: the one line of 08-modes.js.
{ let asked = 0; const real = softFrame; softFrame = (t) => { asked++; return true; }; const before = renderer.info.render.frame; viewLoop(performance.now() + 1000); out.loop = { asked, drawn: renderer.info.render.frame - before }; softFrame = real; }

// ── a card that will not ──
{ lights.visible = false; for (const o of mine) o.visible = false; stand(); beeAuto = { pos: V(-0.25, 1.55, 5) }; settle(); const a = plain(); softAway(); const real = gl.checkFramebufferStatus; gl.checkFramebufferStatus = () => 0; const say = console.warn; let said = ''; console.warn = (...w) => { said += w.join(' '); };
  const drew = softFrame(clock += 1); gl.checkFramebufferStatus = real; console.warn = say; const b = plain();
  out.refused = { drew, said, kept: softNow(), again: softFrame(clock += 1), same: most(a.px, b.px, [0, 0, W, H]), target: renderer.getRenderTarget() === null, clears: renderer.autoClear, shadows: renderer.shadowMap.autoUpdate }; _sfCan = true; }
out.errors = gl.getError();
{ const bad = []; for (const look of softLooks()) { const q = renderer.properties.get(look).currentProgram; if (!q) bad.push('never compiled'); else if (!gl.getProgramParameter(q.program, gl.LINK_STATUS)) bad.push(gl.getProgramInfoLog(q.program)); } out.shaders = bad; }
return out;
"""


@slow("the Fly door's picture drawn a dozen times over in software")
class ASoftBackground(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard(())
        routes["/__yard/row.json"] = json.dumps(_scene(("Blanketflower", "Giant Hyssop"), 3.0, 7)).encode()
        routes["/__yard/soft.js"] = _SOFT.encode()
        routes["/__soft.html"] = (_PAGE % ("?memory=15.7", "soft")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__soft.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_what_one_flies_at_is_drawn_as_it_always_was(self):
        """To the dot. Only what lies behind it is not."""
        self.assertTrue(self.got["drew"])
        self.assertGreater(self.got["board"]["dots"], 5000)
        self.assertGreater(self.got["post"]["wide"], 5)
        self.assertEqual((self.got["board"]["most"], self.got["post"]["most"]), (0, 0))

    def test_what_is_behind_it_is_soft(self):
        """The wall's black and white are gone into one another, and it gives as much light as it did."""
        was, now = self.got["wall"]["was"], self.got["wall"]["now"]
        self.assertGreater(was["rough"], 30, "a wall too plain to say anything of")
        self.assertLess(now["rough"], 2)
        self.assertAlmostEqual(now["light"] / was["light"], 1, delta=0.03)

    def test_an_edge_is_clean(self):
        """Along a stem there is no seam of the sharp garden, and its own colour does not run out over what is soft."""
        seam = self.got["seam"]
        self.assertGreater(seam["was"], 30)
        self.assertLess(max(seam["post"], seam["board"]), 4)
        self.assertEqual(len(seam["edges"]), 4)
        for was, now, bright, same in seam["edges"]:
            self.assertGreater(was, 10, "no dot is part the one and part the other: this proves nothing")
            self.assertLess(now, 4, "the sharp garden shows along the stem")
            self.assertAlmostEqual(same, bright, delta=15, msg="a dark or a pale line along the stem")
        self.assertLess(self.got["glow"], 6)

    def test_what_belongs_to_the_flight_stays_sharp(self):
        """The name of the flower ahead, a light as near as it and the insect one flies as, whose wings say nothing
        of how far off they are: to the dot as they were, over a background that is soft."""
        flight = self.got["flight"]
        self.assertEqual(flight.pop("bare"), 0, "a wall of one colour has to be the same")
        for what, got in flight.items():
            with self.subTest(what):
                self.assertGreater(got["dots"], 1000, "it was not in the picture")
                self.assertEqual(got["most"], 0)
        self.assertEqual(self.got["hidden"], 0, "a light behind a stem shows through it")
        self.assertEqual(self.got["falls"]["falls"], 0, "rain or snow went soft with the garden")
        self.assertGreater(self.got["falls"]["stands"], 30, "so small a thing far off has to go soft")
        self.assertTrue(self.got["falls"]["kept"])

    def test_a_far_light_goes_soft_with_the_garden(self):
        light = self.got["farlight"]
        self.assertGreater(light["was"], light["wall"] + 60)
        self.assertLess(light["now"], light["was"] - 10)

    def test_it_costs_its_five_sheets_and_nothing_twice(self):
        """Nor is a shadow cast anew for it, which would be the most of a frame (``castShadows``). The lights are drawn
        in two shares: one more."""
        self.assertEqual((self.got["cost"]["calls"], self.got["cost"]["tris"]), (5, 5))
        self.assertEqual(self.got["cost"]["same"], 0, "two frames of one moment differ")
        self.assertEqual(self.got["costflight"], 6)
        self.assertEqual(self.got["shadows"], {"on": True, "afresh": 0, "looked": 4})

    def test_it_comes_as_the_flyer_slows_down(self):
        speed = self.got["speed"]
        self.assertGreater(speed["still"], 4)
        self.assertAlmostEqual(speed["slow"], speed["still"], places=3)
        self.assertTrue(0 < speed["between"] < speed["still"])
        self.assertEqual(speed["cruise"], 0, "on its way all is sharp")

    def test_the_nearer_the_flower_the_softer_the_rest(self):
        by = self.got["byHowFar"]
        self.assertEqual(by, sorted(by, reverse=True))
        self.assertGreater(by[0], 1.3 * by[1])
        self.assertEqual(by[-1], 0, "nothing near: all is sharp")
        self.assertLessEqual(by[0], 0.016 * 400 + 1e-6)

    def test_what_is_ahead(self):
        """A plant a metre off, by its near side; nothing behind one's back; the ground where one looks down; the sky."""
        ahead = self.got["ahead"]
        self.assertAlmostEqual(ahead["at"], 1 - ahead["wide"] / 4, delta=0.02)
        self.assertIsNone(ahead["past"])
        self.assertAlmostEqual(ahead["ground"], 1.5 * 2 ** 0.5, delta=0.02)
        self.assertIsNone(ahead["sky"])
        self.assertEqual((self.got["nothing"]["by"], self.got["nothing"]["drew"]), (0, False))

    def test_where_it_is_and_where_it_is_not(self):
        """Not without a graphics card, nor of a yard drawn as a drawing (Stylised). Another size of the window has its own
        pictures; and when Fly is left their memory is given back."""
        self.assertFalse(self.got["off"], "it is drawn in software here")
        self.assertEqual(self.got["detail"], [True, True, False])
        self.assertEqual((self.got["size"]["drew"], self.got["size"]["w"], self.got["size"]["h"], self.got["size"]["textures"]), (True, 480, 300, 0))
        self.assertEqual(self.got["left"], {"drew": False, "kept": False, "textures": 4})

    def test_the_loop_draws_it_in_place_of_its_own(self):
        self.assertEqual(self.got["loop"], {"asked": 1, "drawn": 0})

    def test_a_card_that_will_not_has_the_yard_as_it_was(self):
        refused = self.got["refused"]
        self.assertIn("no soft background", refused.pop("said"))
        self.assertEqual(refused, {"drew": False, "kept": False, "again": False, "same": 0, "target": True, "clears": True, "shadows": True})

    def test_the_card_is_told_of_it_before_anybody_waits(self):
        """With the insect one flies as and its lights (``askFigures``, ``28ga-links.js``)."""
        self.assertEqual(self.got["told"], {"before": [False] * 5, "after": [True] * 5})

    def test_no_shader_is_refused(self):
        self.assertEqual((self.got["errors"], self.got["shaders"]), (0, []))


if __name__ == "__main__":
    unittest.main()
