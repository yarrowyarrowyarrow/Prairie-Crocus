"""
tests/test_suite_setup.py — what ``tests/__init__.py`` does for every test
process, held where it can be checked off Windows (V3.90).

The owner's Windows PC failed 22 tests that pass in CI, and skipped 121 that
run there. Twenty were Qt with no fonts (every character drawn as a box a whole
em wide), one a test's settings that could not be saved, one the tests reading
the app's real data folder, and the skips a browser the tests did not know
where to find.

It also holds the move to ``tests/_support.py`` (V3.93): the count of modules
that still point the database somewhere themselves only falls.
"""

import ast
import os
import pathlib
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


def _test_modules():
    return [(p.name, ast.parse(p.read_text(encoding="utf-8")))
            for p in sorted(pathlib.Path(__file__).resolve().parent
                            .glob("test_*.py"))]


def _sets(tree, attr: str) -> bool:
    """Whether the module assigns ``<anything>.<attr>`` anywhere."""
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign):
            targets = []
            for t in n.targets:
                targets += t.elts if isinstance(t, (ast.Tuple, ast.List)) else [t]
            if any(isinstance(t, ast.Attribute) and t.attr == attr
                   for t in targets):
                return True
    return False


class ABrowserKeepsNoCache(unittest.TestCase):

    def test_every_headless_browser_is_told_to_keep_no_cache(self):
        """V4.78: headless Chromium keeps its cache in a folder of its own in the
        home folder, 36 MB a run, and never takes it away. Two days of tests and
        pictures had filled 54 GB, and the machine had no disk left."""
        root, starts, bare = pathlib.Path(__file__).resolve().parents[1], 0, []
        for folder in ("scripts", "tests", "tools"):
            for path in sorted((root / folder).rglob("*.py")):
                if path == pathlib.Path(__file__).resolve():
                    continue
                text = path.read_text(encoding="utf-8")
                for at in range(text.count('"--headless"')):
                    starts += 1
                    call = text.split('"--headless"')[at + 1].split("]")[0]
                    if "--disk-cache-size=1" not in call:
                        bare.append(f"{path.relative_to(root)}: {call[:60]!r}")
        self.assertGreaterEqual(starts, 7, "it no longer sees how they are started")
        self.assertEqual(bare, [])


class ModulesShareTheSupportModule(unittest.TestCase):
    """``tests/_support.py`` holds what more than one module needs (V3.93, T6
    of the V3.90 plan): until then 85 modules seeded the catalogue for
    themselves (0.8 s each), 86 built the ``QApplication`` and 28 found Node.
    (The ``QApplication`` rule is ``test_architecture_guard``'s.)"""

    #: Modules that still point the plant database at a folder themselves.
    #: Some must: one that seeds from a fixture of its own, one that wants an
    #: empty database, one that keeps a class's rows apart from the next. The
    #: rest move to ``temp_db()`` when they are touched, and this only falls.
    OWN_DATABASE = 78

    def test_the_database_is_pointed_through_temp_db(self):
        own = [name for name, tree in _test_modules()
               if _sets(tree, "_DB_PATH")]
        if len(own) > self.OWN_DATABASE:
            self.fail(f"{len(own)} modules point the plant database somewhere "
                      f"themselves, more than {self.OWN_DATABASE}: use "
                      "tests._support.temp_db() (its docstring says when "
                      "a module must not)")
        if len(own) < self.OWN_DATABASE:
            self.fail(f"{len(own)} modules now: write {len(own)} in "
                      "OWN_DATABASE")

    def test_node_is_found_in_one_place(self):
        """``_support.node()``: one module learned ``nodejs`` (the name some
        Linux packages use) and the others did not."""
        found = []
        for name, tree in _test_modules():
            for n in ast.walk(tree):
                if (isinstance(n, ast.Call)
                        and isinstance(n.func, ast.Attribute)
                        and n.func.attr == "which" and n.args
                        and isinstance(n.args[0], ast.Constant)
                        and n.args[0].value in ("node", "nodejs")):
                    found.append(f"{name}:{n.lineno}")
        self.assertEqual(found, [], "use tests._support.node(), run_node() "
                                    "or skip_without_node")

    def test_the_guards_see_what_they_count(self):
        tree = ast.parse("import src.db.plants as P\n"
                         "P._DATA_DIR, P._DB_PATH = d, f\n")
        self.assertTrue(_sets(tree, "_DB_PATH"))
        self.assertFalse(_sets(tree, "_USER"))


if __name__ == "__main__":
    unittest.main()
