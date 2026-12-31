"""
tests/test_print_flow.py — *File › Print the Plan (PDF)…* (``src/print_flow.py``,
F415, V5.11).

What a person prints first is a plan made a minute ago, whose plants have never
been on their screen: the photographs are fetched before the plan is written,
only the ones it will show, and never for long. No network here: a stand-in for
``image_cache.fetches`` answers, or does not.

    QT_QPA_PLATFORM=offscreen python -m unittest tests.test_print_flow -v
"""

import os
import shutil
import tempfile
import time
import types
import unittest
from contextlib import nullcontext
from unittest import mock

from tests._support import qapp, temp_db

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from src import print_flow
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


class _Fetches:
    """Answers each request a moment later, as ``answers`` says: ``True`` came,
    ``False`` did not, ``None`` never answers."""

    AT_ONCE = 4

    def __init__(self, answers):
        self.answers = answers
        self.asked, self.out, self.most_out = [], 0, 0

    def ask(self, url, _who, _licence, then):
        from PyQt6.QtCore import QTimer
        n = len(self.asked)
        self.asked.append(url)
        self.out += 1
        self.most_out = max(self.most_out, self.out)
        answer = self.answers(n)
        if answer is None:
            return

        def tell():
            self.out -= 1
            then("/tmp/one.jpg" if answer else None)
        QTimer.singleShot(1, tell)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class GettingThePhotographs(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _get(self, many, answers, most_s=20.0, meanwhile=None):
        from PyQt6.QtCore import QTimer
        from src.photo_tiles import Tile
        tiles = [Tile(f"plant:{n}", f"Plant {n}",
                      url=f"https://p.example/{n}/small.jpg") for n in
                 range(many)]
        fetches = _Fetches(answers)
        if meanwhile:
            QTimer.singleShot(60, meanwhile)
        start = time.monotonic()
        with mock.patch("src.image_cache.fetches", fetches):
            print_flow.get(None, tiles, most_s=most_s)
        return fetches, time.monotonic() - start

    def test_all_of_them_and_then_it_goes_on(self):
        fetches, took = self._get(23, lambda n: True)
        self.assertEqual(len(set(fetches.asked)), 23)
        self.assertLess(took, 10)

    def test_a_few_at_a_time(self):
        """So that stopping sends for no more than are already on their way."""
        fetches, _took = self._get(23, lambda n: True)
        self.assertLessEqual(fetches.most_out, 4)

    def test_no_connection_is_not_waited_for(self):
        fetches, took = self._get(40, lambda n: False)
        self.assertLessEqual(len(fetches.asked), 8)
        self.assertLess(took, 10)

    def test_one_photograph_gone_is_not_no_connection(self):
        fetches, _took = self._get(12, lambda n: n not in (2, 5, 6, 7, 9))
        self.assertEqual(len(fetches.asked), 12)

    def test_a_connection_that_never_answers_ends(self):
        fetches, took = self._get(12, lambda n: None, most_s=0.2)
        self.assertEqual(len(fetches.asked), 4)
        self.assertLess(took, 5)

    def test_print_without_them_ends_it_at_once(self):
        from PyQt6.QtWidgets import QProgressDialog, QPushButton

        def press():
            box = next(w for w in self._app.topLevelWidgets()
                       if isinstance(w, QProgressDialog) and w.isVisible())
            self.assertEqual(box.labelText(),
                             "Getting 12 photographs for the plan…")
            button = box.findChild(QPushButton)
            self.assertEqual(button.text(), print_flow.WITHOUT)
            button.click()
        fetches, took = self._get(12, lambda n: None, meanwhile=press)
        self.assertEqual(len(fetches.asked), 4)
        self.assertLess(took, 10)

    def test_nothing_is_left_on_the_screen(self):
        from PyQt6.QtWidgets import QProgressDialog
        self._get(5, lambda n: True)
        self.assertFalse([w for w in self._app.topLevelWidgets()
                          if isinstance(w, QProgressDialog) and w.isVisible()])

    def test_a_photograph_that_comes_after_it_ended_is_no_trouble(self):
        """Its thread is still running when the plan is being written."""
        late = []
        fetches = _Fetches(lambda n: None)
        ask = fetches.ask
        fetches.ask = lambda *a: (late.append(a[3]), ask(*a))
        from src.photo_tiles import Tile
        tile = Tile("plant:1", "Aster", url="https://p.example/1/small.jpg")
        with mock.patch("src.image_cache.fetches", fetches):
            print_flow.get(None, [tile], most_s=0.05)
        self._app.processEvents()
        for then in late:
            then("/tmp/one.jpg")
        self._app.processEvents()


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class WhichPhotographs(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        folder = temp_db(prefix="permadesign_print_")
        cls.addClassCleanup(shutil.rmtree, folder, ignore_errors=True)
        from src.db.plants import get_all_plants
        cls.rows = [r for r in get_all_plants() if r.get("image_url")][:3]

    def _missing(self, have=(), placed=None, seen=None):
        placed = placed if placed is not None else [
            {"plant_id": r["id"]} for r in self.rows for _n in range(4)]
        with mock.patch("src.image_cache.get_cached_image", side_effect=
                        lambda url: "/tmp/x.jpg" if url in have else None):
            return [t.url for t in print_flow.missing(placed, seen)]

    def test_each_kind_once_and_the_light_copy(self):
        from src.photo_tiles import light
        self.assertEqual(sorted(self._missing()),
                         sorted(light(r["image_url"]) for r in self.rows))

    def test_not_one_this_computer_has_in_either_size(self):
        from src.photo_tiles import light
        first, second, third = (r["image_url"] for r in self.rows)
        self.assertEqual(self._missing(have={first, light(second)}),
                         [light(third)])

    def test_the_first_pages_animals_and_no_others(self):
        """The privacy words: iNaturalist's photo store sees which photographs
        a person is shown. The rest of the animals are not printed."""
        from src import pdf_cover
        store = "https://inaturalist-open-data.s3.amazonaws.com/photos"
        animals = [{"id": n, "common_name": f"Animal {n}",
                    "image_url": f"{store}/{n}/medium.jpg"} for n in range(3)]
        with mock.patch.object(pdf_cover, "animals", return_value=animals):
            self.assertEqual(self._missing(placed=[]), [
                f"{store}/{n}/small.jpg" for n in range(3)])

    def test_nothing_planted_asks_for_nothing(self):
        self.assertEqual(self._missing(placed=[]), [])


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class PrintingIt(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="print_flow_")
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        self.shown = []
        from PyQt6.QtWidgets import QWidget
        self.main = QWidget()
        self.addCleanup(self.main.deleteLater)
        self.main.map_widget = mock.Mock()
        self.main.statusBar = lambda: types.SimpleNamespace(
            showMessage=lambda words, ms=0: self.shown.append(words))
        self.main._project = {"properties": {}, "features": []}
        self.main._placed_plants = [{"plant_id": 1}]
        self.main.planning_panel = mock.Mock(get_notes=lambda: "Notes")

    def _print(self, chosen, paper=None, wanted=(), **export):
        paper = paper or types.SimpleNamespace(page=11, said=[], lacking=[])
        with mock.patch("PyQt6.QtWidgets.QFileDialog.getSaveFileName",
                        return_value=(chosen, "")) as self.asked, \
                mock.patch("src.map_furniture_flow.offline_notice_held",
                           side_effect=lambda _m: nullcontext()), \
                mock.patch.object(print_flow, "missing",
                                  return_value=list(wanted)), \
                mock.patch.object(print_flow, "get") as self.got, \
                mock.patch("src.image_cache.get_cached_image",
                           return_value=None), \
                mock.patch("src.plain_messages._run") as self.told, \
                mock.patch("src.pdf_export.export_pdf", **(
                    export or {"return_value": paper})) as self.export:
            print_flow.print_plan(self.main)

    def test_it_says_where_it_is_and_how_long(self):
        path = os.path.join(self.folder, "plan.pdf")
        self._print(path)
        self.assertEqual(self.export.call_args.args[0], path)
        self.assertEqual(self.shown,
                         [f"Open {path} to print the plan: 11 pages"])
        self.got.assert_not_called()
        self.told.assert_not_called()

    def test_a_name_without_its_ending_is_given_it(self):
        for name, saved in (("plan", "plan.pdf"), ("PLAN.PDF", "PLAN.PDF"),
                            ("yard v1.2", "yard v1.2.pdf")):
            self._print(os.path.join(self.folder, name))
            self.assertEqual(os.path.basename(self.export.call_args.args[0]),
                             saved)

    def test_changing_ones_mind_asks_nothing_and_writes_nothing(self):
        self._print("", wanted=["one"])
        self.export.assert_not_called()
        self.got.assert_not_called()
        self.main.map_widget.grab.assert_not_called()
        self.assertEqual(self.shown, [])

    def test_photographs_that_did_not_come_are_said(self):
        tile = types.SimpleNamespace(url="https://p.example/1/small.jpg")
        path = os.path.join(self.folder, "plan.pdf")
        for many, words in (
                (1, "1 photograph could not be fetched: a drawing stands in"),
                (23, "23 photographs could not be fetched: drawings stand "
                     "in")):
            self.shown.clear()
            self._print(path, wanted=[tile] * many)
            self.got.assert_called_once()
            self.assertEqual(self.shown, [
                f"Open {path} to print the plan: 11 pages. {words}"])

    def test_a_file_that_cannot_be_written_is_said_and_the_cursor_comes_back(
            self):
        """On Windows a file open in its reader cannot be written."""
        with self.assertLogs("sitepattern.src.plain_messages", "ERROR"):
            self._print(os.path.join(self.folder, "plan.pdf"),
                        side_effect=OSError("in use"))
        self.told.assert_called_once()
        self.assertIn("If it is open in another program",
                      self.told.call_args.args[0].text())
        self.assertIsNone(self._app.overrideCursor())
        self.assertEqual(self.shown, [])

    def test_a_plan_without_one_of_its_parts_says_which(self):
        """The log alone would leave a person to find out at the nursery."""
        self._print(os.path.join(self.folder, "plan.pdf"),
                    types.SimpleNamespace(page=9, said=[], lacking=[
                        "the shopping list", "the heights"]))
        self.told.assert_called_once()
        self.assertEqual(
            self.told.call_args.args[0].text(),
            "\"plan.pdf\" was saved without the shopping list and the "
            "heights, which could not be drawn. Your design is safe. Try "
            "printing it again.")

    def test_the_3d_windows_pictures_go_with_it(self):
        self.main._presentation_still = ("a still", "Year 5, June")
        self.main._before_after = (["now", "then"], "The same corner")
        self._print(os.path.join(self.folder, "plan.pdf"))
        sent = self.export.call_args.kwargs
        self.assertEqual((sent["still_pixmap"], sent["still_caption"]),
                         ("a still", "Year 5, June"))
        self.assertEqual((sent["before_after"], sent["before_after_caption"]),
                         (["now", "then"], "The same corner"))


if __name__ == "__main__":
    unittest.main()
