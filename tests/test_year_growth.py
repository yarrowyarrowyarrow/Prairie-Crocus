"""
tests/test_year_growth.py — the year slider grows the plants (V4.12, F311).

``html/scene3d/05b-grow.js`` run under Node word for word for its rules (which
plantings grow, from what, how fast); the 3D window's side, which asks for it
only when the year moved, read off the real window's push; and since V4.95
(F404) what is drawn on the way, for its sums were made again to cost a step of
the slider next to nothing. The growth itself was measured in the real viewer on
the worked example (the plan).
"""

import json
import os
import pathlib
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_GROW = _ROOT / "html" / "scene3d" / "05b-grow.js"

_STUBS = """
const window = {};
function M() {} M.prototype.fromArray = function () { return this; };
function V() {}
const THREE = { Matrix4: M, Vector3: V };
"""


def _run(scenario: str):
    return run_node(_STUBS + _GROW.read_text(encoding="utf-8") + "\n" + scenario)


def _pl(pid, x, y, h, c):
    return {"plant_id": pid, "x": x, "y": y, "height_m": h, "canopy_m": c}


@skip_without_node
class WhatGrows(unittest.TestCase):

    def _starts(self, before, after):
        return _run("""
          const shown = new Map();
          for (const p of %s) shown.set(growKey(p), _sizeOf(p));
          const s = growStarts(shown, %s);
          console.log(JSON.stringify([...s.entries()]));
        """ % (json.dumps(before), json.dumps(after)))

    def test_a_planting_starts_at_the_size_it_was_shown(self):
        out = dict(self._starts([_pl(7, 1, 2, 0.4, 0.2)], [_pl(7, 1, 2, 0.8, 0.5)]))
        self.assertEqual(list(out), ["7@1.00,2.00"])
        self.assertAlmostEqual(out["7@1.00,2.00"]["rh"], 0.5)
        self.assertAlmostEqual(out["7@1.00,2.00"]["rc"], 0.4)

    def test_back_in_time_it_shrinks(self):
        out = dict(self._starts([_pl(7, 1, 2, 0.8, 0.5)], [_pl(7, 1, 2, 0.4, 0.5)]))
        self.assertAlmostEqual(out["7@1.00,2.00"]["rh"], 2.0)

    def test_unchanged_new_or_moved_plantings_do_not_grow(self):
        out = self._starts([_pl(7, 1, 2, 1.0, 1.0), _pl(8, 0, 0, 1.0, 1.0)],
                           [_pl(7, 1, 2, 1.0, 1.0),       # full grown already
                            _pl(8, 3, 0, 0.5, 0.5),       # another planting
                            _pl(9, 5, 5, 0.5, 0.5)])      # new this push
        self.assertEqual(out, [])

    def test_a_planting_is_its_kind_and_its_place(self):
        out = self._starts([_pl(7, 1, 2, 0.4, 0.2)], [_pl(8, 1, 2, 0.8, 0.5)])
        self.assertEqual(out, [])


@skip_without_node
class HowItGrows(unittest.TestCase):

    def test_from_the_start_to_one_eased_out(self):
        out = _run("console.log(JSON.stringify([0, 0.25, 0.5, 1, 1.5].map("
                   "(k) => grownRatio(0.5, k))));")
        self.assertAlmostEqual(out[0], 0.5)
        self.assertAlmostEqual(out[3], 1.0)
        self.assertAlmostEqual(out[4], 1.0, msg="held at the new size")
        # Eased out: most of the way in the first half.
        self.assertGreater(out[2] - 0.5, 0.8 * 0.5)
        self.assertLess(out[1], out[2])

    def test_an_instance_goes_with_the_nearest_planting_of_its_kind(self):
        out = _run("""
          const byId = new Map([['7', [{plant_id: 7, x: 0, y: 0}, {plant_id: 7, x: 4, y: 0}]],
                                ['8', [{plant_id: 8, x: 1, y: 0}]]]);
          console.log(JSON.stringify([nearestPlanting(byId, 7, 1.2, 0).x,
                                      nearestPlanting(byId, 7, 3, 0).x,
                                      nearestPlanting(byId, 9, 0, 0)]));
        """)
        # The kind-8 planting at x=1 is nearer to (1.2, 0) but is not its kind.
        self.assertEqual(out, [0, 4, None])

    def test_it_is_short(self):
        self.assertLessEqual(_run("console.log(GROW_MS);"), 600)


