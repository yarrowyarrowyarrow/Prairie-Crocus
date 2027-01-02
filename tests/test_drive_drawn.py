"""
tests/test_drive_drawn.py — a driveway as the viewer has it (V5.37, F581).

Where one goes is ``src/scene_drives.py``'s (``test_scene_drives.py``). What went
wrong in drawing it, or could, is held here:

* a patio's joints run with the compass, so a drive had slabs askew to its sides,
  cut to slivers along one of them;
* where nobody recorded the street, its way over the boulevard was laid twice,
  the second time as sidewalk with the joints of one;
* in January a band of snow lay down the middle of it, where its two strips
  meet; and a drive of gravel was buried as a garden path is;
* grass standing in it, for what grows asks where the street lies;
* paving lies a little over the lawn, and the walk and the lane do not: from
  standing height a thin line of grass lay across the drive where it ends;
* and a walk that bends (V5.40, F586) was cut by the sides of one box, as a drive
  is: its joints stood askew to all but one of its stretches, and one ran down the
  middle of the L that leads from most front doors to the drive.
"""

import json
import math
import pathlib
import re
import sys
import unittest
from datetime import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from src import yard_kinds  # noqa: E402
from src.path_line import strip_m  # noqa: E402
from tests import _houses as made  # noqa: E402
from tests._support import run_node, skip_without_node, slow, viewer_function  # noqa: E402
from tests.test_quick_scene import _BUILT, _PAGE, live_yard  # noqa: E402

_JS = pathlib.Path(__file__).resolve().parent.parent / "html" / "scene3d"


def _line(name, chunk):
    """One constant of a chunk, as it stands there."""
    return re.search(r"^const %s = .*?;$" % name, (_JS / chunk).read_text(
        encoding="utf-8"), re.S | re.M).group(0)


def _lane():
    """A garage behind, its drive of asphalt drawn to the lot line, and a lane."""
    return made.yard(
        made.bungalow(0, -8, building="house"), made.STREET,
        made.garage(0, 10, building="garage"),
        made.road(-90, 24, 90, 24, "service"),
        made.area("driveway", made.box(-2.6, 13.4, 2.6, 18), surface="asphalt"))


def _yard(surface="concrete", street=True, short=0.0):
    """``short``: how far inside the lot line the drive was drawn to."""
    return made.yard(made.front_garage(building="house"),
                     made.area("driveway", made.box(-5.6, -18 + short, -0.2,
                                                    -10), surface=surface),
                     *([made.STREET] if street else []))


#: From the porch's step, along the garage and up to the drive.
_ITS_WALK = ([(1.1, -6), (1.1, -11), (-0.1, -11)], 1.8)


def _with_its_walk():
    return made.yard(
        made.front_garage(building="house"), made.STREET,
        made.area("driveway", made.box(-5.6, -18, -0.1, -10)),
        made.area("path", strip_m(*_ITS_WALK), surface="concrete"))


_SLABS = "\n".join([
    "const THREE = { BufferAttribute: function (a) { this.array = a; } };",
    _line("SLAB_M", "02h-groundlook.js"),
    _line("SLAB_TURN", "02h-groundlook.js"),
    viewer_function("stripOf", "02h-groundlook.js"),
    viewer_function("stripSlabs", "02h-groundlook.js"),
    viewer_function("slabsLaid", "02h-groundlook.js"),
    viewer_function("slabsOf", "02h-groundlook.js"),
    viewer_function("slabRun", "02h-groundlook.js"),
    viewer_function("crossingRun", "02u-street.js")])


