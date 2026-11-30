"""
tests/test_beginner_words.py — words a beginner can act on (V3.85, F285).

The V3.69 tester's items 14 to 16: Advanced tools found only under View, which
a beginner does not open; *Edible* promising "needles (tea)", "resin", "inner
bark" and entries written with a question mark; and *Food for a fussy eater*
explained only in a tooltip nobody saw. These hold the narrower filter (and
Plan My Yard's box, which says "berries and fruit" and read the broad one),
that no use record changed (P12), the new words, saved criteria carrying the
old key, and the switch at the side panel's foot kept in step with View's.
"""

import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FruitOrNutsToPick(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import src.db.plants as plants
        cls._saved = (plants._DATA_DIR, plants._DB_PATH)
        tmp = tempfile.mkdtemp(prefix="beginner_words_")
        plants._DATA_DIR, plants._DB_PATH = tmp, os.path.join(tmp, "t.db")
        plants.init_db()
        cls.pick = {r["common_name"]: r["edible_parts"]
                    for r in plants.search_plants(fruit_to_pick=True)}
        cls.any_part = plants.search_plants(edible_only=True)

    @classmethod
    def tearDownClass(cls):
        import src.db.plants as plants
        plants._DATA_DIR, plants._DB_PATH = cls._saved

    def test_fruit_berries_and_nuts_only(self):
        self.assertEqual(len(self.pick), 45)
        self.assertEqual(len(self.any_part), 180)     # the API's flag, kept
        for name in ("Saskatoon Berry", "Chokecherry", "Beaked Hazelnut",
                     "Wild Strawberry", "Pin Cherry"):
            self.assertIn(name, self.pick)
        for parts in self.pick.values():
            self.assertRegex(parts.lower(), r"\b(fruit|berr|nut)")

    def test_never_a_part_written_with_a_question_mark(self):
        import re
        for name, parts in self.pick.items():
            ok = [t for t in re.split(r"[,;]", parts.lower())
                  if re.match(r"\s*(fruit|fruits|berries|berry|nuts|nut)\b", t)]
            self.assertTrue(any("?" not in t for t in ok), name)

    def test_no_use_record_was_changed(self):
        """P12: the filter narrows; the records stay as authored."""
        with open(os.path.join(ROOT, "data", "plants_master.json"),
                  encoding="utf-8") as fh:
            rows = json.load(fh)
        recorded = sum(1 for r in rows if (r.get("edible_parts") or "").strip())
        self.assertEqual(recorded, 180)
        self.assertFalse(any("indigenous" in (v or "").lower()
                             for v in self.pick.values()))


class TheWords(unittest.TestCase):
    def test_the_qualities_say_it(self):
        from src import plant_filters as pf
        words = {q.key: (q.label, q.tip) for q in pf.QUALITIES}
        self.assertEqual(words["supports_specialist"][0],
                         "Feeds an animal that eats only a few plants")
        self.assertEqual(words["fruit_to_pick"][0], "Fruit or nuts to pick")
        self.assertIn("before you eat it", words["fruit_to_pick"][1])
        self.assertNotIn("edible_only", words)

    def test_a_saved_edible_criterion_reads_as_the_new_one(self):
        from src import plant_filters as pf
        got = pf.criteria_to_kwargs({"edible_only": True})
        self.assertTrue(got.get("fruit_to_pick"))
        self.assertNotIn("edible_only", got)

    def test_plan_my_yards_box_reads_the_same_rule(self):
        from src import design_goals as dg
        from src.generate_design_dialog import MUST_HAVES
        self.assertIn(("food_producing", "Food for people: berries and fruit"),
                      MUST_HAVES)
        self.assertEqual(dg.get_goal("food_producing").filters,
                         {"fruit_to_pick": True})

    def test_the_generator_passes_it_through(self):
        from src.llm_design import _ALLOWED_FILTERS
        self.assertIn("fruit_to_pick", _ALLOWED_FILTERS)


try:
    from PyQt6.QtWidgets import QApplication, QTabWidget, QWidget
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheSwitchAtTheFoot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = QApplication.instance() or QApplication(["sp-words"])

    def test_it_says_what_it_adds_and_drives_the_one_switch(self):
        from src import advanced_tools_flow as af
        main = QWidget()
        self.addCleanup(main.deleteLater)
        holder = af.with_switch(main, QTabWidget())
        box = main.advanced_box
        self.assertIs(box.parent().parent(), holder)
        self.assertIn("3D tools", box.toolTip())
        asked = []
        with mock.patch.object(af, "set_and_apply",
                               lambda _m, on: asked.append(on)):
            box.setChecked(not box.isChecked())
        self.assertEqual(asked, [box.isChecked()])

    def test_the_view_menus_switch_moves_it_without_a_loop(self):
        from src import advanced_tools_flow as af
        main = QWidget()
        self.addCleanup(main.deleteLater)
        af.with_switch(main, QTabWidget())
        asked = []
        with mock.patch.object(af, "set_and_apply",
                               lambda _m, on: asked.append(on)):
            af.apply(main, True)
            self.assertTrue(main.advanced_box.isChecked())
            af.apply(main, False)
            self.assertFalse(main.advanced_box.isChecked())
        self.assertEqual(asked, [])

    def test_the_window_puts_it_under_the_side_panel(self):
        with open(os.path.join(ROOT, "src", "app.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("advanced_tools_flow.with_switch(self, self._side_tabs)",
                      src)


if __name__ == "__main__":
    unittest.main()
