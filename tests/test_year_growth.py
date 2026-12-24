"""
tests/test_year_growth.py — the year slider grows the plants (V4.12, F311).

``html/scene3d/05b-grow.js`` run under Node word for word for its rules (which
plantings grow, from what, how fast); the 3D window's side, which asks for it
only when the year moved, read off the real window's push. The growth itself
was measured in the real viewer on the worked example (the plan).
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
