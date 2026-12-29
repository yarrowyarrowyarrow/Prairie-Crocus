"""
tests/test_yard_things.py — the things that stand in a yard, as models (V5.12,
F431; docs/plans/V5.12-the-yards-things-made-real.md).

The owner, 28 December 2026: "I want the features to be improved in realism".
``tools/yard_things`` makes the files under ``html/assets/things`` and
``html/scene3d/02m-things.js`` draws them. No test can say that a bench looks
real (the plan has the marks of people who had not built it). What one can say:

* every file the viewer asks for is there, in the budget, and wears looks that
  are there too;
* each is as long, as wide and as tall as the catalogue and the shade map say
  (``src/db/structures.py``, ``src/scene_structures.py``): what the map draws,
  what casts a shadow on it and what stands in the 3D are one thing;
* each point knows how much of the sky it sees, or every corner would be as
  bright as a table top;
* the viewer turns, stretches and hangs them as it is told, and draws what it
  drew before where they are not there.
"""

import json
import math
import os
import pathlib
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import scene_structures as SS  # noqa: E402
from src.db.structures import get_structure  # noqa: E402
from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_THINGS = _ROOT / "html" / "assets" / "things"
_CHUNK = _ROOT / "html" / "scene3d" / "02m-things.js"
_THREE = (_ROOT / "html" / "vendor" / "three" / "three.core.js").as_uri()

#: Not in the catalogue: a set of stones that rock gardens and walls are laid with.
SETS = ("rocks",)


def _told() -> dict:
    return json.loads((_THINGS / "things.json").read_text(encoding="utf-8"))


def _glb(name: str) -> tuple:
    """``(document, binary)`` of one model."""
    data = (_THINGS / f"{name}.glb").read_bytes()
    n = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + n]), data[20 + n + 8:]


def _box(name: str, over: float = None) -> tuple:
    """Its least and most along x, y and z, in metres: of all of it, or of what
    of it is higher than ``over``."""
    doc, data = _glb(name)
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for node in doc["nodes"]:
        prim = doc["meshes"][node["mesh"]]["primitives"][0]
        acc = doc["accessors"][prim["attributes"]["POSITION"]]
        by = [s / 32767.0 for s in node["scale"]]
        at = node["translation"]
        if over is None:
            points = (acc["min"], acc["max"])
        else:
            view = doc["bufferViews"][acc["bufferView"]]
            start, step = view.get("byteOffset", 0) + acc.get("byteOffset", 0), view.get("byteStride", 6)
            points = [p for p in (struct.unpack_from("<3h", data, start + i * step) for i in range(acc["count"]))
                      if at[1] + p[1] * by[1] > over]
        for p in points:
            for k in range(3):
                lo[k] = min(lo[k], at[k] + p[k] * by[k])
                hi[k] = max(hi[k], at[k] + p[k] * by[k])
    return lo, hi


class TheFiles(unittest.TestCase):

    def test_every_thing_and_every_look_is_there_and_nothing_else(self):
        told = _told()
        want = {"things.json"} | {f"{k}.glb" for k in told["things"]}
        for look in told["looks"]:
            want |= {f"{look}.webp", f"{look}_n.jpg"}
        self.assertEqual({p.name for p in _THINGS.iterdir()}, want)

    def test_each_wears_looks_that_are_there(self):
        looks = set(_told()["looks"])
        for name in _told()["things"]:
            doc, _ = _glb(name)
            for node in doc["nodes"]:
                self.assertIn(node["extras"]["look"], looks, name)

    def test_they_are_light_enough_to_load(self):
        """The installers carry them, and a graphics card holds the sheets."""
        total = sum(p.stat().st_size for p in _THINGS.iterdir())
        self.assertLess(total, 16e6)
        for name in _told()["things"]:
            doc, binary = _glb(name)
            faces = sum(doc["accessors"][m["primitives"][0]["indices"]]["count"]
                        for m in doc["meshes"]) // 3
            with self.subTest(thing=name, faces=faces):
                self.assertLess(faces, 36000)
                self.assertLess(len(binary), 1.2e6)

    def test_nothing_in_them_is_from_anybody_else(self):
        """Made by arithmetic, as the tool's README says: a file with an
        author in it would need its licence beside it."""
        for name in _told()["things"]:
            asset = _glb(name)[0]["asset"]
            self.assertEqual(asset["generator"], "Prairie Crocus tools/yard_things")
            self.assertNotIn("copyright", asset)

    def test_a_corner_is_darker_than_a_top(self):
        """A colour's fourth number is how much of the sky that point sees."""
        for name in _told()["things"]:
            if name in SETS:                       # shaded by where they are laid
                continue
            doc, binary = _glb(name)
            least, most = 255, 0
            for mesh in doc["meshes"]:
                acc = doc["accessors"][mesh["primitives"][0]["attributes"]["COLOR_0"]]
                at = doc["bufferViews"][acc["bufferView"]]["byteOffset"]
                sees = binary[at + 3:at + 4 * acc["count"]:4]
                least, most = min(least, min(sees)), max(most, max(sees))
            with self.subTest(thing=name):
                self.assertLess(least, 90)
                self.assertGreater(most, 235)


