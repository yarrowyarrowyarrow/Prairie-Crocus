"""
tests/test_shade_words.py — what the status line says about the map's shade
(V3.97).

The owner, testing V3.96 in December: "It appears this new approach
disconnected the scanned buildings from the shade generator. The 3D preview
shade still works but not the map shade generator. It says no shade to show
mark or import some trees/buildings." The buildings were there; the sun, at
the panel's opening moment (21 December, 15:00), was under the floor the map
drew from, and the one message said nothing casts. Whatever happens, these hold
that it says which: nothing casts, the sun is down, or it failed.
"""

import math
import os
import sys
import unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import shade, shade_words  # noqa: E402

_LAT, _LNG = 53.5, -113.5


def _house(height_m=6.0):
    d = 4.0 / 111320.0
    e = d / math.cos(math.radians(_LAT))
    ring = [[_LNG - e, _LAT - d], [_LNG + e, _LAT - d], [_LNG + e, _LAT + d],
            [_LNG - e, _LAT + d], [_LNG - e, _LAT - d]]
    return {"features": [{
        "type": "Feature", "geometry": {"type": "Polygon", "coordinates": [ring]},
        "properties": {"element_type": "canopy_footprint", "height_m": height_m,
                       "source": "lidar"}}]}


class WhyNothingWasDrawn(unittest.TestCase):

    def test_nothing_casts(self):
        self.assertEqual(shade_words.nothing({"features": []},
                                             datetime(2025, 6, 21, 12)),
                         shade_words.NO_CASTERS)
        self.assertIn("Scan this area", shade_words.NO_CASTERS)

    def test_the_sun_is_down_says_when(self):
        words = shade_words.nothing(_house(), datetime(2025, 12, 21, 16, 0))
        self.assertTrue(words.startswith(
            "No shade at 16:00 sun time on 21 December: the sun is down."),
            words)
        self.assertNotIn("Scan", words)        # the buildings are there

    def test_a_failure_is_said_and_logged_not_blamed_on_the_yard(self):
        with mock.patch("src.shade.casters_from_project",
                        side_effect=ValueError("a bad ring")), \
                self.assertLogs(shade_words._log, "ERROR") as logged:
            words = shade_words.nothing(_house(), datetime(2025, 6, 21, 12))
        self.assertEqual(words, shade_words.FAILED)
        self.assertIn("a bad ring", "\n".join(logged.output))

    def test_the_payloads_own_failure_is_logged(self):
        with mock.patch("src.shade._casters_extent_bbox",
                        side_effect=ValueError("no box")), \
                self.assertLogs(shade._log, "ERROR"):
            self.assertIsNone(shade.shadow_polygons_payload(
                _house(), None, {}, datetime(2025, 6, 21, 12)))


class WhatWasDrawn(unittest.TestCase):

    def test_a_low_sun_says_its_shadows_are_cut_short(self):
        payload = shade.shadow_polygons_payload(
            _house(), None, {}, datetime(2025, 12, 21, 15, 0))
        if payload is None:
            self.skipTest("shapely not installed")
        words = shade_words.of(payload)
        self.assertIn(f"{payload['altitude']:.1f}° up", words)
        self.assertIn("60 m at most", words)

    def test_a_high_sun_and_the_other_answers(self):
        self.assertEqual(shade_words.of({"polygons": [[[[0, 0]]]],
                                         "altitude": 40.0}),
                         "Shade overlay updated.")
        self.assertEqual(shade_words.of({"polygons": [], "words": "why"}),
                         "why")
        self.assertEqual(shade_words.of(None), shade_words.EITHER)


class TheMapShowsTheWords(unittest.TestCase):

    def test_the_worker_hands_the_reason_on(self):
        try:
            from tests._support import qapp
            qapp()
        except Exception as exc:                       # pragma: no cover
            self.skipTest(f"no Qt: {exc}")
        got = []
        worker = shade.ShadowPolygonWorker(_house(), None, {},
                                           datetime(2025, 12, 21, 16, 0))
        worker.ready.connect(got.append)
        worker.run()
        self.assertEqual(got[0]["polygons"], [])
        self.assertIn("the sun is down", got[0]["words"])

    def test_the_old_blame_is_gone(self):
        from pathlib import Path
        src = (Path(__file__).resolve().parent.parent / "src" / "controllers"
               / "map_events.py").read_text(encoding="utf-8")
        self.assertNotIn("mark or import some trees", src)
        self.assertEqual(src.count("shade_words.of("), 3)


if __name__ == "__main__":
    unittest.main()
