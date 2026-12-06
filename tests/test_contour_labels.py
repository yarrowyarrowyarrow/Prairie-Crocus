"""
tests/test_contour_labels.py — the slope page's contours and grid (V3.78, F289).

The owner, after V3.76: the *Slope grid* number did nothing they could see, and
the labels of "Label every 5th contour" should land inside the boundary, or at
least on the screen the slope was made from. V3.77 found why
(``docs/plans/V3.77-slope-and-the-yard-from-use.md`` §1):

* **The labels** were every 5 m above the lowest line in the data, which is
  every 10th line at Edmonton's 0.5 m, and only the lowest line on a yard with
  under 5 m of relief; and each sat at the middle vertex of its line as
  fetched, which the City never cuts to the area. ``html/map/06b-contours.js``
  labels every 5th line from round heights, where the line runs inside the
  boundary, else the area asked for, else the view, laid out again on a zoom.
  The pure parts run here in node; where the labels land is read off the real
  map in headless Chromium (``html/contour_probe.html``).
* **The grid** went from the box (30 m by default, a 6 x 4-pixel ramp on a
  yard) to one chosen by the elevation source (``terrain.auto_resolution_m``),
  and the City's contours are read **between the two nearest levels**: the
  old inverse-distance blend terraced, reading a mound's 11% as 32% at 2 m.
"""

import json
import math
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.terrain as T                                         # noqa: E402

_SCRIPT = Path(__file__).resolve().parent.parent / "html" / "map" / "06b-contours.js"


def _node():
    return shutil.which("node") or shutil.which("nodejs")


def _js(expr: str):
    script = _SCRIPT.read_text(encoding="utf-8") + \
        f"\nconsole.log(JSON.stringify({expr}));"
    proc = subprocess.run([_node(), "-"], input=script, capture_output=True,
                          text=True, timeout=60, encoding="utf-8")
    if proc.returncode != 0:
        raise AssertionError(f"node failed: {proc.stderr}")
    return json.loads(proc.stdout)


@unittest.skipIf(_node() is None, "no node binary")
class TheIndexLines(unittest.TestCase):
    """Every 5th line counted from round heights, at any interval."""

    def test_every_fifth_line_at_half_a_metre(self):
        got = _js("[668, 668.5, 669, 670, 672.5, 673, 675].map("
                  "function (e) { return isIndexContour(e, 0.5); })")
        # The old rule, every 5 m above the lowest (668), took 668 and 673.
        self.assertEqual(got, [False, False, False, True, True, False, True])

    def test_no_rounding_pair_at_a_quarter_metre(self):
        # Every 5th line at 0.25 m is every 1.25 m. The old rule labelled
        # 672.75 and 673, a quarter metre apart.
        got = _js("[672.5, 672.75, 673, 673.75].map("
                  "function (e) { return isIndexContour(e, 0.25); })")
        self.assertEqual(got, [True, False, False, True])

    def test_the_interval_is_read_off_the_lines(self):
        self.assertEqual(_js("contourStep([670, 670.5, 671, 672.5])"), 0.5)
        self.assertEqual(_js("contourStep([300, 302, 306])"), 2)
        self.assertEqual(_js("contourStep([670])"), 1)


@unittest.skipIf(_node() is None, "no node binary")
class TheSpots(unittest.TestCase):
    """Where along a line its height is written."""

    def test_a_short_stretch_gets_one_label_at_its_middle(self):
        spots = _js("contourLabelSpots([{x:0,y:0,inside:true},"
                    "{x:100,y:0,inside:true}], 220, 40)")
        self.assertEqual(len(spots), 1)
        self.assertAlmostEqual(spots[0]["x"], 50)

    def test_a_long_stretch_gets_one_every_spacing(self):
        spots = _js("contourLabelSpots([{x:0,y:0,inside:true},"
                    "{x:1000,y:0,inside:true}], 220, 40)")
        self.assertEqual([round(s["x"]) for s in spots], [110, 330, 550, 770, 990])

    def test_only_inside_the_area(self):
        spots = _js("contourLabelSpots([{x:0,y:0,inside:false},"
                    "{x:500,y:0,inside:false},{x:600,y:0,inside:true},"
                    "{x:700,y:0,inside:true},{x:900,y:0,inside:false}], 220, 40)")
        self.assertEqual([round(s["x"]) for s in spots], [650])

    def test_a_scrap_inside_is_not_labelled(self):
        self.assertEqual(_js("contourLabelSpots([{x:0,y:0,inside:true},"
                             "{x:20,y:0,inside:true}], 220, 40)"), [])

    def test_point_in_ring(self):
        ring = "[[0,0],[0,10],[10,10],[10,0]]"
        self.assertEqual(_js(f"[pointInRing(5,5,{ring}), pointInRing(15,5,{ring})]"),
                         [True, False])


try:
    from tests.test_boundary_press import _run_probe
    from tests.test_scene3d_render import _find_chromium
except Exception:                                              # noqa: BLE001
    _find_chromium = lambda: None                               # noqa: E731


