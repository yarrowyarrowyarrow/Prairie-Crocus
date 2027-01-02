"""
tests/test_one_wind.py: one wind over the yard, in the real viewer (V5.44, F367;
docs/plans/V5.44-flowers-that-move-in-the-wind.md).

The sum itself is ``tests/test_insect_seats.py``'s, which works out the shader's own
text. Here it is looked at where it is drawn:

* **Everything that grows goes, and the wind's way**: a plant drawn whole, the same one
  as its picture from a distance, and one that has no model of its own. Until V5.44 a far
  plant stood still and the near ones went each its own way.
* **A whole plant and its picture go together**, and as far as the sum says, or a bed
  jumps where one is taken for the other.
* **What is on a plant goes with it.** A flower, its back, its stalk, a berry or a cluster
  that is a thing by itself is told whose it is, where that stands, and how it gives.
* **The grass between them goes too**, and nothing else does.
"""

import json
import math
import pathlib
import sys
import unittest
from datetime import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from tests import _houses as made  # noqa: E402
from tests._support import slow  # noqa: E402
from tests.test_quick_scene import _BUILT, _PAGE, live_yard  # noqa: E402

#: The plants of the yard, two metres apart: ``*`` one that is drawn by rule, as the hundred
#: and more are that do not grow round Edmonton (and the last is one of them). None that
#: runs: a patch is many, each with a beat of its own.
ROW = ("*Prairie Coneflower", "*Giant Hyssop", "Meadow Blazingstar", "Greater Northern Aster", "Canada Wild Rye",
       "*Mountain Hollyhock", "Giant Wild Rye")
SHRUBS = ("*Saskatoon Berry", "Shrubby Cinquefoil", "*Red Osier Dogwood", "*Chokecherry")
#: Two of each kind, for the flowers of a kind are one mesh: a row that holds one of each cannot
#: show that a flower goes as the other plant does. (The last one's hang.)
PAIRS = ("*Prairie Coneflower", "*Giant Hyssop", "*Mountain Hollyhock", "*Purple Avens (Water Avens)")


def _plants(names, step):
    """Features for ``names`` in a row, and who of them is drawn by rule."""
    from src.db.plants import get_all_plants
    ids = {row["common_name"]: row["id"] for row in map(dict, get_all_plants())}
    row = [{"type": "Feature", "geometry": {"type": "Point", "coordinates": list(made.ll((i - (len(names) - 1) / 2) * step, 0))},
            "properties": {"element_type": "plant", "plant_id": ids[name.lstrip("*")], "common_name": name.lstrip("*")}}
           for i, name in enumerate(names)]
    return row, {name[1:] for name in names if name.startswith("*")}


def _scene(names, step, month, *more):
    from src.scene_contract import build_scene
    row, by_rule = _plants(names, step)
    scene = build_scene(made.yard(*row, *more, street=None), year=4, wind=False, when=datetime(2026, month, 15, 15))
    for plant in scene["plants"]:
        if plant["common_name"] in by_rule:
            plant["by_rule"] = True
    scene["wind"] = {"from_deg": 270, "mean_kmh": 25}              # from the west: everything is to go east, which is right in the picture
    return scene


