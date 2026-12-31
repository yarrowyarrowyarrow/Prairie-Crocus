"""
tests/test_share_panel.py — Share › Export (V3.08).

What leaves the app had four homes (File's exports, Learn › Present, View ›
Growth Snapshots and the 3D preview's own buttons). The Export page is a list
of them that calls what those already do: nothing on it is a second way of
exporting, and the tests hold it to that.
"""

import ast
import inspect
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tests._support import parsed, qapp  # noqa: E402
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtWidgets import QApplication, QLabel, QWidget  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestExport(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _panel(self):
        from src.share_panel import SharePanel
        main = mock.Mock()
        panel = SharePanel(main)
        self.addCleanup(panel.close)
        return panel, main

    def test_every_export_is_a_button_in_the_order_a_person_needs_it(self):
        from src.share_panel import EXPORTS
        panel, _main = self._panel()
        self.assertEqual(list(panel.buttons),
                         [words for _s, rows in EXPORTS for words, _g, _a in rows])
        self.assertEqual(list(panel.buttons)[0], "Print the plan (PDF)…")
        for words, btn in panel.buttons.items():
            self.assertTrue(btn.accessibleDescription(), f"{words} says nothing it gives")
        # One width, so what each gives lines up beside it (V5.09).
        wide = {btn.minimumWidth() for btn in panel.buttons.values()}
        self.assertEqual(len(wide), 1)
        self.assertGreaterEqual(wide.pop(), max(
            btn.sizeHint().width() for btn in panel.buttons.values()))

    def test_the_printed_plan_has_one_name(self):
        """V5.09 (F418): File called it "Export PDF (plan + planting map)…",
        this page "Export PDF…" and the Overview "Print the shopping list and
        care plan". The glossary's word is the plan."""
        from src import yard_overview_items
        from src.share_panel import EXPORTS
        here = EXPORTS[0][1][0][0]
        self.assertEqual(here, "Print the plan (PDF)…")
        menu = [node.args[0].value.replace("&", "")
                for node in ast.walk(parsed(os.path.join(ROOT, "src",
                                                         "app.py"))[1])
                if isinstance(node, ast.Call)
                and getattr(node.func, "attr", "") == "addAction"
                and node.args and isinstance(node.args[0], ast.Constant)
                and "(PDF)" in str(node.args[0].value)]
        self.assertEqual([m.lower() for m in menu], [here.lower()])
        self.assertIn(f'"{here.rstrip("…")}"',
                      inspect.getsource(yard_overview_items.item_cost))

    def test_the_documents_call_what_the_file_menu_calls(self):
        panel, main = self._panel()
        for words, method in (("Print the plan (PDF)…", "_on_export_pdf"),
                              ("Planting plan…", "_on_export_shopping_list"),
                              ("Order file…", "_on_export_order_file")):
            panel.buttons[words].click()
            getattr(main, method).assert_called_once_with()

    def test_the_pictures_open_where_they_are_rendered(self):
        # Stand-ins for the two windows' modules: the 3D preview's imports
        # QtWebEngine, which cannot load once a QApplication exists.
        panel, main = self._panel()
        scene3d, snapshots = mock.Mock(), mock.Mock()
        with mock.patch.dict(sys.modules, {"src.scene3d_window": scene3d,
                                           "src.snapshot_window": snapshots}), \
                mock.patch("src.scene3d_picture_flow.find_a_view") as find:
            panel.buttons["3D picture…"].click()
            panel.buttons["Before / after…"].click()
            panel.buttons["Growth Snapshots…"].click()
        # Each places its own camera: no glide to the plant chosen on the
        # map (V4.23, tests/test_3d_at_chosen_plant.py).
        scene3d.open_3d_view.assert_called_with(main, chosen=False)
        view = scene3d.open_3d_view.return_value
        find.assert_called_once_with(view)
        view._on_before_after.assert_called_once_with()
        snapshots.open_snapshot_view.assert_called_once_with(main)

    def test_a_widget_added_goes_last_above_the_stretch(self):
        panel, _main = self._panel()
        box = QLabel("Where to buy")
        panel.add_to_export(box)
        lay = panel._export_layout
        self.assertIs(lay.itemAt(lay.count() - 2).widget(), box)
        self.assertIsNotNone(lay.itemAt(lay.count() - 1).spacerItem())

    def test_export_is_its_one_page(self):
        """Present was the other until the owner retired it in V3.79
        (F258): one page, and no strip of one tab over it."""
        panel, _main = self._panel()
        self.assertEqual([panel._tabs.tabText(i)
                          for i in range(panel._tabs.count())], ["Export"])
        self.assertTrue(panel._tabs.tabBarAutoHide())


if __name__ == "__main__":
    unittest.main()
