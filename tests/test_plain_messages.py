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

    def test_the_two_questions_name_the_design(self):
        self.assertEqual(pm.save_before_closing_text("Back yard"),
                         "Save changes to \"Back yard\" before closing?")
        self.assertEqual(
            pm.discard_for_new_text("Back yard"),
            "Discard unsaved changes to \"Back yard\" and start a new yard?")
        self.assertIn("this design", pm.save_before_closing_text(""))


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

    def test_the_exit_prompt_has_three_buttons(self):
        from PyQt6.QtWidgets import QMessageBox
        B = QMessageBox.StandardButton
        for button, expected in ((B.Save, "save"), (B.Discard, "discard"),
                                 (B.Cancel, "cancel")):
            with self._answer(button):
                self.assertEqual(pm.ask_save_before_closing(None, "Yard"),
                                 expected)
        box = self.shown[-1]
        self.assertEqual(len(box.buttons()), 3)
        self.assertEqual(box.button(B.Discard).text(), "Don't save")
        self.assertEqual(box.text(), "Save changes to \"Yard\" before closing?")

    def test_starting_a_new_yard_defaults_to_keeping_the_work(self):
        from PyQt6.QtWidgets import QMessageBox
        B = QMessageBox.StandardButton
        with self._answer(B.Cancel):
            self.assertFalse(pm.ask_discard_for_new(None, "Yard"))
        with self._answer(B.Discard):
            self.assertTrue(pm.ask_discard_for_new(None, "Yard"))
        self.assertEqual(self.shown[-1].defaultButton(),
                         self.shown[-1].button(B.Cancel))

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
        with mock.patch.object(pm, "ask_save_before_closing",
                               return_value=choice):
            try:
                _main_window_class().closeEvent(fake, event)
            except TypeError:
                pass          # past the prompt: super() needs a real window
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


if __name__ == "__main__":
    unittest.main()
