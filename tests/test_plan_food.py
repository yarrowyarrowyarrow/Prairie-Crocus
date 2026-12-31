"""
What stands round the berries (F447, V5.13; ``src/plan_food.py``), and a fill
that goes on down its list (``src/plan_cover.py``).

Found by ticking every box on a lot in a new suburb: 68 strawberries, a third
of the back bed bare, and "no open ground left for the plants it uses".
"""

import math
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()

from src import plan_food  # noqa: E402

try:
    import shapely  # noqa: F401
    _HAVE_SHAPELY = True
except ImportError:
    _HAVE_SHAPELY = False

LAT0, LNG0 = 53.50, -113.50
KY = 111320.0
KX = 111320.0 * math.cos(math.radians(LAT0))
#: Every box of the window, with the two goals it opens with.
ALL_BOXES = ["local_native", "pollinator", "well_behaved", "low_cost",
             "pet_friendly", "kid_friendly", "food_producing"]


def _ll(east, north):
    return (LAT0 + north / KY, LNG0 + east / KX)


class WhatMayStandRoundThem(unittest.TestCase):

    def _asked(self, filters):
        asked = []

        def query(**kw):
            asked.append(kw)
            return [{"id": 1}]
        out = plan_food.company(query, filters, lambda rows, f: rows)
        return asked, out

    def test_only_a_plan_asked_for_berries_has_company(self):
        for none in (None, {}, {"pollinator_only": True},
                     {"fruit_to_pick": False}):
            self.assertEqual(self._asked(none), ([], []))

    def test_the_other_boxes_stay_and_nothing_poisonous_is_among_them(self):
        asked, out = self._asked({"fruit_to_pick": True,
                                  "pollinator_only": True,
                                  "native_near": "edmonton"})
        self.assertEqual(asked, [{"pollinator_only": True,
                                  "native_near": "edmonton",
                                  "kid_safe_only": True}])
        self.assertEqual(out, [{"id": 1}])

    def test_a_search_that_fails_leaves_the_plan_be(self):
        def broken(**_kw):
            raise RuntimeError("no such table")
        self.assertEqual(plan_food.company(
            broken, {"fruit_to_pick": True}, lambda rows, f: rows), [])

    def test_the_flowers_said_are_the_most_planted(self):
        bee = "pollinator, bird_food"
        round_them = [{"id": i, "common_name": n, "permaculture_uses": u}
                      for i, n, u in ((1, "Berry", bee), (2, "Aster", bee),
                                      (3, "Fescue", "erosion"),
                                      (4, "Mint", bee), (5, "Flax", bee))]
        project = mock.Mock(placed_plants=[
            {"plant_id": i} for i in [1] * 9 + [2] + [3] * 5 + [4] * 3])
        self.assertEqual(plan_food.flowers(project, [{"id": 1}], round_them),
                         ["Mint", "Aster"])


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class APlanOfBerries(unittest.TestCase):
    """An 11 x 34 m lot: a bed along the front and one across the back, deep
    enough that the berries alone leave a third of it open."""

    @classmethod
    def setUpClass(cls):
        import src.db.plants as plants
        from src import llm_design, yard_kinds
        plants.init_db()
        cls.plants = plants

        def bed(x0, y0, x1, y1):
            pts = [_ll(*p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1),
                                     (x0, y0))]
            return {"type": "Feature",
                    "properties": yard_kinds.drawn_props("bed"),
                    "geometry": {"type": "Polygon", "coordinates": [
                        [[ln, la] for la, ln in pts]]}}
        feats = [bed(0.5, 1, 5, 5.5), bed(0.3, 25, 10.7, 33.7)]

        def plan(goals):
            return llm_design.generate_design_offline(
                site_config={"latitude": LAT0, "longitude": LNG0},
                boundary=[_ll(0, 0), _ll(11, 0), _ll(11, 34), _ll(0, 34)],
                goals=goals, existing_features=feats, setting="front",
                street_side="south", cover=0.70)
        cls.berries = plan(ALL_BOXES)
        with mock.patch.object(plan_food, "company", return_value=[]):
            cls.alone = plan(ALL_BOXES)
        cls.no_berries = plan([g for g in ALL_BOXES if g != "food_producing"])

    def _notes(self, plan):
        return {n.get("code"): n for n in
                plan.as_dict()["properties"].get("generation_notes", [])}

    def _rows(self, plan):
        return [self.plants.get_plant(p["plant_id"]) or {}
                for p in plan.placed_plants]

    def test_no_bed_is_left_bare(self):
        self.assertNotIn("cover_short", self._notes(self.berries))
        self.assertIn("cover_short", self._notes(self.alone),
                      "berries alone fill it too: the test proves nothing")

    def test_the_berries_are_the_ones_it_had(self):
        def fruit(plan):
            ids = {r["id"] for r in self.plants.search_plants(
                fruit_to_pick=True)}
            return sorted(p["plant_id"] for p in plan.placed_plants
                          if p["plant_id"] in ids)
        self.assertGreater(len(fruit(self.berries)), 20)
        self.assertGreaterEqual(len(fruit(self.berries)),
                                len(fruit(self.alone)) - 3)

    def test_nothing_poisonous_is_picked_among(self):
        bad = [r["common_name"] for r in self._rows(self.berries)
               if (r.get("toxicity_humans") or "").lower()
               not in ("", "none", "non-toxic", "safe")]
        self.assertEqual(bad, [])

    def test_it_says_what_stands_round_them(self):
        from src import plan_notes
        note = self._notes(self.berries).get("berries_and_bees")
        self.assertTrue(note and note["names"], note)
        said = plan_notes.could_not([note], plan_notes.DID)
        self.assertEqual(len(said), 1)
        self.assertIn(note["names"][0], said[0])
        self.assertNotIn("berries_and_bees", self._notes(self.no_berries))

    def test_it_names_what_there_is_to_pick(self):
        """F483: somebody who ticked the box read which flowers feed the bees,
        and not which of the thirty kinds the berries were."""
        from src import plan_notes, poison_words
        note = self._notes(self.berries)["berries_and_bees"]
        fruit = {r["common_name"] for r in self.plants.search_plants(
            fruit_to_pick=True)}
        named = [b for b in note["berries"] if not b.endswith("more kinds")]
        self.assertTrue(named)
        self.assertEqual(set(named) - fruit, set())
        self.assertFalse(set(note["names"]) & set(note["berries"]))
        said = plan_notes.could_not([note], plan_notes.DID)[0]
        for words in (*named, poison_words.CHECK_FIRST):
            self.assertIn(words, said)