#: A yard of three kinds, as the viewer would have drawn it: a shrub of two parts, one planting that does not change beside one
#: that does, one that has died; and what the growth must come to, worked out the long way.
_DRAWN = """
THREE.Vector3.prototype.fromArray = function (a, o = 0) { this.x = a[o]; this.y = a[o + 1]; this.z = a[o + 2]; return this; };
THREE.Vector3.prototype.applyMatrix4 = function (m) { const e = m.elements, { x, y, z } = this; this.x = e[0] * x + e[4] * y + e[8] * z + e[12]; this.y = e[1] * x + e[5] * y + e[9] * z + e[13]; this.z = e[2] * x + e[6] * y + e[10] * z + e[14]; return this; };
const lastTerrain = null, terrainHeightAt = (x, y) => 0.5 * x - 0.25 * y, standing = (p) => !p.gone;
const plant = (id, x, y, h, c, more) => Object.assign({ plant_id: id, x: x, y: y, height_m: h, canopy_m: c }, more);
const plants = [plant(7, 1, 2, 0.8, 0.5), plant(7, 4, 2, 1, 1), plant(8, 1.2, 2, 2, 1.5), plant(7, 1.01, 2.01, 0.8, 0.5, { gone: true }), plant(9, 5, 5, 3, 2), plant(null, 0, 0, 1, 1)];
const was = [plant(7, 1, 2, 0.4, 0.2), plant(7, 1.01, 2.01, 0.1, 0.1), plant(7, 4, 2, 1, 1), plant(8, 1.2, 2, 2.5, 1.2), plant(9, 5, 5, 3, 2)];
let n = 7; const any = () => (n = (n * 16807) % 2147483647) / 2147483647 - 0.5;
// [kind, which planting it is, or -1]: each about a tenth of a metre from the foot of its plant.
const mesh = (list) => { const a = new Float32Array(16 * list.length); list.forEach(([id, j], i) => { for (let e = 0; e < 12; e++) a[16 * i + e] = any(); const p = plants[j] || { x: 50, y: 50 }; a[16 * i + 12] = p.x + 0.1 * any(); a[16 * i + 13] = 0.4 + any(); a[16 * i + 14] = -p.y + 0.1 * any(); a[16 * i + 15] = 1; });
  const sphere = { radius: 3, clone() { return { radius: this.radius }; } };
  return { isInstancedMesh: true, count: list.length, userData: { pickId: list.map((l) => l[0]) }, matrixWorld: { elements: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1] }, instanceMatrix: { array: a, needsUpdate: false }, boundingSphere: sphere, sphere: sphere, list: list }; };
const meshes = [mesh([[7, 0], [7, 1], [8, 2], [7, 0], [6, -1]]), mesh([[8, 2], [7, 1]]), mesh([[9, 4]]), Object.assign(mesh([[7, 0]]), { userData: {} })];
const plantsGroup = { traverse(f) { meshes.forEach(f); } };
const built = meshes.map((m) => m.instanceMatrix.array.slice()), as = () => meshes.map((m) => m.instanceMatrix.array);
const starts = growStarts(new Map(was.map((p) => [growKey(p), _sizeOf(p)])), plants);
// Down to its foot, as large as the ratios say, and up again, one column at a time.
const long = (m, base, k) => { const out = base.slice(); m.list.forEach(([, j], i) => { const p = plants[j], st = m.userData.pickId && p && starts.get(growKey(p)); if (!st) return; const h = grownRatio(st.rh, k), c = grownRatio(st.rc, k), foot = [p.x, terrainHeightAt(p.x, p.y), -p.y], by = [c, h, c];
  for (let q = 0; q < 4; q++) for (let r = 0; r < 3; r++) { const f = q === 3 ? foot[r] : 0; out[16 * i + 4 * q + r] = (base[16 * i + 4 * q + r] - f) * by[r] + f; } }); return out; };
const off = (k) => Math.max(...meshes.flatMap((m, i) => { const want = long(m, built[i], k); return [...as()[i]].map((v, e) => Math.abs(v - want[e])); }));
let asked = 0; const nearest = nearestPlanting; nearestPlanting = function () { asked++; return nearest.apply(this, arguments); };
const out = { starts: starts.size };
_startGrowth({ plants: plants }, starts);
out.items = _grow.items.length; out.begins = off(0); out.moved = [...as()[0]].some((v, e) => Math.abs(v - built[0][e]) > 0.05); out.first = asked;
_applyGrowth(0.35); out.third = off(0.35); out.sent = meshes.map((m) => m.instanceMatrix.needsUpdate);
out.left = [16, 64].map((q) => as()[0].slice(q, q + 16).every((v, e) => v === built[0][q + e]));      // the one that does not change, and the one of no planting
out.bounds = meshes.map((m) => m.boundingSphere.radius);
_growOf = plants; out.shown = _shownNow(_grow.t0 + 0.35 * GROW_MS).get('7@1.00,2.00');
_applyGrowth(1); out.ends = off(1);
finishGrowth(); out.back = meshes.every((m, i) => m.instanceMatrix.array.every((v, e) => Object.is(v, built[i][e])) && m.boundingSphere === m.sphere); out.growing = growing();
_startGrowth({ plants: plants }, starts); _applyGrowth(0.6); out.again = off(0.6); out.second = asked - out.first; finishGrowth();
_startGrowth({ plants: plants }, new Map()); out.none = growing();
console.log(JSON.stringify(out));
"""


