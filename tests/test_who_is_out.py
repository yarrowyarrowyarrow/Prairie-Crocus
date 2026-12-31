"""
tests/test_who_is_out.py — the one rule for who is out in a month (V4.06).

The owner answered YD19 yes (docs/plans/V4.05-the-list-and-the-month.md): an
animal is out in a month at a plant when the plant feeds it then and its own
recorded season allows, everywhere a month is shown. The Design tab's *Through
the year*, the animals the 3D view draws and *In this garden* all ask
``what_it_feeds.out_in``. Before V4.06 the tab asked only the plant (it named a
Monarch at Smooth Aster in October, two months after its last flight) and the
picture only the animal (a bird had no season, so the example's January drew a
Ruby-throated Hummingbird at nectar with nothing in flower).

A bird's season is data since schema v111 (``bird_seasons``, seeded from
``data/bird_seasons_master.json``), drafted by a session from the catalogue's
own notes and checked by ``scripts/fetch_bird_months.py`` on the owner's PC.
"""

import json
import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
_TMP = temp_db("who_is_out.db")

from src import what_it_feeds as feeds  # noqa: E402
from src.db.plants import get_connection  # noqa: E402

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SEASONS_JSON = os.path.join(_ROOT, "data", "bird_seasons_master.json")

#: The worked example's site (*Help › Open the Example Design*), where the
#: V4.05 plan measured the five names.
_EXAMPLE_SITE = (53.4874917, -113.5426451)


class TheRule(unittest.TestCase):
    """No database: the months an animal is at a plant."""

    def test_a_flower_feeds_an_animal_only_while_it_is_about(self):
        # Smooth Aster flowers into October; a Monarch flies June-September.
        self.assertEqual(
            feeds.out_in("nectar", [8, 9, 10], [], "lepidoptera", {6, 7, 8, 9}),
            {8, 9})
        # Pussy Willow flowers March-April; a swallowtail first flies in May.
        self.assertEqual(
            feeds.out_in("nectar", [3, 4], [], "lepidoptera", {5, 6, 7}), set())

    def test_no_season_of_its_own_is_the_warm_months(self):
        """P9: an animal whose season nobody recorded is about April to
        October, neither all year nor never."""
        self.assertEqual(feeds.own_months(123, {}), feeds.WARM_MONTHS)
        self.assertEqual(feeds.own_months(123, {123: frozenset({1})}), {1})
        self.assertEqual(feeds.out_in("nectar", [3, 4, 11], [], "other_insect"),
                         {4})
        # An empty season is not "never": it is the warm months.
        self.assertEqual(
            feeds.out_in("nectar", [3, 4, 11], [], "other_insect", ()), {4})

    def test_a_caterpillar_eats_leaves_whatever_months_its_parents_fly(self):
        self.assertEqual(
            feeds.out_in("larval_host", [7], [], "lepidoptera", {6, 7, 8}),
            set(feeds.LEAF_MONTHS))
        # The picture draws the adult, which keeps to its own months.
        self.assertEqual(
            feeds.out_in("larval_host", [7], [], "lepidoptera", {6, 7, 8},
                         adults=True),
            {6, 7, 8})

    def test_a_bee_s_host_plant_is_its_flowers_within_its_flight(self):
        """A bee's ``larval_host`` edge is a flower record (the adult
        provisions its nest from it), so it keeps to the flight season."""
        self.assertEqual(
            feeds.out_in("larval_host", [4, 5, 6], [], "bee", {5, 6, 7, 8, 9}),
            {5, 6})

    def test_fruit_and_seed_keep_to_the_eater_s_months(self):
        # A winter visitor at fruit that ripens August to October.
        self.assertEqual(
            feeds.out_in("fruit_food", [5], [8, 9, 10], "bird",
                         {10, 11, 12, 1, 2, 3, 4}),
            {10})
        self.assertEqual(
            feeds.out_in("seed_food", [7], [9, 10], "bird", {5, 6, 7, 8, 9}),
            {9})

    def test_fruit_held_into_winter_is_fruit_to_eat(self):
        """Highbush Cranberry fruits August to October and holds to March
        (``fruit_held_until``): a Bohemian Waxwing, about November to April
        near Edmonton (V4.07, the owner's GBIF run), eats there all winter,
        which the picture's held fruit shows."""
        held = feeds.held_months([8, 9, 10], 3)
        self.assertEqual(held, {11, 12, 1, 2, 3})
        self.assertEqual(
            feeds.out_in("fruit_food", [6], [8, 9, 10], "bird",
                         {11, 12, 1, 2, 3, 4}, held=held),
            {11, 12, 1, 2, 3})
        # Held fruit is fruit: not a flower, nor a seed.
        self.assertEqual(feeds.out_in("nectar", [6], [8], "bird",
                                      range(1, 13), held=held), {6})
        self.assertEqual(feeds.out_in("seed_food", [6], [8], "bird",
                                      range(1, 13), held=held), {8})
        # Nothing held, nothing ripe, or a held month inside the fruiting.
        self.assertEqual(feeds.held_months([8, 9], None), set())
        self.assertEqual(feeds.held_months([], 3), set())
        self.assertEqual(feeds.held_months([8, 9, 10], 10), set())
        self.assertEqual(feeds.held_months([8, 9], 11), {10, 11})

    def test_shelter_is_used_while_the_animal_is_about(self):
        """A nest site or cover is not food: it is no month's food, and the
        animal uses it in its own months."""
        self.assertEqual(
            feeds.out_in("nesting", [6], [9], "bird", {5, 6, 7, 8, 9}),
            {5, 6, 7, 8, 9})
        self.assertEqual(
            feeds.out_in("cover", [], [], "bird", range(1, 13)),
            set(range(1, 13)))


