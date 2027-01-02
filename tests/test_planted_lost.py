"""
tests/test_planted_lost.py — a plant the catalogue has lost, on Design › Planted
(V5.48, F430).

A design may hold kinds that have left the catalogue (``src/design_plants.py``):
each keeps its name and is number 0. The page counted by number, so three
Black-eyed Susans and two tufts of Sheep Fescue were one row, "Plant #0 ×5", and
*Remove all* on it asked about five Black-eyed Susans and took both kinds. The
shopping list, the drawings and the Overview have told them apart since V5.11.
"""

import os
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
temp_db()

from src import design_plants, map_js  # noqa: E402
from src.db import plants as _plants  # noqa: E402

try:
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QMenu, QMessageBox
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

SUSAN, FESCUE = "Black-eyed Susan", "Sheep Fescue"


def _placed(*kinds):
    """``[(name, number, how many)]`` as a design's plants, one line of each."""
    return [{"plant_id": pid, "common_name": name, "lat": 53.5 + row * 1e-4,
             "lng": -113.5 + i * 1e-4}
            for row, (name, pid, many) in enumerate(kinds) for i in range(many)]


class TheKinds(unittest.TestCase):

    def test_a_lists_number_leads_back_to_its_plants(self):
        placed = _placed((SUSAN, 0, 2), ("Harebell", 7, 1), (FESCUE, 0, 1),
                         (SUSAN.upper(), 0, 1))
        told = design_plants.told_apart(placed)
        kinds = {p["plant_id"] for p in told}
        self.assertEqual(len(kinds), 3, "a name in capitals is the same name")
        for number in kinds:
            got = design_plants.kind_of(placed, number)
            self.assertEqual(len({p["common_name"].casefold() for p in got}), 1)
            self.assertTrue(all(any(p is q for q in placed) for p in got),
                            "the design's own records, not copies")
        self.assertEqual(sum(len(design_plants.kind_of(placed, n)) for n in kinds),
                         len(placed))
        self.assertEqual(design_plants.kind_of(None, 7), [])


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheRows(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        _plants.init_db()
        cls.ids = {r["common_name"]: r["id"] for r in _plants.get_all_plants()}

    def setUp(self):
        from src.on_this_design_panel import OnThisDesignPanel
        self.panel = OnThisDesignPanel()
        self.addCleanup(self.panel.close)
        self.placed = _placed((SUSAN, 0, 3), ("Harebell", self.ids["Harebell"], 4),
                              (FESCUE, 0, 2))

    def _fill(self, placed=None):
        """As the window does: the counts by number, and the design's plants."""
        placed = self.placed if placed is None else placed
        counts = {}
        for p in placed:
            counts[p["plant_id"]] = counts.get(p["plant_id"], 0) + 1
        self.panel.set_plants_counts(counts, placed)
        rows = self.panel._plants_list
        return [rows.item(i) for i in range(rows.count())]

    def _menu(self, item):
        """What a right-click on ``item`` offers."""
        said = []

        def look(menu, *_at):
            said.extend(a.text() for a in menu.actions() if a.text())
        with mock.patch.object(QMenu, "exec", look):
            self.panel._on_plant_row_menu(
                self.panel._plants_list.visualItemRect(item).center())
        return said

    def test_each_kind_has_its_name_and_its_own_row(self):
        from src import planted_rows
        rows = self._fill()
        self.assertEqual([r.text().split("\n")[0] for r in rows],
                         ["Harebell  ×4", f"{SUSAN}  ×3", f"{FESCUE}  ×2"])
        self.assertEqual(self.panel._plants_count_label.text(),
                         "9 plants of 3 kinds")
        for item in rows[1:]:
            self.assertEqual(item.text().split("\n")[1:], ["not in the catalogue"])
            drawn = item.data(planted_rows.ROW_ROLE)
            self.assertEqual(drawn.note, "not in the catalogue",
                             "a row with nothing in it, and no word why")
            self.assertEqual((drawn.animals, drawn.fruit), ((), frozenset()))
        self.assertEqual(rows[0].data(planted_rows.ROW_ROLE).note, "")

    def test_the_reason_is_drawn(self):
        """A row's text is for a screen reader; what is seen is painted."""
        from src import planted_rows
        item = self._fill()[1]
        self.panel.resize(430, 500)
        self.panel.show()
        for _ in range(3):
            self._app.processEvents()

        def drawn():
            view = self.panel._plants_list
            return view.viewport().grab(view.visualItemRect(item)).toImage()
        row, with_it = item.data(planted_rows.ROW_ROLE), drawn()
        item.setData(planted_rows.ROW_ROLE, row._replace(note=""))
        self.assertNotEqual(with_it, drawn())
        item.setData(planted_rows.ROW_ROLE, row)
        self.assertEqual(with_it, drawn(), "the two pictures differ by chance")

    def test_what_is_known_of_a_plant_puts_it_in_order(self):
        """A kind nothing is known of is last by its month and not first."""
        self._fill()
        self.panel._sort.setCurrentIndex(self.panel._sort.findData("first"))
        rows = self.panel._plants_list
        self.assertTrue(rows.item(0).text().startswith("Harebell"))

    def test_one_more_or_one_less_keeps_the_names(self):
        self.assertEqual(len(self._fill()), 3)
        fewer = [p for p in self.placed if p["common_name"] != SUSAN]
        self.assertEqual([r.text().split("\n")[0] for r in self._fill(fewer)],
                         ["Harebell  ×4", f"{FESCUE}  ×2"])
        self.assertEqual(self._fill([]), [])
        self.assertEqual(self.panel._plants_count_label.text(), "None placed yet")

    def test_it_is_offered_what_can_be_done_with_it(self):
        """It has no page in the library, and nothing is known of it to find
        another by."""
        rows = self._fill()
        self.assertEqual(self._menu(rows[0]), [
            "Zoom to on map", "Select on map", "Show in Plant Library",
            "Find a substitute…", "Remove all from design…"])
        self.assertEqual(self._menu(rows[1]), [
            "Zoom to on map", "Select on map", "Remove all from design…"])

    def test_a_name_from_a_file_is_words(self):
        """A design is somebody else's JSON (V4.32), and a tip under the
        pointer reads a tag as markup. So may a community's name be."""
        odd = "<img src=x>"
        item = self._fill(_placed((odd + SUSAN, 0, 1)))[0]
        self.assertIn(odd, item.text())
        self.panel.set_design_data([dict(p, polyculture_name=odd + "Edge",
                                         polyculture_center_lat=53.5,
                                         polyculture_center_lng=-113.5)
                                    for p in self.placed])
        for tip in (item.toolTip(),
                    self.panel._communities_list.item(0).toolTip()):
            self.assertNotIn(odd, tip)
            self.assertIn("&lt;img src=x&gt;", tip)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class WhatARowDoes(unittest.TestCase):
    """Zoom to, select and remove, each on that kind alone. On the map every
    lost plant is number 0, so it is picked there by its name."""

    def setUp(self):
        from src import design_review_flow
        self.flow = design_review_flow
        self.placed = _placed((SUSAN, 0, 3), ("Harebell", 7, 1), (FESCUE, 0, 2))
        self.said, self.shown = [], []
        self.main = SimpleNamespace(
            _placed_plants=self.placed, map_widget=mock.Mock(),
            species_flyout=SimpleNamespace(
                show_plant=lambda row, **_k: self.shown.append(row["id"])),
            statusBar=lambda: SimpleNamespace(
                showMessage=lambda words, *_ms: self.said.append(words)))
        self.number = {p["common_name"]: t["plant_id"] for p, t in zip(
            self.placed, design_plants.told_apart(self.placed))}

    def _picked(self):
        return self.main.map_widget.select_plants_by_species.call_args_list

    def test_zoom_to_it(self):
        self.flow.focus_species(self.main, self.number[FESCUE])
        self.assertEqual(self._picked(), [mock.call(0, [FESCUE])])
        south, west, north, east = self.main.map_widget.fit_bounds.call_args.args
        mine = [p for p in self.placed if p["common_name"] == FESCUE]
        for p in self.placed:
            inside = south <= p["lat"] <= north and west <= p["lng"] <= east
            self.assertEqual(inside, p in mine, p)
        self.assertTrue(self.said[0].startswith(f"{FESCUE}: 2 on the map, selected"))

    def test_select_it(self):
        self.flow.select_species(self.main, self.number[SUSAN])
        self.flow.select_species(self.main, 7)
        self.assertEqual(self._picked(), [mock.call(0, [SUSAN]), mock.call(7)])

    def test_remove_it(self):
        with mock.patch.object(QMessageBox, "question",
                               return_value=QMessageBox.StandardButton.Yes) as asked:
            self.flow.remove_species(self.main, self.number[SUSAN])
        self.assertEqual(asked.call_args.args[2], (
            f"Remove all 3 {SUSAN} plants from the design? (Undo puts them back.)"))
        self.assertEqual(self._picked(), [mock.call(0, [SUSAN])])
        self.main.map_widget.delete_selected.assert_called_once_with()

    def test_the_question_is_words_too(self):
        for p in self.placed[:3]:
            p["common_name"] = "<b>" + SUSAN
        with mock.patch.object(QMessageBox, "question",
                               return_value=QMessageBox.StandardButton.No) as asked:
            self.flow.remove_species(self.main, self.number[SUSAN])
        self.assertIn(f"&lt;b&gt;{SUSAN}", asked.call_args.args[2])
        self.main.map_widget.delete_selected.assert_not_called()

    def test_what_the_map_is_told(self):
        """Both spellings of one name are that one kind, and a name is a string
        in the map's script whatever is in it."""
        for p, name in zip(self.placed, (SUSAN, SUSAN.lower(), SUSAN)):
            p["common_name"] = name
        self.flow.select_species(self.main, self.number[SUSAN])
        names = self._picked()[0].args[1]
        self.assertEqual(sorted(names), [SUSAN, SUSAN.lower()])
        self.assertEqual(map_js.select_plants_by_species(0, [FESCUE]),
                         f'selectPlantsBySpecies(0, ["{FESCUE}"]);')
        self.assertEqual(map_js.select_plants_by_species(7),
                         "selectPlantsBySpecies(7);")
        self.assertIn('"\\"); alert(1); (\\""',
                      map_js.select_plants_by_species(0, ['"); alert(1); ("']))


if __name__ == "__main__":
    unittest.main()
