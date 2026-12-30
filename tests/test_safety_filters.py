"""
tests/test_safety_filters.py

Tests the schema-v18 safety / spread filters added to ``search_plants`` in
V1.44 chunk 2: ``pet_safe_only``, ``kid_safe_only`` and ``well_behaved_only``.

These are DENYLIST filters — they exclude only plants we have classified as
toxic / thorny / aggressive; unassessed plants still pass. The tests assert
both halves of that contract (known-bad excluded, benign-unassessed kept).

Headless; redirects the DB to a tempdir so the real user DB is untouched.
"""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402

_TMP_DIR = temp_db()

from src.db.plants import init_db, search_plants  # noqa: E402


def _names(rows):
    return {r["common_name"] for r in rows}


class TestSafetyFilters(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        init_db()
        cls.all_names = _names(search_plants())

    # ── Seed sanity: the new columns actually populated from JSON ────────────
    def test_seed_populated_toxicity(self):
        baneberry = search_plants(query="Red Baneberry")
        self.assertTrue(baneberry, "Red Baneberry should be in the catalogue")
        self.assertEqual(baneberry[0]["toxicity_pets"], "high")
        self.assertEqual(baneberry[0]["toxicity_humans"], "high")

    def test_seed_populated_death_camas_is_high(self):
        # Safety-critical: death camas must be flagged toxic.
        for row in search_plants(query="Camas"):
            if "camas" in row["common_name"].lower():
                self.assertEqual(row["toxicity_humans"], "high",
                                 f"{row['common_name']} should be high-toxic")

    def test_the_curated_list_and_the_catalogue_agree(self):
        """``scripts/apply_safety_tags.py`` run again changes nothing, and
        every species it names is a plant here under that name. The Canada
        Anemone was filed as *Anemonastrum* and its rating stayed behind with
        the old name, so the boxes that leave out poisonous plants planted 39
        of it (F450, V5.13)."""
        from scripts import apply_safety_tags as tags
        with open(tags._FILES[0], encoding="utf-8") as fh:
            rows = json.load(fh)
        would = {r["common_name"]: changed for r in rows
                 for changed in [{k: v for k, v in tags._classify(r).items()
                                  if (r.get(k) or "") != (v or "")}]
                 if changed}
        self.assertEqual(would, {})
        here = {tags._species_key(r["scientific_name"]) for r in rows}
        named = (set(tags._TOXIC_BY_SPECIES) | set(tags._SPREAD_BY_SPECIES)
                 | set(tags._SPREAD_WAITING) | tags._THORNY_SPECIES)
        # Listed against the day one is added: the tansy is a noxious weed
        # here, and the gooseberry no plant of the catalogue.
        self.assertEqual(named - here, {"Tanacetum vulgare",
                                        "Ribes hirtellum"})

    def test_the_spreaders_that_wait_are_said_nowhere_yet(self):
        """F542 (V5.24): looked up, with their sources, and waiting for the
        owner. Each is a habit the catalogue knows, of a plant with nothing
        recorded, so that a yes is a matter of moving the rows."""
        from scripts import apply_safety_tags as tags
        from src.data_quality import SPREAD_HABITS
        self.assertLessEqual(set(tags._SPREAD_WAITING.values()), SPREAD_HABITS - {""})
        with open(tags._FILES[0], encoding="utf-8") as fh:
            said = {tags._species_key(r["scientific_name"]): r.get("spread_habit")
                    for r in json.load(fh)}
        self.assertEqual({n for n in tags._SPREAD_WAITING if said.get(n)}, set())
        self.assertEqual(set(tags._SPREAD_WAITING) & set(tags._SPREAD_BY_SPECIES),
                         set())

    def test_an_anemone_is_an_anemone_whatever_its_genus(self):
        for name in ("Canada Anemone", "Cut-leaved Anemone", "Prairie Crocus"):
            row = search_plants(query=name)[0]
            self.assertEqual((row["toxicity_pets"], row["toxicity_humans"]),
                             ("low", "low"), name)
            self.assertIn("protoanemonin", row["safety_source"])

    # ── pet_safe_only ───────────────────────────────────────────────────────
    def test_pet_safe_excludes_known_toxic(self):
        safe = _names(search_plants(pet_safe_only=True))
        for toxic in ("Red Baneberry", "Showy Milkweed", "Chokecherry",
                      "Yarrow", "Nodding Onion"):
            if toxic in self.all_names:
                self.assertNotIn(toxic, safe, f"{toxic} must be excluded")

    def test_pet_safe_is_denylist_not_allowlist(self):
        # Most of the catalogue is unassessed and therefore still returned.
        safe = search_plants(pet_safe_only=True)
        self.assertGreater(len(safe), 0.7 * len(self.all_names))
        # A benign, unassessed plant is kept.
        self.assertIn("Saskatoon Berry", _names(safe))

    # ── kid_safe_only (toxic-to-humans OR thorny) ───────────────────────────
    def test_kid_safe_excludes_toxic_and_thorny(self):
        kid = _names(search_plants(kid_safe_only=True))
        for excluded in ("Red Baneberry",        # toxic to humans
                         "Prickly Wild Rose",     # thorns
                         "Black Hawthorn"):       # thorns
            if excluded in self.all_names:
                self.assertNotIn(excluded, kid, f"{excluded} must be excluded")

    def test_kid_safe_keeps_pet_toxic_but_human_edible(self):
        # Wild chives are toxic to pets (onion) but edible for people and
        # thornless — so they pass the KID filter though not the PET filter.
        if "Wild Chives" in self.all_names:
            self.assertIn("Wild Chives", _names(search_plants(kid_safe_only=True)))
            self.assertNotIn("Wild Chives", _names(search_plants(pet_safe_only=True)))

    # ── well_behaved_only ───────────────────────────────────────────────────
    def test_well_behaved_excludes_aggressive(self):
        wb = _names(search_plants(well_behaved_only=True))
        for excluded in ("Wild Mint", "Canada Goldenrod", "Common Horsetail"):
            if excluded in self.all_names:
                self.assertNotIn(excluded, wb, f"{excluded} must be excluded")

    def test_well_behaved_keeps_slow_spreaders(self):
        # slow_spreader / clumping / unassessed are well-behaved enough to pass.
        wb = _names(search_plants(well_behaved_only=True))
        if "Red Osier Dogwood" in self.all_names:   # tagged slow_spreader
            self.assertIn("Red Osier Dogwood", wb)

    # ── Composition with each other and existing filters ────────────────────
    def test_filters_compose_without_error(self):
        rows = search_plants(native_only=True, pet_safe_only=True,
                             kid_safe_only=True, well_behaved_only=True)
        self.assertIsInstance(rows, list)
        names = _names(rows)
        self.assertNotIn("Red Baneberry", names)
        self.assertNotIn("Prickly Wild Rose", names)


if __name__ == "__main__":
    unittest.main()
