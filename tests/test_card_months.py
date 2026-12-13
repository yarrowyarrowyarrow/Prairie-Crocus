"""
tests/test_card_months.py — the months on a card in the 3D window (V4.08,
F322; planned in docs/plans/V4.08-a-month-you-can-open.md).

``src/card_months.py`` says which months each of a card's rows holds and the
words over them; the page draws each month as a button that opens it
(``html/scene3d/28c-months.js``, worked in the real viewer by
``tests/test_garden_drawer.py``).

* A plant's months are the drawer's reading (one source): for every plant
  standing in the worked example, a month lit on its card is a month *In this
  garden* lists it in, and no other.
* Fruit held on the plant is its row's too, said "held to Mar".
* A bee's, butterfly's or moth's flight season is a *flying* row; a season
  the catalogue records as "unknown" draws none (P9: nothing recorded draws
  nothing; until V4.08 it drew a row with no month lit).
* A bird's months are *here*, said as a draft until read off records.
"""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
_TMP = temp_db("card_months.db")

from src import card_months  # noqa: E402
from src import what_it_feeds as feeds  # noqa: E402

_ROSE = {"bloom_period": "Jun-Jul", "fruit_period": "Aug-Oct",
         "fruit_held_until": 3, "flower_color": "#e58fb0",
         "fruit_color": "#c14a2e"}


class APlantsRows(unittest.TestCase):
    """No database."""

    def test_in_flower_and_fruit_held_to_march(self):
        self.assertEqual(card_months.plant_rows(_ROSE), [
            {"row": "bloom", "words": "in flower · Jun–Jul", "months": [6, 7],
             "color": "#e58fb0"},
            {"row": "fruit", "words": "fruit · Aug–Oct, held to Mar",
             "months": [8, 9, 10], "color": "#c14a2e",
             "held": [1, 2, 3, 11, 12]},
        ])

    def test_a_row_with_no_colour_recorded_takes_its_own(self):
        self.assertEqual(card_months.plant_rows({"bloom_period": "May"}), [
            {"row": "bloom", "words": "in flower · May", "months": [5],
             "color": card_months.COLOURS["bloom"]}])

    def test_nothing_recorded_draws_nothing(self):
        for plant in (None, {}, {"bloom_period": "unknown"},
                      {"fruit_period": ""}):
            with self.subTest(plant=plant):
                self.assertEqual(card_months.plant_rows(plant), [])


class AnAnimalsRows(unittest.TestCase):
    """No database: the seasons are ``what_it_feeds.animal_seasons``' shape."""

    SEASONS = {1: frozenset({5, 6, 7, 8, 9}), 2: frozenset(range(1, 13)),
               3: frozenset({4, 5, 6, 7, 8, 9, 10}), 4: frozenset({6, 7})}

    def test_a_bee_or_a_moth_flies(self):
        for taxon in ("bee", "lepidoptera"):
            self.assertEqual(card_months.animal_rows(1, taxon, self.SEASONS), [
                {"row": "flying", "words": "flying · May–Sep",
                 "months": [5, 6, 7, 8, 9], "color": "#9ad0e8"}], taxon)

    def test_no_season_no_row(self):
        self.assertEqual(card_months.animal_rows(99, "lepidoptera", self.SEASONS), [])

    def test_a_bird_read_off_records_and_a_draft(self):
        checked = card_months.animal_rows(3, "bird", self.SEASONS, checked={3})
        self.assertEqual(checked, [
            {"row": "here", "words": "here · Apr–Oct",
             "months": [4, 5, 6, 7, 8, 9, 10], "color": "#9ad0e8"}])
        draft = card_months.animal_rows(3, "bird", self.SEASONS)
        self.assertEqual(draft[0]["words"], "here · Apr–Oct · a draft, not checked yet")
        self.assertIs(draft[0]["draft"], True)

    def test_a_resident_is_here_all_year(self):
        self.assertEqual(
            card_months.animal_rows(2, "bird", self.SEASONS, checked={2})[0]["words"],
            "here all year")

    def test_no_other_animal_claims_a_season(self):
        for taxon in ("other_insect", "mammal", ""):
            self.assertEqual(card_months.animal_rows(4, taxon, self.SEASONS), [], taxon)


class TheCatalogue(unittest.TestCase):
    """The seeded catalogue (a copy, ``temp_db``)."""

    def test_a_season_recorded_unknown_draws_no_row(self):
        """The fault V4.08 found: 103 of the worked example's butterflies and
        moths have their flight season recorded as "unknown", and each card
        drew a *flying* row with no month lit."""
        from src.db.fauna import lep_activity_seasons
        seasons = feeds.animal_seasons()
        unknown = [fid for fid, (_activity, text) in lep_activity_seasons().items()
                   if not feeds.parse_month_range(text or "")]
        self.assertGreater(len(unknown), 100)
        for fid in unknown:
            self.assertEqual(card_months.animal_rows(fid, "lepidoptera", seasons), [])

    def test_every_bird_with_a_season_says_whether_it_was_checked(self):
        """V4.07 read most birds' seasons off records and left the rest as
        drafts; each card says which it is."""
        from src.db.fauna import bird_seasons
        seasons = feeds.animal_seasons()
        checked = card_months.checked_birds()
        birds = bird_seasons()
        self.assertTrue(checked and set(birds) - checked)
        for fid, months in birds.items():
            with self.subTest(fauna_id=fid):
                rows = card_months.animal_rows(fid, "bird", seasons, checked)
                self.assertEqual([r["months"] for r in rows], [sorted(months)])
                self.assertEqual(rows[0].get("draft", False), fid not in checked)


class OneReadingOfAMonth(unittest.TestCase):
    """A month a person clicks on a card is a month the drawer lists the plant
    in: the card's rows and *In this garden* read one source."""

    def test_every_plant_in_the_example_is_listed_in_its_card_s_months(self):
        from src import garden_list, walk_cards
        from src.onboarding import build_example_project
        from src.scene_contract import build_scene
        project = build_example_project()[0]
        scene = build_scene(project, year=5, when=datetime(2025, 7, 15, 13, 0))
        cards = walk_cards.build(scene)["plants"]
        self.assertGreater(len(cards), 10)
        memo: dict = {}
        months = {m: garden_list.build(dict(scene, month=m), memo=memo)
                  for m in range(1, 13)}
        for key, card in cards.items():
            rows = {r["row"]: r for r in card["year"]}
            bloom = set(rows.get("bloom", {}).get("months", ()))
            fruit = set(rows.get("fruit", {}).get("months", ())) \
                | set(rows.get("fruit", {}).get("held", ()))
            for m, g in months.items():
                with self.subTest(plant=card["name"], month=m):
                    flowering = {r["plant_id"] for r in g["flowering"] + g["grasses"]}
                    in_fruit = {r["plant_id"] for r in g["fruit"]}
                    self.assertEqual(int(key) in flowering, m in bloom)
                    self.assertEqual(int(key) in in_fruit, m in fruit)


if __name__ == "__main__":
    unittest.main()