class TheBirdSeasons(unittest.TestCase):
    """The birds' seasons, as shipped and as seeded: drafted in V4.06, read
    off the owner's GBIF run in V4.07 where the records allow
    (``tests/test_fetch_bird_months.py`` holds each to its records)."""

    @classmethod
    def setUpClass(cls):
        with open(_SEASONS_JSON, encoding="utf-8") as fh:
            cls.rows = json.load(fh)

    def test_every_row_reads(self):
        for row in self.rows:
            with self.subTest(row["common_name"]):
                months = row["months"]
                self.assertTrue(months)
                self.assertTrue(all(1 <= m <= 12 for m in months))
                self.assertEqual(len(set(months)), len(months))
                self.assertIn(row["season"], ("resident", "summer", "winter",
                                              "passage", "irregular"))
                self.assertTrue(row["season_citation"].strip())
                # A season is marked verified only with a source other than
                # the session's draft (the owner's records, a named atlas).
                if row.get("verified"):
                    self.assertNotEqual(row["season_source"], "draft")

    def test_a_season_and_its_months_agree(self):
        for row in self.rows:
            months = set(row["months"])
            with self.subTest(row["common_name"]):
                if row["season"] in ("resident", "irregular"):
                    self.assertEqual(months, set(range(1, 13)))
                elif row["season"] == "summer":
                    self.assertFalse(months & {12, 1, 2})
                elif row["season"] == "winter":
                    self.assertIn(1, months)
                    self.assertFalse(months & {6, 7})
                else:                                   # passage
                    self.assertFalse(months & {12, 1, 2, 6, 7})

    def test_seeded_one_row_each_with_its_months(self):
        conn = get_connection()
        try:
            n = conn.execute("SELECT COUNT(*) FROM bird_seasons").fetchone()[0]
            birds = conn.execute(
                "SELECT COUNT(*) FROM fauna WHERE taxon = 'bird'").fetchone()[0]
            hummer = conn.execute(
                "SELECT id FROM fauna WHERE common_name = ?",
                ("Ruby-throated Hummingbird",)).fetchone()[0]
        finally:
            conn.close()
        self.assertEqual(n, len(self.rows))
        # Every bird in the catalogue has a season of its own.
        self.assertEqual(n, birds)
        from src.db.fauna import bird_seasons
        seasons = bird_seasons()
        # May to August near Edmonton (V4.07): its 53 September records
        # are the last few leaving.
        self.assertEqual(seasons[hummer], frozenset({5, 6, 7, 8}))
        self.assertTrue(all(isinstance(v, frozenset) and v
                            for v in seasons.values()))
        # And the rule reads them, with the insects' flight seasons.
        self.assertEqual(feeds.animal_seasons()[hummer], seasons[hummer])


