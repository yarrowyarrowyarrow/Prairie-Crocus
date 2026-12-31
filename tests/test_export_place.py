"""
tests/test_export_place.py — a save box opens where a person's files are, with
the yard's name in it, and a box that opens a file where the last was found
(V5.13, F440).

It opened in the folder the program was started from, as ``design.pdf`` for
every yard: the program's own folder in an install, where nothing may be
written.
"""

import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from PyQt6.QtCore import QStandardPaths                       # noqa: F401
    from PyQt6.QtWidgets import QFileDialog
    _QT = True
except ImportError:
    _QT = False

from src import export_place, settings

_SRC = pathlib.Path(__file__).resolve().parent.parent / "src"


def _yard(name=None):
    return {"properties": {} if name is None else {"project_name": name}}


class TheName(unittest.TestCase):

    def test_it_is_the_yards_and_what_the_file_is(self):
        name = export_place.file_name
        self.assertEqual(name(_yard("Bungalow on a lane"), "plan", ".pdf"),
                         "Bungalow on a lane - plan.pdf")
        self.assertEqual(name(_yard("Front/back: ours"), "year 5", ".png"),
                         "Front back ours - year 5.png")
        for nobody in (_yard(), _yard("Untitled Design"), {}, None):
            self.assertEqual(name(nobody, "plant order", ".csv"),
                             "Plant order.csv")


@unittest.skipUnless(_QT, "PyQt6 not installed in this env")
class ThePlace(unittest.TestCase):

    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.documents = os.path.join(self.home, "Documents")
        os.mkdir(self.documents)
        for patch in (
                mock.patch.object(settings, "_CONFIG_PATH",
                                  os.path.join(self.home, "config.json")),
                mock.patch("PyQt6.QtCore.QStandardPaths.writableLocation",
                           return_value=self.documents)):
            patch.start()
            self.addCleanup(patch.stop)

    def _ask(self, chosen, name="Yard - plan.pdf", *endings):
        with mock.patch.object(QFileDialog, "getSaveFileName",
                               return_value=(chosen, "")) as box:
            got = export_place.ask(None, "Save", name, "PDF (*.pdf)",
                                   *(endings or (".pdf",)))
        return got, box.call_args.args[2]

    def test_it_opens_in_documents_and_then_where_the_last_one_went(self):
        got, offered = self._ask(os.path.join(self.home, "mine"))
        self.assertEqual(offered, os.path.join(self.documents,
                                               "Yard - plan.pdf"))
        self.assertEqual(got, os.path.join(self.home, "mine.pdf"))
        _got, offered = self._ask("")
        self.assertEqual(os.path.dirname(offered), self.home)

    def test_a_folder_that_has_gone_is_not_offered(self):
        gone = os.path.join(self.home, "stick")
        os.mkdir(gone)
        self._ask(os.path.join(gone, "a.pdf"))
        os.rmdir(gone)
        self.assertEqual(export_place.folder(), self.documents)

    def test_closing_the_box_saves_nothing_and_remembers_nothing(self):
        got, _ = self._ask("")
        self.assertEqual(got, "")
        self.assertEqual(settings.load_config(), {})

    def test_an_ending_a_person_typed_is_kept(self):
        got, _ = self._ask(os.path.join(self.home, "list.CSV"), "p.txt",
                           ".txt", ".csv")
        self.assertTrue(got.endswith("list.CSV"))

    def test_no_other_box_picks_its_own_folder(self):
        """The one exception is Save As, which goes by where the design is."""
        def asking(box):
            return sorted(str(p.relative_to(_SRC)).replace(os.sep, "/")
                          for p in _SRC.rglob("*.py")
                          if f"{box}(" in p.read_text(encoding="utf-8"))
        self.assertEqual(asking("getSaveFileName"),
                         ["controllers/persistence.py", "export_place.py"])
        self.assertEqual(asking("getOpenFileName"), ["export_place.py"])

    def _pick(self, chosen, what="design"):
        with mock.patch.object(QFileDialog, "getOpenFileName",
                               return_value=(chosen, "")) as box:
            got = export_place.pick(None, "Open", "All files (*)", what)
        return got, box.call_args.args[2]

    def test_a_file_is_looked_for_where_the_last_of_its_kind_was(self):
        """*Open a file…* looked in the program's own folder."""
        stick = os.path.join(self.home, "stick")
        os.mkdir(stick)
        mine = os.path.join(stick, "yard.perma.geojson")
        self.assertEqual(self._pick(mine), (mine, self.documents))
        self.assertEqual(self._pick(""), ("", stick))
        # A photograph is not looked for where the designs are, nor is a plan
        # printed where one was opened from.
        self.assertEqual(self._pick("", "photo")[1], self.documents)
        self.assertEqual(export_place.folder(), self.documents)
        os.rmdir(stick)
        self.assertEqual(self._pick("")[1], self.documents)


if __name__ == "__main__":
    unittest.main()
