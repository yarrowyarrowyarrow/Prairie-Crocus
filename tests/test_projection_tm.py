"""
tests/test_projection_tm.py — the transverse Mercator a city's survey is read
through (V3.95, F306).

The City of Edmonton's LiDAR is in Alberta 3TM (central meridian 114° W,
scale 0.9999, NAD83 on GRS 1980), and a yard's half-metre cells need the grid
itself, not the cosLat approximation. The anchor is a published one, not a
second implementation agreeing with the first: EPSG Guidance Note 7-2's worked
example for the British National Grid (Airy 1830, origin 49° N 2° W).
"""

from __future__ import annotations

import unittest

from src.projection import GRS80, tm_forward, tm_inverse

#: EPSG Guidance Note 7-2, Transverse Mercator example (OSGB 1936 / BNG).
AIRY = (6377563.396, 1 / 299.3249646)
BNG = dict(lon0=-2.0, k0=0.9996012717, fe=400000.0, fn=-100000.0,
           lat0=49.0, ellipsoid=AIRY)
#: Alberta 3TM, 114° W, as the Edmonton pack names it.
TM3 = dict(lon0=-114.0, k0=0.9999)


class TestEpsgExample(unittest.TestCase):
    def test_forward(self):
        e, n = tm_forward(50.5, 0.5, **BNG)
        self.assertAlmostEqual(e, 577274.99, delta=0.02)
        self.assertAlmostEqual(n, 69740.50, delta=0.02)

    def test_inverse(self):
        lat, lng = tm_inverse(577274.99, 69740.50, **BNG)
        self.assertAlmostEqual(lat, 50.5, places=6)
        self.assertAlmostEqual(lng, 0.5, places=6)


class TestThreeTm(unittest.TestCase):
    def test_round_trip_to_a_millimetre(self):
        for lat, lng in ((53.40, -113.70), (53.55, -113.49), (53.70, -113.25)):
            x, y = tm_forward(lat, lng, **TM3)
            back = tm_inverse(x, y, **TM3)
            # 1e-8 degrees is under a millimetre.
            self.assertAlmostEqual(back[0], lat, delta=1e-8)
            self.assertAlmostEqual(back[1], lng, delta=1e-8)

    def test_the_grid_runs_true(self):
        # On the central meridian the easting is the false easting, and a
        # metre east is a metre on the grid times the scale.
        x, _ = tm_forward(53.5, -114.0, **TM3)
        self.assertAlmostEqual(x, 0.0, places=6)
        x1, _ = tm_forward(53.5, -113.5, **TM3)
        x2, _ = tm_forward(53.5, -113.5 + 1e-4, **TM3)
        metre_lng = 1e-4 * 111320.0 * 0.5948      # cos 53.5°, roughly
        self.assertAlmostEqual((x2 - x1) / metre_lng, 1.0, delta=0.01)

    def test_grs80_is_nad83s(self):
        self.assertEqual(GRS80[0], 6378137.0)
        self.assertAlmostEqual(1 / GRS80[1], 298.257222101)


if __name__ == "__main__":
    unittest.main()
