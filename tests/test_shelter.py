"""
tests/test_shelter.py — a pergola and a cabana (V5.21, F528): on the list and
the map, in the 3D and in the shade.

The owner, 29 December 2026, of the second park: "This area can also include a
pergola or cabana (these should each be designed as features for the yard
placement tab)". They are the first things in a yard that are gone into, and
that let some of the sun through. What could go wrong, and is held here:

* a floor he sinks through, a wall he walks through, or a way in that is shut:
  ``html/scene3d/02y-shelter.js`` answers those from numbers of its own, which
  are the model's (``tools/yard_things/shelter.py``) or nothing fits;
* a board stretched where another should have been laid, or a post that stays
  behind when the pergola is made longer;
* a floor under the lawn, or a post in the air, on a slope;
* a pergola as dark as a roof on the shade map, or its shadow under itself at
  noon, when the sun comes in under its laths;
* an open side nobody can tell on the map.

How they look is read off pictures (docs/plans/V5.21-a-second-park.md).
"""

import json
import math
import pathlib
import struct
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from src import scene_structures as SS  # noqa: E402
from src import shade, shadow_geometry, yard_kinds, yard_palette  # noqa: E402
from src.db.structures import get_structure, open_roof, placed_def, size_range, width_range  # noqa: E402
from tests._support import run_node, skip_without_node, slow  # noqa: E402
from tests.test_quick_scene import _BUILT, _PAGE, live_yard  # noqa: E402
from tests.test_yard_things import _glb  # noqa: E402

_JS = pathlib.Path(__file__).resolve().parent.parent / "html"
_LAT, _LNG = 53.5461, -113.4938
_KX = 111320 * math.cos(math.radians(_LAT))


def _js(name):
    return (_JS / "scene3d" / name).read_text(encoding="utf-8")


def _cut(text, start, end):
    i = text.index(start)
    return text[i:text.index(end, i)]


