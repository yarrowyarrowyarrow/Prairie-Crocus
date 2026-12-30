"""
tests/test_garden_list.py — what *In this garden* says (V4.06, F321; planned
in docs/plans/V4.05-the-list-and-the-month.md).

``src/garden_list.py`` is the drawer's content as data: the plants standing in
the picture grouped by the month shown, the year in twelve bars, and everyone
recorded eating these plants that month near the yard. The page draws it
(``html/scene3d/28b-garden.js``; its behaviour is
``tests/test_garden_drawer.py``'s). The drawer and the Design tab's *Through
the year* say the same month two ways, so one test reads both for every month
of the worked example: they cannot drift.
"""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
_TMP = temp_db("garden_list.db")

from src import garden_list  # noqa: E402
from src import what_it_feeds as feeds  # noqa: E402

#: The worked example's site (*Help › Open the Example Design*).
_EXAMPLE_SITE = (53.4874917, -113.5426451)


class TheWords(unittest.TestCase):
    """No database."""

    def test_held_fruit_says_how_long_it_stays(self):
        self.assertEqual(garden_list.fruit_words([8, 9, 10], []), "Aug–Oct")
        self.assertEqual(
            garden_list.fruit_words([8, 9, 10], [11, 12, 1, 2, 3]),
            "Aug–Oct, held to Mar")

    def test_an_empty_scene_is_an_empty_month_not_an_error(self):
        g = garden_list.build({"month": 1, "plants": []})
        self.assertEqual(g["month"], 1)
        self.assertEqual(g["name"], "January")
        self.assertEqual([b["letter"] for b in g["bars"]],
                         list("JFMAMJJASOND"))
        self.assertFalse(any(b["gap"] for b in g["bars"]),
                         "an empty yard has no gaps to fill")
        for part in ("flowering", "grasses", "fruit", "later", "done",
                     "unknown", "recorded"):
            self.assertEqual(g[part], [], part)
        self.assertEqual((g["kinds"], g["plants"]), (0, 0))

    def test_a_month_out_of_range_is_july(self):
        self.assertEqual(garden_list.build({"month": 0})["month"], 7)
        self.assertEqual(garden_list.build({})["month"], 7)


