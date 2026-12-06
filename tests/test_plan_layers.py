"""
Plan My Yard picks its kinds by layer and bed size (V3.80;
docs/plans/V3.80-more-kinds-fewer-plants.md): the rule on plain rows, and a
plan held to it. The owner: the example "more varied", every plan picked this
way, and grasses "a minority".
"""

import os
import sys
import tempfile
import unittest
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src import plan_layers as PL  # noqa: E402

try:
    import shapely  # noqa: F401
    _HAVE_SHAPELY = True
except ImportError:
    _HAVE_SHAPELY = False


def _row(i, ptype, genus="g", bloom="", canopy=0.6):
    return {"id": i, "plant_type": ptype, "scientific_name": f"{genus} sp{i}",
            "bloom_period": bloom, "mature_canopy_m": canopy,
            "common_name": f"plant {i}"}


class TheRule(unittest.TestCase):

    def test_kinds_grow_with_the_ground_between_the_bounds(self):
        self.assertEqual(PL.kinds_for(18), PL.MIN_KINDS)        # a 6 x 3 m bed
        self.assertEqual(PL.kinds_for(50), 20)
        self.assertEqual(PL.kinds_for(10_000), PL.MAX_KINDS)
        self.assertEqual(PL.kinds_for(0), PL.MIN_KINDS)

    def test_no_more_kinds_than_the_plants_make_drifts_of(self):
        self.assertEqual(PL.kinds_for(80, plants=30), 10)
        self.assertEqual(PL.kinds_for(80, plants=6), PL.MIN_KINDS)

    def test_every_layer_the_pool_offers_gets_a_kind_and_flowers_the_rest(self):
        want = PL.allot(20, {"woody": 9, "ground": 9, "grass": 9,
                             "flowers": 40})
        self.assertEqual(sum(want.values()), 20)
        for layer in ("woody", "ground", "grass"):
            self.assertEqual(want[layer], 3, layer)
        self.assertEqual(want["flowers"], 11)
        # A layer the pool cannot fill gives its kinds to the others.
        thin = PL.allot(10, {"woody": 0, "ground": 1, "grass": 0,
                             "flowers": 40})
        self.assertEqual(thin["woody"] + thin["grass"], 0)
        self.assertEqual(sum(thin.values()), 10)

    def test_a_kind_that_adds_a_month_is_lifted_inside_the_window(self):
        june = [_row(i, "wildflower", genus=f"G{i}", bloom="June")
                for i in range(1, 4)]
        april = _row(9, "wildflower", genus="Pulsatilla", bloom="April")
        got = PL.pick(june + [april], 2)
        self.assertIn(9, [r["id"] for r in got])

    def test_a_genus_is_not_taken_a_third_time_while_others_wait(self):
        asters = [_row(i, "wildflower", genus="Symphyotrichum", bloom="Aug")
                  for i in range(1, 5)]
        other = _row(9, "wildflower", genus="Monarda", bloom="Aug")
        got = PL.pick(asters + [other], 3)
        genera = Counter(r["scientific_name"].split()[0] for r in got)
        self.assertLessEqual(genera["Symphyotrichum"], PL.GENUS_MAX)
        self.assertIn(9, [r["id"] for r in got])

    def test_the_pick_stays_in_ranked_order(self):
        rows = ([_row(i, "wildflower", genus=f"G{i}", bloom=m)
                 for i, m in enumerate(("May", "June", "July", "Aug"), 1)]
                + [_row(10, "shrub", genus="Rosa"),
                   _row(11, "grass", genus="Bouteloua")])
        got = [r["id"] for r in PL.pick(rows, 7)]
        self.assertEqual(got, sorted(got))

    def test_grass_room_keeps_grasses_a_fifth(self):
        rows = [_row(i, "wildflower") for i in range(8)]
        room = PL.grass_room(rows)
        grass = _row(99, "grass")
        n = 0
        while room(grass) and n < 100:
            room.note(grass)
            n += 1
        self.assertEqual(n, 2)            # 2 of 10 is a fifth

    def test_woody_plants_carry_at_most_their_share_of_the_cover(self):
        big = _row(1, "shrub", canopy=4.5)      # 16 m² once grown
        small = _row(2, "shrub", canopy=1.0)
        counts = PL.woody_counts(60, 0.4, [big, small])
        self.assertEqual(counts[1], 1)          # the first kind is kept
        self.assertLessEqual(PL.woody_cover_m2([big, small], counts),
                             max(PL.WOODY_COVER_SHARE * 0.4 * 60,
                                 PL._disc_m2(big)))
        # A second big one that would pass the share is not planted.
        counts = PL.woody_counts(60, 0.4, [big, _row(3, "tree", canopy=4.5)])
        self.assertEqual(counts[3], 0)

    def test_one_kind_is_kept_within_its_share(self):
        """V3.80's rule, which the fill keeps since V3.88 (``kind_room``):
        15% in a plan of 20 kinds or more."""
        rows = [_row(1, "wildflower")] * 2 + [_row(i, "wildflower")
                                               for i in range(2, 22)]
        room = PL.kind_room(rows)                   # kind 1: 2 of 22
        self.assertTrue(room(rows[0]))              # 3 of 23 is within 15%
        room.note(rows[0])
        self.assertFalse(room(rows[0]))             # 4 of 24 is not
        self.assertTrue(room(rows[2]))              # another kind still fits
        self.assertTrue(PL.kind_room(rows, None)(rows[0]))

    def test_a_plan_of_few_kinds_may_hold_more_of_one(self):
        """Three times the average share below 20 kinds: a small bed's drifts
        are not cut to 15% of its plants."""
        rows = [_row(1, "groundcover")] * 2 + [_row(i, "wildflower")
                                                for i in range(2, 8)]
        room = PL.kind_room(rows)                   # 7 kinds, kind 1: 2 of 8
        for _ in range(2):                          # 3 of 9, 4 of 10: in 3/7
            self.assertTrue(room(rows[0]))
            room.note(rows[0])
        self.assertFalse(room(rows[0]))             # 5 of 11 is not


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class APlanHeldToTheRule(unittest.TestCase):
    """The probe's 15 x 10 m yard in south Edmonton, the simple app's goals,
    *Over two or three summers*."""

    @classmethod
    def setUpClass(cls):
        import src.db.plants as plants
        cls._saved = (plants._DATA_DIR, plants._DB_PATH)
        tmp = tempfile.mkdtemp(prefix="plan_layers_")
        plants._DATA_DIR, plants._DB_PATH = tmp, os.path.join(tmp, "t.db")
        plants.init_db()
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import probe_plan_my_yard as probe
        from src.llm_design import generate_design_offline
        made = generate_design_offline(
            site_config=probe.SITE, boundary=probe.BOUNDARY,
            goals=["local_native", "pollinator"], cover=0.40).as_dict()
        from src.db.plants import get_plant
        cls.rows = [get_plant(f["properties"]["plant_id"])
                    for f in made["features"]
                    if f["properties"].get("plant_id")]

    @classmethod
    def tearDownClass(cls):
        import src.db.plants as plants
        plants._DATA_DIR, plants._DB_PATH = cls._saved

    def test_many_kinds_and_none_of_them_the_design(self):
        counts = Counter(r["id"] for r in self.rows)
        self.assertGreaterEqual(len(counts), 15)
        self.assertLessEqual(max(counts.values()),
                             PL.KIND_SHARE * len(self.rows))

    def test_grasses_are_there_and_a_minority(self):
        grass = sum(1 for r in self.rows if PL.is_grass(r))
        self.assertGreater(grass, 0, "a pollinator plan with no grass")
        self.assertLessEqual(grass, PL.GRASS_SHARE * len(self.rows) + 1)

    def test_every_layer_is_planted(self):
        layers = {PL.layer_of(r) for r in self.rows}
        self.assertTrue({"woody", "flowers", "grass"} <= layers, layers)


if __name__ == "__main__":
    unittest.main()
