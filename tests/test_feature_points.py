"""
tests/test_feature_points.py — the habitat score's two V3.79 changes, both the
owner's answers to the V3.77 decisions (docs/plans/V3.79-the-numbers-move-once.md):

* **F256**, each habitat feature scores by what it does (the V3.38 table, with
  a bee log 3 and a bee hotel 2 on the owner's word), up to the same 10 points,
  and two features join the Yard tab: leaf litter and bare ground for bees.
  A bee hotel's yearly fresh tubes are in the care calendar and its month.
* **F184**, a grass, sedge or rush adds no month to bloom continuity, as the
  forage calendars already read them.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP_DIR = tempfile.mkdtemp(prefix="permadesign_feature_points_")
import src.db.plants as _plants_mod  # noqa: E402
_plants_mod._DATA_DIR = _TMP_DIR
_plants_mod._DB_PATH = os.path.join(_TMP_DIR, "permadesign_test.db")

from src import habitat_score as H  # noqa: E402
from src import yard_kinds as Y  # noqa: E402


class TheTable(unittest.TestCase):

    def test_the_owners_numbers(self):
        self.assertEqual(H.STRUCTURE_POINTS, {
            "pond": 4, "snag": 3, "brush_pile": 3, "leaf_litter": 3,
            "bare_ground": 3, "native_bee_log": 3, "rock_xeriscape": 2,
            "rain_garden": 2, "bee_hotel": 2, "swale": 1,
            "native_lawn_patch": 1})

    def test_every_habitat_kind_has_points_and_nothing_else_does(self):
        self.assertEqual(set(H.STRUCTURE_POINTS), set(H.HABITAT_STRUCTURE_IDS))
        self.assertTrue(all(v > 0 for v in H.STRUCTURE_POINTS.values()))
        for k in Y.KINDS:
            if not k.habitat:
                self.assertEqual(k.points, 0, k.key)

    def test_a_rain_barrel_is_not_habitat(self):
        self.assertNotIn("rain_barrel", H.HABITAT_STRUCTURE_IDS)
        self.assertEqual(H.structure_points(["rain_barrel"]), 0)

    def test_a_kind_counts_once_and_the_part_stays_ten(self):
        self.assertEqual(H.structure_points(["bee_hotel", "bee_hotel"]), 2)
        self.assertEqual(H.structure_points(["pond", "snag",
                                             "native_bee_log"]), 10)
        self.assertEqual(H.structure_points(list(H.STRUCTURE_POINTS)),
                         H.STRUCTURE_MAX)

    def test_the_bee_log_is_worth_more_than_the_hotel(self):
        self.assertGreater(H.STRUCTURE_POINTS["native_bee_log"],
                           H.STRUCTURE_POINTS["bee_hotel"])


class TheTwoNewFeatures(unittest.TestCase):

    def _drawn(self, key):
        ring = [[-113.5, 53.5], [-113.49995, 53.5], [-113.49995, 53.50003],
                [-113.5, 53.50003], [-113.5, 53.5]]
        return {"type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": [ring]},
                "properties": Y.drawn_props(key)}

    def test_they_are_in_the_yard_tabs_wildlife_group(self):
        wildlife = dict(Y.PALETTE)["For wildlife"]
        self.assertIn("leaf_litter", wildlife)
        self.assertIn("bare_ground", wildlife)
        for key in ("leaf_litter", "bare_ground"):
            k = Y.BY_KEY[key]
            self.assertEqual(k.verb, Y.AREA)
            self.assertTrue(k.about and Y.icon_of(key))

    def test_a_drawn_one_scores_as_its_own_kind(self):
        for key, sid in (("leaf_litter", "leaf_litter"),
                         ("bare_ground", "bare_ground")):
            f = self._drawn(key)
            defs = Y.structure_defs([f])
            self.assertEqual([d["id"] for d in defs], [sid])
            self.assertEqual(H.structure_points([d["id"] for d in defs]), 3)

    def test_leaf_litter_lies_over_its_ground_and_bare_ground_is_kept_bare(self):
        """Leaf litter is drawn over a bed or under a tree, so it neither
        plants nor keeps out; nothing is planted in bare ground."""
        litter, bare = self._drawn("leaf_litter"), self._drawn("bare_ground")
        self.assertFalse(Y.is_fill(litter))
        self.assertFalse(Y.is_keep_out(litter))
        self.assertTrue(Y.is_keep_out(bare))
        self.assertFalse(Y.is_fill(bare))

    def test_each_has_a_3d_look_the_viewer_draws(self):
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(here, "html", "scene3d", "02c-site.js"),
                  encoding="utf-8") as fh:
            js = fh.read()
        for key in ("leaf_litter", "bare_ground"):
            look = Y.look_of(self._drawn(key))
            self.assertIn(f"\n  {look}:", js, key)

    def test_the_nudge_names_the_features_worth_most(self):
        sc = type("S", (), {"habitat_struct_types": [], "score_structs": 0.0,
                            "gap_months": [], "score_bloom": 20.0})()
        text = " ".join(n["text"] for n in H.habitat_nudges(sc, limit=9))
        self.assertIn("A pond, leaf litter or bare ground for bees adds up "
                      "to +10 pts", text)
        sc.habitat_struct_types = ["pond", "leaf_litter", "bare_ground"]
        sc.score_structs = 10.0
        text = " ".join(n["text"] for n in H.habitat_nudges(sc, limit=9))
        self.assertNotIn("Placement → Yard", text)


class TheYearlyJobs(unittest.TestCase):

    def test_a_bee_hotel_gets_fresh_tubes_in_april(self):
        from src.maintenance_calendar import structure_care
        jobs = structure_care([{"id": "bee_hotel"}, {"id": "bee_hotel"},
                               {"id": "pond"}])
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["month"], 4)
        self.assertIn("fresh tubes", jobs[0]["task"])
        # Last year's tubes hold this year's bees: never thrown out at once.
        self.assertIn("until the bees in them have come out", jobs[0]["task"])

    def test_the_printed_plan_says_them(self):
        from src.maintenance_calendar import (build_maintenance_calendar,
                                              render_maintenance_text)
        cal = build_maintenance_calendar(
            [], [{"id": "bee_hotel"}, {"id": "leaf_litter"}],
            get_plant=lambda _pid: None, get_structure=lambda _sid: None)
        text = render_maintenance_text(cal)
        self.assertIn("EVERY YEAR", text)
        self.assertIn("April", text)
        self.assertIn("October", text)

    def test_through_the_year_puts_it_in_its_month(self):
        from src.db.plants import get_connection, init_db
        from src.through_the_year import year
        init_db()
        conn = get_connection()
        pid = conn.execute("SELECT id FROM plants WHERE common_name = "
                           "'Wild Bergamot'").fetchone()[0]
        conn.close()
        data = year([{"plant_id": pid}], structures=[{"id": "bee_hotel"}])
        april = data["months"][3]
        self.assertTrue(april["jobs"][0].startswith("Put fresh tubes"))
        others = [j for m in data["months"] if m["month"] != 4
                  for j in m["jobs"]]
        self.assertFalse(any("tubes" in j for j in others))


class GrassesAreNotBloom(unittest.TestCase):
    """F184: a grass, sedge or rush records a bloom period and feeds no
    pollinator with it."""

    @classmethod
    def setUpClass(cls):
        from src.db.plants import get_connection, init_db
        init_db()
        conn = get_connection()
        cls.grass = conn.execute(
            "SELECT id, bloom_period FROM plants WHERE plant_type = 'grass' "
            "AND bloom_period IS NOT NULL AND bloom_period != '' "
            "ORDER BY id LIMIT 1").fetchone()
        cls.flower = conn.execute(
            "SELECT id FROM plants WHERE common_name = 'Wild Bergamot'"
        ).fetchone()[0]
        conn.close()

    def test_a_grass_alone_adds_no_bloom(self):
        self.assertTrue(H.parse_month_range(self.grass["bloom_period"]))
        r = H.compute_habitat_score([{"plant_id": self.grass["id"]}], [])
        self.assertEqual(r.bloom_months, [])
        self.assertEqual(r.score_bloom, 0)

    def test_a_flower_beside_it_counts_as_before(self):
        alone = H.compute_habitat_score([{"plant_id": self.flower}], [])
        both = H.compute_habitat_score([{"plant_id": self.flower},
                                        {"plant_id": self.grass["id"]}], [])
        self.assertEqual(alone.bloom_months, both.bloom_months)
        self.assertTrue(alone.bloom_months)

    def test_the_same_rule_as_the_forage_calendar(self):
        from src.forage_calendar import WIND_POLLINATED_TYPES as F
        self.assertEqual(H.WIND_POLLINATED_TYPES, F)


if __name__ == "__main__":
    unittest.main()
