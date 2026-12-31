"""
tests/test_area_details.py — *Details…* on a drawn path or bed (V5.22, F526 and
F534; ``src/area_details.py``, ``src/option_form.py``).

The owner asked for the cost of gravel paths, and a cost is compared: gravel,
then wood chips, then gravel again. Until V5.22 a path had to be taken away and
drawn anew to be anything else. Held here: an answer is one undo step and the map
says it at once; the price under the questions is the one everything else says;
and a question an older design never answered stays unanswered.
"""

import os
import sys
import unittest
from contextlib import contextmanager
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp  # noqa: E402
from tests.test_loose_ground import area  # noqa: E402

from src import loose_ground as lg  # noqa: E402
from src import yard_kinds as Y  # noqa: E402

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


class _Map:
    def __init__(self):
        self.drawn, self.notes = [], []

    def load_shape(self, shape):
        self.drawn.append(shape)

    def set_area_note(self, shape_id, words):
        self.notes.append((shape_id, words))


class _Main:
    def __init__(self, *features):
        self._project = {"type": "FeatureCollection", "properties": {},
                         "features": list(features)}
        self.map_widget = _Map()
        self.checkpoints, self.modified = [], 0
        main = self

        class _P:
            @contextmanager
            def checkpoint(self, label):
                main.checkpoints.append(label)
                yield
        self._persistence = _P()

    def _mark_modified(self):
        self.modified += 1


