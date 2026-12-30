"""
tests/test_path_line.py — a path drawn as a line at a width (V3.82, F291).

The owner (V3.77): "I'd also add a draw as line option for the paths as the
fill area method is a bit cumbersome and unintuitive." The line is kept as the
strip's outline, an ordinary path area, so every area reader reads it; its
centre line and width are kept beside it.
"""

import math
import os
import sys
import unittest
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp  # noqa: E402
from src import path_line as pl  # noqa: E402
from src import yard_kinds as Y  # noqa: E402

_LAT, _LNG = 53.5, -113.5
_KX = 111320.0 * math.cos(math.radians(_LAT))


def _pt(east, north):
    return [_LAT + north / 111320.0, _LNG + east / _KX]


def _xy(ring):
    return [((p[0] - _LNG) * _KX, (p[1] - _LAT) * 111320.0) for p in ring[:-1]]


class TheStrip(unittest.TestCase):
    def test_a_straight_path_is_its_length_by_its_width(self):
        ring = pl.strip([_pt(0, 0), _pt(10, 0)], 1.0)
        xs = [x for x, _y in _xy(ring)]
        ys = [y for _x, y in _xy(ring)]
        self.assertAlmostEqual(max(xs) - min(xs), 10.0, places=2)
        self.assertAlmostEqual(max(ys) - min(ys), 1.0, places=2)
        self.assertAlmostEqual(Y.ring_area_m2(ring), 10.0, delta=0.1)

    def test_a_corner_is_mitred(self):
        ring = pl.strip([_pt(0, 0), _pt(10, 0), _pt(10, 10)], 1.0)
        self.assertEqual(len(ring) - 1, 6)     # 3 a side, no bevel
        pts = _xy(ring)
        # The outer corner sits at (10.5, -0.5), half the width out each way.
        self.assertTrue(any(abs(x - 10.5) < 0.01 and abs(y + 0.5) < 0.01
                            for x, y in pts), pts)
        # About 2 x 10 m of path, 1 m wide.
        self.assertAlmostEqual(Y.ring_area_m2(ring), 20.0, delta=0.6)

    def test_a_hairpin_is_bevelled_not_a_spike(self):
        ring = pl.strip([_pt(0, 0), _pt(10, 0), _pt(0, 0.4)], 1.0)
        for x, _y in _xy(ring):
            self.assertLess(x, 10.0 + 1.6)      # no mitre metres past the turn

    def test_nothing_from_one_point(self):
        self.assertIsNone(pl.strip([_pt(0, 0)], 1.0))
        self.assertIsNone(pl.strip([_pt(0, 0), _pt(0, 0)], 1.0))


class WhatIsKept(unittest.TestCase):
    def test_a_path_area_with_its_line_and_width(self):
        f = pl.feature([_pt(0, 0), _pt(8, 0), _pt(8, 6)],
                       {"width_m": 1.2, "surface": "gravel"})
        props = f["properties"]
        self.assertEqual((props["kind"], props["surface"],
                          props["element_type"]),
                         ("path", "gravel", "custom_shape"))
        self.assertEqual(props["width_m"], 1.2)
        self.assertEqual(len(props["centre_line"]), 3)
        self.assertAlmostEqual(props["area_m2"], 14 * 1.2, delta=0.8)
        self.assertEqual(Y.kind_of(f).key, "path")
        self.assertTrue(Y.is_keep_out(f))

    @unittest.skipUnless(__import__("src.outline_check",
                                    fromlist=["_HAVE_SHAPELY"])._HAVE_SHAPELY,
                         "shapely not installed")
    def test_a_path_over_itself_is_refused(self):
        line = [_pt(0, 0), _pt(10, 0), _pt(10, 5), _pt(5, -5)]
        self.assertIsNone(pl.feature(line, {"width_m": 1.0}))


class _Main:
    def __init__(self, cfg):
        self._project = {"features": []}
        self._hedge_config = cfg
        self.checkpoints, self.rendered, self.status = [], 0, []
        main = self

        class _P:
            @contextmanager
            def checkpoint(self, label):
                main.checkpoints.append(label)
                yield

            def render_project_to_map(self):
                main.rendered += 1
        self._persistence = _P()

    def _mark_modified(self):
        pass

    def _set_mode_label(self, _t):
        pass

    def statusBar(self):
        main = self

        class _B:
            def showMessage(self, t, *_):
                main.status.append(t)
        return _B()


class TheLineToolHandsItOver(unittest.TestCase):
    def test_a_path_line_is_stored_as_its_strip_in_one_step(self):
        import json
        from src.controllers.map_events import MapEventRouter
        main = _Main({"style": "path", "kind": "path", "path_line": True,
                      "width_m": 1.0, "surface": "pavers"})
        MapEventRouter(main)._on_hedgerow_complete(
            "h1", json.dumps([_pt(0, 0), _pt(6, 0)]), "", "path", 6.0, 0)
        (f,) = main._project["features"]
        self.assertEqual(f["geometry"]["type"], "Polygon")
        self.assertEqual(f["properties"]["kind"], "path")
        self.assertEqual(main.checkpoints, ["draw a line"])
        self.assertEqual(main.rendered, 1)
        self.assertIn("Path drawn", main.status[-1])

    def test_a_gravel_path_says_what_it_takes(self):
        """V5.22 (F534): as deep as the form said, and its price."""
        import json
        from src.controllers.map_events import MapEventRouter
        main = _Main({"style": "path", "kind": "path", "path_line": True,
                      "width_m": 1.0, "surface": "gravel", "depth_cm": 15})
        MapEventRouter(main)._on_hedgerow_complete(
            "h1", json.dumps([_pt(0, 0), _pt(6, 0)]), "", "path", 6.0, 0)
        (f,) = main._project["features"]
        self.assertEqual(f["properties"]["depth_cm"], 15)
        self.assertRegex(main.status[-1],
                         r"^Path drawn: 6.0 m², 1 m wide\. Gravel: about "
                         r"\$\d+–\$\d+, delivery apart$")

    def test_any_other_line_is_a_line(self):
        import json
        from src.controllers.map_events import MapEventRouter
        main = _Main({"style": "fence", "kind": "fence"})
        MapEventRouter(main)._on_hedgerow_complete(
            "h2", json.dumps([_pt(0, 0), _pt(6, 0)]), "", "fence", 6.0, 0)
        self.assertEqual(main._project["features"][0]["geometry"]["type"],
                         "LineString")


try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheYardTabOffersIt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_only_a_path_draws_as_a_line(self):
        from src.yard_palette import YardPalette
        p = YardPalette()
        self.addCleanup(p.deleteLater)
        lines = []
        p.draw_line_requested.connect(lines.append)
        p.choose("bed")
        self.assertEqual(p._shape["place"].findData("line"), -1)
        p.choose("path")
        place = p._shape["place"]
        place.setCurrentIndex(place.findData("line"))
        self.assertTrue(p._form.isRowVisible(p._shape["line_width"]))
        self.assertFalse(p._form.isRowVisible(p._pattern["how"]))
        p._shape["line_width"].setValue(1.4)
        p._on_verb()
        cfg = lines[-1]
        self.assertTrue(cfg["path_line"])
        self.assertEqual((cfg["width_m"], cfg["surface"]), (1.4, "flagstone"))
        self.assertEqual(p._armed_mode, "hedgerow")


if __name__ == "__main__":
    unittest.main()