class TheFillGoesOnDownItsList(unittest.TestCase):

    def test_a_dozen_at_a_time_after_the_first(self):
        from src import plan_cover as C

        def row(i, wide=0.5, kind="wildflower"):
            return {"id": i, "plant_type": kind, "mature_canopy_m": wide,
                    "spacing_meters": wide}
        pool = ([row(i) for i in range(1, 13)]
                + [row(13, 0.2), row(14, 0.9), row(15, 0.6),
                   row(16, 3.0, "shrub"), row(17, 0.7)]
                + [row(i) for i in range(18, 30)])
        project = mock.Mock(placed_plants=[])
        got = [([r["id"] for r in rows], growing) for rows, growing in
               C._rounds(project, pool, lambda _id: None, None,
                         lambda r: r["id"] != 15, 0.4, [], [])]
        self.assertFalse(any(growing for _ids, growing in got))
        first = [i for ids, _g in got[:3] for i in ids]
        self.assertEqual(sorted(first), list(range(1, 13)))
        # Then the next dozen: the widest first, none too narrow, none that
        # is no filler, none with no room left (15).
        self.assertEqual(got[3][0][:2], [14, 17])
        later = [i for ids, _g in got[3:] for i in ids]
        self.assertEqual(sorted(later), [14, 17] + list(range(18, 30)))


if __name__ == "__main__":
    unittest.main()
