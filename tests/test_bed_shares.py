"""
Each drawn bed gets its share of a plan (F477, V5.13; ``src/bed_shares.py``).

Found by the use test of December 2026: planned for *Over two or three
summers*, a yard of six beds had four plants in five in the two at the front,
and its side strip and its back bed stood all but empty.
"""

import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()

from src.projection import Projector  # noqa: E402

try:
    import shapely  # noqa: F401
    _HAVE_SHAPELY = True
except ImportError:
    _HAVE_SHAPELY = False

LAT0, LNG0 = 53.50, -113.50
P = Projector(LAT0, LNG0)
SITE = {"latitude": LAT0, "longitude": LNG0, "soil_ph": 7.0}


def _ring(x0, y0, x1, y1):
    return [list(reversed(P.to_latlng(x, y))) for x, y in
            ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]


#: What the plants of a ``_Garden`` are.
FLOWER, SHRUB = ({"id": 1, "plant_type": "wildflower"},
                 {"id": 2, "plant_type": "shrub"})


class _Garden:
    """A design that is a list of plants, each 2 m across."""

    def __init__(self):
        self.features = []

    def as_dict(self):
        return {"features": self.features}

    def plant(self, x, y, kind=FLOWER):
        lat, lng = P.to_latlng(x, y)
        self.features.append({"geometry": {"type": "Point",
                                           "coordinates": [lng, lat]},
                              "properties": {"element_type": "plant",
                                             "plant_id": kind["id"]}})


