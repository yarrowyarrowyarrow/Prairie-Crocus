"""
test_word_limits.py: how many words the app may put in front of a person
(F566, V5.28; docs/plans/V5.28-say-it-shorter.md).

The owner, 31 December 2026: "Reduce the verbosity of the whole app ... text
heavy to the point people turn away not reading it", and yes to a limit on
every page. A menu item's hint is a line, 15 words; a pop-up 25; what an ⓘ says
40; a page on arrival 150. The lessons and the community cards have limits in
their own tests.

An exception is a row below with its reason. A row that nothing needs fails,
so the table only gets shorter.
"""

import ast
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import (  # noqa: E402
    parsed, qapp, temp_db, windows_opened, words_on,
)
from tests.test_vocabulary import prose  # noqa: E402

_TMP = temp_db("word_limits.db")
_SRC = Path(__file__).resolve().parent.parent / "src"

try:
    import PyQt6.QtWebEngineWidgets  # noqa: F401
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except Exception:                                          # noqa: BLE001
    _HAVE_QT = False

#: The most words each call may be handed as they stand in the source.
MOST = {"setStatusTip": 15, "setToolTip": 25, "set_words": 40}
#: ``(module, how it begins): words``.
LONGER = {
    # As the owner approved it, word for word.
    ("site_panel.py", "If you have your own drone"): 29,
}
#: The most a page shows on arrival, and the pages with more.
PAGE = 150
LONGER_PAGE = {
    # With the advanced tools its Details are a table of every measurement.
    "Site Info": 215,
}

#: Where a long dash is not a sentence's: names of files and windows, a source
#: kept as it was fetched, what only a developer or a script reads.
DASHES_ALLOWED = {
    "branding.py", "cli.py", "data_quality.py", "db/plants.py", "docent.py",
    "ecoregion_ranges.py", "hrdem.py", "lawn_zones.py", "lesson_track.py",
     "property_data.py",
    "site_panel.py", "ssl_bootstrap.py", "version_branch.py", "wind_flow.py",
    "static_site_render.py",
}


def _said(node):
    """A call's words when they are written out: a string, an f-string with a
    word for each value, or two added."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "7"
                       for v in node.values)
    if isinstance(node, ast.BinOp):
        return (_said(node.left) or "") + (_said(node.right) or "")
    return None


class WhatIsWritten(unittest.TestCase):

    def test_no_hint_or_pop_up_is_an_essay(self):
        over, used = [], set()
        for path in sorted(_SRC.rglob("*.py")):
            name = path.relative_to(_SRC).as_posix()
            for node in ast.walk(parsed(path)[1]):
                if not (isinstance(node, ast.Call) and node.args
                        and isinstance(node.func, ast.Attribute)
                        and node.func.attr in MOST):
                    continue
                words = _said(node.args[0]) or ""
                n, most = len(words.split()), MOST[node.func.attr]
                for (module, start), limit in LONGER.items():
                    if module == name and words.startswith(start):
                        used.add((module, start))
                        most = limit
                if n > most:
                    over.append(f"{name}:{node.lineno} {n} words, "
                                f"{most} allowed: {words[:60]}")
        self.assertEqual(over, [], "say what to do, and stop")
        self.assertEqual(used, set(LONGER), "a row nothing needs")

    def test_no_long_dash_in_what_a_person_reads(self):
        """The owner's yes to "a full stop or a comma"."""
        found = [f"{name}: {text[:70]}"
                 for path in sorted(_SRC.rglob("*.py"))
                 for name in [path.relative_to(_SRC).as_posix()]
                 if name not in DASHES_ALLOWED
                 for text in prose(path) if "—" in text]
        self.assertEqual(found, [])


@unittest.skipUnless(_HAVE_QT, "PyQt6 and PyQt6-WebEngine needed")
class WhatAPageShows(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        from src import advanced_tools, onboarding, settings
        settings._CONFIG_PATH = os.path.join(_TMP, "config.json")
        cls._on = mock.patch.object(advanced_tools, "is_on",
                                    return_value=True)
        cls._on.start()
        cls.addClassCleanup(cls._on.stop)
        from src.app import MainWindow
        from src.project import save_project
        with windows_opened(cls._app):
            cls.win = MainWindow()
            cls.win.resize(1440, 1000)
            cls.win.show()
            project, _ = onboarding.build_example_project()
            path = os.path.join(_TMP, "yard.perma.geojson")
            save_project(project, path)
            cls.win._modified = False
            cls.win._load_from_path(path)
            cls._app.processEvents()

    @classmethod
    def tearDownClass(cls):
        cls.win._modified = False
        cls.win.close()
        cls.win.deleteLater()

    def _pages(self, tabs):
        """``(tab, page)`` for each page in ``tabs``, the tabs in it opened."""
        from PyQt6.QtWidgets import QTabWidget
        for i in range(tabs.count()):
            if not tabs.isTabVisible(i):
                continue
            tabs.setCurrentIndex(i)
            self._app.processEvents()
            page = tabs.widget(i)
            inner = page if isinstance(page, QTabWidget) else next(
                (t for t in page.findChildren(QTabWidget)
                 if t.isVisibleTo(page)), None)
            if inner is not None:
                yield from self._pages(inner)
            else:
                yield tabs.tabText(i).replace("&&", "&"), page

    def test_a_page_can_be_read_at_a_glance(self):
        from PyQt6.QtWidgets import QTabWidget
        top = next(t for t in self.win.findChildren(QTabWidget)
                   if t.count() and t.tabText(0).strip().endswith("Site"))
        seen = {name.strip(): words_on(page)
                for name, page in self._pages(top)}
        self.assertGreater(len(seen), 12, seen)
        self.assertGreater(sum(seen.values()), 600, seen)
        over = {name: n for name, n in seen.items()
                if n > LONGER_PAGE.get(name, PAGE)}
        self.assertEqual(over, {}, "what to do first, then the answer for "
                                   "this yard; the rest behind an ⓘ")
        for name in LONGER_PAGE:
            self.assertGreater(seen[name], PAGE, "a row nothing needs")


if __name__ == "__main__":
    unittest.main()