@skip_without_node
class ItsSlabs(unittest.TestCase):

    def _of(self, rings):
        return run_node(_SLABS + """
const run = (ring) => { const at = {}, pos = { count: ring.length, getX: (i) => ring[i][0], getZ: (i) => -ring[i][1] };
  slabRun({ attributes: { position: pos }, setAttribute: (k, v) => { at[k] = [...v.array]; } }, ring); return at.aRun; };
console.log(JSON.stringify(%s.map((ring) => ({ slabs: slabsOf(ring), run: run(ring) }))));"""
                        % json.dumps(rings))

    def test_whole_ones_from_side_to_side(self):
        """As many across and along as fit, near enough square, and none of
        them cut: a joint lies on each of its four sides."""
        for wide, long in ((5.4, 8), (2.0, 7), (2.4, 10), (3.1, 9), (6, 6),
                           (8.8, 7), (5.5, 1.6)):
            turns = [made.turned(made.box(3.3, 1.7, 3.3 + wide, 1.7 + long),
                                 deg) for deg in (0, 27, 90, 141)]
            for got in self._of(turns):
                with self.subTest(wide=wide, long=long):
                    short = min(wide, long)
                    each = sorted(got["slabs"]["pitch"])
                    self.assertEqual(got["slabs"]["n"].count(1) == 0,
                                     short >= 2.2)
                    self.assertLessEqual(each[0], 3.15)
                    self.assertGreaterEqual(each[0], min(short, 1.1) - 1e-6)
                    self.assertLess(each[1] / each[0], 1.45)
                    for k in (0, 1):                    # along, and across
                        ends = {round(v, 3) for v in got["run"][k::3]}
                        self.assertEqual(len(ends), 2)
                        lo, hi = sorted(ends)
                        self.assertAlmostEqual(lo, round(lo), places=3)
                        self.assertAlmostEqual(hi, round(hi), places=3)

    def test_the_strips_over_the_boulevard(self):
        """A slab from each side of a strip to the other, and one that says it
        is a drive's: no snow is left along its sides."""
        street = made.scene(_yard())["street"]
        got = run_node(_SLABS + "console.log(JSON.stringify(%s.map((c) =>"
                       " c.ring.map(([x, y]) => crossingRun(c)(x, y)))));"
                       % json.dumps(street["crossings"]))
        self.assertEqual(len(got), 2)
        for strip, c in zip(got, street["crossings"]):
            for _along, across, half in strip:
                self.assertEqual(half, -c["width_m"] / 2)
                self.assertAlmostEqual(abs(across), c["width_m"] / 2,
                                       delta=0.02)
            along = [a for a, _c, _h in strip]
            self.assertLess(min(along), 0.2)
            self.assertAlmostEqual(max(along) - min(along), 2.5, delta=0.1)


#: Walks by the line along their middle and their width: from a porch to the
#: drive, round one corner and round two, on a slant, and in a bow.
WALKS = {
    "to the drive": ([(1.1, -6), (1.1, -11), (-0.2, -11)], 1.85),
    "round a corner": ([(0, 0), (0, -7), (5, -7)], 1.2),
    "a wide one": ([(0, 0), (0, -6), (6, -6)], 2.6),
    "round two": ([(0, 0), (0, -4), (1.6, -4), (1.6, -9)], 1.2),
    "on a slant": ([(0, 0), (0, -4), (3, -6), (3, -11)], 1.2),
    "sharply back": ([(0, 0), (0, -6), (4, -2)], 1.2),
    "in a bow": ([(4 * math.cos(a / 8), 6 * math.sin(a / 8))
                  for a in range(13)], 1.3),
}


def _walk(name):
    return [list(p) for p in strip_m(*WALKS[name])]


