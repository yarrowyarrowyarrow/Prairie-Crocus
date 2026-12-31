"""
tests/test_plain_messages.py — a failed open, save or plan says what happened
and what to do, and closing asks to save (V3.18, WD-4).

docs/homeowner/09-words.md §3.7. A damaged design file showed a JSON parser's
"Expecting value: line 1 column 1", and closing with unsaved work offered only
*Exit anyway?*. Every box goes through ``plain_messages._run``, replaced here so
nothing waits for an answer.
"""

import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp  # noqa: E402
from src import plain_messages as pm  # noqa: E402


def _qt():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
        return qapp()
    except Exception:                                      # noqa: BLE001
        return None


class TestTheWords(unittest.TestCase):

    def test_open_names_the_file_and_says_the_rest_are_fine(self):
        text = pm.open_failed_text("/home/a/Back yard.perma.geojson")
        # The design's name, not its file's: ".perma.geojson" is never shown
        # (vocabulary.NEVER; V3.42).
        self.assertTrue(text.startswith("Couldn't open \"Back yard\"."), text)
        self.assertIn("damaged or from a newer version", text)
        self.assertIn("Your other designs are fine", text)

    def test_save_says_the_work_is_still_open_and_what_to_try(self):
        text = pm.save_failed_text("Back yard")
        self.assertIn("Couldn't save \"Back yard\"", text)
        self.assertIn("still open", text)
        self.assertIn("Save As", text)

    def test_a_printed_plan_open_in_its_reader_says_what_to_do(self):
        """V5.09 (F418): it showed Windows' own "[Errno 13] Permission
        denied"."""
        text = pm.export_failed_text("design.pdf")
        self.assertTrue(text.startswith("Couldn't save \"design.pdf\"."), text)
        self.assertIn("open in another program", text)
        self.assertIn("give it another name", text)
        self.assertNotIn("Errno", text)

    def test_a_plan_printed_without_a_part_names_it(self):
        """V5.11 (F415): one page that cannot be drawn does not cost the rest,
        and a person is told before they stand at the nursery without a list."""
        self.assertEqual(
            pm.printed_without_text("plan.pdf", ["the shopping list"]),
            "\"plan.pdf\" was saved without the shopping list, which could not "
            "be drawn. Your design is safe. Try printing it again.")
        self.assertIn("without the walk, the ground and the heights, which",
                      pm.printed_without_text("plan.pdf", [
                          "the walk", "the ground", "the heights"]))

    def test_a_plan_failure_is_worded_by_its_cause(self):
        self.assertIn("no plants matched everything you asked for",
                      pm.plan_failed_text(
                          "offline generation found no plants or "
                          "communities to place"))
        self.assertIn("no yard outline or address",
                      pm.plan_failed_text("no site location: pass a "
                                          "boundary or site_config"))
        self.assertIn("Check that your yard outline or bed is closed",
                      pm.plan_failed_text("Unexpected error: KeyError 'x'"))

    def test_no_message_carries_the_generators_words(self):
        for detail in ("offline generation found no plants or communities",
                       "no site location: pass a boundary",
                       "Unexpected error during generation: boom"):
            text = pm.plan_failed_text(detail)
            self.assertNotIn("offline generation", text)
            self.assertNotIn("site_config", text)
            self.assertNotIn("boom", text)

    def test_the_question_names_the_design(self):
        self.assertEqual(pm.save_first_text("Back yard", closing=True),
                         "Save changes to \"Back yard\" before closing?")
        self.assertEqual(pm.save_first_text("Back yard"),
                         "Save changes to \"Back yard\" first?")
        self.assertIn("this design", pm.save_first_text(""))


