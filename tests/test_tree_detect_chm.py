"""
Tests for src/tree_detect_chm.py — canopy-height-map tree detection (V2.26).

The algorithm (variable-window local-maxima on real heights) is exercised on
synthetic canopy-height rasters — cones standing for tree crowns — so treetop
count, measured height, position and crown separation are checked against
ground truth with no network and no rasterio. The live Meta-CHM fetch is
injected as a fake reader (mirroring how the RGB detector's tile fetch is
stubbed).
"""

import math
import unittest

try:
    import numpy as np
    _HAVE_NUMPY = True
except ImportError:
    _HAVE_NUMPY = False

from src import tree_detect_chm as chm

_LAT, _LNG = 53.5, -113.3       # must work anywhere; a prairie acreage here


def _geo(px_m=1.0):
    """A north-up metric geotransform (world = metres E/N from origin) plus a
    to_lnglat that places the origin near (_LAT, _LNG). pixel (col,row) → world
    (col·px, −row·px); world → lat/lng via the cosLat metric."""
    gt = (0.0, px_m, 0.0, 0.0, 0.0, -px_m)
    cos_lat = math.cos(math.radians(_LAT))

    def to_lnglat(x, y):
        return (_LNG + x / (111320.0 * cos_lat), _LAT + y / 111320.0)
    return gt, to_lnglat


def _cone(arr, row_c, col_c, apex, radius_px):
    """Add a cone (height = apex·(1−d/radius)) into a 2D array, taking the max
    so overlapping cones merge like real touching crowns."""
    rows, cols = arr.shape
    r0, r1 = max(0, row_c - radius_px), min(rows, row_c + radius_px + 1)
    c0, c1 = max(0, col_c - radius_px), min(cols, col_c + radius_px + 1)
    for r in range(r0, r1):
        for c in range(c0, c1):
            d = math.hypot(r - row_c, c - col_c)
            if d <= radius_px:
                arr[r, c] = max(arr[r, c], apex * (1.0 - d / radius_px))
    return arr


def _px_of(top, gt, to_lnglat):
    """Ground distance (m) from a detected top to a known pixel apex center."""
    x, y = chm._pixel_to_xy(top[1] + 0.5, top[0] + 0.5, gt)
    lng, lat = to_lnglat(x, y)
    return lat, lng


@unittest.skipUnless(_HAVE_NUMPY, "numpy not installed")
class TestDetectTreetops(unittest.TestCase):
    def test_single_cone(self):
        gt, to_ll = _geo()
        arr = np.zeros((60, 60))
        _cone(arr, 30, 30, 12.0, 9)
        tops = chm.detect_treetops(arr, gt, to_ll)
        self.assertEqual(len(tops), 1)
        t = tops[0]
        self.assertAlmostEqual(t["height_m"], 12.0, delta=0.6)
        alat, alng = _px_of((30, 30), gt, to_ll)
        self.assertLess(chm._ground_m(alat, alng, t["lat"], t["lng"]), 2.5)
        self.assertEqual(t["source"], "canopy-height")
        self.assertIsNone(t["foliage"])
        self.assertGreater(t["radius_m"], 0.9)

    def test_two_separated_cones(self):
        gt, to_ll = _geo()
        arr = np.zeros((60, 80))
        _cone(arr, 30, 20, 12.0, 8)
        _cone(arr, 30, 60, 9.0, 7)
        tops = chm.detect_treetops(arr, gt, to_ll)
        self.assertEqual(len(tops), 2)
        heights = sorted(t["height_m"] for t in tops)
        self.assertAlmostEqual(heights[0], 9.0, delta=0.7)
        self.assertAlmostEqual(heights[1], 12.0, delta=0.7)

    def test_close_shorter_peak_is_suppressed(self):
        # Two peaks 3 px apart — the shorter falls inside the taller's crown
        # and merges into one tree (variable-window non-max suppression).
        gt, to_ll = _geo()
        arr = np.zeros((60, 60))
        _cone(arr, 30, 30, 13.0, 9)
        _cone(arr, 30, 33, 8.0, 6)
        tops = chm.detect_treetops(arr, gt, to_ll)
        self.assertEqual(len(tops), 1)
        self.assertAlmostEqual(tops[0]["height_m"], 13.0, delta=0.7)

    def test_min_height_filters_shrubs(self):
        gt, to_ll = _geo()
        arr = np.zeros((40, 40))
        _cone(arr, 20, 20, 2.4, 6)          # a 2.4 m shrub
        self.assertEqual(chm.detect_treetops(arr, gt, to_ll,
                                             min_height_m=3.0), [])
        # Lower the bar and it appears.
        self.assertEqual(len(chm.detect_treetops(arr, gt, to_ll,
                                                 min_height_m=1.0)), 1)

    def test_flat_ground_no_trees(self):
        gt, to_ll = _geo()
        self.assertEqual(chm.detect_treetops(np.zeros((30, 30)), gt, to_ll), [])
        self.assertEqual(
            chm.detect_treetops(np.full((30, 30), 1.0), gt, to_ll), [])

    def test_nan_and_negative_treated_as_ground(self):
        gt, to_ll = _geo()
        arr = np.zeros((50, 50))
        _cone(arr, 25, 25, 10.0, 8)
        arr[0, 0] = np.nan
        arr[1, 1] = -9999.0
        tops = chm.detect_treetops(arr, gt, to_ll)
        self.assertEqual(len(tops), 1)

    def test_pixel_size_scales_crowns(self):
        # A coarser raster (2 m/px) makes the same cone's crown ~2× wider in
        # metres — radius tracks ground scale, not pixel count.
        gt2, to_ll2 = _geo(px_m=2.0)
        arr = np.zeros((40, 40))
        _cone(arr, 20, 20, 12.0, 8)
        t2 = chm.detect_treetops(arr, gt2, to_ll2,
                                 pixel_size_m=2.0)[0]
        gt1, to_ll1 = _geo(px_m=1.0)
        t1 = chm.detect_treetops(arr, gt1, to_ll1, pixel_size_m=1.0)[0]
        self.assertAlmostEqual(t1["height_m"], t2["height_m"], delta=0.1)


