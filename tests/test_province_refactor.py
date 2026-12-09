"""
tests/test_province_refactor.py

Verifies the V2.15 province-neutral data-model refactor (schema v42):

  * the ``plants.ab_ecoregion`` column is renamed to ``plants.ecoregion``
    (fresh install has no stray ``ab_ecoregion`` column),
  * a ``native_provinces`` column is added to ``plants`` and ``fauna`` and
    seeded (derived from ``native_to_alberta`` for the AB seed data),
  * ``search_plants`` accepts both the legacy ``ab_ecoregion`` filter and the
    new ``ecoregion`` filter, plus a ``native_province`` filter,
  * read-side plant dicts still expose ``ab_ecoregion`` as a back-compat alias
    of ``ecoregion`` (so the frozen API / downstream consumers keep working),
  * (a v41 database is older than the migration floor since V3.94, and is
    rebuilt: ``tests/test_migration_floor.py``).

Each test runs against a fresh temp DB so we never touch the real user data.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()

from src.db.plants import (  # noqa: E402
    init_db,
    get_connection,
    get_all_plants,
    search_plants,
    _SCHEMA_VERSION,
)


def _plant_columns(conn) -> set:
    return {r[1] for r in conn.execute("PRAGMA table_info(plants)").fetchall()}


class TestProvinceRefactor(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        init_db()

    def test_schema_version_is_at_least_42(self):
        self.assertGreaterEqual(_SCHEMA_VERSION, 42)

    def test_ecoregion_column_renamed_no_stray(self):
        conn = get_connection()
        try:
            cols = _plant_columns(conn)
        finally:
            conn.close()
        self.assertIn("ecoregion", cols)
        self.assertNotIn("ab_ecoregion", cols,
                         "fresh install must not carry a stray ab_ecoregion column")

    def test_native_provinces_columns_exist(self):
        conn = get_connection()
        try:
            pcols = _plant_columns(conn)
            fcols = {r[1] for r in conn.execute(
                "PRAGMA table_info(fauna)").fetchall()}
        finally:
            conn.close()
        self.assertIn("native_provinces", pcols)
        self.assertIn("native_provinces", fcols)

    def test_native_provinces_seeded_from_native_to_alberta(self):
        """Every AB-native seed plant gets native_provinces containing 'AB'."""
        conn = get_connection()
        try:
            ab_natives = conn.execute(
                "SELECT COUNT(*) FROM plants WHERE native_to_alberta = 1"
            ).fetchone()[0]
            tagged_ab = conn.execute(
                "SELECT COUNT(*) FROM plants "
                "WHERE (',' || COALESCE(native_provinces,'') || ',') LIKE '%,AB,%'"
            ).fetchone()[0]
        finally:
            conn.close()
        self.assertGreater(ab_natives, 0)
        self.assertGreaterEqual(tagged_ab, ab_natives)

    def test_read_side_ab_ecoregion_alias(self):
        """Plant dicts expose ab_ecoregion == ecoregion for back-compat."""
        plants = get_all_plants()
        sample = next((p for p in plants if p.get("ecoregion")), None)
        self.assertIsNotNone(sample, "expected at least one ecoregion-tagged plant")
        self.assertEqual(sample["ab_ecoregion"], sample["ecoregion"])

    def test_search_ecoregion_and_legacy_param_agree(self):
        """`ab_ecoregion` is the frozen agent-API spelling of `ecoregion`.

        The key is taken from the catalogue rather than typed in. It was
        `mixedgrass_prairie`, retired by the V2.67 survey, and a retired key
        matches nothing — so `assertEqual(len(new), len(legacy))` was comparing
        0 to 0 and the alias could have been broken the whole time. The
        `assertTrue` guard is what caught it. Reading the key off the data
        means the check survives the next vocabulary change too."""
        from src.ecoregion import geographic_keys

        key = next((k for k in geographic_keys() if search_plants(ecoregion=k)),
                   None)
        self.assertIsNotNone(key, "no ecoregion selects any plant")
        new = search_plants(ecoregion=key)
        legacy = search_plants(ab_ecoregion=key)
        self.assertTrue(new)
        self.assertEqual(len(new), len(legacy))

    def test_search_native_province_filter(self):
        ab = search_plants(native_province="AB")
        self.assertTrue(ab, "expected AB-native plants")
        # A province with no seeded natives yet (pre Phase C) returns nothing,
        # never raises.
        self.assertEqual(search_plants(native_province="QC"), [])


if __name__ == "__main__":
    unittest.main()
