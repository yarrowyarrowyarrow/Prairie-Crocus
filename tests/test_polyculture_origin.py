"""
tests/test_polyculture_origin.py — user communities survive the reseed
(schema v46).

Before v46 the schema-bump reseed ran ``DELETE FROM polycultures``, which
destroyed every community a user had authored in the builder — on every
release. These tests pin the fix:

  * the seeder stamps its rows ``origin='seed'``; the builder default is
    ``'user'``,
  * a version-bump reseed wipes + re-seeds ONLY the examples; user rows
    (and their members) survive, without duplicating the examples,
  * user members are re-pointed at the reseeded plant rows by name
    (plant ids shift on every reseed — AUTOINCREMENT is never reset),
  * (a v45 database is older than the migration floor since V3.94: it is
    rebuilt, its communities copied across, in
    ``tests/test_migration_floor.py``).
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()

from src.db.plants import (                      # noqa: E402
    _SCHEMA_VERSION, get_connection, init_db,
)
from src.db import polycultures                  # noqa: E402


def _force_reseed():
    """Rewind the stored schema version so the next init_db reseeds."""
    conn = get_connection()
    try:
        conn.execute("UPDATE _schema_version SET version = ?",
                     (_SCHEMA_VERSION - 1,))
        conn.commit()
    finally:
        conn.close()
    init_db()


def _seed_count(conn):
    return conn.execute("SELECT COUNT(*) FROM polycultures "
                        "WHERE origin='seed'").fetchone()[0]


class TestUserPolyculturesSurviveReseed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()

    def _any_two_plants(self):
        conn = get_connection()
        try:
            rows = conn.execute(
                "SELECT id, common_name, scientific_name FROM plants "
                "ORDER BY id LIMIT 2").fetchall()
        finally:
            conn.close()
        return [dict(r) for r in rows]

    def test_examples_are_stamped_seed_and_builder_default_is_user(self):
        conn = get_connection()
        try:
            self.assertGreater(_seed_count(conn), 0,
                               "examples should be seeded as origin='seed'")
        finally:
            conn.close()
        pid = polycultures.create_polyculture("Origin Default Probe", "", None)
        try:
            conn = get_connection()
            try:
                origin = conn.execute(
                    "SELECT origin FROM polycultures WHERE id=?",
                    (pid,)).fetchone()[0]
            finally:
                conn.close()
            self.assertEqual(origin, "user")
        finally:
            polycultures.delete_polyculture(pid)

    def test_user_community_survives_reseed_with_members_remapped(self):
        plants = self._any_two_plants()
        pid = polycultures.create_polyculture(
            "Aurianna's Test Guild", "user-authored", plants[0]["id"])
        polycultures.add_polyculture_member(
            pid, plants[0]["id"], "overstory", 0.0, 0.0)
        polycultures.add_polyculture_member(
            pid, plants[1]["id"], "groundcover", 1.0, 1.0)

        conn = get_connection()
        try:
            examples_before = _seed_count(conn)
        finally:
            conn.close()

        _force_reseed()

        conn = get_connection()
        try:
            row = conn.execute(
                "SELECT id, origin, center_plant_id FROM polycultures "
                "WHERE name=?", ("Aurianna's Test Guild",)).fetchone()
            self.assertIsNotNone(row, "user community wiped by reseed!")
            self.assertEqual(row["origin"], "user")

            members = conn.execute(
                "SELECT pm.plant_id, p.common_name FROM polyculture_members pm "
                "JOIN plants p ON p.id = pm.plant_id "
                "WHERE pm.polyculture_id=?", (row["id"],)).fetchall()
            self.assertEqual(len(members), 2,
                             "user members lost or orphaned across reseed")
            names = {m["common_name"] for m in members}
            self.assertEqual(
                names, {plants[0]["common_name"], plants[1]["common_name"]},
                "members must be re-pointed at the same species by name")
            # The center plant must also resolve inside the fresh catalogue.
            center = conn.execute(
                "SELECT common_name FROM plants WHERE id=?",
                (row["center_plant_id"],)).fetchone()
            self.assertIsNotNone(center)
            self.assertEqual(center["common_name"], plants[0]["common_name"])

            self.assertEqual(_seed_count(conn), examples_before,
                             "examples must be re-seeded once, not duplicated")
        finally:
            conn.close()
            polycultures.delete_polyculture(row["id"])


if __name__ == "__main__":
    unittest.main()
