"""
tests/test_yard_patterns.py — several yard things put down at once (V3.82,
F290).

The owner (V3.77): "place multiple, like a row of raised beds ... Or a fill
area of bee logs. Basically, bring over the placement options from plants."
The map lays out a row, a grid or a circle (``html/map/05f-yardpatterns.js``,
run here in node) and Python makes the lot as one undo step and one group
(``src/yard_patterns.py``, ``src/yard_pattern_flow.py``); Fill an area is laid
out in Python.
"""

import json
import math
import os
import shutil
import subprocess
import sys
import unittest
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import yard_patterns as yp  # noqa: E402

_ROOT = Path(__file__).resolve().parent.parent
_SCRIPT = _ROOT / "html" / "map" / "05f-yardpatterns.js"
_LAT, _LNG = 53.5, -113.5
_KX = 111320.0 * math.cos(math.radians(_LAT))


def _node():
    return shutil.which("node") or shutil.which("nodejs")


def _layout(kind, b_east, b_north, fp, gap, turn="along"):
    a = [_LAT, _LNG]
    b = [_LAT + b_north / 111320.0, _LNG + b_east / _KX]
    script = "\n".join([
        _SCRIPT.read_text(encoding="utf-8"),
        "console.log(JSON.stringify(yardPatternLayout(%s, %s, %s, %s, %s, %s)));"
        % tuple(json.dumps(x) for x in (kind, a, b, fp, gap, turn)),
    ])
    proc = subprocess.run([_node(), "-"], input=script, capture_output=True,
                          text=True, timeout=60, encoding="utf-8")
    if proc.returncode != 0:
        raise AssertionError(f"node failed: {proc.stderr}")
    out = json.loads(proc.stdout)
    return [((p["lng"] - _LNG) * _KX, (p["lat"] - _LAT) * 111320.0,
             p["bearing"]) for p in out]


_BED = {"len": 3.0, "wid": 1.2, "round": False}
_LOG = {"len": 1.2, "wid": 1.2, "round": True}


@unittest.skipIf(_node() is None, "no node binary")
class TheMapLaysThemOut(unittest.TestCase):
    def test_a_row_of_raised_beds_side_by_side(self):
        """Across the row: each bed's long side across it, 1.2 m wide plus a
        0.6 m path, so 10 m east holds six."""
        got = _layout("row", 10.0, 0.0, _BED, 0.6, "across")
        self.assertEqual(len(got), 6)
        for i, (e, n, b) in enumerate(got):
            self.assertAlmostEqual(e, i * 1.8, places=2)
            self.assertAlmostEqual(n, 0.0, places=2)
            self.assertAlmostEqual(b % 180, 0.0, places=3)

    def test_a_row_along_turns_with_it(self):
        got = _layout("row", 10.0, 0.0, _BED, 0.5, "along")
        self.assertEqual(len(got), 3)              # 3.5 m apart over 10 m
        for _e, _n, b in got:
            self.assertAlmostEqual(b, 90.0, places=3)

    def test_a_grid_between_two_corners(self):
        got = _layout("grid", 5.0, 7.0, _BED, 0.6)
        # north: 3 m + 0.6 -> 2 rows in 7 m; east: 1.2 + 0.6 -> 3 in 5 m
        self.assertEqual(len(got), 6)
        self.assertEqual({round(n, 1) for _e, n, _b in got}, {0.0, 3.6})

    def test_a_circle_of_bee_logs(self):
        got = _layout("circle", 4.0, 0.0, _LOG, 1.0)
        # circumference 25.1 m at 2.2 m a log
        self.assertEqual(len(got), 11)
        for e, n, _b in got:
            self.assertAlmostEqual(math.hypot(e, n), 4.0, places=2)

    def test_never_more_than_a_yard_holds(self):
        got = _layout("grid", 400.0, 400.0, {"len": 0.5, "wid": 0.5,
                                             "round": True}, 0.0)
        self.assertEqual(len(got), 300)