def _shares(garden, *boxes, due=0.4):
    from src.bed_shares import BedShares
    return BedShares.of(garden, [_ring(*b) for b in boxes], due)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheShares(unittest.TestCase):
    """Two beds of 3 x 2 m, five metres apart; a plant covers about half."""

    ONE, OTHER = (0, 0, 3, 2), (8, 0, 11, 2)

    def setUp(self):
        wide = mock.patch("src.yard_overview.canopy_m", return_value=2.0)
        rows = mock.patch("src.db.plants.get_plant", new=lambda pid: next(
            r for r in (FLOWER, SHRUB) if r["id"] == pid))
        for p in (wide, rows):
            p.start()
            self.addCleanup(p.stop)
        self.garden = _Garden()
        self.shares = _shares(self.garden, self.ONE, self.OTHER)
        self.here, self.there = P.to_latlng(1.5, 1), P.to_latlng(9.5, 1)

    def test_one_bed_or_none_has_nothing_to_share(self):
        self.assertIsNone(_shares(self.garden, self.ONE))
        self.assertIsNone(_shares(self.garden))

    def test_an_empty_yard_is_open_everywhere(self):
        self.assertEqual(self.shares.first([self.here, self.there]),
                         [self.here, self.there])

    def test_a_bed_with_its_share_waits_for_the_other(self):
        self.garden.plant(1.5, 1)
        full = self.shares.count()
        self.assertGreater(full[0], 0.4)
        self.assertEqual(full[1], 0.0)
        self.assertEqual(self.shares.first([self.here, self.there]),
                         [self.there])
        self.assertFalse(self.shares.wants(*self.here))
        self.assertTrue(self.shares.wants(*self.there))

    def test_with_no_place_in_the_other_it_goes_where_it_can(self):
        self.garden.plant(1.5, 1)
        self.assertEqual(self.shares.first([self.here]), [self.here])

    def test_once_each_has_its_share_every_place_is_open(self):
        self.garden.plant(1.5, 1)
        self.garden.plant(9.5, 1)
        self.shares.count()
        self.assertTrue(self.shares.wants(*self.here))
        self.assertFalse(self.shares.hungry(0.05))

    def test_a_bed_that_takes_no_more_holds_nobody_up(self):
        self.garden.plant(1.5, 1)
        self.shares.begin()
        self.assertTrue(self.shares.hungry(0.05))
        self.assertTrue(self.shares.settle(), "the first bed is open again")
        self.assertTrue(self.shares.wants(*self.here))
        self.assertFalse(self.shares.hungry(0.05))
        self.assertFalse(self.shares.settle(), "once")

    def test_where_all_are_short_nothing_is_tried_twice(self):
        self.shares.begin()
        self.assertFalse(self.shares.settle())

    def test_what_the_shade_took_is_seen_bed_by_bed(self):
        self.garden.plant(1.5, 1)
        self.garden.plant(9.5, 1)
        had = self.shares.count()
        self.assertFalse(self.shares.lost(had, 0.05))
        del self.garden.features[1]
        self.assertTrue(self.shares.lost(had, 0.05))

    def test_a_crown_is_half_of_a_beds_share_at_most(self):
        """F484: one shrub was all that a bed was owed, and it stood in bare
        soil for its first ten years."""
        self.garden.plant(1.5, 1, SHRUB)
        full = self.shares.count()
        self.assertAlmostEqual(full[0], 0.2, places=3)
        self.assertTrue(self.shares.hungry(0.05))
        self.garden.plant(9.5, 1)
        self.shares.count()
        self.assertTrue(self.shares.wants(*self.here, FLOWER))
        self.assertFalse(self.shares.wants(*self.there, FLOWER))
        # Flowers past the crown are the other half; under it they add nothing.
        self.garden.plant(1.5, 1)
        self.assertAlmostEqual(self.shares.count()[0], 0.2, places=3)
        self.garden.plant(0, 1)
        self.assertGreater(self.shares.count()[0], 0.38)

    def test_the_next_shrub_goes_to_the_bed_with_none(self):
        self.garden.plant(1.5, 1, SHRUB)
        both = [self.here, self.there]
        self.assertEqual(self.shares.first(both, SHRUB), [self.there])
        self.assertEqual(self.shares.first(both, FLOWER), both)
        self.garden.plant(9.5, 1, SHRUB)
        self.assertEqual(self.shares.first(both, SHRUB), both, "both have one")

    def test_a_bed_drawn_inside_another_is_not_counted_twice(self):
        inside = _shares(self.garden, self.ONE, (0.5, 0.5, 1.5, 1.5),
                         self.OTHER)
        self.assertEqual(len(inside.count()), 2)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class WholePlans(unittest.TestCase):
    """A front bed, one along the side and one at the back."""

    BEDS = ((1, 1, 7, 6), (0.3, 10, 1.7, 20), (1, 25, 14, 28))

    def _full(self, low=False, **answers):
        """How much of each bed is covered once grown; ``low``: by what is no
        shrub or tree, past their crowns."""
        from shapely.geometry import Point, Polygon
        from shapely.ops import unary_union
        from src.db.plants import get_plant
        from src.llm_design import generate_design_offline
        from src.plan_layers import layer_of
        from src.yard_overview import canopy_m
        beds = [{"type": "Feature",
                 "geometry": {"type": "Polygon", "coordinates": [_ring(*b)]},
                 "properties": {"element_type": "custom_shape",
                                "shape_type": "Garden Bed"}}
                for b in self.BEDS]
        plan = generate_design_offline(
            site_config=dict(SITE), existing_features=beds,
            boundary=[(q[1], q[0]) for q in _ring(0, 0, 15, 30)],
            match_site=False, **answers)
        discs = [(get_plant(p["plant_id"]), Point(*P.to_xy(
            p["lat"], p["lng"]))) for p in plan.placed_plants]
        discs = [(row, at.buffer(canopy_m(row) / 2.0, 16))
                 for row, at in discs]
        cover = unary_union([d for _row, d in discs])
        if low:
            cover = cover.difference(unary_union([
                d for row, d in discs if layer_of(row) == "woody"]))
        return [cover.intersection(Polygon(
            [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])])).area
            / ((b[2] - b[0]) * (b[3] - b[1])) for b in self.BEDS]

    def test_a_light_plan_fills_every_bed_alike(self):
        for variant in (0, 1):
            full = self._full(cover=0.4, variant=variant)
            self.assertGreaterEqual(min(full), 0.33, full)
            self.assertLessEqual(max(full), 0.55, full)

    def test_no_bed_of_it_is_a_shrub_in_bare_soil(self):
        """F484: half of what each bed is owed is flowers, grasses and
        groundcovers past its shrubs' crowns, to the twentieth a plan may
        stop short by. The back bed had 9 and 4 in a hundred."""
        for variant in (0, 1):
            low = self._full(low=True, cover=0.4, variant=variant)
            self.assertGreaterEqual(min(low), 0.14, low)

    def test_a_budget_is_shared_too(self):
        full = self._full(cover=0.7, budget=500.0)
        self.assertGreater(min(full), 0.0, full)


if __name__ == "__main__":
    unittest.main()