@unittest.skipIf(_qt() is None, "PyQt6 not installed in this env")
class TestTheBoxes(unittest.TestCase):

    def setUp(self):
        self.app = _qt()
        self.shown = []

    def _answer(self, button=None):
        def run(box):
            self.shown.append(box)
            return button
        return mock.patch.object(pm, "_run", run)

    def test_a_damaged_file_shows_the_new_text_and_no_parser_message(self):
        from src.project import load_project
        path = os.path.join(tempfile.mkdtemp(), "Back yard.perma.geojson")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write('{"type": "FeatureCollection", "features": [')
        with self._answer(), \
                self.assertLogs("sitepattern", level="ERROR") as logs:
            try:
                load_project(path)
            except Exception:                              # noqa: BLE001
                pm.tell_open_failed(None, path)
        box = self.shown[0]
        self.assertEqual(box.text(), pm.open_failed_text(path))
        self.assertNotIn("Expecting", box.text())
        self.assertNotIn("line 1", box.text())
        self.assertIn("log", box.detailedText())
        record = logs.records[0]
        self.assertIsInstance(record.exc_info[1], json.JSONDecodeError)

    def test_the_question_has_three_buttons(self):
        from PyQt6.QtWidgets import QMessageBox
        B = QMessageBox.StandardButton
        for button, expected in ((B.Save, "save"), (B.Discard, "discard"),
                                 (B.Cancel, "cancel")):
            with self._answer(button):
                self.assertEqual(pm.ask_save_first(None, "Yard"), expected)
        box = self.shown[-1]
        self.assertEqual(len(box.buttons()), 3)
        self.assertEqual(box.button(B.Discard).text(), "Don't save")
        self.assertEqual(box.defaultButton(), box.button(B.Save))
        self.assertEqual(box.text(), "Save changes to \"Yard\" first?")

    def test_a_question_has_room_for_an_address(self):
        """V5.09 (F418): Rename opened 200 px wide, with a third of an address
        showing. Qt takes no width for the box itself, only for its line."""
        from PyQt6.QtWidgets import QInputDialog
        widths = []

        def run(box):
            self.assertIsInstance(box, QInputDialog)
            box.show()
            self.app.processEvents()
            widths.append(box.width())
            box.close()
            return True
        with mock.patch.object(pm, "_run", run):
            self.assertEqual(pm.ask_design_name(
                None, title="Rename design", label="New name:",
                suggested="  4823   Ravine Drive "), "4823 Ravine Drive")
            self.assertEqual(pm.ask_words(None, "Add Note", "Note text:"), "")
        self.assertGreaterEqual(min(widths), pm.ASK_WIDTH)
        with self._answer(0):
            self.assertIsNone(pm.ask_words(None, "Add Note", "Note text:", "x"))
            self.assertEqual(pm.ask_design_name(None, suggested="x"), "")

    def test_nothing_asks_a_question_another_way(self):
        import re
        src = os.path.dirname(os.path.abspath(pm.__file__))
        found = []
        for folder, _dirs, files in os.walk(src):
            for name in files:
                if name.endswith(".py"):
                    path = os.path.join(folder, name)
                    with open(path, encoding="utf-8") as fh:
                        if re.search(r"QInputDialog\.getText", fh.read()):
                            found.append(os.path.relpath(path, src))
        self.assertEqual(found, [], "ask with plain_messages.ask_words")

    def test_a_failed_export_says_what_to_try(self):
        with self._answer(), self.assertLogs("sitepattern", level="ERROR"):
            try:
                raise PermissionError(13, "Permission denied", "C:\\plan.pdf")
            except PermissionError:
                pm.tell_export_failed(None, "plan.pdf")
        self.assertEqual(self.shown[0].text(), pm.export_failed_text("plan.pdf"))
        self.assertIn("open in another program", self.shown[0].text())
        self.assertNotIn("Errno", self.shown[0].text())


def _main_window_class():
    try:
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        from src.app import MainWindow
        return MainWindow
    except Exception:                                      # noqa: BLE001
        return None


@unittest.skipIf(_qt() is None or _main_window_class() is None,
                 "needs PyQt6 and PyQt6-WebEngine")
class TestClosingWithUnsavedWork(unittest.TestCase):
    """The window stays open unless the work is saved or let go."""

    def _close(self, choice, save_works=True):
        fake = mock.MagicMock()
        fake._modified = True
        fake._project = {"properties": {"project_name": "Yard"}}

        def on_save():
            if save_works:
                fake._modified = False

        fake._on_save.side_effect = on_save
        event = mock.MagicMock()
        with mock.patch.object(pm, "ask_save_first",
                               return_value=choice) as asked:
            try:
                _main_window_class().closeEvent(fake, event)
            except TypeError:
                pass          # past the prompt: super() needs a real window
        asked.assert_called_once_with(fake, "Yard", True)
        return fake, event

    def test_cancel_keeps_the_window(self):
        fake, event = self._close("cancel")
        event.ignore.assert_called_once()
        fake._on_save.assert_not_called()

    def test_a_save_that_did_not_happen_keeps_the_window(self):
        fake, event = self._close("save", save_works=False)
        fake._on_save.assert_called_once()
        event.ignore.assert_called_once()

    def test_a_save_that_worked_closes(self):
        fake, event = self._close("save", save_works=True)
        fake._on_save.assert_called_once()
        event.ignore.assert_not_called()

    def test_dont_save_closes_without_saving(self):
        fake, event = self._close("discard")
        fake._on_save.assert_not_called()
        event.ignore.assert_not_called()


