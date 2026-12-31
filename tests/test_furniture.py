"""
tests/test_furniture.py — a bench and the fire pit, drawn by the viewer
(V4.29, F345 and F348).

The owner, on the park: "The benches looking proper as well as making the
fire ring [an] actual metal fire pit would elevate the design."
``html/scene3d/02e-furniture.js`` draws both from plain solids; this module
holds its sizes to ``src/scene_structures.VIEWER_DRAWN`` (what the shade map
casts at) and to the catalogue, builds both under Node with the vendored
three.js to measure them, and checks that the map's heavier edge, a bench's
back, is the side the 3D bench turns away from. The look itself was judged in
the real viewer (the plan's pictures).
"""

import json
import math
import os
import pathlib
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import scene_structures as SS  # noqa: E402
from src import yard_kinds as Y  # noqa: E402
from src.db.structures import get_structure, size_range  # noqa: E402
from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_HTML = _ROOT / "html"
_FURNITURE = _HTML / "scene3d" / "02e-furniture.js"
_THREE = (_HTML / "vendor" / "three" / "three.core.js").as_uri()


def _text(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def _cut(path, start, end):
    """The text of ``path`` from ``start`` up to, not including, ``end``."""
    code = _text(path)
    i = code.index(start)
    return code[i:code.index(end, i)]


def _with_three(body):
    """A Node script: the vendored three.js as ``THREE``, the furniture chunk
    word for word, then ``body``, which prints its answer."""
    return ("(async () => {\nconst THREE = await import(%s);\n%s\n%s\n})()"
            ".catch((e) => { console.error(e); process.exit(1); });"
            % (json.dumps(_THREE), _text(_FURNITURE), body))


#: The extent of a built object along x, y and z, and what it is made of.
_MEASURE = """
function measure(g) {
  g.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(g);
  const parts = {};
  g.traverse((o) => {
    if (!o.isMesh) return;
    const p = parts[o.name] || (parts[o.name] = { n: 0, metal: 0 });
    p.n += 1; p.metal = Math.max(p.metal, o.material.metalness || 0);
  });
  return { min: box.min.toArray(), max: box.max.toArray(), parts };
}
"""


class TheSizesAreOne(unittest.TestCase):
    """Three places say how big a bench and the fire pit are: the catalogue
    (what the map draws), VIEWER_DRAWN (what the shade map casts at) and the
    viewer's FURNITURE. They must agree."""

    @skip_without_node
    def test_the_viewer_draws_at_viewer_drawns_sizes(self):
        js = run_node(_cut(_FURNITURE, "const FURNITURE = {", "// One solid")
                      + "console.log(JSON.stringify(FURNITURE));")
        self.assertEqual(sorted(js), sorted(SS.VIEWER_DRAWN))
        for sid, spec in SS.VIEWER_DRAWN.items():
            for key, value in spec.items():
                if key == "scale_mode":
                    continue
                self.assertAlmostEqual(js[sid][key], value, msg=f"{sid}.{key}")

    def test_the_catalogue_places_them_at_the_same_size(self):
        for sid, spec in SS.VIEWER_DRAWN.items():
            sd = get_structure(sid)
            self.assertIsNotNone(sd, sid)
            self.assertAlmostEqual(sd["size_m"], spec["size_m"], msg=sid)
            if "width_m" in spec:
                self.assertAlmostEqual(sd["width_m"], spec["width_m"], msg=sid)
            lo, hi = size_range(sid)
            self.assertLessEqual(lo, spec["size_m"])
            self.assertLessEqual(spec["size_m"], hi)

    def test_they_have_no_model_to_drift_from(self):
        """Drawn by the viewer, so no Blender model of either is shipped: a
        stale model would be what a build without this chunk drew."""
        manifest = json.loads(_text(_HTML / "assets" / "models" / "manifest.json"))
        for sid in SS.VIEWER_DRAWN:
            self.assertNotIn(sid, manifest.get("structures", {}))
            self.assertFalse((_HTML / "assets" / "models" / f"struct_{sid}.glb").exists(),
                             sid)

    def test_the_shade_map_casts_them_at_their_drawn_height(self):
        for sid, spec in SS.VIEWER_DRAWN.items():
            props = {"struct_id": sid, "struct_def": {"id": sid, "size_m": spec["size_m"]}}
            self.assertAlmostEqual(SS.drawn_height(props), spec["height_m"], msg=sid)


@skip_without_node
class TheBench(unittest.TestCase):

    def _bench(self, size=None, width=None, bearing=None):
        s = {"struct_id": "bench", "x": 0, "y": 0}
        if size is not None:
            s["size_m"] = size
        if width is not None:
            s["width_m"] = width
        if bearing is not None:
            s["bearing_deg"] = bearing
        return run_node(_with_three(_MEASURE + "console.log(JSON.stringify("
                                    "measure(furnitureFor(%s))));" % json.dumps(s)))

    def test_it_stands_at_the_catalogues_size(self):
        spec = SS.VIEWER_DRAWN["bench"]
        m = self._bench(spec["size_m"], spec["width_m"])
        size = [hi - lo for lo, hi in zip(m["min"], m["max"])]
        self.assertAlmostEqual(m["min"][1], 0.0, places=3, msg="on the ground")
        self.assertAlmostEqual(size[1], spec["height_m"], delta=0.01, msg="the back's top")
        self.assertAlmostEqual(size[0], spec["size_m"], delta=0.01, msg="its length")
        self.assertLessEqual(size[2], spec["width_m"] + 1e-6, "within its footprint")
        self.assertGreater(size[2], spec["width_m"] * 0.8)

    def test_it_is_a_seat_and_a_back_on_steel_frames(self):
        m = self._bench()
        self.assertEqual(m["parts"]["seat"]["n"], 4)
        self.assertEqual(m["parts"]["back"]["n"], 3)
        self.assertGreater(m["parts"]["frame"]["metal"], 0.5)
        self.assertEqual(m["parts"]["seat"]["metal"], 0)

    def test_a_long_bench_gets_a_middle_frame_without_an_arm(self):
        short = self._bench(1.8)["parts"]["frame"]["n"]
        long_ = self._bench(2.8)["parts"]["frame"]["n"]
        self.assertEqual(short, 2 * 5)            # two ends: legs, rail, arm
        self.assertEqual(long_, short + 3)         # and a middle: legs, rail

    def test_a_long_bench_is_drawn_long(self):
        m = self._bench(2.8)
        self.assertAlmostEqual(m["max"][0] - m["min"][0], 2.8, delta=0.01)


@skip_without_node
class TheWayItFaces(unittest.TestCase):
    """A bench's long side runs along its bearing and it faces the bearing's
    right, away from the back the map draws heavier."""

    def test_its_front_is_to_the_right_of_its_bearing(self):
        bearings = [0, 45, 90, 135, 200, 300]
        out = run_node(_with_three("""
const fronts = %s.map((b) => {
  const g = furnitureFor({ struct_id: 'bench', bearing_deg: b });
  g.updateMatrixWorld(true);
  const f = new THREE.Vector3(0, 0, 1).applyQuaternion(g.quaternion);
  const along = new THREE.Vector3(1, 0, 0).applyQuaternion(g.quaternion);
  return [f.x, -f.z, along.x, -along.z];        // east, north
});
console.log(JSON.stringify(fronts));""" % json.dumps(bearings)))
        for b, (fe, fn, ae, an) in zip(bearings, out):
            face = math.radians(b + 90)
            self.assertAlmostEqual(fe, math.sin(face), places=6, msg=b)
            self.assertAlmostEqual(fn, math.cos(face), places=6, msg=b)
            self.assertAlmostEqual(ae, math.sin(math.radians(b)), places=6, msg=b)
            self.assertAlmostEqual(an, math.cos(math.radians(b)), places=6, msg=b)

    def test_the_maps_heavier_edge_is_its_back(self):
        """05b-yard.js draws the long edge on the bearing's left heavier: the
        3D bench faces away from it."""
        yard = _HTML / "map" / "05b-yard.js"
        code = (_cut(yard, "function _structureCorners(", "var _hoverObject")
                + _cut(yard, "function _backEdge(st)", "// Turn an object"))
        bearings = [0, 30, 90, 160, 270]
        out = run_node(code + """
const lat = 53.5, lng = -113.5, kx = 111320 * Math.cos(lat * Math.PI / 180);
console.log(JSON.stringify(%s.map((b) => {
  const e = _backEdge({ lat, lng, sizeM: 1.8, widthM: 0.6, bearing: b });
  const mid = [(e[0][0] + e[1][0]) / 2, (e[0][1] + e[1][1]) / 2];
  const len = Math.hypot((e[0][0] - e[1][0]) * 111320, (e[0][1] - e[1][1]) * kx);
  return [(mid[1] - lng) * kx, (mid[0] - lat) * 111320, len];
})));""" % json.dumps(bearings))
        for b, (east, north, length) in zip(bearings, out):
            self.assertAlmostEqual(length, 1.8, places=3, msg="the long edge")
            left = math.radians(b - 90)
            self.assertAlmostEqual(east, 0.3 * math.sin(left), places=3, msg=b)
            self.assertAlmostEqual(north, 0.3 * math.cos(left), places=3, msg=b)

    def test_the_map_draws_the_back_and_moves_it_with_the_bench(self):
        yard = _text(_HTML / "map" / "05b-yard.js")
        self.assertIn("if (structDef.has_back || st.plan)", yard)
        self.assertIn("if (st.back) st.back.setLatLngs(_insideLines(st));",
                      yard)
        self.assertIn("if (!st.plan) return _backEdge(st);", yard)
        self.assertTrue(get_structure("bench").get("has_back"))


@skip_without_node
class TheFirePit(unittest.TestCase):

    def _pit(self, size):
        return run_node(_with_three(_MEASURE + "console.log(JSON.stringify("
                                    "measure(furnitureFor({ struct_id: 'fire_pit', "
                                    "size_m: %s }))));" % json.dumps(size)))

    def test_it_is_a_steel_ring_with_a_fire_and_a_grate(self):
        m = self._pit(2.0)
        self.assertGreater(m["parts"]["steel"]["metal"], 0.3, "steel, not stone")
        self.assertEqual(m["parts"]["logs"]["n"], 3)
        self.assertIn("ash", m["parts"])            # snows over (05-flowers.js)
        self.assertAlmostEqual(m["min"][1], 0.0, places=3)
        self.assertAlmostEqual(m["max"][1], SS.VIEWER_DRAWN["fire_pit"]["height_m"],
                               delta=0.01, msg="the grate's post is the top")

    def test_the_ring_follows_the_footprint_but_not_its_height(self):
        small, big = self._pit(2.0), self._pit(4.0)
        across = lambda m: m["max"][2] - m["min"][2]        # noqa: E731
        # A ring a metre across and its rolled lip, 5 cm all round, which
        # stays 5 cm on a bigger ring.
        self.assertAlmostEqual(across(small), 1.1, delta=0.02, msg="1 m ring and its lip")
        self.assertAlmostEqual(across(big) - across(small), 1.0, delta=0.02)
        self.assertLessEqual(across(big), 4.0)
        self.assertAlmostEqual(big["max"][1], small["max"][1], places=6)


class TheWiring(unittest.TestCase):

    def test_build_structures_asks_the_furniture_first(self):
        flowers = _text(_HTML / "scene3d" / "05-flowers.js")
        body = flowers[flowers.index("function buildStructures("):]
        self.assertLess(body.index("furnitureFor(s)"), body.index("window.glbStructure(s)"))
        chunks = _text(_HTML / "scene3d" / "chunks.js")
        self.assertLess(chunks.index("'scene3d/02e-furniture.js'"),
                        chunks.index("'scene3d/05-flowers.js'"))

    def test_a_bench_seat_takes_snow(self):
        flowers = _text(_HTML / "scene3d" / "05-flowers.js")
        snow = flowers[flowers.index("const _STRUCT_SNOW"):].split("\n", 1)[0]
        self.assertIn("'seat'", snow)
        self.assertIn("'ash'", snow)

    def test_a_bench_is_placed_from_around_the_yard(self):
        self.assertIn("bench", dict(Y.PALETTE)["Around the yard"])
        kind = Y.BY_KEY["bench"]
        self.assertEqual(kind.struct_ids, ("bench",))
        self.assertEqual(Y.icon_of("bench"), get_structure("bench")["icon"])
        self.assertTrue(Y.is_keep_out({"properties": {
            "element_type": "structure", "struct_id": "bench",
            "struct_def": get_structure("bench")}}))


if __name__ == "__main__":
    unittest.main()
