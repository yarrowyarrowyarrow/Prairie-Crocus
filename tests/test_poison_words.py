"""
tests/test_poison_words.py: what a design holds that is rated poisonous, in
*About this plan*, the printed plan and its text (F410, V5.05).
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402

temp_db()

from src import poison_words  # noqa: E402
from src.db.plants import search_plants  # noqa: E402

ROWS = {
    1: {"common_name": "Milkweed", "toxicity_humans": "high",
        "toxicity_pets": "high"},
    2: {"common_name": "Chokecherry", "toxicity_humans": "low",
        "toxicity_pets": "high"},
    3: {"common_name": "Crocus", "toxicity_humans": "low",
        "toxicity_pets": "low"},
    4: {"common_name": "Yarrow", "toxicity_humans": "",
        "toxicity_pets": "low"},
    5: {"common_name": "Bergamot", "toxicity_humans": "",
        "toxicity_pets": ""},
    6: {"common_name": "Baneberry", "toxicity_humans": "high",
        "toxicity_pets": "high"},
}


class TestTheWords(unittest.TestCase):

    def test_one_line_names_what_is_rated_high(self):
        self.assertEqual(poison_words.line([5, 2, 2, 3], ROWS.get),
                         "Poisonous to pets if eaten: Chokecherry.")
        self.assertEqual(
            poison_words.line([1, 2, 6], ROWS.get),
            "Poisonous to people and pets if eaten: Baneberry and Milkweed. "
            "Poisonous to pets if eaten: Chokecherry.")

    def test_nothing_rated_nothing_said(self):
        self.assertEqual(poison_words.line([3, 4, 5], ROWS.get), "")
        self.assertEqual(poison_words.lines([5], ROWS.get), [])
        self.assertEqual(poison_words.lines([], ROWS.get), [])

    def test_print_names_the_low_ones_and_says_the_rest_are_not_checked(self):
        self.assertEqual(poison_words.lines([2, 3, 4, 5], ROWS.get), [
            "Poisonous to pets if eaten: Chokecherry.",
            "Low poison risk: Crocus (people and pets); Chokecherry (people); "
            "Yarrow (pets). The rest are not checked for poison."])
        self.assertEqual(poison_words.lines([1, 5], ROWS.get), [
            "Poisonous to people and pets if eaten: Milkweed. The rest are "
            "not checked for poison."])
        self.assertEqual(poison_words.lines([3], ROWS.get),
                         ["Low poison risk: Crocus (people and pets)."])

    def test_the_words_are_the_plant_pages(self):
        """One wording: the page of the same plant says the same."""
        from src import plant_priority
        row = next(r for r in search_plants(query="Chokecherry")
                   if r["common_name"] == "Chokecherry")
        cautions = plant_priority.assess(row).cautions
        self.assertIn("Poisonous to pets if eaten", cautions)
        self.assertTrue(poison_words.line([row["id"]]).startswith(
            "Poisonous to pets if eaten"))


class TestWhereTheyAre(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from src.permadesign_api import Project
        cls.project = Project.create("Yard", site_config={
            "latitude": 53.5461, "longitude": -113.4938})
        for i, name in enumerate(("Chokecherry", "Wild Bergamot",
                                  "Prairie Crocus")):
            row = next(r for r in search_plants(query=name)
                       if r["common_name"] == name)
            cls.project.place_plant(row["id"], 53.5461 + i * 1e-5, -113.4938)

    def test_about_this_plan(self):
        """And within its limit of lines, whatever else the plan did."""
        from src import plan_notes
        did = [{"code": "shade_swap", "what": "the garage",
                "names": ["Wild Bergamot"]},
               {"code": "rain_garden_planted", "names": ["Prairie Crocus"]}]
        said = plan_notes.summary(self.project.as_dict(), did, where="yard",
                                  setting="front")["lines"]
        self.assertEqual(len(said), plan_notes.MAX_LINES)
        self.assertIn("Poisonous to pets if eaten: Chokecherry.", said)

    def test_the_text_plan(self):
        from src.planting_plan import build_planting_plan, render_plan_text
        text = render_plan_text(build_planting_plan(
            self.project.placed_plants))
        self.assertIn("\nPoisonous to pets if eaten: Chokecherry.\n", text)
        self.assertIn("Low poison risk: Prairie Crocus (people and pets); "
                      "Chokecherry (people). The rest are not checked for "
                      "poison.", text)
        self.assertNotIn("oison", render_plan_text(build_planting_plan(
            self.project.placed_plants[1:2])))

    def test_the_printed_plan(self):
        """Read as the page is drawn and not out of the file: that takes
        pdftotext, which GitHub's test machine does not have."""
        try:
            from PyQt6.QtWidgets import QApplication        # noqa: F401
        except ImportError:
            self.skipTest("PyQt6 not installed in this env")
        import tempfile
        from unittest import mock
        from tests._support import qapp
        app = qapp()                       # kept, or the painter aborts
        from src.pdf_export import export_pdf
        from src.pdf_planting_plan import _Sheet
        drawn, text = [], _Sheet.text

        def spy(sheet, words, *args, **kwargs):
            drawn.append(words)
            text(sheet, words, *args, **kwargs)

        out = os.path.join(tempfile.mkdtemp(prefix="poison_"), "plan.pdf")
        with mock.patch.object(_Sheet, "text", spy):
            export_pdf(out, self.project.as_dict(),
                       self.project.placed_plants, [], notes="")
        said = " ".join(drawn)
        self.assertIn("Poisonous to pets if eaten: Chokecherry.", said)
        self.assertIn("The rest are not checked for poison.", said)
        self.assertGreater(os.path.getsize(out), 1000)
        del app


if __name__ == "__main__":
    unittest.main()