@skip_without_node
class AWalkThatBends(unittest.TestCase):
    """A mason cuts each stretch square and makes the corner one slab."""

    def _slabs(self, *rings):
        return run_node(_SLABS + "console.log(JSON.stringify(%s.map("
                        "stripSlabs)));" % json.dumps(rings))

    @staticmethod
    def _joints(pieces):
        """Each joint, as two places: where a piece's own count is whole."""
        out = []
        for p in pieces:
            a, b, c, d = p["ring"]
            for (lo, hi), ((p0, p1), (q0, q1)) in (
                    (p["x"], ((a, d), (b, c))), (p["y"], ((a, b), (d, c)))):
                for k in range(math.ceil(lo - 1e-6), math.floor(hi + 1e-6) + 1):
                    t = (k - lo) / (hi - lo)
                    out.append(tuple(
                        (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)
                        for u, v in ((p0, p1), (q0, q1))))
        return out

    def test_it_is_all_of_it_and_once(self):
        names = list(WALKS)
        for name, got in zip(names, self._slabs(*map(_walk, names))):
            with self.subTest(name):
                self.assertTrue(got)
                self.assertAlmostEqual(sum(made.size(p["ring"]) for p in got),
                                       made.size(_walk(name)), places=6)
                for p in got:
                    self.assertEqual(len(p["ring"]), 4)
                    self.assertLess(p["x"][0], p["x"][1])
                    self.assertLess(p["y"][0], p["y"][1])

    def test_every_joint_is_square_to_its_stretch(self):
        """Or along it, or the fold of a corner; in a bow it fans out with the
        sides. Never the one box's for all of them."""
        for name in ("to the drive", "round a corner", "a wide one",
                     "round two", "on a slant", "sharply back"):
            line = WALKS[name][0]
            ways = [math.atan2(q[1] - p[1], q[0] - p[0])
                    for p, q in zip(line, line[1:])]
            (got,) = self._slabs(_walk(name))
            for (x0, y0), (x1, y1) in self._joints(got):
                way = math.atan2(y1 - y0, x1 - x0)
                off = min(abs(math.remainder(way - w, math.pi / 2))
                          for w in ways)
                with self.subTest(name, joint=(x0, y0, x1, y1)):
                    self.assertLess(off, 0.01)

    def test_slabs_near_enough_square_and_none_cut(self):
        """As long as they are wide, more or less; and a strip under 2.2 m has
        no joint along its middle."""
        for name, (line, wide) in WALKS.items():
            (got,) = self._slabs(_walk(name))
            # (The stub a corner goes on with is a part of the corner's slab.)
            across = {math.ceil(p["y"][1]) for p in got}
            self.assertEqual(across, {1 if wide < 2.2 else 2}, name)
            slabs = {}                      # which slab: how much of it there is
            for p in got:
                x0, x1 = p["x"]
                for k in range(math.floor(x0 + 1e-6), math.ceil(x1 - 1e-6)):
                    part = (min(x1, k + 1) - max(x0, k)) / (x1 - x0)
                    slabs[k] = slabs.get(k, 0) + part * made.size(p["ring"])
            whole = wide * wide / max(across)
            # (A corner that turns sharply is the more, the sharper it turns.)
            most = 2.6 if name == "sharply back" else 1.6
            for k, area in slabs.items():
                with self.subTest(name, slab=k):
                    self.assertGreater(area, 0.35 * whole)
                    self.assertLess(area, most * whole)

    def test_the_same_wherever_its_ring_begins(self):
        """A person's path is a ring of corners and nobody says which is the
        door's; and a file may hold it either way round."""
        def outlines(got):
            return sorted(sorted((round(x, 6), round(y, 6))
                                 for x, y in p["ring"]) for p in got)
        for name in WALKS:
            ring = _walk(name)
            turns = [r[k:] + r[:k] for r in (ring, ring[::-1])
                     for k in (0, 1, len(ring) // 2, len(ring) - 1)]
            first, *rest = map(outlines, self._slabs(*turns))
            for got in rest:
                with self.subTest(name):
                    self.assertEqual(got, first)

    def test_what_is_no_strip_is_cut_as_a_drive_is(self):
        """A straight one, a patio's L of two widths, a triangle, a bow with one
        side pulled out, and two corners that run into each other."""
        bow = _walk("in a bow")
        bow[4] = [bow[4][0] + 0.6, bow[4][1]]
        for ring in (made.box(0, 0, 1.2, 8),
                     [(0, 0), (6, 0), (6, 3), (1.2, 3), (1.2, 8), (0, 8)],
                     [(0, 0), (4, 0), (0, 4)], bow,
                     strip_m([(0, 0), (0, -4), (0.6, -4), (0.6, -9)], 1.2)):
            with self.subTest(ring):
                self.assertEqual(self._slabs(ring), [None])

    def test_each_place_says_how_far_along_it_is(self):
        """What the joints are drawn by: whole at a piece's ends and sides, and
        where a slab goes on round a gentle bend, the same from both sides."""
        got = run_node(_SLABS + """
const mergeGeometries = (all) => all;
const lay = (ring) => { const mid = [0, 1].map((k) => ring.reduce((s, p) => s + p[k] / 4, 0)), all = [...ring, mid], at = {};
  at.position = { count: 5, getX: (i) => all[i][0], getZ: (i) => -all[i][1] };
  return { all, attributes: at, setAttribute: (k, v) => { at[k] = [...v.array]; } }; };
console.log(JSON.stringify(%s.map((ring) => slabsLaid(stripSlabs(ring), lay).map((g) => ({ all: g.all, run: g.attributes.aRun })))));"""
                       % json.dumps([_walk("in a bow"),
                                     _walk("round a corner")]))
        bow, corner = got
        for pieces in got:
            for p in pieces:
                x, y = (p["run"][k::3] for k in (0, 1))
                for i, want in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))):
                    self.assertAlmostEqual(y[i], want[1], places=4)
                self.assertAlmostEqual(x[0], x[1], places=4)
                self.assertAlmostEqual(x[2], x[3], places=4)
                self.assertTrue(x[0] < x[4] < x[2])
                self.assertTrue(y[0] < y[4] < y[1])
        for a, b in zip(bow, bow[1:]):
            self.assertAlmostEqual(a["run"][6], b["run"][0], places=3)
        self.assertGreater(len(bow), len({round(p["run"][0] - 0.5)
                                          for p in bow}))
        self.assertEqual(len(corner), 10)       # five, the corner, and four