_WIND = _BUILT + r"""
const out = {}, W = 1500, H = 260, gl = renderer.getContext(), P = new THREE.Vector3(), M4 = new THREE.Matrix4();
_bridge = { sceneShown: () => {}, sceneForeseen: () => {} };
permaAdaptHold(); renderer.setAnimationLoop(null); renderer.setPixelRatio(1); renderer.setSize(W, H, false);
const reach = HAND_NEAR.reach.slice(), tris = HAND_NEAR.tris.slice();
const near = (how) => { HAND_NEAR.reach = how === 'whole' ? [0, 1e6, 1e6] : how === 'far' ? [0, 0, 0] : reach.slice(); HAND_NEAR.tris = how === 'whole' ? [0, 1e9, 1e9] : tris.slice(); handNearNow(); woodyPartsNow(); nearBloomsNow(); };
const stand = async (name, detail) => { permaSetQuality(detail); const sc = await get(name); permaSetScene(sc); await until(() => permaModelsReady(), 'its models'); return sc; };
const FAR = 9; const view = () => { look(0, 0.9, 7.2, FAR); };
// The eye stands south of (x, 0) and as high as it looks, `far` away, with `half` metres of the yard to either side in the picture.
const look = (x, up, half, far) => { camera.fov = 2 * Math.atan(H / W * half / far) * 180 / Math.PI; camera.aspect = W / H; camera.near = 0.05; camera.position.set(x, up, far); camera.lookAt(x, up, 0); camera.updateProjectionMatrix(); camera.updateMatrixWorld(true); };
const seen = (time, blowing) => { windUniforms.uTime.value = time; windUniforms.uWindAmp.value = blowing; renderer.render(scene, camera); const px = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); return px; };
const differs = (a, b, i) => Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 36;
// How much of a plant is in each column of the band that is looked at: all that is not there without the plants.
const columns = (px, none, rows) => { const col = new Float64Array(W); for (let j = (H - rows) >> 1; j < (H + rows) >> 1; j++) for (let i = 0; i < W; i++) { const o = 4 * (j * W + i); col[i] += Math.min(120, Math.abs(px[o] - none[o]) + Math.abs(px[o + 1] - none[o + 1]) + Math.abs(px[o + 2] - none[o + 2])); } return col; };
// How many columns to the right `b` is `a` again: where the one laid over the other fits best. (Not where it is on the mean: what leans away dips out of the band.)
const shift = (a, b, most) => { const fit = (d) => { let s = 0; for (let i = Math.max(0, -d); i < Math.min(W, W - d); i++) s += a[i] * b[i + d]; return s; }; let best = -1, at = 0; for (let d = -most; d <= most; d++) { const s = fit(d); if (s > best) { best = s; at = d; } }
  const l = fit(at - 1), r = fit(at + 1), bend = l - 2 * best + r; return best > 0 ? at + (bend ? 0.5 * (l - r) / bend : 0) : null; };

// What the wind's program asks for of a mesh, it is to be given: a thing that is not told whose it is goes as one at the yard's middle does.
const asks = () => {
  const bad = [], rows = {}, dips = {}; let n = 0; scene.updateMatrixWorld(true); renderer.render(scene, camera);
  const plants = lastSceneObj.plants;
  plantsGroup.traverse((m) => {
    if (!m.geometry || !m.material) return; const q = renderer.properties.get(m.material), prog = q && q.currentProgram; if (!prog) return;
    const nod = q.uniforms && q.uniforms.uNod, has = m.geometry.attributes, want = Object.keys(prog.getAttributes()).filter((a) => !/^(instance|gl_)/.test(a)), name = m.userData.part || (_simpleBlooms.includes(m) ? 'simple' : m.type);
    // (Does it go down on the far side as it goes over? All that is of one plant does, or none of it.)
    if (nod && m.visible) { const d = dips[name] = dips[name] || []; if (!d.includes(nod.value)) d.push(nod.value); }
    for (const a of want) if (!has[a] && /^(aHost|aAt)$/.test(a)) bad.push([name, a]);
    if (!has.aHost) return; n++; rows[name] = (rows[name] || 0) + (m.isInstancedMesh ? m.count : has.aHost.count);
    // … and it is its own plant's: where that has its foot, how it is turned and stretched, and how its body gives.
    const own = m.isInstancedMesh ? m.count : has.aHost.count; if (!/hand|part_/.test(name)) for (let i = 0; i < own; i++) {
      const p = plants.find((r) => Math.abs(r.x - has.aHost.getX(i)) < 1e-3 && Math.abs(r.y + has.aHost.getY(i)) < 1e-3); if (!p || (m.userData.pickId && m.userData.pickId[i] !== p.plant_id)) { bad.push([name, 'stands nowhere', i]); continue; }
      // (It stands on that plant, too: none of the others is nearer to it.)
      if (m.isInstancedMesh) { m.getMatrixAt(i, M4); P.setFromMatrixPosition(M4); } else P.fromBufferAttribute(has.position, i);
      const away = (r) => Math.hypot(P.x - r.x, P.z + r.y); if (plants.some((r) => away(r) < away(p) - 1e-6)) { bad.push([p.common_name, name, 'is on another']); continue; }
      const f = bodyOf(p); if (!f) { bad.push([p.common_name, 'has no body']); continue; }
      const off = Math.max(Math.abs(f.sxz - has.aHost.getW(i)), Math.abs(f.gy - has.aAt.getX(i)), Math.abs(1 / f.sy - has.aAt.getY(i)), Math.abs(f.k - has.aAt.getW(i)), 2 * Math.abs(Math.sin((f.rotY - has.aHost.getZ(i)) / 2)));
      if (!(off < 1e-3)) bad.push([p.common_name, name, 'off by ' + off.toFixed(4)]);
    }
  });
  return { bad: [...new Set(bad.map(String))].slice(0, 12), n, rows, dips };
};
// The body a plant is drawn with by rule, read off the scene: its row's place, turn and stretch, and its material's give.
const bodyOf = (p) => { let got = null; const m4 = new THREE.Matrix4(), pos = new THREE.Vector3(), turn = new THREE.Quaternion(), big = new THREE.Vector3(), e = new THREE.Euler();
  plantsGroup.traverse((m) => { if (got || !m.isInstancedMesh || m.userData.part || _simpleBlooms.includes(m) || !(m.userData.pickId || []).includes(p.plant_id) || !(m.material.userData.sway > 0)) return;
    for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, m4); m4.decompose(pos, turn, big); if (m.userData.pickId[i] === p.plant_id && Math.hypot(pos.x - p.x, pos.z + p.y) < 1e-3) { e.setFromQuaternion(turn, 'YXZ'); got = { gy: pos.y, sxz: big.x, sy: big.y, rotY: e.y, k: m.material.userData.sway }; return; } } });
  return got; };

// ── a row of herbs, in July ──
const T = [3.1, 7.7, 12.4], BLOWS = 2, STEPS = 6;
const sc = await stand('row', 2); view(); near('whole');
out.asks = { whole: asks() };
out.row = sc.plants.map((p) => ({ name: p.common_name, by_rule: !!swayFrame(p), h: p.height_m, whole: [], far: [], sum: [] })); out.stirs = 0;
const HALF = 1.1, perM = W / 2 / HALF;
sc.plants.forEach((p, k) => {
  const r = out.row[k], f = swayFrame(p) || { k: HAND_WIND, sxz: 1 }, rows = Math.round(0.12 * p.height_m * perM); look(p.x, 0.86 * p.height_m, HALF, 6);
  plantsGroup.visible = false; const none = seen(0, 0); plantsGroup.visible = true;
  for (const how of r.by_rule ? ['whole'] : ['whole', 'far']) {      // (one drawn by rule is the same at any distance)
    near(how); const calm = seen(0, 0), still = seen(40, 0); for (let i = 0; i < W * H; i++) if (differs(calm, still, 4 * i)) out.stirs++;
    // The wind comes up in steps, each so small that no stem can be taken for the next one.
    const was = columns(calm, none, rows); for (const t of T) { let over = 0, last = was; for (let i = 1; i <= STEPS; i++) { const now = columns(seen(t, BLOWS * i / STEPS), none, rows), d = shift(last, now, Math.round(0.1 * perM)); over += d === null ? NaN : d; last = now; } r[how].push(isNaN(over) ? null : over / perM); }
  }
  for (const t of T) { windUniforms.uTime.value = t; windUniforms.uWindAmp.value = BLOWS; r.sum.push(swayNow(0.86 * (swayFrame(p) ? 1 : p.height_m), 0, 0, f.k, p.x, -p.y) * f.sxz); }
});
view(); near();
plantsGroup.visible = false; const none = seen(0, 0); plantsGroup.visible = true;
// … and nothing else does: the yard without its plants.
{ plantsGroup.visible = false; const px = seen(T[1], BLOWS); let n = 0; for (let i = 0; i < W * H; i++) if (differs(px, none, 4 * i)) n++; out.ground = n; plantsGroup.visible = true; }
out.asks.far = asks();
for (const q of [1, 0]) { await stand('row', q); view(); near(); out.asks['detail ' + q] = asks(); }
await stand('pairs', 2); view(); near(); out.asks.pairs = asks();

// ── shrubs in blossom and in fruit, and grass let grow ──
for (const name of ['june', 'august']) {
  await stand(name, 2); view(); near(); out.asks[name] = asks();
  // … and with the eye beside a cluster, whose flowers are then there one by one (15h-clusters.js).
  const m = plantsGroup.children.find((o) => o.userData.part === 'bloom_card'); if (!m) continue;
  const at4 = new THREE.Matrix4(); m.getMatrixAt(0, at4); P.setFromMatrixPosition(at4); camera.position.copy(P).add(new THREE.Vector3(0.15, 0.05, 0.3)); camera.lookAt(P); camera.updateMatrixWorld(true); near(); out.asks[name + ', close'] = asks();
}
await stand('august', 0); view(); near(); out.asks['august, flat'] = asks();
await stand('august', 2); view(); near();
// The eye is over the meadow: how much of the picture is another than in still air, and how much by the blades at its feet alone.
const meadow = (blowing) => { const a = seen(3.1, 0), b = seen(9.4, blowing); let n = 0; for (let i = 0; i < W * H; i++) if (differs(a, b, 4 * i)) n++; return n / (W * H); };
camera.fov = 40; camera.position.set(0, 0.9, 12.5); camera.lookAt(0, 0.2, 9.2); camera.updateProjectionMatrix(); camera.updateMatrixWorld(true); bladesNow();
const bunches = []; scene.traverse((o) => { if (/^tufts:/.test(o.name)) bunches.push(o); });
out.meadow = { blown: meadow(BLOWS), still: meadow(0), bunches: bunches.length }; for (const o of bunches) o.visible = false; out.meadow.blades = meadow(BLOWS); for (const o of bunches) o.visible = true;
{ const feet = scene.getObjectByName('blades'); feet.visible = false; out.meadow.bunched = meadow(BLOWS); feet.visible = true; }
// Each bunch is one card, and its four corners go as one: each says where its foot is, and how high over it that corner stands.
{ const g = bunches[0].geometry.attributes, foot = (i) => [g.position.getX(i) - g.aTan.getX(i) * g.uv.getY(i), g.position.getZ(i) - g.aTan.getZ(i) * g.uv.getY(i)]; let apart = 0, low = 0, high = 9, wrong = 0;
  for (let i = 0; i < g.position.count; i += 4) { const f = foot(i); for (let k = 1; k < 4; k++) { const q = foot(i + k); apart = Math.max(apart, Math.hypot(q[0] - f[0], q[1] - f[1])); } low = Math.max(low, g.uv.getX(i), g.uv.getX(i + 1)); high = Math.min(high, g.uv.getX(i + 2), g.uv.getX(i + 3));
    wrong = Math.max(wrong, Math.abs(g.position.getY(i + 3) - g.position.getY(i) - g.uv.getX(i + 3)), Math.abs(g.position.getY(i + 2) - g.position.getY(i + 1) - g.uv.getX(i + 2))); }
  Object.assign(out.meadow, { apart, low, high, wrong, cards: g.position.count / 4 }); }
return out;
"""


