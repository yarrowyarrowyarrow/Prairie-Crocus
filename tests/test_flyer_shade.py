"""
tests/test_flyer_shade.py: the insect one flies as throws its own shadow on whatever the
sun lights (V5.47, F118; docs/plans/V5.47-close-up.md), in the real viewer.

Nothing draws that shadow: each surface works out for itself whether the insect stands
between it and the sun (``html/scene3d/06e-flyershade.js``). So it is held here to the
insect itself: it is photographed from the sun, and its shadow on a white sheet has to be
that picture, wherever it flies to and however its wings stand.

* **Of its own size and shape**, a bee's, a butterfly's and a moth's, whose wings beat in it.
* **Dark and sharp on what is near, wide and faint on what is far**, as the sun makes it.
* **On everything**: every look in the yard that the sun lights reads the same numbers.
* **Not on itself**, in no other door, and in no picture that is not the eye's own.
"""

import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from tests._support import slow  # noqa: E402
from tests.test_one_wind import _scene  # noqa: E402
from tests.test_quick_scene import _BUILT, _PAGE, live_yard  # noqa: E402

_SHADE = _BUILT + r"""
const out = {}, N = 300, gl = renderer.getContext(), V = (x, y, z) => new THREE.Vector3(x, y, z), look = typeof SEE === 'undefined' ? null : SEE;
_bridge = { sceneShown: () => {}, sceneForeseen: () => {} };
permaAdaptHold(); renderer.setAnimationLoop(null); renderer.setPixelRatio(1); renderer.setSize(N, N, false); windUniforms.uWindAmp.value = 0; if (typeof SOFT !== 'undefined') SOFT.on = false;
permaSetQuality(1); const sc = await get('row'), who = await get('who'); permaSetScene(sc); await until(() => permaModelsReady(), 'its models'); renderer.toneMapping = THREE.NoToneMapping;
const fly = (kind) => { permaSetBeeMode(false); permaSetBeeTargets(sc.plants.map((p) => p.plant_id), kind, kind, [], who[kind], true); permaSetBeeMode(true); for (const o of [beeNameSprite, beaconGroup]) if (o) o.visible = false; };
// A sheet of paper that the sun falls on squarely, high over the yard; and an eye that looks at it from the sun.
const S = sun.position.clone().sub(sun.target.position).normalize(), paper = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.MeshStandardMaterial({ color: 0xb0b0b0, roughness: 1 }));
paper.quaternion.setFromUnitVectors(V(0, 0, 1), S); paper.layers.set(3); scene.add(paper);
for (const l of [sun, hemi]) { l.layers.enable(3); l.layers.enable(4); }
const fromSun = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 40), px = () => { const p = new Uint8Array(N * N * 4); gl.readPixels(0, 0, N, N, gl.RGBA, gl.UNSIGNED_BYTE, p); return p; };
const light = (v) => Math.pow(v / 255, 2.2), fog = scene.fog; scene.fog = null;
const mine = scene.onBeforeRender; let gate = mine;
scene.onBeforeRender = (...a) => gate(...a);
const shot = (layer, eye) => { const e = eye || fromSun; if (layer != null) e.layers.set(layer); renderer.render(scene, e); return px(); };
// The eye stands 30 m up, turned by `yaw` and `pitch` from the way the light goes, and its wings stand as they do at `t`.
const stand = (yaw, pitch, t) => { const d = S.clone().negate(), y = Math.atan2(d.x, -d.z) + yaw, p = Math.asin(d.y) + pitch; camera.position.set(0, 30, 0); camera.lookAt(Math.sin(y) * Math.cos(p), 30 + Math.sin(p), -Math.cos(y) * Math.cos(p)); flapWings(beeAvatar, t); camera.updateMatrixWorld(true); };
// What of the sun's light each dot of the paper is without, `off` metres behind the insect; and how much of each dot the insect itself covers, as the sun sees it.
const pair = (half, off) => {
  const mid = V().setFromMatrixPosition(beeAvatar.matrixWorld);
  Object.assign(fromSun, { left: -half, right: half, top: half, bottom: -half }); fromSun.updateProjectionMatrix(); fromSun.position.copy(mid).addScaledVector(S, 0.3); fromSun.up.set(0, 1, 0); fromSun.lookAt(mid); fromSun.updateMatrixWorld(true);
  paper.position.copy(mid).addScaledVector(S, -off); paper.updateMatrixWorld(true);
  gate = (r, s, eye) => flyerShadeFor(eye); const dark = shot(3); gate = () => { _fsU[3] = 0; }; const lit = shot(3), had = sun.intensity; sun.intensity = 0; const none = shot(3); sun.intensity = had; gate = mine;
  const shade = new Float32Array(N * N); for (let i = 0; i < N * N; i++) { const a = light(lit[4 * i + 1]), b = light(none[4 * i + 1]); shade[i] = (a - light(dark[4 * i + 1])) / (a - b); }
  beeAvatar.traverse((o) => o.layers.enable(4)); const bg = scene.background, on = (c) => { renderer.setClearColor(c, 1); scene.background = null; return shot(4); }, black = on(0x000000), white = on(0xffffff); scene.background = bg;
  const body = new Float32Array(N * N); for (let i = 0; i < N * N; i++) body[i] = 1 - (white[4 * i + 1] - black[4 * i + 1]) / 255;
  return { shade, body };
};
const like = ({ shade, body }, half, at) => { let both = 0, any = 0, a = 0, b = 0, most = 0, n = 0, deep = 0; for (let i = 0; i < N * N; i++) { const s = shade[i] > at, o = body[i] > at; n += s; deep += shade[i] > 0.8; if (s && o) both++; if (s || o) any++; a += shade[i]; b += body[i]; most = Math.max(most, shade[i]); } const dot = (2 * half / N) ** 2 * 1e6; return { same: both / any, shade: a * dot, body: b * dot, most, deep: deep / n }; };
const drawn = (one) => { const c = document.createElement('canvas'); c.width = 2 * N; c.height = N; const g = c.getContext('2d'), d = g.createImageData(2 * N, N); [one.body, one.shade].forEach((f, k) => { for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const v = 255 - 255 * Math.min(1, Math.max(0, f[(N - 1 - j) * N + i])), o = 4 * (j * 2 * N + k * N + i); d.data[o] = d.data[o + 1] = d.data[o + 2] = v; d.data[o + 3] = 255; } }); g.putImageData(d, 0, 0); return c.toDataURL('image/png'); };
out.like = []; out.pictures = [];
for (const [kind, half, at] of [['bee', 0.014, 0.5], ['butterfly', 0.055, 0.45], ['moth', 0.05, 0.45]]) {
  fly(kind);
  for (const [yaw, pitch, t] of [[0, 0, 0], [0.9, 0.2, 40], [-1.6, 0.5, 90], [2.6, 0.9, 150], [0.3, 0.6, 200]].slice(0, kind === 'moth' ? 2 : 5)) { stand(yaw, pitch, t); const one = pair(half, 0.15); out.like.push(Object.assign({ kind, yaw, t }, like(one, half, at))); if (look) out.pictures.push(drawn(one)); }
}
// On the paper where that is between it and the sun there is none of it.
fly('butterfly'); stand(0, 0, 0); { const { shade } = pair(0.055, -0.15); out.before = shade.reduce((a, v) => Math.max(a, v), 0); }
// By how far off the paper is: how dark it is at the darkest, and how wide the dark is.
out.far = {}; for (const [kind, half] of [['bee', 0.03], ['butterfly', 0.09]]) { fly(kind); stand(0, 0.9, 0); out.far[kind] = [0.1, 0.5, 1, 2, 4].map((off) => { const { shade } = pair(half, off); let most = 0, sum = 0; for (const s of shade) { most = Math.max(most, s); sum += s; } return [most, sum * (2 * half / N) ** 2 * 1e6]; }); }

// ── what it does not do ──
fly('butterfly'); stand(0, 0, 0); paper.layers.set(0); { const mid = V().setFromMatrixPosition(beeAvatar.matrixWorld); paper.position.copy(mid).addScaledVector(S, -0.4); paper.updateMatrixWorld(true); }
const differ = (a, b) => { let n = 0; for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) n++; return n; };
const frame = () => { renderer.render(scene, camera); const calls = renderer.info.render.calls; return { px: px(), calls, left: _fsU[3] }; };
{ frame(); const on = frame(); FLYER_SHADE.on = false; const off = frame(); FLYER_SHADE.on = true; out.eye = { differ: differ(on.px, off.px), calls: on.calls - off.calls, left: on.left };
  // … itself: each dot of it is the same. (Which those are: it alone, before black and before white.)
  const bg = scene.background, alone = (c) => { renderer.setClearColor(c, 1); scene.background = null; const mask = camera.layers.mask, px = shot(4, camera); camera.layers.mask = mask; scene.background = bg; return px; }, black = alone(0x000000), white = alone(0xffffff);
  out.itself = { dots: 0, differ: 0 }; for (let i = 0; i < N * N; i++) if (white[4 * i + 1] - black[4 * i + 1] < 3) { out.itself.dots++; if ([0, 1, 2].some((k) => on.px[4 * i + k] !== off.px[4 * i + k])) out.itself.differ++; }
  // … and where what is behind is drawn soft, which is drawn without the insect, its shadow is in it all the same (28p-soft.js).
  beeVel.set(0, 0, 0); beeAuto = { pos: paper.position.clone() }; SOFT.on = true; _sfAhead.at = -1e9; let clock = performance.now(); for (let i = 0; i < 60; i++) softBy(clock += 50);
  const soft = () => { const drew = softFrame(clock += 1); return { drew, px: px() }; }, with_ = soft(); FLYER_SHADE.on = false; const without = soft(); FLYER_SHADE.on = true; SOFT.on = false; beeAuto = null; softAway();
  out.soft = { drew: with_.drew && without.drew, differ: differ(with_.px, without.px) };
  // … another eye, and another door.
  const seen = []; paper.onBeforeRender = () => seen.push(_fsU[3]); const other = camera.clone(false); other.updateMatrixWorld(true); scene.add(other); renderer.render(scene, other); frame(); permaSetBeeMode(false); stand(0, 0, 0); frame(); delete paper.onBeforeRender; scene.remove(other); out.who = seen.map((v) => v > 0); permaSetBeeMode(true); }
// Every look in the yard that the sun lights reads the one list.
{ stand(0, 0, 0); camera.position.set(0, 1.6, 6); camera.lookAt(0, 0.3, 0); camera.updateMatrixWorld(true); frame(); let n = 0; const without = []; scene.traverse((o) => { for (const m of [].concat(o.material || [])) { const q = m && renderer.properties.get(m); if (!q || !q.uniforms || !q.uniforms.directionalLights) continue; n++; if (!q.uniforms.uFlyer || q.uniforms.uFlyer.value !== _fsU) without.push(m.type + ' ' + (m.name || o.name || o.type)); } }); out.looks = { n, without }; }
// An animal is in the shade of what stands between it and the sun: the one that one flies as, and those of the yard.
// (three.js casts a shadow of what the eye could see: so the board, which is behind this eye, is in its layer too.)
{ paper.visible = false; const board = new THREE.Mesh(new THREE.PlaneGeometry(3, 3), new THREE.MeshStandardMaterial({ color: 0x404040, side: THREE.DoubleSide })); board.castShadow = true; board.layers.enableAll(); board.quaternion.setFromUnitVectors(V(0, 0, 1), S); scene.add(board);
  const bright = (o, eye) => { o.traverse((m) => m.layers.enable(4)); const bg = scene.background, back = (c) => { renderer.setClearColor(c, 1); scene.background = null; return shot(4, eye); }, black = back(0x000000), white = back(0xffffff); scene.background = bg; let n = 0, v = 0; for (let i = 0; i < N * N; i++) if (white[4 * i + 1] - black[4 * i + 1] < 3) { n++; v += light(black[4 * i + 1]); } return [n, v / n]; };
  const both = (o, mid, half) => { Object.assign(fromSun, { left: -half, right: half, top: half, bottom: -half }); fromSun.updateProjectionMatrix(); fromSun.position.copy(mid).addScaledVector(S, 0.4); fromSun.lookAt(mid); fromSun.updateMatrixWorld(true); const was = [];
    for (const off of [500, 1.2]) { board.position.copy(mid).addScaledVector(S, off); board.updateMatrixWorld(true); castsAgain(); was.push(bright(o, fromSun)); } return was; };
  const box = frameBox(), x = (box.min_x + box.max_x) / 2, y = (box.min_y + box.max_y) / 2, at = V(x, terrainHeightAt(x, y, lastTerrain) + 2, -y); camera.position.copy(at); camera.lookAt(at.x, at.y, at.z - 1); camera.updateMatrixWorld(true); out.shaded = { flown: both(beeAvatar, V().setFromMatrixPosition(beeAvatar.matrixWorld), 0.06) };
  for (const kind of ['bird', 'butterfly', 'bee']) { const o = critterFigure({ kind, app: who[kind], size: who[kind].real_size, name: kind, seed: 1 }); scene.add(o); o.position.copy(at); o.updateMatrixWorld(true); const q = new THREE.Box3().setFromObject(o); out.shaded[kind] = both(o, q.getCenter(V()), 0.6 * q.getSize(V()).length()); scene.remove(o); }
  scene.remove(board); }
out.errors = gl.getError(); out.refused = renderer.info.programs.filter((p) => !gl.getProgramParameter(p.program, gl.LINK_STATUS)).map((p) => p.name); scene.fog = fog;
return out;
"""