class TheExample(unittest.TestCase):
    """The worked example, as the 3D window builds it."""

    @classmethod
    def setUpClass(cls):
        from src import fauna_fit
        from src.onboarding import build_example_project
        from src.scene_contract import build_scene, standing_plants
        cls.project = build_example_project()[0]
        cls.records = fauna_fit.for_point(*_EXAMPLE_SITE)
        cls.scenes = {m: build_scene(cls.project, year=5,
                                     when=datetime(2025, m, 15, 13, 0))
                      for m in range(1, 13)}
        cls.memo = {}
        cls.month = {m: garden_list.build(s, records=cls.records,
                                          memo=cls.memo)
                     for m, s in cls.scenes.items()}
        cls.standing = [p for p in standing_plants(cls.scenes[7])
                        if p.get("plant_id") is not None]

    def test_every_kind_standing_is_listed_once(self):
        """In flower, a grass in flower, later, done, or no flowering
        recorded: one of the five, and the counts are the picture's."""
        counts = {}
        for p in self.standing:
            counts[p["plant_id"]] = counts.get(p["plant_id"], 0) + 1
        for m, g in self.month.items():
            seen = {}
            for part in ("flowering", "grasses", "later", "done", "unknown"):
                for r in g[part]:
                    self.assertNotIn(r["plant_id"], seen, (m, r["name"]))
                    seen[r["plant_id"]] = r["count"]
            self.assertEqual(seen, counts, m)
            self.assertEqual(g["kinds"], len(counts))
            self.assertEqual(g["plants"], sum(counts.values()))

    def test_in_flower_means_its_bloom_months_say_so(self):
        months = feeds.plant_months([p["plant_id"] for p in self.standing])
        for m, g in self.month.items():
            for part in ("flowering", "grasses"):
                for r in g[part]:
                    self.assertIn(m, months[r["plant_id"]]["bloom"],
                                  (m, part, r["name"]))
            for r in g["later"]:
                self.assertTrue(any(b > m for b in
                                    months[r["plant_id"]]["bloom"]))
            for r in g["done"]:
                self.assertTrue(all(b < m for b in
                                    months[r["plant_id"]]["bloom"]))
            for r in g["fruit"]:
                pm = months[r["plant_id"]]
                self.assertTrue(m in pm["fruit"] or m in pm["held"],
                                (m, r["name"]))

    def test_each_bar_is_its_month_s_flowers(self):
        july = self.month[7]
        for m, g in self.month.items():
            bar = july["bars"][m - 1]
            self.assertEqual(bar["m"], m)
            self.assertEqual(bar["kinds"], len(g["flowering"]), m)
            self.assertEqual(g["bars"], july["bars"], "the year is the same")
        # 18 until V5.24 gave the Stiff Goldenrod and the Many-flowered Aster
        # the July that photographs from here show (F550).
        self.assertEqual(len(self.month[7]["flowering"]), 20,
                         "the example's July, as V5.13 planted it")

    def test_the_drawer_and_the_design_tab_say_the_same_month(self):
        """The Design tab's *Through the year* over the same standing
        plants: the same kinds in flower, the same gap months, and every
        animal it names is among the drawer's, which names all of them
        rather than three."""
        from src import through_the_year
        placed = [{"plant_id": p["plant_id"]} for p in self.standing]
        tab = through_the_year.year(placed, records=self.records)
        for slot in tab["months"]:
            m = slot["month"]
            g = self.month[m]
            with self.subTest(month=m):
                self.assertEqual(sorted(slot["flowering"]),
                                 sorted(r["name"] for r in g["flowering"]))
                self.assertEqual(slot["gap"], g["bars"][m - 1]["gap"])
                drawer = [r["name"] for r in g["recorded"]]
                for v in slot["visitors"]:
                    self.assertIn(v["name"], drawer)

    def test_no_one_is_recorded_out_of_their_season(self):
        """The one rule (YD19), and "in flight" only where a flight season
        is recorded (YD18)."""
        seasons = feeds.animal_seasons()
        for m, g in self.month.items():
            for r in g["recorded"]:
                fid = r["fauna_id"]
                with self.subTest(month=m, name=r["name"]):
                    if r["in_flight"]:
                        self.assertIn(r["taxon"], ("bee", "lepidoptera"))
                        self.assertIn(m, seasons[fid])
                    if "caterpillars" not in r["what"]:
                        self.assertIn(m, feeds.own_months(fid, seasons))
        # In January, birds at what still hangs on the shrubs.
        self.assertEqual({(r["taxon"], r["what"].split(" of ")[0])
                          for r in self.month[1]["recorded"]},
                         {("bird", "fruit")})
        self.assertTrue(self.month[7]["recorded"])

    def test_each_animal_is_named_once(self):
        """The catalogue held the Aphrodite Fritillary under two genera
        (*Speyeria* and *Argynnis*) until V4.07, and July named it twice."""
        for m, g in self.month.items():
            names = [r["name"] for r in g["recorded"]]
            self.assertEqual(len(names), len(set(names)), m)

    def test_january_has_the_fruit_the_birds_eat(self):
        """Held fruit (``fruit_held_until``) is the winter's food: the
        example's January lists it, with how long it stays."""
        jan = self.month[1]
        self.assertEqual(jan["flowering"], [])
        self.assertTrue(jan["fruit"], "nothing in fruit in January")
        for r in jan["fruit"]:
            self.assertIn("held to", r["months"], r["name"])

    def test_the_month_changes_nothing_but_the_month(self):
        """What depends on what stands is built once: the memo holds one
        entry for the example's twelve months, and a cached build is the
        same as a fresh one."""
        self.assertEqual(len(self.memo), 1)
        fresh = garden_list.build(self.scenes[6], records=self.records)
        self.assertEqual(fresh, self.month[6])

    def test_a_set_shown_a_moment_ago_is_not_built_again(self):
        """V4.38 (F340): the last few sets of standing plants are kept, so the
        Year slider going back builds nothing again, and what is kept is what
        a fresh build says."""
        from unittest import mock
        scene = self.scenes[7]
        kinds = sorted({p["plant_id"] for p in self.standing})
        self.assertGreaterEqual(len(kinds), garden_list.KEPT + 2)
        fewer = [dict(scene, plants=[p for p in scene["plants"]
                                     if p.get("plant_id") != gone])
                 for gone in kinds[:garden_list.KEPT + 2]]
        memo = {}
        with mock.patch.object(garden_list, "_base",
                               wraps=garden_list._base) as base:
            first = garden_list.build(scene, records=self.records, memo=memo)
            garden_list.build(fewer[0], records=self.records, memo=memo)
            again = garden_list.build(scene, records=self.records, memo=memo)
            self.assertEqual(base.call_count, 2)
            self.assertEqual(again, first)
            for s in fewer[1:]:
                garden_list.build(s, records=self.records, memo=memo)
        self.assertEqual(len(memo), garden_list.KEPT, "the oldest let go")
        self.assertEqual(
            garden_list.build(fewer[-1], records=self.records, memo=memo),
            garden_list.build(fewer[-1], records=self.records))

    def test_outside_every_pack_it_says_so(self):
        g = garden_list.build(self.scenes[7], records=None)
        self.assertFalse(g["near"])
        self.assertEqual(g["about"], garden_list.FAR_WORDS)
        self.assertTrue(self.month[7]["near"])
        self.assertEqual(self.month[7]["about"], garden_list.NEAR_WORDS)


if __name__ == "__main__":
    unittest.main()