@slow("a row of plants whole and from a distance, in still air and in a wind, in the viewer")
class OneWind(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard(())
        meadow = made.area("remnant", made.box(-6, -14, 6, -7))
        for name, *what in (("row", ROW, 2.0, 7), ("pairs", PAIRS * 2, 1.5, 7), ("june", SHRUBS * 2, 4.5, 6, meadow),
                            ("august", SHRUBS * 2, 4.5, 8, meadow)):
            routes[f"/__yard/{name}.json"] = json.dumps(_scene(*what)).encode()
        routes["/__yard/wind.js"] = _WIND.encode()
        routes["/__wind.html"] = (_PAGE % ("?memory=15.7", "wind")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__wind.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def _each(self):
        """(name and moment, how it was drawn, metres it was over, metres the sum says)."""
        for row in self.got["row"]:
            for how in ("whole", "far"):
                for k, over in enumerate(row[how]):
                    yield f"{row['name']}, {how}, the {k + 1}. moment", how, over, row["sum"][k]

    def test_as_far_as_the_sum_says_and_the_winds_way(self):
        """A west wind: to the east, near and far, with a model of its own or without. ``swayNow``, by which
        an insect sits on it, says how far."""
        seen = list(self._each())
        self.assertEqual(len(seen), 3 * (7 + 3))
        self.assertGreater(max(said for *_, said in seen), 0.25, "too little wind to say anything of")
        for what, _how, over, said in seen:
            with self.subTest(what):
                self.assertIsNotNone(over, "it was not seen at all")
                self.assertGreater(said, 0)
                self.assertAlmostEqual(over, said, delta=0.015 + 0.15 * said)

    def test_a_plant_and_its_picture_go_together(self):
        """Until V5.44 a plant swayed while it was near and stood still from five metres on."""
        pairs = [(row["name"], *pair) for row in self.got["row"] if row["far"] for pair in zip(row["whole"], row["far"])]
        self.assertEqual(len(pairs), 9)
        for name, whole, far in pairs:
            with self.subTest(name):
                self.assertAlmostEqual(whole, far, delta=0.015 + 0.05 * whole)

    def test_in_still_air_nothing_moves(self):
        self.assertEqual(self.got["stirs"], 0)
        self.assertEqual(self.got["ground"], 0, "the yard itself went with the wind")

    def test_a_thing_on_a_plant_is_told_whose_it_is(self):
        """Where that plant has its foot, how it is turned and stretched, and how its body gives: with another
        number in one of them a flower leaves its stem as soon as a wind comes up."""
        kinds = set()
        for when, got in self.got["asks"].items():
            with self.subTest(when):
                self.assertEqual(got["bad"], [])
                self.assertGreater(got["n"], 0)
            kinds |= set(got["rows"])
        self.assertIn("floret_stalk", self.got["asks"]["pairs"]["rows"], "no flower that hangs among them")
        self.assertLessEqual({"simple", "floret", "flower_back", "flower_stalk", "bloom_card", "bloom_near", "fruit_card", "Points",
                              "part_picture"}, kinds, "one of them was not in any of the pictures")

    def test_a_plant_dips_whole_or_not_at_all(self):
        """One made by hand goes down on the far side as it goes over (``_windBends``, ``uNod``): every part
        of it, and its picture from a distance. What is drawn by rule does not, nor what it carries."""
        dips = {}
        for got in self.got["asks"].values():
            for part, how in got["dips"].items():
                dips.setdefault(part, set()).update(how)
        by_hand = {part for part in dips if part.startswith("hand")}
        self.assertLessEqual({"hand_leaf", "hand_pig", "hand_card"}, by_hand, "one of them was in no picture")
        self.assertEqual({part: how for part, how in dips.items() if how != {1 if part in by_hand else 0}}, {})

    def test_the_grass_between_them_goes_too(self):
        meadow = self.got["meadow"]
        self.assertEqual(meadow["still"], 0)
        self.assertGreater(meadow["blown"], 0.2, "a meadow that stands like wire in a wind")
        self.assertGreater(meadow["bunched"], 0.1, "the blades at one's feet go and the bunches stand like wire")
        self.assertGreater(meadow["blades"], 0.02, "the blades at one's feet stand like wire")
        self.assertGreater(meadow["cards"], 100)
        self.assertLess(meadow["apart"], 1e-4, "the corners of one bunch go by other feet: it is pulled askew")
        self.assertEqual(meadow["low"], 0, "a foot that leaves the ground")
        self.assertGreater(meadow["high"], 0.03)
        self.assertLess(meadow["wrong"], 1e-5, "a corner says another height than it stands at")


if __name__ == "__main__":
    unittest.main()