@skip_without_node
class WhereItLies(unittest.TestCase):

    def test_ploughed_whatever_it_is_made_of(self):
        """A garden path of gravel is left under the snow; a drive is not."""
        looks = "".join((_JS / n).read_text(encoding="utf-8")
                        for n in ("02c-site.js", "02d-kinds.js"))
        known = re.findall(r"^  (\w+):\s+(?:\{|Object\.assign\()", looks, re.M)
        got = run_node("\n".join([
            "const SURFACE_LOOK = Object.fromEntries(%s.map((k) => [k, {}])),"
            " _winter = (m) => m === 1;" % json.dumps(known),
            _line("SNOW_SWEPT", "02j-snow.js"),
            viewer_function("layAs", "02c-site.js"),
            "const of = (kind, driven, m) => layAs({ kind, driven }, m);",
            "console.log(JSON.stringify({ drives: %s.map((k) => !!SNOW_SWEPT["
            "of(k, true, 1)]), path: !!SNOW_SWEPT[of('gravel', false, 1)],"
            " july: of('gravel', true, 7), other: of('a wish', true, 1) }));"
            % json.dumps([v for v, _w in yard_kinds.DRIVE_SURFACES])]))
        self.assertEqual(got, {"drives": [True] * 4, "path": False,
                               "july": "gravel", "other": "custom"})

    def test_grass_snow_and_leaves_are_told_of_its_way_to_the_road(self):
        got = run_node("\n".join([
            "const _ribbonRings = () => [];",
            viewer_function("streetLengths", "02u-street.js").replace(
                "STREET.longest", "26").replace("STREET.most", "12"),
            _line("_STREET_LIES", "02u-street.js").split(";")[0] + ";",
            viewer_function("streetLies", "02u-street.js"),
            "console.log(JSON.stringify(%s.map((street) => streetLies({"
            " street }))));" % json.dumps([
                made.scene(_yard(street=s))["street"] for s in (True, False)])
        ]))
        for lies in got:
            walks = [ring for kind, ring in lies if kind == "sidewalk"]
            for spot in ((-4.2, -20.5), (-1.5, -20.5)):
                self.assertTrue([r for r in walks if _inside(*spot, r)], spot)
            self.assertFalse([r for r in walks if _inside(4, -20.5, r)])