@skip_without_node
class WhatIsDrawnOnTheWay(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.got = _run(_DRAWN)

    def test_every_part_is_scaled_about_the_foot_of_its_plant(self):
        self.assertEqual((self.got["starts"], self.got["items"]), (3, 2))
        self.assertTrue(self.got["moved"], "it proves nothing")
        for when in ("begins", "third", "ends", "again"):
            with self.subTest(when):
                self.assertLess(self.got[when], 1e-6)
        self.assertEqual(self.got["sent"], [True, True, False, False], "what does not change is not handed over again")

    def test_a_plant_that_does_not_change_stays_as_it_is(self):
        """Though one of its kind beside it does. Until V4.95 it went by the
        nearest of those that change."""
        self.assertEqual(self.got["left"], [True, True])

    def test_nothing_is_culled_on_its_way(self):
        # The furthest that any of them has to go: the tall one's 0.5 m and 0.3 m, or the small one's 0.4 and 0.3.
        self.assertAlmostEqual(self.got["bounds"][0], 3 + (0.5 ** 2 + 0.3 ** 2) ** 0.5, places=6)
        self.assertEqual(self.got["bounds"][2:], [3, 3])

    def test_a_step_in_the_middle_starts_from_what_is_seen(self):
        k = 1 - 0.65 ** 3
        self.assertAlmostEqual(self.got["shown"]["h"], 0.4 + 0.4 * k)
        self.assertAlmostEqual(self.got["shown"]["c"], 0.2 + 0.3 * k)

    def test_and_ends_as_it_was_built(self):
        self.assertEqual((self.got["back"], self.got["growing"], self.got["none"]), (True, False, False))

    def test_whose_a_part_is_is_asked_once(self):
        """A month that is kept comes back with the same things."""
        self.assertEqual((self.got["first"], self.got["second"]), (8, 0))


class TheWiring(unittest.TestCase):

    def test_after_the_push_it_wraps_and_called_from_the_loop(self):
        chunks = (_ROOT / "html" / "scene3d" / "chunks.js").read_text(encoding="utf-8")
        modes = (_ROOT / "html" / "scene3d" / "08-modes.js").read_text(encoding="utf-8")
        grow = _GROW.read_text(encoding="utf-8")
        self.assertLess(chunks.index("'scene3d/05-flowers.js'"),
                        chunks.index("'scene3d/05b-grow.js'"))
        self.assertIn("if (typeof stepGrowth === 'function') stepGrowth(t);", modes)
        self.assertIn("sc.ease_growth", grow, "opt-in, per push")
        self.assertIn("finishGrowth(); return snap.apply", grow,
                      "a still is never half grown")


def _qt():
    try:
        from tests._support import qapp
        return qapp()
    except Exception:          # noqa: BLE001
        return None


_APP = _qt()


@unittest.skipIf(_APP is None, "PyQt6 not installed")
class TheWindowAsksOnlyWhenTheYearMoved(unittest.TestCase):

    def test_a_year_move_eases_and_nothing_else_does(self):
        from tests._support import temp_db
        temp_db()
        from src.db.plants import init_db
        init_db()
        try:
            from src.scene3d_window import Scene3DWindow
        except Exception as exc:          # noqa: BLE001
            self.skipTest(f"no 3D window here: {exc}")
        from src.onboarding import build_example_project

        class _Main:
            pass
        m = _Main()
        m._project = build_example_project()[0]
        win = Scene3DWindow(m)
        self.addCleanup(win.deleteLater)
        pushed = []
        win.viewer.run_js = lambda js: None
        win.viewer.offer_scene = lambda sc, text=None: pushed.append(
            (sc.get("year"), sc.get("ease_growth", False)))
        win._push_scene()
        # Set quietly, so each push here is this test's own.
        for slider, v in ((win._month, 8), (win._year, 10)):
            slider.blockSignals(True)
            slider.setValue(v)
            slider.blockSignals(False)
            win._push_scene()
        win._push_scene()
        self.assertEqual(pushed, [(5, False), (5, False), (10, True), (10, False)])


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()