@unittest.skipIf(_find_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class WhereTheLabelsLand(unittest.TestCase):
    """The real map: lines made as the City sends them, whole and running far
    past the view to the east."""
    m = None

    @classmethod
    def setUpClass(cls):
        cls.m = _run_probe("contour_probe.html")
        if "error" in cls.m:
            raise AssertionError(cls.m["error"])

    def test_every_label_is_on_screen(self):
        for case in ("no_boundary", "with_boundary", "no_interval"):
            s = self.m[case]
            self.assertGreater(s["count"], 0, case)
            self.assertEqual(s["on_screen"], s["count"], case)

    def test_both_index_heights_are_written(self):
        self.assertEqual(self.m["no_boundary"]["heights"], ["670.0 m", "672.5 m"])

    def test_a_line_through_the_yard_is_written_inside_it(self):
        s = self.m["with_boundary"]
        self.assertEqual(s["per_height"]["672.5 m"], s["in_yard"])
        self.assertGreaterEqual(s["in_yard"], 1)

    def test_a_line_that_misses_the_yard_is_written_in_the_area(self):
        self.assertGreaterEqual(self.m["with_boundary"]["per_height"]["670.0 m"], 1)

    def test_a_reopened_design_reads_the_interval_off_its_lines(self):
        self.assertEqual(self.m["no_interval"]["heights"], ["670.0 m", "672.5 m"])

    def test_laid_out_again_after_a_zoom(self):
        # V3.89: the probe had not zoomed in a container (the test passed on
        # the labels laid out before), and the map never re-laid them: its
        # hook was set before the map existed. 670.0 runs off the screen at
        # zoom 20, so a layout after the zoom writes it nowhere.
        self.assertEqual(self.m["zoom"], 20)
        s = self.m["zoomed_in"]
        self.assertGreater(s["count"], 0)
        self.assertEqual(s["on_screen"], s["count"])
        self.assertNotIn("670.0 m", s["per_height"])

    def test_laid_out_again_after_a_pan(self):
        s = self.m["panned"]
        self.assertGreater(s["count"], 0)
        self.assertEqual(s["on_screen"], s["count"])

    def test_off_and_cleared(self):
        self.assertEqual((self.m["off"], self.m["cleared"]), (0, 0))

    def test_index_lines_drawn_heavier(self):
        self.assertEqual(self.m["index"], [True, False, False, True, False])


# ── The grid ───────────────────────────────────────────────────────────────

LAT0, LNG0 = 53.52, -113.52
_M_LAT, _M_LNG = T.metres_per_deg(LAT0)


def _box(w_m, h_m):
    return {"south": LAT0, "north": LAT0 + h_m / _M_LAT,
            "west": LNG0, "east": LNG0 + w_m / _M_LNG}


def _mound(x, y):
    """A gentle 2% slope with a 1.5 m mound: steepest about 11%."""
    return 670 + 0.02 * x + 1.5 * math.exp(-((x - 60) ** 2 + (y - 50) ** 2) / 200)


class TheGridFollowsTheSource(unittest.TestCase):

    def test_a_yard_gets_metres_not_thirty(self):
        box = _box(160, 100)
        self.assertEqual(T.auto_resolution_m(box, T.CONTOUR_GRID_M), 3.0)
        self.assertEqual(T.auto_resolution_m(box, T.LIDAR_GRID_M), 2.0)
        self.assertEqual(T.auto_resolution_m(box, T.COARSE_GRID_M), 15.0)

    def test_a_big_view_widens_to_stay_under_the_cell_limit(self):
        for w, h in ((400, 260), (1500, 900), (4000, 3000)):
            box = _box(w, h)
            res = T.auto_resolution_m(box, T.CONTOUR_GRID_M)
            cols, rows = T.grid_dims(box, res)
            self.assertLessEqual(cols * rows, T._MAX_GRID_CELLS, (w, h))

    def test_the_result_says_the_grid_used_and_the_area(self):
        real_om = T.fetch_openmeteo_grid
        box = _box(160, 100)
        seen = {}

        def fake(bbox, res):
            seen["res"] = res
            cols, rows = T.grid_dims(bbox, res)
            return {"grid": [[670.0 + c * 0.1 for c in range(cols)]
                             for _ in range(rows)],
                    "cols": cols, "rows": rows, "bbox": bbox,
                    "source": "Open-Meteo", "missing_pct": 0.0}
        T.fetch_openmeteo_grid = fake
        try:
            out = T.generate_terrain(box, {"force_source": "openmeteo",
                                           "want_contours": False})
        finally:
            T.fetch_openmeteo_grid = real_om
        self.assertEqual(seen["res"], 15.0)
        self.assertEqual(out["resolution_m"], 15.0)
        self.assertEqual(out["bbox"], box)
        self.assertEqual(T.grid_words(out["resolution_m"]),
                         ", slope sampled every 15 m")
        self.assertEqual(T.grid_words(None), "")


class TheContoursAreReadBetweenLevels(unittest.TestCase):
    """The mound read from its own 0.5 m contours, as the City's arrive."""

    @classmethod
    def setUpClass(cls):
        w, h = 160, 100
        cls.box = _box(w, h)
        fine = [[_mound(c * 0.5, h - r * 0.5) for c in range(w * 2 + 1)]
                for r in range(h * 2 + 1)]
        lo = min(map(min, fine))
        hi = max(map(max, fine))
        levels = [round(math.floor(lo * 2) / 2 + 0.5 * i, 2)
                  for i in range(int((hi - lo) * 2) + 3)]
        cls.contours = T.marching_squares(fine, levels, cls.box)

    def _steepest(self, res):
        grid = T._grid_from_contours(self.contours, self.box, res)
        return max(max(row) for row in T.compute_slope_grid(grid))

    def test_the_mound_reads_near_its_true_slope(self):
        # True steepest about 11%. The old blend at the old 30 m default read
        # 1.5%; at 2 m it read 32%.
        self.assertGreater(self._steepest(T.CONTOUR_GRID_M), 8.0)
        self.assertLess(self._steepest(T.CONTOUR_GRID_M), 14.0)

    def test_one_height_alone_says_nothing(self):
        one = [{"elevation_m": 670.0,
                "segments": [[[LAT0, LNG0], [LAT0 + 0.001, LNG0 + 0.001]]]}]
        self.assertIsNone(T._grid_from_contours(one, self.box, 3.0))


if __name__ == "__main__":
    unittest.main()