def _inside(x, y, ring):
    from src.geometry import in_ring
    return in_ring(x, y, [tuple(p) for p in ring])


_DRAWN = _BUILT + """
const out = {}, refused = [], said = console.error;
console.error = (...of) => { if (/Shader Error/.test(String(of[0]))) refused.push(String(of[0]).slice(0, 300)); return said.apply(console, of); };
_bridge = { sceneShown: () => {}, sceneForeseen: () => {}, inspected: () => {}, walkAsked: () => {} };
renderer.setAnimationLoop(null);
const gl = renderer.getContext();
// Straight down on the way in, 16 m of it from the top of the picture to the foot, without the line of the lot; and the mean
// colour about a place.
const above = () => {
  designGroup.traverse((m) => { if (m.name === 'boundary') m.visible = false; });
  camera.near = 0.5; camera.far = 200; camera.fov = 2 * Math.atan(8 / 30) * 180 / Math.PI; camera.up.set(0, 0, -1);
  camera.position.set(-1, 30, 17.5); camera.lookAt(-1, 0, 17.5); camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
  renderer.setScissorTest(false); renderer.render(scene, camera);
  const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(4 * w * h); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
  camera.up.set(0, 1, 0);
  return (x, y, rx = 0.2, ry = rx) => {
    const at = (dx, dy) => { const v = new THREE.Vector3(x + dx, 0, -(y + dy)).project(camera); return [(v.x + 1) / 2 * w, (v.y + 1) / 2 * h]; };
    const [x0, y0] = at(-rx, -ry), [x1, y1] = at(rx, ry), sum = [0, 0, 0]; let n = 0;
    for (let j = Math.floor(y0); j <= y1; j++) for (let i = Math.floor(x0); i <= x1; i++) { const k = 4 * (j * w + i); for (let c = 0; c < 3; c++) sum[c] += px[k + c]; n++; }
    return sum.map((v) => v / n);
  };
};
// The way to a drive's end from five metres outside it, at a man's eyes: each row of the picture across it, in the order they are seen.
const along = ([x, from], [to, past]) => {
  designGroup.traverse((m) => { if (m.name === 'boundary') m.visible = false; });
  camera.near = 0.05; camera.far = 400; camera.fov = 14; camera.position.set(x, 1.6, -from); camera.lookAt(x, 0, -to); camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
  renderer.setScissorTest(false); renderer.render(scene, camera);
  const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(4 * w * h); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const at = (y) => Math.max(0, Math.min(h - 1, Math.round((new THREE.Vector3(x, 0, -y).project(camera).y + 1) / 2 * h))), rows = [];
  for (let j = at(to - past); j <= at(to + past); j++) {
    const sum = [0, 0, 0]; let n = 0;
    for (let i = Math.round(w * 0.4); i < w * 0.6; i++) { const k = 4 * (j * w + i); for (let c = 0; c < 3; c++) sum[c] += px[k + c]; n++; }
    rows.push(sum.map((v) => v / n));
  }
  return rows;
};
// What is laid under each name: [[how many square metres, the mesh's own kind of ground], ...].
const laid = () => {
  const got = {};
  designGroup.traverse((m) => {
    if (!m.isMesh || !/^(surface:|street:)/.test(m.name)) return;
    const g = m.geometry, p = g.attributes.position, areas = m.userData.areas || [{ name: m.name, from: 0 }];
    const at = (i) => (g.index ? g.index.getX(i) : i), n = g.index ? g.index.count : p.count, sum = areas.map(() => 0);
    for (let i = 0; i < n; i += 3) {
      const [a, b, c] = [at(i), at(i + 1), at(i + 2)]; let k = areas.length - 1; while (k && areas[k].from > a) k--;
      sum[k] += Math.abs((p.getX(b) - p.getX(a)) * (p.getZ(c) - p.getZ(a)) - (p.getX(c) - p.getX(a)) * (p.getZ(b) - p.getZ(a))) / 2;
    }
    areas.forEach((a, k) => (got[a.name] = got[a.name] || []).push([sum[k], m.material.userData.look || null, !!g.attributes.aRun]));
  });
  return got;
};
const stand = async (name, detail) => { permaSetQuality(detail); const sc = await get(name); permaSetScene(sc); if (typeof thingsNow === 'function') thingsNow(); return sc; };
await stand('concrete', 1); await until(() => THINGS.told && THINGS.made.get('door'), 'the door');
for (const [name, x, from, to, past] of [['concrete', -4.2, -23.5, -18, 0.6], ['told', -4.2, -23.5, -18, 0.6], ['short', -4.2, -23.5, -18, 0.6], ['shorter', -4.2, -23.5, -18, 0.9], ['concrete', -4.2, -28.5, -23, 0.6], ['lane', 0, 27, 21.5, -2]]) {
  await stand(name, 1); out['along ' + name + ' ' + to] = along([x, from], [to, past]);
}
for (const name of ['concrete', 'asphalt', 'told', 'short', 'walk', 'gravel_january', 'concrete_january']) {
  await stand(name, 1); const of = above();
  out[name] = { laid: laid(), drive: of(-4.2, -13), walk: of(4, -18.75), lawn: of(4, -14), boulevard: of(4, -21), road: of(-4.2, -24.4, 0.4), lot_line: of(-4.2, -18, 0.25, 0.1),
    gap: of(-4.2, -17.88, 0.25, 0.06), over_walk: of(-4.2, -18.75), over: [-5.0, -4.2, -3.4, -2.9, -2.4, -1.5, -0.8].map((x) => of(x, -20.8, 0.12, 1.4)), snow: [[-4.2, -13], [-2.9, -20.5], [4, -14], [4, -21]].map(([x, y]) => snowTopAt(x, y)) };
}
for (const [name, detail] of [['asphalt', 0], ['gravel_january', 0], ['asphalt', 2], ['gravel_january', 2], ['concrete_january', 2]]) { await stand(name, detail); above(); }
out.refused = refused;
return out;
"""