def _points(name, group, look=None):
    """Every corner of the parts of one group of a model, in metres."""
    doc, data = _glb(name)
    out = []
    for node in doc["nodes"]:
        wears, of = node["name"].split(":", 1)
        if of != group or (look and wears != look):
            continue
        acc = doc["accessors"][doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
        view = doc["bufferViews"][acc["bufferView"]]
        start, step = view.get("byteOffset", 0) + acc.get("byteOffset", 0), view.get("byteStride", 6)
        by, at = [s / 32767.0 for s in node["scale"]], node["translation"]
        out += [[at[k] + p[k] * by[k] for k in range(3)]
                for p in (struct.unpack_from("<3h", data, start + i * step) for i in range(acc["count"]))]
    assert out, (name, group)
    return out


def _reach(points, axis):
    along = [p[axis] for p in points]
    return min(along), max(along)


#: The viewer's own functions under Node, on a lawn that falls as it is told.
_VIEWER = "\n".join([
    "let FALLS = [0, 0]; const groundHeightAt = (x, y) => x * FALLS[0] + y * FALLS[1], _SITE_LIFT_M = 0.01, SURFACE_LOOK = { custom: { rank: 1 } };",
    "const terrainHeightAt = (x, y, t) => groundHeightAt(x, y, t) + siteRiseAt(x, y);",
    _cut(_js("02e-furniture.js"), "const FURNITURE = {", "// One solid, its shadows on"),
    _cut(_js("02d-kinds.js"), "let SITE_RISES", "// (x, y) -> those of `list`"),
    _cut(_js("02d-kinds.js"), "function siteRiseAt(", "// The drawn pond (x, y)"),
    _js("02qa-doors.js"),                    # it asks there of a porch (V5.36)
    _js("02y-shelter.js"), _js("02ya-deck.js"),
])


def _node(body):
    return run_node(_VIEWER + "\n" + body)


def _thing(kind, x=0.0, y=0.0, bearing=90.0, **more):
    of = get_structure(kind)
    return dict({"struct_id": kind, "x": x, "y": y, "size_m": of["size_m"], "width_m": of["width_m"], "bearing_deg": bearing}, **more)


@skip_without_node
class TheNumbersAreTheModels(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.has = _node("console.log(JSON.stringify(SHELTER));")

    def test_the_cabanas_floor(self):
        self.assertAlmostEqual(_reach(_points("cabana", "xn9", "deal"), 1)[1], self.has["floor"], delta=0.003)

    def test_its_roof_from_the_back_to_the_front(self):
        """A drop lands on the seams of the steel, wherever he looks from."""
        half = get_structure("cabana")["width_m"] / 2
        steel = _points("cabana", "xz", "paint")
        for z in (-half, 0.0, half):
            near = [p for p in steel if abs(p[2] - z) < 0.3]
            over = [p[1] - self.has["slope"] * (p[2] - z) for p in near]
            with self.subTest(z=z):
                self.assertAlmostEqual(max(over), self.has["low"] + self.has["slope"] * (z + half) + self.has["thick"], delta=0.02)
        sides, ends = _reach(steel, 0), _reach(steel, 2)
        side, back, front = self.has["eave"]
        self.assertAlmostEqual(sides[1], get_structure("cabana")["size_m"] / 2 + side, delta=0.03)
        self.assertAlmostEqual(ends[0], -half - back, delta=0.04)
        self.assertAlmostEqual(ends[1], half + front, delta=0.04)

    def test_he_sits_in_the_middle_of_its_bench(self):
        seat = [p for p in _points("cabana", "xb.seat", "cedar") if p[1] < self.has["floor"] + 0.46]
        lo, hi = _reach(seat, 2)
        mid = self.has["seat"] - get_structure("cabana")["width_m"] / 2
        self.assertTrue(lo < mid < (lo + hi) / 2 + 0.05, (lo, mid, hi))
        self.assertAlmostEqual(_reach(seat, 1)[1] - self.has["floor"], 0.45, delta=0.01)    # a bench's own height

    def test_the_posts(self):
        """In the corners of the pergola's outline and inside the cabana's walls."""
        for kind, group, look in (("pergola", "rf", "cedar"), ("cabana", "rf", "cedar")):
            low = [p for p in _points(kind, group, look) if p[1] < 1.0]         # (under its strut)
            x, z = _reach(low, 0), _reach(low, 2)
            at = _node("const [p] = [_shPosts(%s)].map((l) => l[1]); console.log(JSON.stringify(p));" % json.dumps(_thing(kind)))
            with self.subTest(kind):
                self.assertAlmostEqual(x[1] - x[0], self.has["post"], delta=0.004)
                self.assertAlmostEqual((x[0] + x[1]) / 2, at[0], delta=0.004)
                self.assertAlmostEqual((z[0] + z[1]) / 2, -at[1], delta=0.004)            # (lying east and west, its front south)

    def test_the_pair_in_the_middle_comes_at_one_length(self):
        told = json.loads((_JS / "assets" / "things" / "things.json").read_text(encoding="utf-8"))["things"]
        self.assertEqual(told["pergola"]["third"], self.has["third"])
        got = _node("console.log(JSON.stringify([5.2, 5.3].map((L) => _shPosts({ ...%s, size_m: L }).length)));" % json.dumps(_thing("pergola")))
        self.assertEqual(got, [4, 6])

    def test_each_is_built_on_concrete_a_slope_can_show(self):
        told = json.loads((_JS / "assets" / "things" / "things.json").read_text(encoding="utf-8"))["things"]
        for kind in ("pergola", "cabana"):
            low = min(p[1] for group in ("lf", "rb") for p in _points(kind, group, "concrete"))
            self.assertAlmostEqual(low, -told[kind]["feet_m"], delta=0.005)


@skip_without_node
class ItIsGoneInto(unittest.TestCase):

    def test_its_outline_is_the_maps(self):
        """The corners the 3D asks about are the ring the map draws and the
        shade is cast from, back edge first."""
        for bearing in (None, 0.0, 90.0, 137.0):
            for kind in ("pergola", "cabana"):
                ring = _node("console.log(JSON.stringify(shelterRing(%s)));" % json.dumps(_thing(kind, 3.0, 4.0, bearing)))
                sd = dict(get_structure(kind))
                feature = {"geometry": {"type": "Point", "coordinates": [_LNG, _LAT]},
                           "properties": {"element_type": "structure", "struct_id": kind, "struct_def": sd, "bearing_deg": bearing or 0.0}}
                # (A thing nobody has turned lies north and south on the map, and the viewer is told so.)
                drawn = [(3 + (p[0] - _LNG) * _KX, 4 + (p[1] - _LAT) * 111320) for p in yard_kinds.footprint_ring(feature)[:-1]]
                if bearing is None:
                    continue
                with self.subTest(kind=kind, bearing=bearing):
                    for p in ring:
                        self.assertLess(min(math.dist(p, q) for q in drawn), 0.02, (ring, drawn))

    def test_the_heavy_edge_on_the_map_is_the_wall_behind(self):
        """The map draws three sides of a cabana heavy: the open one is where
        he walks in. (``_insideLines``, html/map/05b-yard.js.)"""
        got = _node("""
          const s = %s, r = shelterRing(s), w = shelterWalls({ structures: [s] }).filter((o) => o.seg);
          console.log(JSON.stringify([r, w.map((o) => o.seg)]));""" % json.dumps(_thing("cabana", 0.0, 0.0, 90.0)))
        ring, walls = got
        self.assertEqual(len(walls), 3)
        south = min(p[1] for p in ring)
        for ax, az, bx, bz in walls:                             # none lies along the south side
            self.assertFalse(abs(-az - south) < 1e-6 and abs(-bz - south) < 1e-6)

    def test_its_floor_is_a_step_up_and_level(self):
        """On a lawn that falls 8 in 100 it stands as high as its highest
        corner, but for what its frame hides, wherever on it he stands."""
        got = _node("""
          const sc = { structures: [%s] }, out = [];
          for (const f of [[0, 0], [0.08, 0], [0, -0.08], [0.05, 0.05]]) {
            FALLS = f; setSiteRises([], sc);
            const at = [[0, 0], [1.6, 1.1], [-1.6, -1.1], [1.6, -1.1]].map(([x, y]) => terrainHeightAt(x, y, null));
            out.push([at, thingFoot(sc.structures[0], null), Math.max(...shelterRing(sc.structures[0]).map(([x, y]) => groundHeightAt(x, y))), terrainHeightAt(4, 4, null) - groundHeightAt(4, 4)]);
          }
          console.log(JSON.stringify(out));""" % json.dumps(_thing("cabana")))
        for at, foot, highest, beside in got:
            self.assertLess(max(at) - min(at), 1e-9, "it is not level")
            self.assertAlmostEqual(at[0] - foot, 0.12, places=6)
            self.assertGreater(at[0], highest, "the lawn comes up through it")
            self.assertLessEqual(foot, max(highest, 0) + 1e-9)
            self.assertEqual(beside, 0)

    def test_a_pergola_has_no_floor(self):
        got = _node("""
          const sc = { structures: [%s] }; setSiteRises([], sc);
          console.log(JSON.stringify([terrainHeightAt(0, 0, null), shelterRooms(sc).length, shelterFeet(sc).length, shelterWalls(sc).filter((o) => o.seg).length, shelterSeats(sc).length, shelterRoofAt(sc, 0, 0)]));""" % json.dumps(_thing("pergola")))
        self.assertEqual(got, [0, 0, 4, 0, 0, None])

    def test_he_sits_with_his_back_to_the_wall_and_looks_out(self):
        for bearing, out in ((90.0, (0, -1)), (0.0, (1, 0)), (270.0, (0, 1))):
            got = _node("const sc = { structures: [%s] }, [b] = shelterSeats(sc); console.log(JSON.stringify([b.x, b.z, b.y, b.front, b.long]));"
                        % json.dumps(_thing("cabana", 2.0, 5.0, bearing)))
            with self.subTest(bearing=bearing):
                x, z, y, front, long_ = got
                self.assertAlmostEqual(front[0], out[0], places=6)
                self.assertAlmostEqual(-front[1], out[1], places=6)
                # Behind the middle of it, on its own floor.
                self.assertAlmostEqual((x - 2.0) * out[0] + (-z - 5.0) * out[1], 0.36 - 1.3, places=6)
                self.assertAlmostEqual(y, 0.12, places=6)
                self.assertGreater(long_, 3.0)

    def test_the_rain_stops_at_its_roof(self):
        got = _node("""
          const sc = { structures: [%s] };
          console.log(JSON.stringify([[0, 0], [0, 1.3], [0, -1.3], [0, -1.65], [0, -1.8], [2.1, 0]].map(([x, y]) => shelterRoofAt(sc, x, y))));""" % json.dumps(_thing("cabana")))
        middle, back, front, eave, past, beside = got
        self.assertTrue(back < middle < front < eave, got)       # it falls to the back
        self.assertEqual([past, beside], [None, None])


@skip_without_node
class AnotherSizeIsMoreBoards(unittest.TestCase):
    """``_tgFrame`` (html/scene3d/02m-things.js), with made-up parts."""

    @classmethod
    def setUpClass(cls):
        three = (_JS / "vendor" / "three" / "three.core.js").as_uri()
        body = """
(async () => {
const THREE = await import(%s); globalThis.THREE = THREE;
%s
function part(group, lo, hi) {
  const g = new THREE.BoxGeometry(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]); g.translate((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2);
  return { group, n: g.attributes.position.count, pos: new Float32Array(g.attributes.position.array) };
}
const spec = { size_m: 4, width_m: 2, third: 5 };
const parts = [part('lf', [-2, 0, 0.9], [-1.9, 2, 1]), part('rb', [1.9, 0, -1], [2, 2, -0.9]), part('tf', [-0.05, 0, 0.9], [0.05, 2, 1]),
  part('xf', [-2.3, 1.8, 0.9], [2.3, 2, 1]), ...[0, 1, 2, 3, 4].map((i) => part('nz' + i, [-2 + i - 0.02, 2, -1.4], [-2 + i + 0.02, 2.1, 1.4]))];
const out = {};
for (const [name, L, W] of [['as made', 4, 2], ['long', 6, 2], ['wide', 4, 3], ['small', 2, 2]]) {
  const got = [];
  _tgFrame({ size_m: L, width_m: W }, spec, parts, (p, at) => {
    const b = new THREE.Box3(), v = new THREE.Vector3(); for (let i = 0; i < p.n; i++) b.expandByPoint(v.fromArray(p.pos, 3 * i).applyMatrix4(at));
    got.push([p.group, b.min.toArray(), b.max.toArray()]);
  });
  out[name] = got;
}
console.log(JSON.stringify(out));
})().catch((e) => { console.error(e); process.exit(1); });""" % (json.dumps(three), _cut(_js("02m-things.js"), "function _tgFrame(", "// What is on a house's wall"))
        cls.got = run_node(body)

    def _of(self, name, group):
        return [(lo, hi) for g, lo, hi in self.got[name] if g.startswith(group)]

    def test_as_it_was_made_nothing_moves(self):
        self.assertEqual(self._of("as made", "tf"), [])
        [(lo, hi)] = self._of("as made", "xf")
        self.assertAlmostEqual(lo[0], -2.3, places=5)
        self.assertEqual(len(self._of("as made", "nz")), 5)

    def test_a_long_one(self):
        [(lo, hi)] = self._of("long", "lf")
        self.assertAlmostEqual(lo[0], -3.0, places=5)
        self.assertAlmostEqual(hi[0] - lo[0], 0.1, places=5, msg="a post is drawn out")
        [(lo, hi)] = self._of("long", "xf")
        self.assertAlmostEqual(hi[0], 3.3, places=5, msg="it hangs over by another length")
        self.assertEqual(len(self._of("long", "tf")), 1)
        rafters = sorted(lo[0] for lo, _hi in self._of("long", "nz"))
        self.assertEqual(len(rafters), 7)
        for a, b in zip(rafters, rafters[1:]):
            self.assertAlmostEqual(b - a, 1.0, places=5, msg="they are laid another distance apart")

    def test_a_wide_one(self):
        [(lo, hi)] = self._of("wide", "rb")
        self.assertAlmostEqual(lo[2], -1.5, places=5)
        for lo, hi in self._of("wide", "nz"):
            self.assertAlmostEqual(hi[2], 1.9, places=5)
            self.assertAlmostEqual(hi[0] - lo[0], 0.04, places=5)

    def test_a_small_one_has_fewer(self):
        self.assertEqual(len(self._of("small", "nz")), 3)


class OnTheListAndTheMap(unittest.TestCase):

    def test_they_are_around_the_yard_and_objects(self):
        around = dict(yard_kinds.PALETTE)["Around the yard"]
        for key in ("pergola", "cabana"):
            self.assertIn(key, around)
            self.assertEqual(yard_kinds.BY_KEY[key].verb, yard_kinds.OBJECT)

    def test_both_sizes_are_kept(self):
        for key in ("pergola", "cabana"):
            of = get_structure(key)
            (lo, hi), (wlo, whi) = size_range(key), width_range(key)
            self.assertTrue(lo <= of["size_m"] <= hi and wlo <= of["width_m"] <= whi, key)
            made = placed_def(key, of["name"], 5.0, 2.2)
            self.assertEqual((made["size_m"], made["width_m"]), (5.0, 2.2))
            self.assertEqual(placed_def(key, of["name"], of["size_m"])["width_m"], of["width_m"])
            fp = SS.footprint({"struct_def": made, "struct_id": key})
            self.assertEqual((fp["size_m"], fp["width_m"]), (5.0, 2.2))
        self.assertIsNone(width_range("bench"))                  # nobody is asked how deep a bench is

    def test_the_water_runs_round_a_floor_and_under_laths(self):
        self.assertEqual(yard_kinds.BY_KEY["cabana"].water_way, yard_kinds.BLOCKS)
        self.assertNotEqual(yard_kinds.BY_KEY["pergola"].water_way, yard_kinds.BLOCKS)

    def test_neither_scores_as_habitat(self):
        from src.habitat_score import HABITAT_STRUCTURE_IDS
        self.assertFalse({"pergola", "cabana"} & set(HABITAT_STRUCTURE_IDS))

    @skip_without_node
    def test_the_map_shows_the_way_in(self):
        """Three heavy sides and an open one, the one the 3D's walls leave
        open; a pergola's rafters, across it and as far apart as in the 3D."""
        text = (_JS / "map" / "05b-yard.js").read_text(encoding="utf-8")
        got = run_node(_VIEWER + _cut(text, "function _structureCorners(", "var _hoverObject")
                       + _cut(text, "function _backEdge(st)", "// Turn an object") + """
const lat = 53.5, lng = -113.5, kx = 111320 * Math.cos(lat * Math.PI / 180), m = (p) => [(p[1] - lng) * kx, (p[0] - lat) * 111320];
const of = (plan, sizeM, widthM, bearing) => _insideLines({ lat, lng, sizeM, widthM, bearing, plan });
console.log(JSON.stringify([0, 90, 200].map((b) => {
  const walls = shelterWalls({ structures: [{ struct_id: 'cabana', x: 0, y: 0, size_m: 3.6, width_m: 2.6, bearing_deg: b }] }).filter((o) => o.seg).map((o) => o.seg);
  return [of('room', 3.6, 2.6, b).map(m), walls, of('rafters', 3.6, 3.0, b).map((l) => l.map(m))];
})));""")
        for line, walls, rafters in got:
            self.assertEqual(len(line), 4)
            drawn = [tuple(sorted((tuple(a), tuple(b)))) for a, b in zip(line, line[1:])]
            for ax, az, bx, bz in walls:
                here = sorted(((ax, -az), (bx, -bz)))
                self.assertLess(min(max(math.dist(p, q) for p, q in zip(here, d)) for d in drawn), 0.02, (here, drawn))
            self.assertEqual(len(rafters), 7)
            for a, b in rafters:
                self.assertAlmostEqual(math.dist(a, b), 3.0, places=2)


def _yard(*things):
    return {"features": [
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [_LNG + x / _KX, _LAT + y / 111320]},
         "properties": {"element_type": "structure", "struct_id": key, "struct_def": dict(get_structure(key)), "bearing_deg": 90.0}}
        for key, x, y in things]}