#: Whoever puts another design in the window's place, and need not ask: the
#: launch, with nothing open yet, and ``on_graduate``'s own step, which it
#: takes once it has asked.
_NOTHING_TO_LOSE = {"_open_last_design", "open_in_design"}


class TestNobodyReplacesADesignUnasked(unittest.TestCase):
    """V5.13: *Open…* threw a plan of 279 plants away without a word."""

    def test_all_of_them_ask(self):
        import ast
        import pathlib
        root = pathlib.Path(__file__).resolve().parent.parent / "src"
        askers, silent = set(), set()
        for path in sorted(root.rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for fn in ast.walk(tree):
                if not isinstance(fn, ast.FunctionDef):
                    continue
                names = {getattr(n.func, "attr", getattr(n.func, "id", ""))
                         for n in ast.walk(fn) if isinstance(n, ast.Call)}
                # (A loader asked for by its name went unseen here until the
                # wild landscapes' *Take into Design* was tried by hand.)
                said = {n.value for n in ast.walk(fn)
                        if isinstance(n, ast.Constant)}
                if ("_load_from_path" in names | said or fn.name == "_on_new"
                        or "open_in_design" in names):
                    (askers if "may_go" in names else silent).add(fn.name)
        self.assertEqual(silent, _NOTHING_TO_LOSE)
        self.assertEqual(askers, {"_on_new", "_on_open", "_open",
                                  "open_example", "on_graduate"})


@unittest.skipIf(_qt() is None or _main_window_class() is None,
                 "needs PyQt6 and PyQt6-WebEngine")
class TestAnotherDesignInItsPlace(unittest.TestCase):

    def _with(self, answer, act, save_works=True, modified=True):
        """``act`` on a window with unsaved work, the question answered
        ``answer``: the window, and how often it was asked."""
        fake = mock.MagicMock()
        fake._modified = modified
        fake._project = {"properties": {"project_name": "Yard"}}

        def on_save():
            if save_works:
                fake._modified = False

        fake._on_save.side_effect = on_save
        with mock.patch.object(pm, "ask_save_first",
                               return_value=answer) as asked:
            act(fake)
        return fake, asked.call_count

    def _open_from_the_list(self, fake):
        from PyQt6.QtWidgets import QDialog
        with mock.patch("src.saves_dialog.SavesDialog") as dialog:
            dialog.return_value.exec.return_value = (
                QDialog.DialogCode.Accepted)
            dialog.return_value.chosen.return_value = "/x.perma.geojson"
            _main_window_class()._on_open(fake)

    def test_open(self):
        for answer, saves, opens in (("cancel", 0, 0), ("discard", 0, 1),
                                     ("save", 1, 1)):
            fake, asked = self._with(answer, self._open_from_the_list)
            self.assertEqual((asked, fake._on_save.call_count,
                              fake._load_from_path.call_count),
                             (1, saves, opens), answer)

    def test_a_save_that_did_not_happen_opens_nothing(self):
        fake, _asked = self._with("save", self._open_from_the_list,
                                  save_works=False)
        fake._load_from_path.assert_not_called()

    def test_with_nothing_unsaved_nobody_is_asked(self):
        fake, asked = self._with("cancel", self._open_from_the_list,
                                 modified=False)
        self.assertEqual((asked, fake._load_from_path.call_count), (0, 1))

    def test_a_design_of_the_start_screen_and_a_new_yard(self):
        from src import start_flow
        fake, asked = self._with("cancel", lambda main: start_flow._open(
            main, "/x.perma.geojson"))
        self.assertEqual((asked, fake._load_from_path.call_count), (1, 0))
        kept = []
        _fake, asked = self._with("cancel", lambda main: kept.append(
            _main_window_class()._on_new(main)))
        self.assertEqual((asked, kept), (1, [False]))

    def test_the_example(self):
        from src import onboarding_flow
        fake, asked = self._with("cancel", onboarding_flow.open_example)
        self.assertEqual((asked, fake._load_from_path.call_count), (1, 0))

    def test_a_wild_landscape(self):
        """*Take into Design* writes the landscape as a design and opens it."""
        from src import graduation, graduation_flow
        win = mock.MagicMock()
        for answer, opens in (("cancel", 0), ("discard", 1)):
            def take(main):
                win._main = main
                graduation_flow.on_graduate(win)
            with mock.patch.object(graduation, "plant_records", return_value=[1]), \
                    mock.patch.object(graduation, "graduate"), \
                    mock.patch.object(graduation, "save_as_design",
                                      return_value="/x.perma.geojson") as kept:
                fake, asked = self._with(answer, take)
            self.assertEqual((asked, kept.call_count,
                              fake._load_from_path.call_count),
                             (1, opens, opens), answer)


if __name__ == "__main__":
    unittest.main()
