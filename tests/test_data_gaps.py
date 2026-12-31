"""tests/test_data_gaps.py: the page that says which facts have a source is
counted from the data, not typed (V5.24, F547; scripts/where_facts_stand.py).

docs/DATA_GAPS.md held its numbers by hand and fell three releases behind them:
"36 of 395 coloured species are checkable" when 350 were.
"""

import os
import re
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts"))

import where_facts_stand as wfs                                      # noqa: E402


class ThePage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with open(wfs.PAGE, encoding="utf-8") as f:
            cls.text = f.read()
        cls.rows = wfs.plant_rows() + wfs.animal_rows()

    def test_it_says_what_the_data_says(self):
        self.assertEqual(self.text, wfs.page_with(wfs.counted(), self.text),
                         "docs/DATA_GAPS.md is out of date: run "
                         "python scripts/where_facts_stand.py --write")

    def test_no_more_have_a_source_than_are_recorded(self):
        for r in self.rows:
            self.assertGreater(r.recorded, 0, r.fact)
            self.assertLessEqual(r.sourced, r.recorded, r.fact)
            self.assertEqual(bool(r.who), r.sourced > 0, f"{r.fact}: whose, and how many")

    def test_what_has_no_source_says_what_is_left(self):
        for r in self.rows:
            if r.sourced < r.recorded:
                self.assertTrue(r.rest, r.fact)

    def test_the_tables_it_points_at_are_there(self):
        for path in re.findall(r"\]\(([^)#]+\.md)\)", wfs.counted()):
            self.assertTrue(os.path.exists(os.path.join(_ROOT, "docs", path)), path)

    def test_a_page_without_its_marks_is_not_written_over(self):
        with self.assertRaises(SystemExit):
            wfs.page_with("x", self.text.replace(wfs.END, ""))


if __name__ == "__main__":
    unittest.main()
