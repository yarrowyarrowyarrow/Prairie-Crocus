"""
tests/test_woody_growth.py — trees and shrubs at their own pace, from nursery
stock (V4.99, F407).

The owner, 26 December 2026: *"The growth rate of the trees in particular I
believe is a bit faster than it is in reality. They are a bit more slow growing
I think. And also start smaller than year 1 indicates."*

A poplar was 6.5 m tall on planting day and every tree full grown by its
fifteenth to twenty-fifth summer, while the file of the USDA's own twenty-year
heights sat unread. What these tests hold is that a tree stands, twenty years
after it is planted, where the sources put it; that it starts as it is sold;
and that the catalogue's years say what the picture shows.
"""

import json
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import growth_sources as G  # noqa: E402
from src import woody_growth as W  # noqa: E402

_FT = 0.3048


def _json(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


CATALOGUE = _json("plants_master.json")
WOODY = [r for r in CATALOGUE if r["plant_type"] in ("tree", "shrub")]
TREES = [r for r in WOODY if r["plant_type"] == "tree"]


def _size(row):
    """Height and width as the database gives them (width is 1.5 spacings)."""
    return float(row["mature_height_m"]), 1.5 * float(row["spacing_m"])


def _tree(**kw):
    return dict({"plant_type": "tree", "scientific_name": "Nullus arbor",
                 "growth_rate": "moderate", "growth_curve": "steady",
                 "years_to_maturity": 40, "mature_height_meters": 20.0,
                 "mature_canopy_m": 8.0}, **kw)


class ItStartsAsItIsSold(unittest.TestCase):

    def test_no_tree_or_shrub_goes_in_taller_than_a_person_can_carry(self):
        for row in WOODY:
            h, w = _size(row)
            tall, wide = W.share(row, 1, h, w)
            name = row["common_name"]
            self.assertLessEqual(tall * h, 1.2 + 1e-9, name)
            self.assertLessEqual(tall, W.START_SHARE + 1e-9, name)
            if row.get("branching") == "prostrate":          # a juniper in its pot
                self.assertGreater(wide * w, tall * h, f"{name} lies low")
                self.assertLessEqual(tall * h, W.START_M["low"] + 1e-6, name)
                continue
            self.assertLess(wide * w, tall * h, f"{name} is upright then")

    def test_an_evergreen_tree_goes_in_smaller_than_a_leafy_one(self):
        h = 20.0
        self.assertEqual(W.start_height(_tree(), h), 1.2)
        self.assertEqual(W.start_height(
            _tree(deciduous_evergreen="evergreen"), h), 0.5)

    def test_a_low_shrub_is_a_share_of_itself(self):
        low = {"plant_type": "shrub", "years_to_maturity": 3}
        self.assertAlmostEqual(W.start_height(low, 0.25), 0.1)


class TwentyYearsOn(unittest.TestCase):

    def test_every_tree_stands_where_its_sources_put_it(self):
        """Summer 21 is twenty years after summer 1. The curve is solved to
        pass through it, whatever its shape."""
        for row in TREES:
            h, w = _size(row)
            after = W.after_twenty(row, h)
            tall, _wide = W.share(row, 21, h, w)
            self.assertAlmostEqual(tall * h, after.expected, places=2,
                                   msg=row["common_name"])
            self.assertLessEqual(after.low, after.expected + 1e-9)
            self.assertGreaterEqual(after.high, after.expected - 1e-9)

    def test_it_is_the_mean_of_what_they_say(self):
        """White Spruce, whose three sources are the furthest apart: each is
        read straight off the two files and turned into metres here."""
        row = next(r for r in TREES if r["scientific_name"] == "Picea glauca")
        h, _w = _size(row)
        usda = _json("growth_sources.json")["plants"]["Picea glauca"]
        guides = _json("tree_growth.json")["trees"]["Picea glauca"]
        said = [h * usda["height_20y_m"] / usda["height_mature_m"],
                sum(guides["montana_ft"]) / 2 * _FT,
                sum(guides["alberta_cm"]) / 2 * 20 / 100]
        after = W.after_twenty(row)
        self.assertAlmostEqual(after.expected, sum(said) / 3)
        self.assertAlmostEqual(after.low, min(said))
        self.assertAlmostEqual(after.high, max(said))
        self.assertEqual(after.by, ("usda", "montana", "alberta"))

    def test_a_source_for_better_ground_is_a_share_not_a_height(self):
        """The USDA's heights are for the best ground, both of them: a tree it
        gives half its height at twenty years has half of the height it
        reaches here."""
        facts = {"plants": {"Nullus arbor": {"height_20y_m": 12.0,
                                             "height_mature_m": 24.0}}}
        with mock.patch.object(G, "_data", return_value=facts):
            self.assertAlmostEqual(W.after_twenty(_tree()).expected, 10.0)

    def test_no_source_calls_it_grown_past_nine_tenths(self):
        facts = {"plants": {"Nullus arbor": {"height_20y_m": 24.0,
                                             "height_mature_m": 24.0}}}
        with mock.patch.object(G, "_data", return_value=facts):
            self.assertAlmostEqual(W.after_twenty(_tree()).expected, 18.0)

    def test_where_nobody_says_it_goes_by_the_word_for_its_growth(self):
        """P9: an estimate, and it is said to be one."""
        said = {w: W.after_twenty(_tree(growth_rate=w)) for w in
                ("slow", "moderate", "fast")}
        self.assertLess(said["slow"].expected, said["moderate"].expected)
        self.assertLess(said["moderate"].expected, said["fast"].expected)
        self.assertEqual(said["fast"].by, ())
        self.assertIsNone(W.after_twenty(_tree(), only="usda"))
        self.assertIn("estimate", W.after_words(_tree()))

    def test_only_a_tree_has_one(self):
        self.assertIsNone(W.after_twenty({"plant_type": "shrub",
                                          "mature_height_meters": 3.0}))
        self.assertEqual(W.after_words({"plant_type": "herb"}), "")


class YearByYear(unittest.TestCase):

    def test_none_of_them_ever_shrinks_and_all_of_them_finish(self):
        for row in WOODY:
            h, w = _size(row)
            was = (0.0, 0.0)
            for summer in list(range(1, 80)) + [100, 150, 250, 400]:
                now = W.share(row, summer, h, w)
                for a, b in zip(was, now):
                    self.assertLessEqual(a, b + 1e-9,
                                         f"{row['common_name']} at {summer}")
                was = now
            self.assertEqual(was, (1.0, 1.0), row["common_name"])

    def test_nought_is_fully_grown(self):
        self.assertEqual(W.share(_tree(), 0, 20.0, 8.0), (1.0, 1.0))
        self.assertEqual(W.share(_tree(), None, 20.0, 8.0), (1.0, 1.0))

    def test_a_young_tree_is_not_a_small_old_one(self):
        """A broad oak goes in as a narrow whip and widens as it grows: its
        width over its height climbs from the nursery's to its own."""
        oak = _tree(mature_height_meters=18.0, mature_canopy_m=15.0)
        ratios = []
        for summer in (1, 5, 10, 20, 40):
            tall, wide = W.share(oak, summer, 18.0, 15.0)
            ratios.append(wide * 15.0 / (tall * 18.0))
        self.assertAlmostEqual(ratios[0], W.START_WIDE["leafy"])
        self.assertEqual(ratios, sorted(ratios))
        self.assertLess(ratios[-1], 15.0 / 18.0)

    def test_a_shrub_is_grown_at_the_catalogues_years(self):
        shrub = {"plant_type": "shrub", "years_to_maturity": 9,
                 "growth_curve": "steady"}
        tall, _wide = W.share(shrub, 10, 4.0, 3.75)
        self.assertAlmostEqual(tall, W.GROWN, places=3)


class TheCatalogueSaysTheSame(unittest.TestCase):

    def test_its_years_are_the_curves(self):
        """The plant page, the filter *how long it takes* and the 3D read the
        same plant: ``years_to_maturity`` is what ``years_to_full`` makes of
        the sources. After a new source, a new height or a new word for its
        growth, write the number this names into plants_master.json and bump
        the schema version."""
        wrong = {r["common_name"]: (r["years_to_maturity"], W.years_to_full(r))
                 for r in WOODY
                 if int(r["years_to_maturity"]) != W.years_to_full(r)}
        self.assertEqual(wrong, {}, "(the catalogue's, the curve's)")

    def test_every_tree_the_guides_speak_of_is_in_it(self):
        """A renamed tree would lose its sources silently."""
        blob = _json("tree_growth.json")
        names = {r["scientific_name"] for r in TREES}
        self.assertEqual(sorted(set(blob["trees"]) - names), [])
        for name, row in blob["trees"].items():
            for key in row:
                source = key.split("_")[0]
                self.assertIn(source, blob["sources"], f"{name}: {key}")
        for key, source in blob["sources"].items():
            for field in ("name", "place", "by", "url", "gives"):
                self.assertTrue(source.get(field), f"{key}: {field}")

    def test_no_tree_is_left_to_a_word_but_the_one_nobody_measured(self):
        """Bebb's Willow. Another here means a source was lost, or a tree was
        added and nobody looked for its height."""
        alone = [r["common_name"] for r in TREES if not W.after_twenty(r).by]
        self.assertEqual(alone, ["Bebb's Willow"])


class TheWords(unittest.TestCase):

    def _words(self, sci):
        row = next(r for r in TREES if r["scientific_name"] == sci)
        return W.after_words(row)

    def test_who_says_so(self):
        self.assertEqual(
            self._words("Betula papyrifera"),
            "Twenty years after planting it stands about 8 m tall (6 to 11 m), "
            "by the USDA's figures and the planting guides of Montana and "
            "Alberta.")
        self.assertEqual(
            self._words("Ulmus americana"),
            "Twenty years after planting it stands about 10 m tall, by the "
            "USDA's figures.")

    def test_the_page_says_it_after_the_size(self):
        """And never a word for the rate, a range of years, or a figure past
        a hundred years, which nobody knows."""
        from src.plant_page_sections import size_words
        row = next(r for r in TREES if r["scientific_name"] == "Picea glauca")
        text = size_words(dict(row, mature_canopy_m=7.5))
        self.assertTrue(text.startswith(
            "Grows to 25 m tall and 7.5 m wide in a hundred years or more. "
            "Twenty years after planting it stands about "), text)
        self.assertNotIn("PLANTS database rates", text)
        self.assertNotIn("may take", text)

    def test_a_shrubs_page_says_what_it_said(self):
        from src.plant_page_sections import size_words
        row = next(r for r in WOODY
                   if r["scientific_name"] == "Amelanchier alnifolia")
        text = size_words(row)
        self.assertIn("in about 9 years", text)
        self.assertNotIn("Twenty years after", text)

    def test_the_websites_two_cells(self):
        from src.static_site_species import _years
        spruce = next(r for r in TREES if r["scientific_name"] == "Picea glauca")
        birch = next(r for r in TREES
                     if r["scientific_name"] == "Betula papyrifera")
        self.assertEqual(_years(spruce), "100 or more")
        self.assertEqual(_years(birch), "80")
        self.assertEqual(W.after_figure(birch), "about 8 m (6 to 11 m)")
        self.assertEqual(W.after_figure({"plant_type": "shrub"}), "")


class AWildLandscapeHasStoodForALongTime(unittest.TestCase):
    """A walk opens on its twelfth year. With trees at their own pace its
    aspens would be saplings there, so its trees and shrubs come with
    summers behind them; what a person plants in it starts as it is sold."""

    def _project(self, **props):
        return {"type": "FeatureCollection", "features": [],
                "properties": props}

    def test_which_projects_have(self):
        from src.reference_ecosystem import STOOD_SUMMERS, stood
        self.assertEqual(stood(self._project(reference_version=3)),
                         STOOD_SUMMERS)
        self.assertEqual(stood(self._project()), 0)
        self.assertEqual(stood(None), 0)
        self.assertEqual(stood(self._project(
            reference_version=3, graduated_from="aspen_parkland")), 0,
            "a walk made into a design is a yard still to be planted")

    def test_its_own_trees_are_grown_and_a_new_one_is_not(self):
        from src.scene3d import plant_3d_state
        aspen = next(r for r in TREES
                     if r["scientific_name"] == "Populus tremuloides")
        aspen = dict(aspen, mature_height_meters=aspen["mature_height_m"],
                     mature_canopy_m=7.5)
        theirs = plant_3d_state(aspen, 0, 0, 12, stood=50)
        new = plant_3d_state(aspen, 0, 0, 12, planted_year=12, stood=50)
        self.assertGreater(theirs["height_m"], 0.8 * 20)
        self.assertAlmostEqual(new["height_m"], 1.2, places=2)

    def test_what_comes_up_and_thins_is_told_from_year_one(self):
        """The head start is a tree's size alone: aged by it in everything,
        the walk's quick starters would have died out before it opens."""
        from src.scene3d import plant_3d_state
        gumweed = {"plant_type": "wildflower", "years_to_maturity": 2,
                   "permaculture_uses": "early_successional",
                   "perennial_or_annual": "biennial",
                   "mature_height_meters": 0.5}
        for year in (1, 3, 12):
            self.assertEqual(plant_3d_state(gumweed, 0, 0, year),
                             plant_3d_state(gumweed, 0, 0, year, stood=50))


if __name__ == "__main__":
    unittest.main()
