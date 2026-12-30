"""tests/test_growing_facts.py: the light, the soil and the flowering months that
were looked up (V5.24, F548, F550).

``scripts/seed_growing_facts.py`` is the record of who says so. Run again it
changes nothing, so a value altered by hand in the JSON fails here.
"""

import json
import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts"))

import seed_growing_facts as sgf                                     # noqa: E402


class TheRecord(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with open(sgf.MASTER, encoding="utf-8") as f:
            cls.plants = json.load(f)

    def test_run_again_it_changes_nothing(self):
        self.assertEqual(
            [(p["common_name"], field, was, now)
             for p, field, was, now in sgf.changes(self.plants)], [])

    def test_two_sources_or_more_stand_beside_each(self):
        for name, row in sgf.ROWS.items():
            self.assertTrue(row.light or row.water, name)
            self.assertGreaterEqual(len({who for who, _u, _s in row.said}), 2, name)
            for who, url, says in row.said:
                self.assertTrue(url.startswith("https://"), url)
                self.assertTrue(who and says, name)

    def test_none_is_made_a_pond_plant(self):
        """``high`` alone is standing water to the planner: a plant of moist
        woods written so would be offered for a pond and nowhere else."""
        from src.zoning import needs_standing_water
        by_name = {p["scientific_name"]: p for p in self.plants}
        for name, row in sgf.ROWS.items():
            self.assertNotEqual(row.water, "high", name)
            if row.water:
                self.assertFalse(needs_standing_water(by_name[name]), name)

    def test_what_was_looked_up_and_left_is_not_changed_too(self):
        self.assertFalse(set(sgf.ROWS) & set(sgf.LEFT))
        self.assertFalse(set(sgf.MONTHS) & set(sgf.LEFT_MONTHS))

    def test_a_month_that_went_in_has_photographs_and_a_source(self):
        """Neither alone: a photograph can be of a plant wrongly named, and a
        source can speak of another country."""
        import where_facts_stand as wfs
        photos = wfs._load("fetched", "photo_candidates.json")
        from src.habitat_score import parse_month_range
        for name, row in sgf.MONTHS.items():
            self.assertTrue(row.said, name)
            self.assertTrue(all(u.startswith("https://") for _w, u, _s in row.said), name)
            ours = set(parse_month_range(row.bloom))
            self.assertTrue(2 <= len(ours) <= 5, name)
            shown = {m for m, n in wfs.in_flower_here(photos[name]).items() if n >= wfs.PHOTOS}
            self.assertTrue(shown, name)
            self.assertLessEqual(shown, ours, name)

    def test_none_went_in_on_one_person_s_one_day(self):
        """Lindley's Aster had October for an hour on two photographs of the
        sixth of October 2024. A source of this country decides alone."""
        import where_facts_stand as wfs
        from src.habitat_score import parse_month_range
        photos = wfs._load("fetched", "photo_candidates.json")
        for name, row in sgf.MONTHS.items():
            if any("Saskatchewan" in says for _w, _u, says in row.said):
                continue
            seen = {}
            for f in photos[name]["groups"]["flower"]:
                if f.get("taken_on") and wfs.HERE.search(f.get("place") or ""):
                    seen.setdefault(int(f["taken_on"][5:7]), set()).add((f["taken_on"], f["user"]))
            self.assertTrue(any(len(seen.get(m, ())) >= 2
                                for m in parse_month_range(row.bloom)), name)

    def test_the_page_holds_the_script_s_tables(self):
        with open(os.path.join(_ROOT, "docs", "plans", "V5.24", "light-soil-and-months.md"),
                  encoding="utf-8") as f:
            page = [line for line in f.read().splitlines() if line.startswith("|")]
        self.assertEqual(page, [line for line in sgf.table().splitlines() if line])

    def test_a_photograph_is_from_here_by_its_place(self):
        """The file's own label takes in British Columbia's interior, where
        spring is weeks ahead: six plants got a month on it for an hour."""
        import where_facts_stand as wfs
        photo = {"taken_on": "2022-04-15", "where": "Alberta or Saskatchewan"}
        seen = lambda place: sum(wfs.in_flower_here(                  # noqa: E731
            {"groups": {"flower": [{**photo, "place": place}]}}).values())
        for place in ("Edmonton, AB, CA", "Division No. 17, CA-SK, CA", "Moose Jaw, Saskatchewan"):
            self.assertEqual(seen(place), 1, place)
        for place in ("Penticton, BC, Canada", "Okanagan-Similkameen, CA-BC, CA", "Lethbridge", ""):
            self.assertEqual(seen(place), 0, place)

    def test_no_photograph_disagrees_that_nobody_has_looked_into(self):
        import where_facts_stand
        odd, compared = where_facts_stand.odd_months()
        self.assertGreater(compared, 300)
        self.assertEqual([r[0] for r in odd if not r[3]], [])

    def test_the_page_says_it_in_words(self):
        """All three lights is new to the catalogue with this list."""
        from src.plant_page_sections import growing_words
        by_name = {p["scientific_name"]: p for p in self.plants}
        said = lambda n: growing_words({                          # noqa: E731
            "sun": by_name[n]["sun_requirement"], "water": by_name[n]["water_needs"]})
        self.assertEqual(said("Potentilla anserina"),
                         "Full sun to part shade. Average to moist soil.")
        self.assertTrue(said("Glyceria striata").startswith("Full sun to shade."))
        self.assertTrue(said("Populus tremuloides").startswith("Full sun. "))


if __name__ == "__main__":
    unittest.main()
