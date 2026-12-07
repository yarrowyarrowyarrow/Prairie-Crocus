"""
tests/test_suite_setup.py — what ``tests/__init__.py`` does for every test
process, held where it can be checked off Windows (V3.90).

The owner's Windows PC failed 22 tests that pass in CI, and skipped 121 that
run there. Twenty were Qt with no fonts (every character drawn as a box a whole
em wide), one a test's settings that could not be saved, one the tests reading
the app's real data folder, and the skips a browser the tests did not know
where to find.
"""

import os
import sys
import tempfile
import unittest
from unittest import mock

import tests
from src import user_paths


@unittest.skipIf(sys.platform == "darwin",
                 "macOS keeps ~/Library/Application Support, which no variable moves")
class TheDataFolderIsTheTestsOwn(unittest.TestCase):

    def test_not_the_persons(self):
        """Their saved designs, the recovery copy of unsaved work and the
        cached elevation live there; on the owner's PC the cache changed what
        Plan My Yard did in a test."""
        folder = os.path.realpath(user_paths._data_dir_str())
        self.assertTrue(
            folder.startswith(os.path.realpath(tempfile.gettempdir())), folder)
        self.assertIn("prairie_crocus_tests_", folder)


class SettingsAreFilesOfTheProcesssOwn(unittest.TestCase):

    def setUp(self):
        try:
            from PyQt6.QtCore import QSettings  # noqa: F401
        except ImportError:
            self.skipTest("no PyQt6")

    def test_a_setting_reads_back_with_no_organisation_name(self):
        """On Windows a test's QSettings had been the registry, where with no
        organisation name nothing is saved: the mulch box read back unticked."""
        from PyQt6.QtCore import QSettings
        key = "suite_setup/probe"
        self.addCleanup(lambda: QSettings().remove(key))
        QSettings().setValue(key, True)
        self.assertTrue(QSettings().value(key, False, type=bool))

    def test_kept_in_an_ini_file_in_the_tests_folder(self):
        from PyQt6.QtCore import QSettings
        settings = QSettings()
        self.assertEqual(settings.format(), QSettings.Format.IniFormat)
        self.assertIn("prairie_crocus_tests_", settings.fileName())


class FontsForQtOnWindows(unittest.TestCase):

    def _windows_fonts(self, names):
        folder = tempfile.mkdtemp()
        for name in names:
            with open(os.path.join(folder, name), "wb") as f:
                f.write(name.encode())
        return folder

    def _run(self, names, env=None, on_windows=True):
        env = {} if env is None else env
        temp = tempfile.mkdtemp()
        tests._fonts_for_qt_on_windows(env, on_windows,
                                       self._windows_fonts(names), temp)
        return env, temp

    def test_segoe_ui_is_copied_and_named(self):
        env, temp = self._run(["segoeui.ttf", "segoeuib.ttf", "arial.ttf",
                               "webdings.ttf"])
        folder = env["QT_QPA_FONTDIR"]
        self.assertTrue(folder.startswith(temp))
        # Segoe UI alone: a family the app asks for that is not there falls
        # back to the first font that is, which must not be Webdings.
        self.assertEqual(sorted(os.listdir(folder)),
                         ["segoeui.ttf", "segoeuib.ttf"])

    def test_arial_when_there_is_no_segoe_ui(self):
        env, _ = self._run(["arial.ttf", "arialbd.ttf"])
        self.assertEqual(sorted(os.listdir(env["QT_QPA_FONTDIR"])),
                         ["arial.ttf", "arialbd.ttf"])

    def test_a_copy_already_there_is_used(self):
        """Eight processes start at once and share one folder."""
        env, temp = self._run(["segoeui.ttf"])
        target = os.path.join(env["QT_QPA_FONTDIR"], "segoeui.ttf")
        with open(target, "wb") as f:
            f.write(b"already here")
        again = {}
        tests._fonts_for_qt_on_windows(again, True,
                                       self._windows_fonts(["segoeui.ttf"]),
                                       temp)
        self.assertEqual(again["QT_QPA_FONTDIR"], env["QT_QPA_FONTDIR"])
        with open(target, "rb") as f:
            self.assertEqual(f.read(), b"already here")

    def test_nothing_without_a_font_to_copy(self):
        env, _ = self._run(["webdings.ttf"])
        self.assertEqual(env, {})

    def test_a_folder_a_person_set_is_kept(self):
        env, temp = self._run(["segoeui.ttf"], env={"QT_QPA_FONTDIR": "mine"})
        self.assertEqual(env, {"QT_QPA_FONTDIR": "mine"})
        self.assertEqual(os.listdir(temp), [])

    def test_only_on_windows(self):
        """Linux and CI draw in the fonts fontconfig finds, as before."""
        env, temp = self._run(["segoeui.ttf"], on_windows=False)
        self.assertEqual(env, {})
        self.assertEqual(os.listdir(temp), [])


class BrowsersWhereWindowsInstallsThem(unittest.TestCase):

    def test_chrome_then_edge(self):
        from scripts import render_yard as render
        places = {"PROGRAMFILES": "PF", "PROGRAMFILES(X86)": "PF86",
                  "LOCALAPPDATA": "LAD"}
        with mock.patch.object(render.os, "name", "nt"), \
                mock.patch.dict(os.environ, places):
            found = list(render.installed_browsers())
        chrome = [i for i, p in enumerate(found) if p.endswith("chrome.exe")]
        edge = [i for i, p in enumerate(found) if p.endswith("msedge.exe")]
        self.assertTrue(chrome and edge, found)
        self.assertLess(max(chrome), min(edge))
        self.assertTrue(any(p.startswith("PF86") and p.endswith("msedge.exe")
                            for p in found), found)

    def test_one_finder_for_every_gate(self):
        """The yard and structure gates asked a copy of their own, which never
        learned these places: four tests skipped on the owner's PC after the
        rest had found Edge."""
        from scripts import render_yard
        from tests import test_scene3d_render
        self.assertIs(test_scene3d_render._find_chromium,
                      render_yard.find_chromium)


if __name__ == "__main__":
    unittest.main()