def _who() -> dict:
    """What the viewer is told of four animals (``appearance_for_fauna``, as the window asks it for the Fly door)."""
    from src.db.plants import get_connection
    from src.scene_wildlife import appearance_for_fauna
    conn = get_connection()
    try:
        ids = {kind: conn.execute("SELECT id FROM fauna WHERE common_name = ?", (name,)).fetchone()[0]
               for kind, name in (("bee", "Tricoloured Bumble Bee"), ("butterfly", "Canadian Tiger Swallowtail"), ("moth", "White-lined Sphinx"),
                                    ("bird", "American Robin"))}
    finally:
        conn.close()
    return {kind: appearance_for_fauna(i) for kind, i in ids.items()}


@slow("the insect one flies as photographed from the sun, a dozen times over in software")
class TheFlyersShadow(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard(())
        routes["/__yard/row.json"] = json.dumps(_scene(("Blanketflower", "Giant Hyssop"), 3.0, 7)).encode()
        routes["/__yard/who.json"] = json.dumps(_who()).encode()
        routes["/__yard/shade.js"] = _SHADE.encode()
        routes["/__shade.html"] = (_PAGE % ("?memory=15.7", "shade")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__shade.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_it_is_the_insects_own(self):
        """As large, as it lies, and its wings where they are in their stroke: laid over the insect as the sun sees it,
        most of the one is the other, in five ways of flying."""
        for one in self.got["like"]:
            with self.subTest(one["kind"], yaw=one["yaw"], t=one["t"]):
                # (A hawk-moth's wings are narrower than the plates they are painted on, and its shadow is a third too wide.)
                same, off = {"bee": (0.57, 0.08), "butterfly": (0.69, 0.2), "moth": (0.6, 0.42)}[one["kind"]]
                self.assertGreater(one["same"], same)
                self.assertAlmostEqual(one["shade"] / one["body"], 1, delta=off)
                self.assertGreater(one["most"], 0.97, "its body lets no sun through")
                if one["kind"] != "bee":
                    self.assertGreater(one["deep"], 0.8, "and scales let hardly any")
        for kind in ("bee", "butterfly"):
            sizes = [one["shade"] for one in self.got["like"] if one["kind"] == kind]
            self.assertGreater(max(sizes), 1.5 * min(sizes), "the same whichever way it flies: this proves nothing")

    def test_far_off_it_is_wide_and_faint(self):
        """The sun is half a degree across. A bee's shadow is black at half a metre, half gone at one and not to be seen
        at four; a swallowtail's is still half there. What it takes of the light is about the same from anywhere."""
        for kind, least in (("bee", (0.97, 0.9, 0.4, 0.1, 0.0)), ("butterfly", (0.97, 0.97, 0.95, 0.85, 0.35))):
            dark, sums = zip(*self.got["far"][kind])
            with self.subTest(kind):
                self.assertEqual(list(dark), sorted(dark, reverse=True))
                for got, want in zip(dark, least):
                    self.assertGreaterEqual(got, want)
                self.assertLess(max(sums) / min(sums), 1.5)
        self.assertLess(self.got["before"], 0.02, "what is nearer the sun than the insect is in its shade")
        self.assertLess(self.got["far"]["bee"][-1][0], 0.08)
        self.assertLess(self.got["far"]["butterfly"][-1][0], 0.6)

    def test_it_is_in_the_eyes_picture_and_costs_no_drawing(self):
        self.assertGreater(self.got["eye"]["differ"], 300)
        self.assertEqual((self.got["eye"]["calls"], self.got["eye"]["left"]), (0, 0))

    def test_it_is_in_a_soft_picture_too(self):
        """The garden behind what one flies at is drawn without the insect (``softFrame``), and had no shadow in it."""
        self.assertTrue(self.got["soft"]["drew"])
        self.assertGreater(self.got["soft"]["differ"], 300)

    def test_it_does_not_stand_in_its_own_light(self):
        self.assertGreater(self.got["itself"]["dots"], 1000)
        self.assertEqual(self.got["itself"]["differ"], 0)

    def test_it_is_in_no_other_picture(self):
        """Not in one taken by another eye (a plant's photograph for its card), nor in another door."""
        self.assertEqual(self.got["who"], [False, True, False])

    def test_everything_the_sun_lights_knows_of_it(self):
        """Grass, soil, petals, leaves, bark, walls: every look that has the sun in it reads the one list."""
        self.assertGreater(self.got["looks"]["n"], 8)
        self.assertEqual(self.got["looks"]["without"], [])

    def test_an_animal_is_in_the_shade_it_is_in(self):
        """With a board between it and the sun it has the sky's light left and its own little (F590). Until V5.47 it was
        as bright as in the sun."""
        for kind, ((dots, sunny), (same, shaded)) in self.got["shaded"].items():
            with self.subTest(kind):
                self.assertGreater(dots, 1000)
                self.assertAlmostEqual(dots, same, delta=0.01 * dots)
                self.assertTrue(0.15 < shaded / sunny < 0.75, (sunny, shaded))

    def test_no_shader_is_refused(self):
        self.assertEqual((self.got["errors"], self.got["refused"]), (0, []))


if __name__ == "__main__":
    unittest.main()