class TheirSizes(unittest.TestCase):

    def test_they_are_the_catalogues(self):
        for name, spec in _told()["things"].items():
            if name in SETS:
                continue
            of = get_structure(name)
            with self.subTest(thing=name):
                self.assertIsNotNone(of)
                if spec["scale"] != "wall":
                    self.assertEqual(spec["size_m"], of["size_m"])
                    if "width_m" in spec:
                        self.assertEqual(spec["width_m"], of["width_m"])

    def test_the_shade_map_casts_them_at_the_height_they_are_drawn(self):
        for name, spec in _told()["things"].items():
            if name in SETS or spec["scale"] == "wall":
                continue
            with self.subTest(thing=name):
                self.assertAlmostEqual(
                    SS.drawn_height({"struct_def": get_structure(name)}),
                    spec["height_m"])

    def test_each_is_as_tall_as_it_says(self):
        for name, spec in _told()["things"].items():
            if name in SETS or name == "downspout":     # a pipe as long as its wall: the viewer draws it out
                continue
            lo, hi = _box(name)
            with self.subTest(thing=name, top=round(hi[1], 3)):
                self.assertAlmostEqual(hi[1], spec["height_m"],
                                       delta=0.04 * spec["height_m"] + 0.01)

    def test_each_stands_on_the_ground_inside_its_footprint(self):
        for name, spec in _told()["things"].items():
            if name in SETS or spec["scale"] == "wall":
                continue
            (left, low, _), (right, _, _) = _box(name)
            lo, hi = _box(name, over=0.06)
            wide = spec.get("width_m", spec["size_m"])
            with self.subTest(thing=name, lo=lo, hi=hi):
                self.assertLessEqual(low, 0.005, "it hangs over the ground")
                # (What stands on posts goes down as far as it says, for a yard that slopes.)
                self.assertGreater(low, -max(0.12, spec.get("feet_m", 0) + 0.005), "it is in the ground")
                # (A barrel's hose lies along the wall, a step from it and no more.)
                self.assertLess(max(right - hi[0], lo[0] - left), 0.5)
                # Bark and leaves lie a little past what is measured.
                self.assertLess(hi[0] - lo[0], spec["size_m"] * 1.18)
                self.assertLess(hi[2] - lo[2], wide * 1.35)
                self.assertGreater(hi[0] - lo[0], spec["size_m"] * 0.45)

    def test_what_hangs_on_a_wall_stands_out_from_it(self):
        """Its front is toward +z and the wall is at z = 0."""
        for name in ("door", "downspout", "spigot"):
            lo, hi = _box(name)
            with self.subTest(thing=name):
                self.assertGreater(hi[2], 0.05)
                self.assertGreater(lo[2], -0.1, "it goes through the wall")


#: The viewer's own chunk under Node, with made-up models: a box for each part.
_VIEWER = """
(async () => {
const THREE = await import(%s);
globalThis.THREE = THREE;
const QUALITY = 2, SNOW_ON = { value: 0 }, skyU = { uZenith: {}, uHorizon: {} };
let lastTerrain = null;
const terrainHeightAt = () => 0, groundHeightAt = () => 0, thingFoot = () => 0;
const mulberry32 = (a) => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
let eave = null; const _eaveOver = () => eave;
%s
// A part a metre each way, from its own middle, or from `lo` to `hi`.
function part(look, group, lo, hi) {
  const g = new THREE.BoxGeometry(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]); g.translate((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2);
  const n = g.attributes.position.count;
  return { look, group, n, pos: new Float32Array(g.attributes.position.array), nor: new Float32Array(g.attributes.normal.array), uv: new Float32Array(g.attributes.uv.array), col: new Uint8Array(4 * n).fill(255), idx: new Uint32Array(g.index.array) };
}
function extent(list) {
  const b = new THREE.Box3(), v = new THREE.Vector3();
  for (const t of list) for (let i = 0; i < t.part.n; i++) b.expandByPoint(v.fromArray(t.part.pos, 3 * i).applyMatrix4(t.at));
  return { min: b.min.toArray(), max: b.max.toArray() };
}
%s
})().catch((e) => { console.error(e); process.exit(1); });
"""


