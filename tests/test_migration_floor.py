"""
tests/test_migration_floor.py — a database older than v46 is rebuilt, not
migrated, and what a person made in it is copied across (V3.94).

Until V3.94 ``init_db`` carried twelve migrations from v2 to v46 and three that
ran on every launch. ``src/db/migration_floor.py`` replaced them: the old file
is set aside, never deleted, a new one is seeded, and the person's communities
and plant mixes come across, their plants matched by name because ids change.
The old databases here are made from a current one: the columns it gained
after v46 make no difference to the copy, which reads only what it needs.
"""

import json
import os
import sqlite3
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
temp_db()

import src.db.plants as plants  # noqa: E402
from src.db import migration_floor  # noqa: E402
from src.db.polycultures import EXAMPLE_POLYCULTURES  # noqa: E402

#: A shipped community with variations, for a variation a person added to it.
_EXAMPLE = next(e["name"] for e in EXAMPLE_POLYCULTURES if e.get("variations"))
#: Old plant ids are moved this far, so a copy that kept them would point at
#: nothing in the new catalogue.
_SHIFT = 100000


def _connect(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def _fresh() -> str:
    """A new folder with a current database in it; the database's path."""
    temp_db(prefix="migration_floor_")
    plants.init_db()
    return plants._DB_PATH


def _stamp(path, version):
    conn = _connect(path)
    conn.execute("UPDATE _schema_version SET version = ?", (version,))
    conn.commit()
    conn.close()


def _rebuild() -> "list[str]":
    """``init_db`` on a too-old database; what it logged."""
    with unittest.TestCase().assertLogs(migration_floor._log, "WARNING") as said:
        plants.init_db()
    return said.output


def _make_v45(path) -> "list[str]":
    """Make the database at ``path`` a v45 one with a person's rows in it: no
    ``origin`` column, plant ids that are not the new catalogue's, a member
    with only a role, a member whose plant no longer ships, a variation of a
    shipped community and a plant mix. Returns the three species used."""
    conn = _connect(path)
    conn.execute("ALTER TABLE polycultures DROP COLUMN origin")
    species = conn.execute(
        "SELECT id, scientific_name FROM plants ORDER BY id LIMIT 3").fetchall()
    conn.execute("UPDATE plants SET id = id + ?", (_SHIFT,))
    conn.execute("UPDATE polyculture_members SET plant_id = plant_id + ?",
                 (_SHIFT,))
    a, b, c = (r["id"] + _SHIFT for r in species)
    gone = conn.execute(
        "INSERT INTO plants (common_name, scientific_name, plant_type) "
        "VALUES ('Gone Plant', 'Extinctus fictus', 'shrub')").lastrowid
    guild = conn.execute(
        "INSERT INTO polycultures (name, description, center_plant_id) "
        "VALUES ('Legacy User Guild', 'made in v45', ?)", (a,)).lastrowid
    conn.executemany(
        "INSERT INTO polyculture_members (polyculture_id, plant_id, role, "
        "layer, functions, offset_x, offset_y) VALUES (?, ?, ?, ?, ?, ?, ?)",
        [(guild, a, "overstory", "overstory", '["pollinator"]', 0, 0),
         (guild, b, "canopy", None, None, 1.5, 0),
         (guild, gone, "groundcover", None, None, 0, 1)])
    parent = conn.execute("SELECT id FROM polycultures WHERE name = ?",
                          (_EXAMPLE,)).fetchone()["id"]
    conn.execute("INSERT INTO polycultures (name, parent_id) "
                 "VALUES ('My Variation', ?)", (parent,))
    mix = conn.execute("INSERT INTO polyculture_recipes (name) "
                       "VALUES ('Old prairie mix')").lastrowid
    conn.execute("INSERT INTO polyculture_recipe_members "
                 "(recipe_id, plant_id, weight) VALUES (?, ?, 3)", (mix, c))
    conn.commit()
    conn.close()
    _stamp(path, 45)
    return [r["scientific_name"] for r in species]


class AnOldDatabaseIsRebuilt(unittest.TestCase):
    """One v45 database, rebuilt once (a rebuild is a full seed); each test
    reads the result."""

    @classmethod
    def setUpClass(cls):
        cls.path = _fresh()
        cls.kept = cls.path + migration_floor.SUFFIX
        cls.species = _make_v45(cls.path)
        cls.said = _rebuild()

    def test_it_says_what_it_did(self):
        self.assertIn("older than schema v46", self.said[0])
        self.assertIn(self.kept, self.said[0])

    def test_the_old_file_is_kept_and_a_current_one_built(self):
        self.assertTrue(os.path.exists(self.kept))
        old = _connect(self.kept)
        self.assertEqual(old.execute(
            "SELECT version FROM _schema_version").fetchone()[0], 45)
        self.assertIsNotNone(old.execute(
            "SELECT 1 FROM polycultures WHERE name = 'Legacy User Guild'"
        ).fetchone())
        old.close()
        new = _connect(self.path)
        self.assertEqual(new.execute(
            "SELECT version FROM _schema_version").fetchone()[0],
            plants._SCHEMA_VERSION)
        columns = {r[1] for r in new.execute("PRAGMA table_info(plants)")}
        self.assertIn("ecoregion", columns)
        self.assertNotIn("ab_ecoregion", columns)
        new.close()

    def test_the_persons_community_comes_across_by_plant_name(self):
        conn = _connect(self.path)
        guild = conn.execute(
            "SELECT p.origin, p.description, c.scientific_name AS centre "
            "FROM polycultures p JOIN plants c ON c.id = p.center_plant_id "
            "WHERE p.name = 'Legacy User Guild'").fetchone()
        self.assertEqual((guild["origin"], guild["description"],
                          guild["centre"]),
                         ("user", "made in v45", self.species[0]))
        members = conn.execute(
            "SELECT pl.scientific_name, m.layer, m.functions, m.offset_x "
            "FROM polyculture_members m JOIN plants pl ON pl.id = m.plant_id "
            "JOIN polycultures p ON p.id = m.polyculture_id "
            "WHERE p.name = 'Legacy User Guild' ORDER BY m.offset_x").fetchall()
        conn.close()
        self.assertEqual(
            [(m[0], m[1], json.loads(m[2]), m[3]) for m in members],
            [(self.species[0], "overstory", ["pollinator"], 0),
             # Only a role: its layer is derived, as the builder would.
             (self.species[1], "overstory", [], 1.5)])
        # The member whose plant no longer ships is dropped, not stranded.

    def test_shipped_communities_are_seeded_once_not_copied(self):
        conn = _connect(self.path)
        dupes = conn.execute("SELECT name, COUNT(*) c FROM polycultures "
                             "WHERE parent_id IS NULL GROUP BY name "
                             "HAVING c > 1").fetchall()
        self.assertEqual([tuple(d) for d in dupes], [])
        variation = conn.execute(
            "SELECT v.origin, p.name, p.origin FROM polycultures v "
            "JOIN polycultures p ON p.id = v.parent_id "
            "WHERE v.name = 'My Variation'").fetchone()
        conn.close()
        self.assertEqual(tuple(variation), ("user", _EXAMPLE, "seed"))

    def test_a_plant_mix_comes_across(self):
        conn = _connect(self.path)
        rows = conn.execute(
            "SELECT r.name, pl.scientific_name, m.weight "
            "FROM polyculture_recipes r "
            "JOIN polyculture_recipe_members m ON m.recipe_id = r.id "
            "JOIN plants pl ON pl.id = m.plant_id").fetchall()
        conn.close()
        self.assertEqual([tuple(r) for r in rows],
                         [("Old prairie mix", self.species[2], 3)])

class WhatIsTooOld(unittest.TestCase):

    def setUp(self):
        self.path = _fresh()
        self.kept = self.path + migration_floor.SUFFIX

    def test_a_second_old_file_does_not_replace_the_first(self):
        with open(self.kept, "wb") as fh:
            fh.write(b"an earlier one")
        _stamp(self.path, 30)
        _rebuild()
        self.assertTrue(os.path.exists(self.kept + ".2"))
        with open(self.kept, "rb") as fh:
            self.assertEqual(fh.read(), b"an earlier one")

    def test_v46_is_migrated_in_place(self):
        """The floor is v46 itself: what V2.22 left is still migrated."""
        conn = _connect(self.path)
        conn.execute("INSERT INTO polycultures (name, origin) "
                     "VALUES ('Kept In Place', 'user')")
        conn.commit()
        conn.close()
        _stamp(self.path, 46)
        self.assertFalse(migration_floor.too_old(self.path))
        plants.init_db()
        self.assertFalse(os.path.exists(self.kept))
        conn = _connect(self.path)
        self.assertIsNotNone(conn.execute(
            "SELECT 1 FROM polycultures WHERE name = 'Kept In Place'"
        ).fetchone())
        conn.close()

    def test_a_current_database_is_not(self):
        self.assertFalse(migration_floor.too_old(self.path))

    def test_unstamped_with_plants_is(self):
        """Before v2 nothing was stamped; a first seed that crashed looks the
        same, and is better rebuilt too."""
        conn = _connect(self.path)
        conn.execute("DROP TABLE _schema_version")
        conn.commit()
        conn.close()
        self.assertTrue(migration_floor.too_old(self.path))

    def test_a_fresh_install_is_not(self):
        folder = os.path.dirname(self.path)
        self.assertFalse(migration_floor.too_old(os.path.join(folder, "none.db")))
        empty = os.path.join(folder, "empty.db")
        open(empty, "wb").close()
        self.assertFalse(migration_floor.too_old(empty))

    def test_a_file_that_is_not_a_database_is_left_to_init_db(self):
        junk = os.path.join(os.path.dirname(self.path), "junk.db")
        with open(junk, "wb") as fh:
            fh.write(b"not sqlite at all, " * 20)
        self.assertFalse(migration_floor.too_old(junk))
        self.assertIsNone(migration_floor.set_aside_if_too_old(junk))
        self.assertTrue(os.path.exists(junk))

    def test_a_copy_that_fails_keeps_the_file_and_says_so(self):
        junk = os.path.join(os.path.dirname(self.path), "junk.db")
        with open(junk, "wb") as fh:
            fh.write(b"not sqlite at all, " * 20)
        with self.assertLogs(migration_floor._log, "ERROR"):
            self.assertIsNone(migration_floor.carry_across(junk))
        self.assertTrue(os.path.exists(junk))


if __name__ == "__main__":
    unittest.main()