class ThePergolasShade(unittest.TestCase):

    def test_it_takes_some_of_the_sun_from_over_his_head(self):
        [c] = shade.casters_from_project(_yard(("pergola", 0, 0)))
        roof = open_roof("pergola")
        self.assertEqual((c["takes"], c["from_m"]), (roof["takes"], roof["from_m"]))
        self.assertTrue(0.5 <= c["takes"] <= 0.7)
        self.assertGreater(c["from_m"], 2.0)
        self.assertLess(c["from_m"], c["height_m"])
        ring = [((p[0] - _LNG) * _KX, (p[1] - _LAT) * 111320) for p in c["footprint"]]
        self.assertAlmostEqual(max(p[0] for p in ring), 1.8 + roof["past_m"], delta=0.01)     # its laths hang over
        self.assertAlmostEqual(max(p[1] for p in ring), 1.5 + roof["past_m"], delta=0.01)

    def test_a_cabana_is_a_little_house(self):
        [c] = shade.casters_from_project(_yard(("cabana", 0, 0)))
        self.assertNotIn("takes", c)
        self.assertEqual(c["kind"], "building")
        self.assertIsNone(open_roof("cabana"))
        self.assertIsNone(open_roof(None))

    @unittest.skipUnless(shadow_geometry._HAVE_SHAPELY, "needs shapely")
    def test_the_sun_comes_in_under_it(self):
        """A roof 2.4 to 2.6 m up, the sun at 45 degrees in the south: its
        shadow lies from 2.4 m north of its south edge to 2.6 m north of its
        north one, and the ground at its south edge is in the sun."""
        from shapely.geometry import Point, Polygon
        roof = Polygon([(-2, -2), (2, -2), (2, 2), (-2, 2)])
        lies = shadow_geometry.cast_shadow(roof, 2.6, 180.0, 45.0, from_m=2.4)
        self.assertAlmostEqual(lies.bounds[1], 0.4, places=6)
        self.assertAlmostEqual(lies.bounds[3], 4.6, places=6)
        self.assertFalse(lies.contains(Point(0, 0)))
        whole = shadow_geometry.cast_shadow(roof, 2.6, 180.0, 45.0)
        self.assertAlmostEqual(whole.bounds[1], -2.0, places=6)
        self.assertTrue(whole.contains(Point(0, 0)))

    @unittest.skipUnless(shadow_geometry._HAVE_SHAPELY, "needs shapely")
    def test_the_low_sun_gets_in_no_farther_than_a_shadow_is_drawn(self):
        from shapely.geometry import Polygon
        roof = Polygon([(-2, -2), (2, -2), (2, 2), (-2, 2)])
        low = shadow_geometry.cast_shadow(roof, 2.6, 180.0, 1.5, from_m=2.4, min_alt=1.0)
        self.assertLessEqual(low.bounds[3], 2 + shade._MAX_SHADOW_M + 1e-6)

    def test_the_map_counts_part_of_an_hour(self):
        """One moment on the shade map: what a building shades is a whole one,
        what a pergola does is its share, and under both the building's."""
        out, bbox = _moment(_yard(("cabana", 8, 0), ("pergola", -8, 0)))
        values = {round(v, 3) for row in out for v in row}
        self.assertEqual(values, {0.0, open_roof("pergola")["takes"], 1.0})
        both, _ = _moment(_yard(("cabana", 0, 0), ("pergola", 0, 0)))
        only, _ = _moment(_yard(("cabana", 0, 0)))
        for row, alone in zip(both, only):
            for v, a in zip(row, alone):
                self.assertTrue(v == 1.0 if a else v in (0.0, open_roof("pergola")["takes"]))

    def test_without_one_the_map_is_as_it_was(self):
        """To the last bit: the layers are only worked out where there is one."""
        yard = _yard(("cabana", 3, 0))
        a, bbox = _moment(yard)
        b = [[0.0] * len(a[0]) for _ in a]
        shade._accumulate_shade(b, shade.casters_from_project(yard), _SUN, _LAT, _LNG, len(a), len(a[0]), bbox)
        self.assertEqual(a, b)

    def test_a_plant_beside_it_loses_part_of_its_sun(self):
        """The years' own model (src/succession_engine.py) says as the map
        does: less than a cabana takes, and nothing south of it."""
        from src.succession_engine import SuccessionEngine, static_casters_from_project
        low = {"mature_height_m": 0.4, "spacing_m": 0.4, "plant_type": "wildflower", "sun_requirement": "full_sun"}
        at = [(0.0, 2.0), (0.0, -2.6)]
        got = {}
        for key in ("pergola", "cabana"):
            eng = SuccessionEngine([{"plant_id": 1, "lat": _LAT + y / 111320, "lng": _LNG + x / _KX} for x, y in at], get_plant=lambda _id: low,
                                   static_casters=static_casters_from_project(_yard((key, 0, 0))), origin=(_LAT, _LNG))
            got[key] = [eng.experienced_shade(i, 5) for i in range(2)]
        self.assertGreater(got["pergola"][0], 0.0)
        self.assertLess(got["pergola"][0], got["cabana"][0])
        self.assertEqual(got["pergola"][1], 0.0)

    def test_the_wind_goes_through_a_pergola(self):
        from src import wind_shadow
        self.assertEqual(wind_shadow._standing(_yard(("pergola", 0, 0))), [])
        self.assertEqual(len(wind_shadow._standing(_yard(("cabana", 0, 0)))), 1)