@unittest.skipUnless(_HAVE_NUMPY, "numpy not installed")
class TestWholeMetrePlateaus(unittest.TestCase):
    """The published tiles store heights in whole metres (V3.81), so a crown's
    top is a plateau, and the old 3 x 3 peak test put a treetop on most of its
    pixels: 102 on the example lot for about 28 crowns."""

    def _flat_topped(self, arr, row, col, apex, radius_px):
        _cone(arr, row, col, apex, radius_px)
        return arr

    def test_a_whole_metre_crown_is_one_tree(self):
        gt, to_ll = _geo(px_m=0.71)
        arr = np.zeros((60, 60))
        self._flat_topped(arr, 30, 30, 11.0, 9)
        arr = np.floor(arr)                    # as the tiles store it
        tops = chm.detect_treetops(arr, gt, to_ll, pixel_size_m=0.71)
        self.assertEqual(len(tops), 1, [t["height_m"] for t in tops])

    def test_two_crowns_with_a_saddle_stay_two(self):
        gt, to_ll = _geo(px_m=0.71)
        arr = np.zeros((60, 80))
        _cone(arr, 30, 28, 10.0, 8)
        _cone(arr, 30, 44, 9.0, 8)             # 11 m apart, touching
        arr = np.floor(arr)
        tops = chm.detect_treetops(arr, gt, to_ll, pixel_size_m=0.71)
        self.assertEqual(len(tops), 2)

    def test_a_shoulder_of_one_crown_is_not_a_tree(self):
        gt, to_ll = _geo(px_m=0.71)
        arr = np.zeros((60, 80))
        # One broad crown, its top at 10 m, with two bumps 11 m tall 5.7 m
        # apart and no dip between them below 10 m.
        _cone(arr, 30, 32, 10.0, 14)
        arr[24:37, 22:43] = np.maximum(arr[24:37, 22:43], 10.0)
        arr[28:33, 25:28] = 11.0
        arr[28:33, 33:36] = 11.0
        arr = np.floor(arr)
        tops = chm.detect_treetops(arr, gt, to_ll, pixel_size_m=0.71)
        self.assertEqual(len(tops), 1)

    def test_a_reason_comes_back_with_no_result(self):
        res, why = chm.detect_trees_chm_why(
            {"west": -113.4, "south": 53.4, "east": -113.2, "north": 53.6},
            _reader=lambda b: "no_map")
        self.assertIsNone(res)
        self.assertEqual(why, "no_map")


@unittest.skipUnless(_HAVE_NUMPY, "numpy not installed")
class TestDetectTreesChm(unittest.TestCase):
    def _reader(self):
        gt, to_ll = _geo()
        arr = np.zeros((60, 80))
        _cone(arr, 30, 20, 14.0, 8)
        _cone(arr, 30, 60, 8.0, 7)

        def reader(bbox):
            return arr, gt, to_ll
        return reader

    def test_end_to_end_with_injected_reader(self):
        # bbox must contain the cones' lat/lng (origin-anchored geo).
        gt, to_ll = _geo()
        lng_w, lat_s = to_ll(0, -60)
        lng_e, lat_n = to_ll(80, 0)
        bbox = {"west": lng_w - 0.001, "south": lat_s - 0.001,
                "east": lng_e + 0.001, "north": lat_n + 0.001}
        res, _why = chm.detect_trees_chm_why(bbox, _reader=self._reader())
        self.assertIsNotNone(res)
        self.assertEqual(res["source"], "canopy-height")
        self.assertEqual(len(res["trees"]), 2)
        self.assertAlmostEqual(res["m_per_px"], 1.0, delta=0.05)
        for t in res["trees"]:
            self.assertEqual(t["source"], "canopy-height")
            self.assertGreaterEqual(t["height_m"], 3.0)

    def test_reader_none_returns_none(self):
        self.assertIsNone(chm.detect_trees_chm_why(
            {"west": -113.4, "south": 53.4, "east": -113.2, "north": 53.6},
            _reader=lambda b: None)[0])

    def test_import_adds_and_messages(self):
        res, _why = chm.detect_trees_chm_why(
            self._bbox(), _reader=self._reader())
        project = {"features": []}
        out = chm.import_chm_result(res, project)
        self.assertEqual(out["added"], 2)
        self.assertEqual(len(project["features"]), 2)
        props = project["features"][0]["properties"]
        self.assertEqual(props["element_type"], "existing_tree")
        self.assertEqual(props["source"], "canopy-height")
        self.assertIn("canopy-height map", out["message"])
        self.assertIn("measured", out["message"])

    def test_import_none_is_silent(self):
        out = chm.import_chm_result(None, {"features": []})
        self.assertEqual(out["added"], 0)
        self.assertEqual(out["message"], "")

    def _bbox(self):
        gt, to_ll = _geo()
        lng_w, lat_s = to_ll(0, -60)
        lng_e, lat_n = to_ll(80, 0)
        return {"west": lng_w - 0.001, "south": lat_s - 0.001,
                "east": lng_e + 0.001, "north": lat_n + 0.001}


if __name__ == "__main__":
    unittest.main()