_RING = [[_LNG, _LAT], [_LNG + 10 / _KX, _LAT],
         [_LNG + 10 / _KX, _LAT + 6 / 111320.0],
         [_LNG, _LAT + 6 / 111320.0], [_LNG, _LAT]]


class PythonFillsAnArea(unittest.TestCase):
    def test_fill_keeps_every_one_inside(self):
        spots = yp.fill_positions(_RING, 1.2, 1.2, 1.0, round_=True)
        # 10 m / 2.2 -> 4 across; 6 m / 2.2 -> 3 up
        self.assertEqual(len(spots), 12)
        for lat, lng in spots:
            e, n = (lng - _LNG) * _KX, (lat - _LAT) * 111320.0
            self.assertGreaterEqual(e - 0.6, -1e-6)
            self.assertLessEqual(e + 0.6, 10 + 1e-6)
            self.assertGreaterEqual(n - 0.6, -1e-6)

    def test_too_big_to_fit_gives_none(self):
        self.assertEqual(yp.fill_positions(_RING, 8.0, 12.0, 0.5), [])

    def test_a_rectangle_is_the_maps(self):
        ring = yp.rectangle(_LAT, _LNG, 3.0, 1.2, 90.0)
        es = [(p[0] - _LNG) * _KX for p in ring[:-1]]
        ns = [(p[1] - _LAT) * 111320.0 for p in ring[:-1]]
        self.assertAlmostEqual(max(es) - min(es), 3.0, places=3)
        self.assertAlmostEqual(max(ns) - min(ns), 1.2, places=3)

    def test_areas_carry_their_kind_and_one_group(self):
        cfg = {"kind": "bed", "place": "rectangle", "place_length_m": 3.0,
               "place_width_m": 1.2, "raised_cm": 45, "now": "bare",
               "pattern": {"kind": "row"}}
        feats = yp.area_features(cfg, [{"lat": _LAT, "lng": _LNG,
                                        "bearing": 0.0},
                                       {"lat": _LAT, "lng": _LNG + 2 / _KX,
                                        "bearing": 0.0}])
        self.assertEqual(len(feats), 2)
        groups = {f["properties"]["placement_group_id"] for f in feats}
        self.assertEqual(len(groups), 1)
        props = feats[0]["properties"]
        self.assertEqual((props["kind"], props["raised_cm"], props["now"]),
                         ("bed", 45, "bare"))
        self.assertAlmostEqual(props["area_m2"], 3.6, places=1)
        self.assertNotIn("pattern", props)


class _Main:
    def __init__(self):
        self._project = {"features": []}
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

    def statusBar(self):
        main = self

        class _B:
            def showMessage(self, text, *_):
                main.status.append(text)
        return _B()


class TheFlowAddsOneStep(unittest.TestCase):
    def test_a_row_of_objects_is_one_undo_step(self):
        from unittest import mock
        from src import yard_pattern_flow as flow
        main = _Main()
        payload = {"what": "object", "id": "native_bee_log",
                   "name": "Native Bee Log", "size_m": 1.2,
                   "items": [{"lat": _LAT, "lng": _LNG + i / _KX,
                              "bearing": 90} for i in range(4)]}
        with mock.patch("src.db.structures.get_structure",
                        return_value={"id": "native_bee_log",
                                      "name": "Native Bee Log",
                                      "size_m": 1.0}):
            n = flow.on_placed(main, json.dumps(payload))
        self.assertEqual(n, 4)
        self.assertEqual(main.checkpoints, ["place 4 Native Bee Log"])
        self.assertEqual(main.rendered, 1)
        props = [f["properties"] for f in main._project["features"]]
        self.assertEqual({p["struct_def"]["size_m"] for p in props}, {1.2})
        self.assertEqual({p["bearing_deg"] for p in props}, {90.0})
        self.assertEqual(len({p["placement_group_id"] for p in props}), 1)
        self.assertIn("Ctrl+Z", main.status[-1])

    def test_fill_an_area_with_beds(self):
        from src import yard_pattern_flow as flow
        main = _Main()
        cfg = {"kind": "bed", "place": "rectangle", "place_length_m": 2.0,
               "place_width_m": 1.0}
        n = flow.fill(main, _RING, {"payload": {"what": "area",
                                                "config": cfg},
                                    "gap_m": 0.5, "words": "Bed"})
        # 10 m / 1.5 -> 6 across; 6 m / 2.5 -> 2 up
        self.assertEqual(n, 12)
        self.assertEqual(len(main.checkpoints), 1)


