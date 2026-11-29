"""
tests/test_one_wildlife_count.py — one wildlife count, worded as records
(V3.20, OV-5).

The Report card counted every animal with any record on the design's plants,
food or shelter, as "wildlife species supported"; Design › Food counted food
edges and said "Your plants feed N animals". One design read 263 on one and 271
on the other (OVF-4), and "supported" or "feed" claims more than a record of an
animal eating a plant somewhere in two provinces can (R15). All three pages now
count food edges and say "recorded as food for".
"""

import os
import re
import sys
import tempfile
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

_TMP = tempfile.mkdtemp(prefix="sp_one_count_")
import src.db.plants as _plants_mod  # noqa: E402
_plants_mod._DATA_DIR = _TMP
_plants_mod._DB_PATH = os.path.join(_TMP, "one_count.db")

try:
    from PyQt6.QtWidgets import QApplication
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

_COUNT = re.compile(r"recorded as food for (\d+) kinds", re.I)


class TheCount(unittest.TestCase):

    def test_shelter_alone_does_not_count(self):
        from src import what_it_feeds as feeds
        fed = [{"taxon": "bird", "food": True}, {"taxon": "bee", "food": True},
               {"taxon": "bird", "food": False}]
        with unittest.mock.patch.object(feeds, "animals_fed",
                                        return_value=fed):
            counts = feeds.food_counts([1])
        self.assertEqual(list(counts.items()), [("bee", 1), ("bird", 1)])
        self.assertEqual(feeds.food_words(counts),
                         "recorded as food for 2 kinds of wildlife")
        self.assertEqual(feeds.food_words({}), "")


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class ThreePagesOneNumber(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = QApplication.instance() or QApplication(["sp-one-count"])
        _plants_mod.init_db()
        from src.onboarding import resolve_example_planting
        placements, missing = resolve_example_planting()
        assert not missing, missing
        cls.placed = [{"plant_id": p["plant_id"]} for p in placements]

    def _number(self, text):
        found = _COUNT.search(re.sub(r"<[^>]+>", "", text))
        self.assertIsNotNone(found, text[:300])
        return int(found.group(1))

    def test_the_year_habitat_and_the_overview_agree(self):
        """The Report card was the third page until V3.55 (F270); the
        Overview says the number now."""
        from src.analysis_panel import AnalysisPanel
        from src.food_page import FoodPage
        from src.what_it_feeds import food_counts, food_words

        for lat, lng in ((None, None), EDMONTON, CALGARY):
            food = FoodPage()
            self.addCleanup(food.close)
            food.set_placed_plants(self.placed)
            food.set_site(lat, lng)
            food.refresh()
            on_food = self._number(food._summary_line.text())

            on_overview = self._number(food_words(food_counts(
                {p["plant_id"] for p in self.placed}, lat=lat, lng=lng)))

            habitat = AnalysisPanel()
            self.addCleanup(habitat.close)
            habitat.set_placed_plants(self.placed)
            habitat.set_site_location(lat, lng)
            habitat._calc_habitat_score()
            on_habitat = self._number(habitat._habitat_breakdown.text())

            self.assertEqual((on_overview, on_habitat), (on_food, on_food),
                             (lat, lng))
            self.assertGreater(on_food, 0)


EDMONTON = (53.5461, -113.4938)
CALGARY = (51.05, -114.07)          # outside every region pack


class ByTheYard(unittest.TestCase):
    """F190, V3.79 (the owner's answer to V3.77's decisions): the count takes
    only animals recorded near the yard, or too thinly recorded to tell."""

    @classmethod
    def setUpClass(cls):
        _plants_mod.init_db()
        conn = _plants_mod.get_connection()
        cls.bearberry = conn.execute(
            "SELECT id FROM plants WHERE common_name LIKE 'Bearberry%'"
        ).fetchone()[0]
        conn.close()

    def test_an_animal_never_recorded_near_edmonton_is_not_counted(self):
        from src import fauna_fit
        from src import what_it_feeds as feeds
        here = feeds.food_counts([self.bearberry], lat=EDMONTON[0],
                                 lng=EDMONTON[1])
        away = feeds.food_counts([self.bearberry], lat=CALGARY[0],
                                 lng=CALGARY[1])
        self.assertLess(sum(here.values()), sum(away.values()))
        records = fauna_fit.for_point(*EDMONTON)
        out = [a["name"] for a in feeds.animals_fed([self.bearberry])
               if a["food"] and not feeds.counted(records, a)]
        self.assertIn("Willow Ptarmigan", out)
        for a in feeds.animals_fed([self.bearberry]):
            if a["food"] and feeds.counted(records, a):
                self.assertIn(records.band(a["scientific_name"]),
                              fauna_fit.DRAWN, a["name"])

    def test_outside_every_pack_every_animal_counts(self):
        from src import what_it_feeds as feeds
        everything = {}
        for a in feeds.animals_fed([self.bearberry]):
            if a["food"]:
                everything[a["taxon"]] = everything.get(a["taxon"], 0) + 1
        self.assertEqual(feeds.food_counts([self.bearberry], lat=CALGARY[0],
                                           lng=CALGARY[1]), everything)

    def test_the_overview_says_what_it_counts(self):
        from src import fauna_fit
        from src.yard_overview_items import CAVEAT, caveat
        self.assertIn("near Edmonton", caveat(fauna_fit.for_point(*EDMONTON)))
        self.assertEqual(caveat(None), CAVEAT)

    def test_the_plant_page_counts_the_same_way(self):
        from src import plant_priority
        from src.db.plants import get_plant
        row = get_plant(self.bearberry)
        near = plant_priority.assess(row, plant_priority.records_near(
            "edmonton"), place="edmonton")
        every = plant_priority.assess(row, place="edmonton")
        n = lambda a: sum(int(w) for r in a.reasons  # noqa: E731
                          for w in re.findall(r"for (\d+) kinds", r))
        self.assertLessEqual(n(near), n(every))


class NoPageSaysSupported(unittest.TestCase):

    def test_no_visible_wildlife_species_supported(self):
        root = os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "src")
        for name in sorted(os.listdir(root)):
            if not name.endswith(".py"):
                continue
            with open(os.path.join(root, name), encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn("wildlife species supported", text, name)
            self.assertNotIn("Wildlife supported", text, name)


if __name__ == "__main__":
    unittest.main()