def drawn(key, **options):
    f = area(key, 0, 0, 6, 1, **options)
    f["properties"]["shape_id"] = "s1"
    return f


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class AskedAgain(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _open(self, main, said=1, **answers):
        """Open it, give those answers and press OK; ``self.seen`` is what the
        window showed first."""
        from src import area_details as ad

        def answer(dialog):
            self.addCleanup(dialog.deleteLater)
            self.dialog, self.seen = dialog, dialog.answers()
            for key, value in answers.items():
                box = dialog.boxes[key]
                if hasattr(box, "findData"):
                    box.setCurrentIndex(box.findData(value))
                else:
                    box.setValue(value)
            return said
        with mock.patch("src.area_details._exec", side_effect=answer):
            return ad.open_for(main, "s1")

    def _props(self, main):
        return main._project["features"][0]["properties"]

    def test_a_gravel_path_becomes_wood_chips_in_one_step(self):
        main = _Main(drawn("path", surface="gravel", depth_cm=12))
        self.assertTrue(self._open(main, surface="wood_chips"))
        self.assertEqual(self.seen, {"surface": "gravel", "depth_cm": 12.0})
        props = self._props(main)
        self.assertEqual((props["surface"], props["depth_cm"]),
                         ("wood_chips", 12.0))
        self.assertEqual((main.checkpoints, main.modified),
                         (["path details"], 1))
        (shape,) = main.map_widget.drawn
        self.assertEqual((shape["shape_id"], shape["kind_words"]),
                         ("s1", "Path: wood chips"))
        self.assertTrue(shape["note"].startswith("Wood chips: about $"))
        self.assertTrue(shape["details"])

    def test_paved_it_has_no_depth_and_no_price(self):
        main = _Main(drawn("path", surface="gravel"))
        self._open(main, surface="flagstone")
        self.assertNotIn("depth_cm", self._props(main))
        self.assertEqual(main.map_widget.drawn[0]["note"], "")

    def test_a_paved_patio_becomes_gravel_and_goes_back(self):
        """With gravel's colour on the map, and its price (V5.22, F537)."""
        main = _Main(drawn("patio", surface="flagstone"))
        paved = self._props(main)["fill_color"]
        self.assertTrue(self._open(main, surface="gravel"))
        props = self._props(main)
        self.assertEqual((props["surface"], props["depth_cm"],
                          props["fill_color"]),
                         ("gravel", Y.PATH_DEPTH_CM, Y.GRAVEL_COLOURS[0]))
        shape = main.map_widget.drawn[-1]
        self.assertEqual(shape["kind_words"], "Patio: gravel")
        self.assertTrue(shape["note"].startswith("Gravel: about $"))
        self.assertTrue(self._open(main, surface="flagstone"))
        self.assertNotIn("depth_cm", self._props(main))
        self.assertEqual(self._props(main)["fill_color"], paved)
        self.assertEqual(main.map_widget.drawn[-1]["note"], "")

    def test_nothing_changed_is_nothing_saved(self):
        """Not an undo step either, for an older design's path and bed too,
        which hold fewer answers than the window asks."""
        old_path, old_bed = drawn("path", surface="gravel"), drawn("bed")
        del old_path["properties"]["depth_cm"]
        for key in ("now", "covered", "raised_cm"):
            old_bed["properties"].pop(key)
        for f in (drawn("path", surface="gravel"), drawn("path"),
                  drawn("bed", covered="gravel"), drawn("mulch"),
                  drawn("patio"), old_path, old_bed):
            was = dict(f["properties"])
            main = _Main(f)
            with self.subTest(was):
                self.assertFalse(self._open(main))
                self.assertEqual(self._props(main), was)
                self.assertEqual((main.checkpoints, main.modified,
                                  main.map_widget.drawn), ([], 0, []))

    def test_cancel_is_nothing_saved(self):
        main = _Main(drawn("path", surface="gravel"))
        self.assertFalse(self._open(main, said=0, surface="pavers"))
        self.assertEqual(self._props(main)["surface"], "gravel")

    def test_what_nobody_answered_stays_unanswered(self):
        """P9: a bed from before *There now* was asked is read as it was. The
        window showed it as lawn, and OK would have had its sod taken off."""
        bed = drawn("bed")
        del bed["properties"]["now"]
        main = _Main(bed)
        self.assertTrue(self._open(main, covered="gravel"))
        box = self.dialog.boxes["now"]
        self.assertEqual(box.itemText(box.currentIndex()), "Not said")
        self.assertNotIn("now", self._props(main))
        self.assertEqual(self._props(main)["covered"], "gravel")
        self.assertTrue(self._open(main, now="bare"))
        self.assertEqual(self._props(main)["now"], "bare")

    def test_what_a_file_may_hold(self):
        """An answer with no words here, or a depth that is no number."""
        path = drawn("path", surface="gravel")
        path["properties"].update(surface="cobbles", depth_cm="deep")
        main = _Main(path)
        self.assertFalse(self._open(main))
        box = self.dialog.boxes["surface"]
        self.assertEqual(box.itemText(box.currentIndex()), "As it is")
        self.assertEqual(self._props(main)["surface"], "cobbles")

    def test_the_price_follows_the_answers(self):
        """For this path's own size, and the words the map will say."""
        main = _Main(drawn("path", surface="flagstone"))
        self._open(main, said=0)
        line, boxes = self.dialog.price, self.dialog.boxes
        self.assertTrue(line.isHidden())
        boxes["surface"].setCurrentIndex(boxes["surface"].findData("gravel"))
        self.assertFalse(line.isHidden())
        self.assertEqual(line.text(), lg.words_for(drawn(
            "path", surface="gravel")))
        boxes["depth_cm"].setValue(20)
        self.assertEqual(line.text(), lg.words_for(drawn(
            "path", surface="gravel", depth_cm=20)))
        boxes["depth_cm"].setValue(0)
        self.assertTrue(line.isHidden())

    def test_only_what_has_something_to_change(self):
        from src import area_details as ad
        with mock.patch("src.area_details._exec") as asked:
            for f in (drawn("lawn"), drawn("deck"), drawn("building")):
                self.assertFalse(ad.open_for(_Main(f), "s1"))
            self.assertFalse(ad.open_for(_Main(drawn("path")), "gone"))
        asked.assert_not_called()


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class ThePriceOnTheMap(unittest.TestCase):
    """What an area costs is said when it is drawn, and again when it is
    reshaped: a longer path at the old price is a wrong price."""

    _WHERE = "[[53.5,-113.5],[53.5,-113.4999],[53.5001,-113.4999]]"

    def _router(self, *features):
        from src.controllers.map_events import MapEventRouter
        main = mock.MagicMock()
        main._project = {"features": list(features)}
        return main, MapEventRouter(main)

    def _draw(self, key, **options):
        from src.controllers.mode import ModeController
        main, router = self._router()
        payload = Y.drawn_props(key, **options)
        payload.pop("element_type")
        ModeController(main)._enter_shape_mode(payload)
        router._on_shape_complete("s1", self._WHERE, "", payload["shape_type"],
                                  "#8d6e63", "#5d4037", 0.35, "8 4", 38.0, 0.0)
        return main, main._project["features"][-1]

    def _said(self, main):
        return main.statusBar().showMessage.call_args[0][0]

    def test_drawn(self):
        main, path = self._draw("path", surface="gravel", depth_cm=15)
        self.assertEqual((path["properties"]["surface"],
                          path["properties"]["depth_cm"]), ("gravel", 15))
        words = lg.words_for(path)
        self.assertTrue(words.startswith("Gravel: about $"), words)
        main.map_widget.set_area_note.assert_called_with("s1", words)
        self.assertTrue(self._said(main).endswith(f". {words}"),
                        self._said(main))

    def test_a_bed_under_gravel(self):
        main, bed = self._draw("bed", covered="gravel")
        self.assertEqual(bed["properties"]["covered"], "gravel")
        self.assertIn("Gravel: about $", self._said(main))

    def test_what_has_no_price_says_none(self):
        main, _bed = self._draw("bed")
        self.assertNotIn("$", self._said(main))
        main.map_widget.set_area_note.assert_not_called()

    def test_reshaped(self):
        main, path = self._draw("path", surface="gravel")
        from src.controllers.map_events import MapEventRouter
        was = lg.words_for(path)
        MapEventRouter(main)._on_shape_geom_changed("s1", [
            [53.5, -113.5], [53.5, -113.4999], [53.5003, -113.4999]])
        words = lg.words_for(path)
        self.assertNotEqual(words, was)
        main.map_widget.set_area_note.assert_called_with("s1", words)

    def test_the_map_is_told_with_a_saved_design_too(self):
        from src.project import feature_to_shape
        for f, words in ((drawn("path", surface="gravel"), "Gravel: about $"),
                         (drawn("bed", covered="gravel"), "Gravel: about $"),
                         (drawn("lawn"), "")):
            shape = feature_to_shape(f)
            self.assertTrue(shape["note"].startswith(words), shape["note"])
            self.assertEqual(bool(shape["note"]), bool(words))
            self.assertEqual(shape["details"], Y.has_details(f))


if __name__ == "__main__":
    unittest.main()