class TheYardTabOffersThem(unittest.TestCase):
    def test_every_pattern_has_words_and_a_wall_object_none(self):
        self.assertEqual([k for k, _w in yp.PATTERNS],
                         ["single", "row", "grid", "circle", "fill"])
        from src.db.structures import get_structure
        self.assertTrue(get_structure("door")["on_wall"])

    def test_the_map_page_loads_the_chunk(self):
        html = (_ROOT / "html" / "map.html").read_text(encoding="utf-8")
        self.assertIn('map/05f-yardpatterns.js', html)
        core = (_ROOT / "html" / "map" / "01-core.js").read_text(
            encoding="utf-8")
        self.assertIn("yardPatternClick(lat, lng)", core)


if __name__ == "__main__":
    unittest.main()


try:
    from PyQt6.QtWidgets import QApplication
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheYardTabsControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls._app = QApplication.instance() or QApplication(["sp-patterns"])

    def setUp(self):
        from src.yard_palette import YardPalette
        self.p = YardPalette()
        self.addCleanup(self.p.deleteLater)
        self.sent = []
        for sig in ("draw_area_requested", "place_object_requested",
                    "fill_requested"):
            getattr(self.p, sig).connect(
                lambda d, s=sig: self.sent.append((s, d)))

    def _visible(self, key):
        w = self.p._pattern.get(key)
        return w is not None and self.p._form.isRowVisible(w)

    def test_an_object_offers_every_pattern(self):
        self.p.choose("bee_log")
        how = self.p._pattern["how"]
        self.assertEqual([how.itemData(i) for i in range(how.count())],
                         ["single", "row", "grid", "circle", "fill"])
        self.assertFalse(self._visible("gap"))
        how.setCurrentIndex(how.findData("row"))
        self.assertTrue(self._visible("gap"))
        self.assertTrue(self._visible("turn"))       # a log is 1.2 x 0.4 m
        self.p._on_verb()
        sig, sd = self.sent[-1]
        self.assertEqual(sig, "place_object_requested")
        self.assertEqual(sd["pattern"]["kind"], "row")

    def test_a_round_one_has_no_long_side(self):
        self.p.choose("brush_pile")
        how = self.p._pattern["how"]
        how.setCurrentIndex(how.findData("circle"))
        self.assertFalse(self._visible("turn"))

    def test_an_object_on_a_wall_takes_none(self):
        self.p.choose("door")
        self.assertEqual(self.p._pattern, {})

    def test_an_area_takes_one_only_when_placed_whole(self):
        self.p.choose("bed")
        place = self.p._shape["place"]
        place.setCurrentIndex(place.findData("outline"))
        self.assertFalse(self._visible("how"))
        self.assertEqual(self.p.pattern()["kind"], "single")
        place.setCurrentIndex(place.findData("rectangle"))
        self.assertTrue(self._visible("how"))
        how = self.p._pattern["how"]
        how.setCurrentIndex(how.findData("row"))
        self.assertTrue(self._visible("turn"))
        self.p._on_verb()
        sig, props = self.sent[-1]
        self.assertEqual(sig, "draw_area_requested")
        self.assertEqual(props["pattern"]["kind"], "row")
        self.assertEqual(props["place"], "rectangle")

    def test_fill_an_area_asks_for_an_outline(self):
        self.p.choose("bee_log")
        how = self.p._pattern["how"]
        how.setCurrentIndex(how.findData("fill"))
        self.p._on_verb()
        sig, spec = self.sent[-1]
        self.assertEqual(sig, "fill_requested")
        self.assertEqual(spec["payload"]["what"], "object")
        self.assertEqual(spec["payload"]["id"], "native_bee_log")
        self.assertEqual(self.p._armed_mode, "fill")