@skip_without_node
class TheViewerDrawsThem(unittest.TestCase):

    def _run(self, body: str):
        return run_node(_VIEWER % (json.dumps(_THREE),
                                   _CHUNK.read_text(encoding="utf-8"), body))

    def test_nothing_is_drawn_with_what_is_not_there(self):
        """No file, or one of them missing: null, and buildStructures goes on
        to what it drew before."""
        self.assertEqual(self._run("""
const none = thingFor({ struct_id: 'bench', x: 0, y: 0 });
THINGS.told = { looks: {}, things: { bench: { size_m: 1.8, width_m: 0.6, height_m: 0.85, scale: 'bench' } } };
console.log(JSON.stringify([none, thingFor({ struct_id: 'bench', x: 0, y: 0 }), thingFor({ struct_id: 'pond', x: 0, y: 0 }), thingFor(null)]));"""),
                         [None, None, None, None])

    def test_its_long_side_runs_along_its_bearing(self):
        out = self._run("""
THINGS.told = { looks: {}, things: { native_bee_log: { size_m: 1.2, width_m: 0.4, height_m: 0.45, scale: 'uniform' } } };
THINGS.made.set('native_bee_log', [part('bark', '', [-0.6, 0, -0.2], [0.6, 0.45, 0.2])]);
console.log(JSON.stringify([0, 90].map((b) => extent(thingFor({ struct_id: 'native_bee_log', x: 5, y: 7, size_m: 1.2, width_m: 0.4, bearing_deg: b })))));""")
        for box, along in zip(out, (2, 0)):          # north is -z, east +x
            across = 2 - along
            self.assertAlmostEqual(box["max"][along] - box["min"][along], 1.2, places=5)
            self.assertAlmostEqual(box["max"][across] - box["min"][across], 0.4, places=5)
            self.assertAlmostEqual((box["max"][0] + box["min"][0]) / 2, 5, places=5)
            self.assertAlmostEqual((box["max"][2] + box["min"][2]) / 2, -7, places=5)

    def test_a_long_bench_has_long_slats_and_the_same_iron(self):
        out = self._run("""
THINGS.told = { looks: {}, things: { bench: { size_m: 1.8, width_m: 0.6, height_m: 0.85, scale: 'bench' } } };
THINGS.made.set('bench', [part('slat', 'slats', [-0.9, 0.4, -0.3], [0.9, 0.45, 0.3]), part('iron', 'left', [-0.85, 0, -0.3], [-0.75, 0.85, 0.3]), part('iron', 'right', [0.75, 0, -0.3], [0.85, 0.85, 0.3]), part('iron', 'third', [-0.05, 0, -0.3], [0.05, 0.6, 0.3])]);
const wide = (l) => l.map((t) => { const e = extent([t]); return [t.part.group, e.max[0] - e.min[0], (e.max[0] + e.min[0]) / 2, e.max[1]]; });
console.log(JSON.stringify([1.8, 2.8].map((L) => wide(thingFor({ struct_id: 'bench', x: 0, y: 0, size_m: L, width_m: 0.6, bearing_deg: 90 })))));""")
        short, long_ = ({r[0]: r[1:] for r in rows} for rows in out)
        self.assertEqual(sorted(short), ["left", "right", "slats"])
        self.assertEqual(sorted(long_), ["left", "right", "slats", "third"])
        self.assertAlmostEqual(short["slats"][0], 1.8, places=5)
        self.assertAlmostEqual(long_["slats"][0], 2.8, places=5)
        for side in ("left", "right"):
            self.assertAlmostEqual(long_[side][0], short[side][0], places=5, msg="its iron is stretched")
            self.assertAlmostEqual(abs(long_[side][1]) - abs(short[side][1]), 0.5, places=5)

    def test_a_wider_fire_ring_is_no_taller(self):
        out = self._run("""
THINGS.told = { looks: {}, things: { fire_pit: { size_m: 2, height_m: 0.45, scale: 'wide' }, snag: { size_m: 1, height_m: 3.5, scale: 'uniform' } } };
THINGS.made.set('fire_pit', [part('rust', '', [-0.5, 0, -0.5], [0.5, 0.45, 0.5])]); THINGS.made.set('snag', [part('bare', '', [-0.3, 0, -0.3], [0.3, 3.5, 0.3])]);
console.log(JSON.stringify([extent(thingFor({ struct_id: 'fire_pit', x: 0, y: 0, size_m: 4 })), extent(thingFor({ struct_id: 'snag', x: 0, y: 0, size_m: 2 }))]));""")
        pit, snag = out
        self.assertAlmostEqual(pit["max"][0] - pit["min"][0], 2.0, places=5)
        self.assertAlmostEqual(pit["max"][1] - pit["min"][1], 0.45, places=5)
        self.assertAlmostEqual(snag["max"][1] - snag["min"][1], 7.0, places=5)
        for one in (pit, snag):                     # sunk in a little, and never over the ground
            self.assertTrue(-0.01 <= one["min"][1] <= 0, one["min"][1])

    def test_a_downspout_reaches_the_trough_over_it(self):
        """V4.15: up to the eavestrough on its wall, or three quarters of the
        way where the wall has none."""
        out = self._run("""
THINGS.told = { looks: {}, things: { downspout: { size_m: 0.3, width_m: 0.6, height_m: 1.7, scale: 'wall' } } };
THINGS.made.set('downspout', [part('zinc', 'pipe', [-0.04, 0.27, 0], [0.04, 1.27, 0.06]), part('zinc', 'foot', [-0.04, 0, 0], [0.04, 0.27, 0.3]), part('zinc', 'head', [-0.04, 0, 0], [0.04, 0.42, 0.45]), part('zinc', 'strap', [-0.06, 0, 0], [0.06, 0.03, 0.07])]);
const s = { struct_id: 'downspout', x: 0, y: 0, width_m: 0.6, facing_deg: 180, on_wall: true, wall_h_m: 4 };
const bare = thingFor(s); eave = { h: 3.2, d: 0.45 }; const under = thingFor(s);
console.log(JSON.stringify([extent(bare), extent(under), bare.filter((t) => t.part.group === 'head').length, under.filter((t) => t.part.group === 'strap').length]));""")
        bare, under, heads, straps = out
        self.assertAlmostEqual(bare["max"][1], 3.0, places=5)
        self.assertEqual(heads, 0, "a bend under a trough that is not there")
        self.assertAlmostEqual(under["max"][1], 3.18, places=5)
        self.assertGreaterEqual(straps, 2)
        # Facing south, out from the wall is +z.
        self.assertGreater(bare["max"][2], 0)

    def test_a_yard_of_one_look_is_one_drawing(self):
        """F400: what keeps a graphics card waiting is how many drawings there
        are; and each still knows whose every stretch of it is."""
        out = self._run("""
THINGS.told = { looks: { bark: {}, cut: {} }, things: { native_bee_log: { size_m: 1.2, height_m: 0.45, scale: 'uniform' } } };
THINGS.made.set('native_bee_log', [part('bark', '', [-0.6, 0, -0.2], [0.6, 0.4, 0.2]), part('cut', '', [-0.61, 0, -0.2], [-0.6, 0.4, 0.2])]);
THINGS.mats = { bark: new THREE.MeshBasicMaterial(), cut: new THREE.MeshBasicMaterial() };
const group = new THREE.Group(), all = [0, 3, 6].flatMap((x) => thingFor({ struct_id: 'native_bee_log', x, y: 0, size_m: 1.2 }));
thingsJoined(group, all);
console.log(JSON.stringify(group.children.map((m) => [m.name, m.geometry.attributes.position.count, m.userData.areas.map((a) => [a.id, a.from, a.to])])));""")
        self.assertEqual([m[0] for m in out], ["thing:bark", "thing:cut"])
        for _name, count, areas in out:
            self.assertEqual([a[0] for a in areas], ["native_bee_log"] * 3)
            self.assertEqual((areas[0][1], areas[-1][2]), (0, count))


class TheWiring(unittest.TestCase):

    def test_the_viewer_asks_for_them_first(self):
        flowers = (_ROOT / "html/scene3d/05-flowers.js").read_text(encoding="utf-8")
        body = flowers[flowers.index("function buildStructures("):]
        self.assertLess(body.index("thingFor(s)"), body.index("furnitureFor(s)"))

    def test_a_rebuild_keeps_what_they_wear(self):
        """A look is made once for the session: thrown away with a scene, each
        month would unpack a dozen pictures again."""
        flowers = (_ROOT / "html/scene3d/05-flowers.js").read_text(encoding="utf-8")
        kept = flowers[flowers.index("function buildersKeep"):]
        kept = kept[:kept.index("\n}\n")]
        for shared in ("thingsShared()", "bladesShared()", "looseShared()"):
            self.assertIn(shared, kept)


if __name__ == "__main__":
    unittest.main()
