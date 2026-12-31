"""
tests/test_growth_sources.py — where the growth rates come from, and the band
(V4.20, F326).
"""

import json
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from src import growth_sources as G  # noqa: E402

FAKE = {"fetched": "2026-12-15", "plants": {
    "Quercus macrocarpa": {"rate": "slow", "lifespan": "long"},
    "Prunus virginiana": {"rate": "fast"},
    "Alnus viridis": {"rate": "slow"},
    "Gaillardia aristata": {"rate": "moderate"},
}}


def _plant(sci, rate, years):
    return {"scientific_name": sci, "growth_rate": rate,
            "years_to_maturity": years}


class TheBand(unittest.TestCase):

    def setUp(self):
        p = mock.patch.object(G, "_data", return_value=FAKE)
        p.start()
        self.addCleanup(p.stop)

    def test_agreeing_sources_leave_no_band(self):
        b = G.band(_plant("Quercus macrocarpa", "slow", 30))
        self.assertEqual((b.low, b.expected, b.high), (30, 30, 30))
        self.assertTrue(b.agrees)
        self.assertEqual(G.years_text(_plant("Quercus macrocarpa", "slow", 30)),
                         "30")
        self.assertIn("slow too", G.source_words(
            _plant("Quercus macrocarpa", "slow", 30)))

    def test_a_faster_source_reaches_down_a_step_at_a_time(self):
        b = G.band(_plant("Prunus virginiana", "moderate", 6))
        self.assertEqual((b.low, b.expected, b.high), (4, 6, 6))
        b = G.band(_plant("Prunus virginiana", "slow", 9))
        self.assertEqual((b.low, b.high), (4, 9), "two steps: 9 / 1.5²")

    def test_a_slower_source_reaches_up(self):
        b = G.band(_plant("Alnus viridis", "fast", 5))
        self.assertEqual((b.low, b.high), (5, 11))
        words = G.source_words(_plant("Alnus viridis", "fast", 5))
        self.assertIn("rates its growth slow, where this catalogue says fast",
                      words)
        self.assertIn("5 to 11 years", words)

    def test_never_fewer_than_one_year(self):
        b = G.band(_plant("Prunus virginiana", "slow", 1))
        self.assertEqual(b.low, 1)

    def test_unknown_is_not_slow(self):
        """P9: a plant no outside source rates has no band and is never
        given one; its years are said to be an estimate."""
        plant = _plant("Penstemon albidus", "slow", 3)
        self.assertIsNone(G.band(plant))
        self.assertEqual(G.years_text(plant), "3")
        self.assertIn("estimate", G.source_words(plant))

    def test_no_years_says_nothing(self):
        self.assertEqual(G.source_words(_plant("Penstemon albidus", "", None)),
                         "")
        self.assertEqual(G.years_text(_plant("Penstemon albidus", "", None)),
                         "")


    def test_a_tree_has_no_band(self):
        """V4.99: the sources give its height at twenty years, which says more
        than a word for its rate (tests/test_woody_growth.py)."""
        oak = dict(_plant("Quercus macrocarpa", "moderate", 120),
                   plant_type="tree", mature_height_meters=18.0)
        self.assertIsNone(G.band(oak))
        self.assertEqual(G.years_text(oak), "100 or more")
        self.assertEqual(G.years_text(dict(oak, years_to_maturity=80)), "80")
        self.assertTrue(G.source_words(oak).startswith(
            "Twenty years after planting"))


class OnThePage(unittest.TestCase):

    def setUp(self):
        p = mock.patch.object(G, "_data", return_value=FAKE)
        p.start()
        self.addCleanup(p.stop)

    def test_the_page_names_the_source_after_the_years(self):
        from src.plant_page_sections import size_words
        text = size_words({"scientific_name": "Prunus virginiana",
                           "growth_rate": "moderate", "years_to_maturity": 6,
                           "mature_height_m": 4})
        self.assertIn("in about 6 years.", text)
        self.assertIn("USDA's PLANTS database rates its growth fast", text)

    def test_the_website_shows_the_range(self):
        from src.static_site_species import _years
        self.assertEqual(_years(_plant("Prunus virginiana", "moderate", 6)),
                         "4 to 6")

    def test_the_entries_carry_the_rate_the_band_reads(self):
        for path in ("src/plant_directory.py", "src/scene_dossier.py"):
            with open(os.path.join(ROOT, path), encoding="utf-8") as f:
                self.assertIn('"growth_rate": plant.get("growth_rate")',
                              f.read(), path)


class TheFile(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "data", "growth_sources.json"),
                  encoding="utf-8") as f:
            cls.blob = json.load(f)
        with open(os.path.join(ROOT, "data", "plants_master.json"),
                  encoding="utf-8") as f:
            cls.names = {r["scientific_name"] for r in json.load(f)}

    def test_every_plant_in_it_is_in_the_catalogue(self):
        """A renamed plant would lose its source silently: the gate says so."""
        missing = sorted(set(self.blob["plants"]) - self.names)
        self.assertEqual(missing, [], "rename it in data/growth_sources.json "
                         "too, or re-run scripts/apply_growth_sources.py")

    def test_it_holds_only_words_the_band_knows(self):
        for name, facts in self.blob["plants"].items():
            if "rate" in facts:
                self.assertIn(facts["rate"], ("slow", "moderate", "fast"),
                              name)

    def test_the_shipped_reader_finds_it(self):
        G._data.cache_clear()
        self.addCleanup(G._data.cache_clear)
        self.assertEqual(G.usda("Quercus macrocarpa").get("rate"), "slow")
        self.assertTrue(G.fetched())


class TheApplyScript(unittest.TestCase):

    def test_a_cultivar_only_record_gives_nothing(self):
        import apply_growth_sources as A
        rec = {"status": "ok", "wild": False, "symbol": "ELTR7",
               "characteristics": [["Growth Rate", "Rapid"]]}
        self.assertEqual(A.facts(rec), {})

    def test_the_species_record_gives_its_words_and_metres(self):
        import apply_growth_sources as A
        rec = {"status": "ok", "wild": True, "symbol": "QUMA2",
               "characteristics": [["Growth Rate", "Slow"],
                                   ["Lifespan", "Long"],
                                   ["Height at 20 Years, Maximum (feet)", "25"],
                                   ["Height, Mature (feet)", "100.0"]]}
        self.assertEqual(A.facts(rec), {
            "symbol": "QUMA2", "rate": "slow", "lifespan": "long",
            "height_20y_m": 7.6, "height_mature_m": 30.5})

    def test_rapid_is_fast(self):
        import apply_growth_sources as A
        self.assertEqual(A.facts({"status": "ok", "wild": True, "symbol": "x",
                                  "characteristics": [["Growth Rate", "Rapid"]]
                                  })["rate"], "fast")


if __name__ == "__main__":
    unittest.main()