class TheWinterBirds(unittest.TestCase):
    """The catalogue's own winter birds at the shrubs that hold fruit."""

    def _ids(self, fauna, plant):
        conn = get_connection()
        try:
            fid = conn.execute("SELECT id FROM fauna WHERE common_name = ?",
                               (fauna,)).fetchone()[0]
            pid = conn.execute("SELECT id FROM plants WHERE common_name = ?",
                               (plant,)).fetchone()[0]
        finally:
            conn.close()
        return fid, pid

    def test_a_waxwing_eats_held_cranberries_all_winter(self):
        fid, pid = self._ids("Bohemian Waxwing", "Highbush Cranberry")
        plan = feeds.animal_plans([fid], [pid])[fid]
        self.assertTrue({11, 12, 1, 2, 3} <= set(plan["months_here"]),
                        plan["months_here"])
        # Never in summer, when it is in the boreal forest to breed.
        self.assertFalse({6, 7, 8} & set(plan["months_here"]))

    def test_a_summer_bird_at_the_same_shrub_keeps_to_its_summer(self):
        fid, pid = self._ids("Cedar Waxwing", "Highbush Cranberry")
        plan = feeds.animal_plans([fid], [pid])[fid]
        self.assertTrue(plan["months_here"])
        self.assertFalse({11, 12, 1, 2, 3} & set(plan["months_here"]))


class TheExample(unittest.TestCase):
    """The worked example, where the V4.05 plan found the rule broken both
    ways: five names out of their season on the Design tab, and summer birds
    in the picture's January."""

    @classmethod
    def setUpClass(cls):
        from src.onboarding import build_example_project
        cls.project = build_example_project()[0]
        cls.placed = [f.get("properties") for f in cls.project["features"]
                      if (f.get("properties") or {}).get("plant_id")
                      is not None]
        conn = get_connection()
        try:
            cls.fid = {r[0]: r[1] for r in conn.execute(
                "SELECT common_name, id FROM fauna")}
        finally:
            conn.close()
        cls.seasons = feeds.animal_seasons()

    def _own(self, name):
        return feeds.own_months(self.fid[name], self.seasons)

    def test_the_design_tab_names_no_one_out_of_season(self):
        from src import fauna_fit, through_the_year
        records = fauna_fit.for_point(*_EXAMPLE_SITE)
        months = through_the_year.visitors(self.placed, records=records)
        named = {m: {r["name"] for r in rows} for m, rows in months.items()}
        # The five the V4.05 plan found.
        self.assertNotIn("Canadian Tiger Swallowtail", named[3])
        self.assertNotIn("Painted Lady", named[4])
        self.assertNotIn("Frigid Bumble Bee", named[4])
        self.assertNotIn("Monarch", named[10])
        self.assertNotIn("Central Bumble Bee", named[10])
        # And the rule for every name in every month: about then, or eating
        # leaves as a caterpillar.
        for m, rows in months.items():
            for r in rows:
                with self.subTest(month=m, name=r["name"]):
                    if r["kind"] == "larval_host" and r["taxon"] != "bee":
                        self.assertIn(m, feeds.LEAF_MONTHS)
                    else:
                        self.assertIn(m, self._own(r["name"]))
        # Someone is still about when the yard feeds them.
        self.assertTrue(named[7])

    def test_january_draws_only_the_birds_that_stay(self):
        from src.scene_contract import build_scene
        from src.scene_wildlife import wildlife_for_scene
        winter = wildlife_for_scene(build_scene(
            self.project, year=5, when=datetime(2025, 1, 21, 13, 0)))
        names = {c["name"] for c in winter}
        for summer_bird in ("Ruby-throated Hummingbird", "Yellow Warbler",
                            "American Goldfinch"):
            self.assertNotIn(summer_bird, names)
        self.assertNotIn("bee", {c["kind"] for c in winter})
        self.assertNotIn("butterfly", {c["kind"] for c in winter})
        for c in winter:
            with self.subTest(c["name"]):
                self.assertIn(1, self._own(c["name"]))

    def test_july_still_draws_the_summer(self):
        from src.scene_contract import build_scene
        from src.scene_wildlife import wildlife_for_scene
        summer = wildlife_for_scene(build_scene(
            self.project, year=5, when=datetime(2025, 7, 21, 13, 0)))
        kinds = {c["kind"] for c in summer}
        self.assertIn("bee", kinds)
        self.assertGreater(len(summer), 10)
        for c in summer:
            with self.subTest(c["name"]):
                self.assertIn(7, self._own(c["name"]))


if __name__ == "__main__":
    unittest.main()