def _tone(rgb):
    return sum(rgb) / 3


def _green(rgb):
    return rgb[1] - (rgb[0] + rgb[2]) / 2


@slow("nine made-up yards with a driveway drawn in the viewer, from above and "
      "from the street: about 30 s")
class InTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard(())
        for name, month, *of in (
                ("concrete", 7, "concrete"), ("asphalt", 7, "asphalt"),
                ("told", 7, "concrete", False),
                ("short", 7, "concrete", True, 0.25),
                ("shorter", 7, "concrete", True, 0.6),
                ("gravel_january", 1, "gravel"),
                ("concrete_january", 1, "concrete")):
            routes[f"/__yard/{name}.json"] = json.dumps(made.scene(
                _yard(*of), when=datetime(2027, month, 15, 12))).encode()
        for name, yard in (("lane", _lane()), ("walk", _with_its_walk())):
            routes[f"/__yard/{name}.json"] = json.dumps(made.scene(
                yard, when=datetime(2027, 7, 15, 12))).encode()
        routes["/__yard/drive.js"] = _DRAWN.encode()
        routes["/__drive.html"] = (_PAGE % ("", "drive")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__drive.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")),
                         (None, []))

    def test_no_shader_is_refused(self):
        self.assertEqual(self.got["refused"], [])

    def test_it_goes_over_the_boulevard_to_the_curb(self):
        for name in ("concrete", "asphalt", "told", "short"):
            got = self.got[name]
            with self.subTest(name):
                self.assertGreater(_green(got["boulevard"]), 20)
                self.assertGreater(_green(got["lawn"]), 20)
                for over in got["over"] + [got["over_walk"], got["lot_line"],
                                           got["gap"]]:
                    self.assertLess(_green(over), 8, "grass in it")
                for over in got["over"]:
                    self.assertAlmostEqual(_tone(over) / _tone(got["walk"]),
                                           1.0, delta=0.25)
                self.assertLess(_tone(got["road"]), 0.8 * _tone(got["walk"]))

    def test_no_line_of_grass_across_its_end(self):
        """From standing height, five metres off: over the lot line, at the
        curb, and where one ends at a lane."""
        ends = {k: v for k, v in self.got.items() if k.startswith("along ")}
        self.assertEqual(len(ends), 6)
        for name, rows in ends.items():
            with self.subTest(name):
                self.assertGreater(len(rows), 30)
                self.assertLess(max(map(_green, rows)), 9)

    def test_asphalt_is_asphalt(self):
        got = self.got["asphalt"]
        self.assertLess(_tone(got["drive"]), 0.75 * _tone(got["over"][1]))
        self.assertLess(_green(got["drive"]), 5)
        ((_area, look, along_it),) = got["laid"]["surface:asphalt"]
        self.assertEqual((look, along_it), ("asphalt", False))

    def test_concrete_has_slabs_of_its_own(self):
        ((area, look, along_it),) = self.got["concrete"]["laid"][
            "surface:concrete"]
        self.assertEqual((look, along_it), ("concrete", True))
        self.assertAlmostEqual(area, 8 * 5.4, delta=0.5)

    def test_a_walk_round_a_corner_is_drawn_whole(self):
        """Each slab is laid by itself (V5.40) and they are one thing again."""
        got = self.got["walk"]["laid"]["surface:concrete"]
        self.assertEqual({(look, run) for _a, look, run in got},
                         {("concrete", True)})
        # (With them the hand's breadth of it that goes in under the garage.)
        *_seam, walk, drive = sorted(area for area, _look, _run in got)
        self.assertAlmostEqual(drive, 8 * 5.5, delta=0.5)
        self.assertAlmostEqual(walk, made.size(strip_m(*_ITS_WALK)), delta=0.2)

    def test_laid_once_where_the_street_was_only_told(self):
        laid = self.got["told"]["laid"]
        ways = sum(a for a, _look, _run in laid["street:crossing"])
        self.assertEqual(len(laid["street:crossing"]), 2)
        self.assertAlmostEqual(ways, 4.5 * 5.42, delta=0.5)
        walk = made.scene(_yard(street=False))["street"]["sidewalk"]
        self.assertAlmostEqual(sum(
            a for a, _look, _run in laid["street:sidewalk"]),
            made.size(walk), delta=1.0)

    def test_ploughed_in_january(self):
        for name, look in (("gravel_january", "gravel"),
                           ("concrete_january", "concrete")):
            got = self.got[name]
            with self.subTest(name):
                drive, way, lawn, boulevard = got["snow"]
                self.assertLess(max(drive, way), 0.02)
                self.assertGreater(min(lawn, boulevard), 0.08)
                self.assertLess(_tone(got["drive"]), 0.9 * _tone(got["lawn"]))
                # No more of it along a strip's sides than in its middle: one
                # of them is the middle of the drive.
                over = [_tone(v) for v in got["over"]]
                self.assertLess(max(over), 1.2 * min(over))
        self.assertIn("surface:gravel_drive",
                      self.got["gravel_january"]["laid"])


if __name__ == "__main__":
    unittest.main()
