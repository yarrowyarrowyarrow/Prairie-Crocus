"""
tests/test_community_names.py — a community's name is never cut in the
library list (V3.19, QF-10, R21).

The first review: at 1366 px Placement › Communities cut the names to about
twelve characters, "Boreal Conifer…", "Boreal Peavin…", "Boreal Shade …",
"Boreal Woodl…", because the facts column took 288 of the list's 392 px and
left the names 104. A name now has its row's whole line, over the community's
photographs, and folds onto a second before it is cut
(``src/community_rows.py``, V5.10).

The check reads the row as Qt lays it out: the text the delegate draws, split
into its lines, against the cell's own rectangle (``visualRect``), so it does
not repeat the delegate's arithmetic. ``tests/test_app_smoke.py`` runs the same
check in the real window at 1366 × 768
(``test_no_community_name_is_cut_at_a_laptops_width``).
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
_TMP = temp_db("community_names.db")
import src.db.plants as _plants_mod  # noqa: E402

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

from tests._cell_fit import LINE, cut_cells  # noqa: E402

#: The library's width in the window at 1366 × 768 (measured, V3.19).
LIST_WIDTH = 408


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestNoNameIsCut(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        _plants_mod.init_db()

    def _panel(self, width=LIST_WIDTH):
        """The panel with its list ``width`` px wide, laid out."""
        from src.polyculture_panel import PolyculturePanel
        panel = PolyculturePanel()
        self.addCleanup(panel.close)
        panel.resize(width + 12, 900)
        panel.show()
        self._settle()
        tree = panel.polyculture_tree
        panel.resize(panel.width() + width - tree.width(), 900)
        self._settle()
        self.assertEqual(tree.width(), width)
        return panel

    def _settle(self):
        for _ in range(4):
            self._app.processEvents()

    def test_every_name_fits_at_the_laptop_width(self):
        tree = self._panel().polyculture_tree
        self.assertGreater(tree.topLevelItemCount(), 20)
        self.assertEqual(cut_cells(tree), [])

    def _narrow(self, width=200):
        """The list on its own, ``width`` px wide: too narrow for the longest
        name on one line (the panel will not go below about 320)."""
        from src.community_rows import CommunityTree
        tree = CommunityTree()
        self.addCleanup(tree.close)
        for i, name in enumerate(("Boreal Peavine & Aster Thicket",
                                  "Prairie Pothole Margin",
                                  "Bur Oak Community")):
            tree.addTopLevelItem(tree.item(
                {"id": i + 1, "name": name, "member_ids": []}, name))
        tree.resize(width, 300)
        tree.show()
        self._settle()
        return tree

    def test_a_long_name_takes_two_lines_not_an_ellipsis(self):
        from PyQt6.QtWidgets import QStyleOptionViewItem
        tree = self._narrow()
        item = tree.topLevelItem(0)
        option = QStyleOptionViewItem()
        tree.itemDelegate().initStyleOption(option, tree.indexFromItem(item, 0))
        self.assertIn(LINE, option.text)
        self.assertEqual(option.text.replace(LINE, " "), item.text(0))
        self.assertEqual(cut_cells(tree), [])
        # Its row is a line taller, and only its row.
        long, short = (tree.visualItemRect(tree.topLevelItem(i)).height()
                       for i in (0, 2))
        self.assertEqual(long - short, tree.itemDelegate().LINE_H)

    def test_a_list_made_wider_puts_the_name_back_on_one_line(self):
        """Qt keeps a row's height until it is told a row has changed."""
        tree = self._narrow()
        two = tree.visualItemRect(tree.topLevelItem(0)).height()
        tree.resize(400, 300)
        self._settle()
        self.assertLess(tree.visualItemRect(tree.topLevelItem(0)).height(),
                        two)
        self.assertEqual(cut_cells(tree), [])

    def test_the_item_keeps_its_whole_name(self):
        """What a screen reader, the tooltip and Place read."""
        tree = self._narrow()
        self.assertEqual(tree.topLevelItem(0).text(0),
                         "Boreal Peavine & Aster Thicket")
        panel_tree = self._panel().polyculture_tree
        for i in range(panel_tree.topLevelItemCount()):
            text = panel_tree.topLevelItem(i).text(0)
            self.assertNotIn(LINE, text)
            self.assertNotIn("\n", text)

    def test_variations_and_groups_fit_too(self):
        panel = self._panel()
        panel._show_variations = True
        panel._group_by = "habitat"
        panel._refresh_polyculture_list()
        self._settle()
        self.assertEqual(cut_cells(panel.polyculture_tree), [])

    def test_no_line_ends_on_an_ampersand(self):
        """The V3.19 review saw "Wet Meadow Aster & / Monkeyflower"."""
        from src.list_photos import fold_parts, two_lines

        class _Metrics:                     # 8 px a character
            def horizontalAdvance(self, text):
                return 8 * len(text)

            def elidedText(self, text, _mode, width):
                return text

        name = "Wet Meadow Aster & Monkeyflower"
        self.assertEqual(fold_parts(name),
                         ["Wet", "Meadow", "Aster", "& Monkeyflower"])
        for width in range(80, 8 * len(name)):
            first = two_lines(name, _Metrics(), width).split("\n")[0]
            self.assertFalse(first.endswith("&"), (width, first))


if __name__ == "__main__":
    unittest.main()