@skip_without_node
class TheHeavyLineStays(unittest.TestCase):
    """V5.21: a bench's back and a cabana's walls went as thin as the rest of
    the outline the first time anything was picked, or Esc pressed."""

    def test_a_selection_leaves_it_alone(self):
        does = _cut((_JS / "map" / "01-core.js").read_text(encoding="utf-8"), "function _refreshSelectionVisuals()", "// Shapes (OSM buildings") + "}"
        got = run_node("""
const line = (own) => ({ w: own || 2, _own: own, setStyle(s) { this.w = s.weight; } }), outline = line(0), back = line(5), other = line(0);
const group = (...of) => ({ eachLayer(f) { of.forEach(f); } });
const plantMarkers = {}, boundaries = [], structureMarkers = { a: group(outline, back), b: group(other) }; let picked = 'a';
const _selectionContains = (s) => s.structureId === picked, photoEdge = (c) => c;
%s
_refreshSelectionVisuals(); const first = [outline.w, back.w, other.w]; picked = null; _refreshSelectionVisuals();
console.log(JSON.stringify([first, [outline.w, back.w, other.w]]));""" % does)
        self.assertEqual(got, [[4, 5, 2], [2, 5, 2]])


_INSIDE = _BUILT + """
const out = {};
_bridge = { sceneShown: () => {}, sceneForeseen: () => {}, inspected: () => {}, walkAsked: () => {} };
permaAdaptHold(); renderer.setAnimationLoop(null); permaSetQuality(0);
const july = await get('july'), L = 3.6, W = 2.6;
july.plants = []; july.lines = []; july.buildings = []; july.terrain = null;
// Its open side to the south, (0, -1) on the map; and a pergola to the east of it.
july.structures = [{ struct_id: 'cabana', name: 'Cabana', x: 0, y: 0, size_m: L, width_m: W, height_m: 2.75, bearing_deg: 90 }, { struct_id: 'pergola', name: 'Pergola', x: 8, y: 0, size_m: L, width_m: 3, height_m: 2.6, bearing_deg: 90 }];
permaSetScene(july);
let T = 1000;
const go = (secs, each) => { for (let i = 0; i < Math.round(secs * 50); i++) { T += 20; walkStep(T); if (each && each() === false) return i / 50; } return secs; };
const him = () => [walkAvatar.position.x, -walkAvatar.position.z, walkAvatar.position.y], eye = () => [camera.position.x, -camera.position.z, camera.position.y];
const put = (x, y, heading) => { benchLeave(); walkAvatar.position.set(x, 0, -y); walkFacing = walkYaw = heading; walkPitch = 0.3; _walkDist = 5; go(0.6); };
const key = (code, down) => dispatchEvent(new KeyboardEvent(down === false ? 'keyup' : 'keydown', { code: code, key: code.slice(-1).toLowerCase(), bubbles: true }));
// How far into a wall he, or the eye, has come: 0 where the way is clear.
const inWall = ([x, y]) => Math.abs(x) < L / 2 + 0.02 && Math.abs(y) < W / 2 + 0.02 ? Math.max(0, Math.abs(x) - (L / 2 - 0.02), y - (W / 2 - 0.02)) : 0;
const crossed = (a, b) => { const steps = 20; for (let i = 0; i <= steps; i++) if (inWall([a[0] + (b[0] - a[0]) * i / steps, a[1] + (b[1] - a[1]) * i / steps])) return true; return false; };

permaSetWalkMode(true); await until(() => walkAvatar.userData.man, 'the walker');
out.seats = benches().length;
const [seat] = benches();
// 1. In at the open side on foot, as far as he comes; and at the wall behind from outside.
put(0.6, -4, 0); key('KeyW'); go(5); key('KeyW', false); out.in = him(); go(1.5); out.eye_in = eye();
put(0.6, 4, Math.PI); key('KeyW'); go(5); key('KeyW', false); out.behind = him();
put(4, 0.2, -Math.PI / 2); key('KeyW'); go(4); key('KeyW', false); out.beside = him();
// 2. To its bench from in front, from behind and from its side: never through a wall.
out.went = {};
for (const [from, x, y] of [['front', 1, -4], ['behind', 0.4, 3], ['side', -3.5, 0.3]]) {
  put(x, y, 0); let was = him(), through = 0; benchGo(seat, 0.2);
  const took = go(25, () => { const now = him(); if (crossed(was, now)) through++; was = now; return _bn.phase !== 'sit'; });
  out.went[from] = { phase: _bn.phase, took, through, at: him() };
}
// 3. What he sees from it; and from outside of him, the view stays where nothing is between.
go(3); const look = () => camera.getWorldDirection(new THREE.Vector3()).toArray();
out.sat = { eye: eye(), look: look(), hint: document.getElementById('bee-hint').textContent };
renderer.domElement.dispatchEvent(new WheelEvent('wheel', { deltaY: 100, bubbles: true, cancelable: true })); go(2.5);
out.outside = { eye: eye(), look: look(), off: camera.position.distanceTo(walkAvatar.position) };
let hid = 0; for (let i = 0; i < 24; i++) { walkYaw += Math.PI / 12; go(0.4); const e = eye(); if (inWall(e) || (Math.abs(e[0]) > L / 2 && Math.abs(e[1]) < W / 2) || e[1] > W / 2) hid++; } out.outside.hid = hid;
// 4. Up, and straight out of it by W.
key('KeyW'); go(0.2); key('KeyW', false); go(3.5); key('KeyW'); go(3); key('KeyW', false); out.out = { phase: _bn.phase, at: him() };
// 5. E behind its wall is nobody's bench.
put(0, 2, 0); key('KeyE'); go(0.3); key('KeyE', false); out.none = _bn.phase;
// 6. Under the pergola, and against its post.
put(8, -4, 0); key('KeyW'); go(5); key('KeyW', false); out.under = him();
put(8 + 1.73, -4, 0); key('KeyW'); go(2.5); key('KeyW', false); out.post = him();
return out;
"""


@slow("a man walked into a cabana and sat down in it in the viewer, about 20 s")
class HeGoesIn(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15),))
        routes["/__yard/inside.js"] = _INSIDE.encode()
        routes["/__inside.html"] = (_PAGE % ("?memory=15.7", "inside")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__inside.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_in_by_the_open_side_and_no_other(self):
        x, y, high = self.got["in"]
        self.assertAlmostEqual(high, 0.12, delta=0.005, msg="he is not on its floor")
        self.assertTrue(0.1 < y < 0.95, "he stands %.2f m from the middle: the bench is in his way there" % y)
        self.assertGreater(self.got["behind"][1], 1.3 + 0.3)
        self.assertEqual(self.got["behind"][2], 0)
        self.assertGreater(self.got["beside"][0], 1.8 + 0.3)

    def test_to_its_bench_from_wherever_he_is(self):
        for name, went in self.got["went"].items():
            with self.subTest(name):
                self.assertEqual((went["phase"], went["through"]), ("sit", 0))
                self.assertLess(went["took"], 16)
                self.assertAlmostEqual(went["at"][2], 0.12, delta=0.01)
                self.assertAlmostEqual(went["at"][1], 1.3 - 0.36 - 0.40, delta=0.05)

    def test_the_view_from_it(self):
        sat = self.got["sat"]
        self.assertTrue(1.1 < sat["eye"][2] - 0.12 < 1.35, sat)
        self.assertGreater(sat["look"][2], 0.99, "he does not look out of it")
        self.assertIn("On the bench", sat["hint"])

    def test_no_wall_is_between_him_and_the_view(self):
        seen = self.got["outside"]
        self.assertLess(seen["look"][2], -0.8, "he is looked at from behind the wall")
        self.assertGreater(seen["off"], 1.5)
        self.assertEqual(seen["hid"], 0, "going round him, the view went through a wall")
        self.assertLess(self.got["eye_in"][1], 0.9)

    def test_up_and_out(self):
        self.assertEqual(self.got["out"]["phase"], "")
        self.assertLess(self.got["out"]["at"][1], -1.5, "he got up and walked into the wall")
        self.assertEqual(self.got["none"], "", "E sat him on a bench behind a wall")

    def test_a_pergola_is_walked_under(self):
        self.assertGreater(self.got["under"][1], 3)
        self.assertEqual(self.got["under"][2], 0)
        self.assertLess(self.got["post"][1], -1.4)
        self.assertEqual(self.got["seats"], 1)


class _Sun:
    azimuth, altitude = 180.0, 45.0


_SUN = _Sun()


def _moment(project, rows=80, cols=80):
    out = [[0.0] * cols for _ in range(rows)]
    bbox = {"south": _LAT - 14 / 111320, "north": _LAT + 14 / 111320, "west": _LNG - 14 / _KX, "east": _LNG + 14 / _KX}
    shade._accumulate_moment(out, shade.casters_from_project(project), _SUN, _LAT, _LNG, rows, cols, bbox, month=7)
    return out, bbox


class TheFormAsksForBoth(unittest.TestCase):

    def test_a_width_is_typed_beside_a_length(self):
        source = pathlib.Path(yard_palette.__file__).read_text(encoding="utf-8")
        self.assertIn("width_range", source)
        self.assertIn("width_m", source)


if __name__ == "__main__":
    unittest.main()
