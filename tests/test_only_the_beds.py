"""
A plan plants the beds it is given, all of each, and nothing beside them
(F467 and F468, V5.13; ``src/exclusion.py``, ``src/sight_lines.py``).

Found by the use test of December 2026. A strip 40 cm wide lay between two
lines of the planner's grid, so the plan took the whole yard for its bed: 12
plants of 18 went out on the lawn. A bed drawn in the middle of a drawn lawn
was lawn to the planner: no shrub and no drift found a place in it, and what
stood there was under 20 cm, as it must be beside a lawn. A bed on the
boulevard, past the lot line, was left bare without a word.
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()

from src import exclusion, sight_lines  # noqa: E402
from src.errors import LLMError  # noqa: E402
from src.geometry import point_in_ring  # noqa: E402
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


LOT = [(q[1], q[0]) for q in _ring(0, 0, 15, 10)]


def _area(shape_type, *box, **props):
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [_ring(*box)]},
            "properties": dict(props, element_type="custom_shape",
                               shape_type=shape_type)}


def _bed(*box, **props):
    return _area("Garden Bed", *box, **props)


def _lawn(*box):
    return _area("Lawn Area", *box)


def _spruce(x, y, r):
    lat, lng = P.to_latlng(x, y)
    return {"type": "Feature",
            "properties": {"element_type": "existing_tree",
                           "canopy_radius_m": r, "height_m": 9.0,
                           "tree_foliage": "evergreen"},
            "geometry": {"type": "Point", "coordinates": [lng, lat]}}


def _plan(*features, **answers):
    from src.llm_design import generate_design_offline
    answers.setdefault("cover", 0.7)
    return generate_design_offline(
        site_config=SITE, boundary=LOT, match_site=False,
        existing_features=list(features), **answers)


def _rows(plan):
    from src.db.plants import get_plant
    return [dict(get_plant(p["plant_id"]), lat=p["lat"], lng=p["lng"])
            for p in plan.placed_plants]


def _outside(plan, *beds) -> int:
    return sum(not any(point_in_ring(p["lat"], p["lng"],
                                     b["geometry"]["coordinates"][0])
                       for b in beds) for p in plan.placed_plants)


class TheGround(unittest.TestCase):
    """The parts, without a plan."""

    def test_a_strip_between_two_lines_of_the_grid_is_found(self):
        for box in ((2, 2, 5, 2.4), (2, 2, 8, 2.2), (2, 2, 2.3, 2.3)):
            ring = _ring(*box)
            spots = exclusion.open_spots([ring], None)
            self.assertTrue(spots, box)
            self.assertTrue(all(point_in_ring(la, ln, ring)
                                for la, ln in spots))

    def test_a_bed_wholly_under_a_conifer_has_none(self):
        bed, tree = _bed(3, 3, 6, 7), _spruce(4.5, 5, 4.0)
        keep = exclusion.keepout_areas({"features": [bed, tree]})
        self.assertEqual(exclusion.open_spots(
            exclusion.fill_regions({"features": [bed]}), keep), [])

    def _kept_out(self, x, y, *features) -> bool:
        keep = exclusion.keepout_areas({"features": list(features)})
        return not exclusion.is_clear(*P.to_latlng(x, y), keep)

    def test_a_lawn_gives_way_to_the_bed_on_it(self):
        lawn, bed = _lawn(1, 1, 14, 9), _bed(3, 3, 8, 6)
        self.assertTrue(self._kept_out(5, 4, lawn))
        self.assertFalse(self._kept_out(5, 4, lawn, bed))
        self.assertFalse(self._kept_out(5, 4, bed, lawn))
        self.assertTrue(self._kept_out(10, 8, lawn, bed))     # still lawn

    def test_a_patch_of_lawn_left_in_a_bed_stays_lawn(self):
        lawn, bed = _lawn(4, 3, 9, 7), _bed(1, 1, 14, 9)
        self.assertTrue(self._kept_out(6, 5, lawn, bed))
        # One side of it along the bed's own: still in it.
        self.assertTrue(self._kept_out(6, 5, _lawn(4, 1, 9, 7), bed))

    def test_paving_gives_way_to_a_raised_bed_alone(self):
        patio = _area("Patio / Deck", 1, 1, 14, 9)
        flat = _bed(3, 3, 8, 6)
        raised = _bed(3, 3, 8, 6, kind="bed", raised_cm=45)
        self.assertTrue(self._kept_out(5, 4, patio, flat))
        self.assertFalse(self._kept_out(5, 4, patio, raised))
        path = _area("Pathway", 4, 0, 5, 10)
        self.assertTrue(self._kept_out(4.5, 4, path, flat))

    def test_the_whole_of_it_says_the_same(self):
        """``KeepOut.geometry``, which the ground under trees is cut from."""
        if not _HAVE_SHAPELY:
            self.skipTest("shapely not installed")
        from shapely.geometry import Point
        keep = exclusion.keepout_areas({"features": [
            _lawn(1, 1, 14, 9), _bed(3, 3, 8, 6)]}).geometry(P)
        self.assertFalse(keep.contains(Point(5, 4)))
        self.assertTrue(keep.contains(Point(10, 8)))


class TheOutline(unittest.TestCase):
    """``exclusion.around``: where a plan looks for its places."""

    def _around(self, boundary, *beds):
        return exclusion.around(boundary, {"features": list(beds)})

    def test_beds_inside_leave_it_alone(self):
        self.assertIs(self._around(LOT, _bed(2, 2, 8, 6)), LOT)
        self.assertIs(self._around(LOT), LOT)

    def test_a_bed_a_little_over_the_line_leaves_it_alone(self):
        self.assertIs(self._around(LOT, _bed(2, -0.1, 8, 3)), LOT)

    def test_a_bed_past_the_line_is_reached(self):
        ring = [list(reversed(p)) for p in
                self._around(LOT, _bed(16, 2, 19, 5))]
        for x, y in ((18.5, 4), (1, 1), (14, 9)):
            la, ln = P.to_latlng(x, y)
            self.assertTrue(point_in_ring(la, ln, ring), (x, y))
        la, ln = P.to_latlng(18.5, 9)
        self.assertFalse(point_in_ring(la, ln, ring))

    def test_a_bed_alone_is_enough(self):
        ring = [list(reversed(p)) for p in
                self._around(None, _bed(2, 2, 8, 6))]
        self.assertTrue(point_in_ring(*P.to_latlng(5, 4), ring))
        garden = _area("Custom", 2, 2, 5, 4, kind="rain_garden")
        self.assertTrue(self._around(None, garden))
        self.assertIsNone(self._around(None))


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheView(unittest.TestCase):
    """``sight_lines``: nobody stands in the bed to look at it."""

    def _views(self, *features):
        return sight_lines.views_for(P, features)

    def test_the_bed_is_cut_from_the_lawn_under_it(self):
        lawn, bed = _lawn(0, 0, 15, 10), _bed(3, 3, 11, 7)
        self.assertEqual(self._views(lawn).distance(7, 5), 0.0)
        self.assertAlmostEqual(self._views(lawn, bed).distance(7, 5), 2.0,
                               delta=0.05)
        self.assertEqual(self._views(lawn, bed).distance(1, 1), 0.0)

    def test_a_sliver_of_lawn_is_nowhere_to_stand(self):
        """The bed against a fence, with a hand's width of the drawn lawn
        between them: its back stays its back."""
        lawn, bed = _lawn(0, 0, 15, 10), _bed(3, 6, 11, 9.85)
        views = self._views(lawn, bed)
        self.assertGreater(views.distance(7, 9.8), 3.0)
        self.assertLess(views.distance(7, 6.1), 0.2)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class WholePlans(unittest.TestCase):

    def test_nothing_goes_outside_a_small_bed(self):
        for box in ((2, 2, 5, 2.4), (2, 2, 8, 2.3), (2, 2, 3, 3),
                    (2, 2, 2.6, 2.6)):
            for setting in ("", "front"):
                with self.subTest(box=box, setting=setting):
                    bed = _bed(*box)
                    plan = _plan(bed, setting=setting)
                    self.assertGreaterEqual(len(plan.placed_plants), 3)
                    self.assertEqual(_outside(plan, bed), 0)

    def test_a_bed_on_a_lawn_is_planted_as_a_bed(self):
        """All sizes of plant, not a carpet of the lowest."""
        bed, lawn = _bed(3, 2, 11, 7), _lawn(1, 1, 14, 9)
        plan = _plan(bed, lawn)
        rows = _rows(plan)
        self.assertEqual(_outside(plan, bed), 0)
        self.assertGreaterEqual(len({r["id"] for r in rows}), 11)
        tall = [r for r in rows
                if float(r.get("mature_height_meters") or 0) >= 0.6]
        self.assertGreaterEqual(len(tall) / len(rows), 0.35)

    def test_a_rain_garden_on_a_lawn_is_planted(self):
        garden = _area("Custom", 4, 3, 7, 5.5, kind="rain_garden")
        plan = _plan(garden, _lawn(1, 1, 14, 9), own_only=True)
        self.assertGreater(len(plan.placed_plants), 8)
        self.assertEqual(_outside(plan, garden), 0)

    def test_a_bed_past_the_line_is_planted_where_it_is(self):
        front, boulevard = _bed(2, 2, 5, 5), _bed(16, 2, 19, 5)
        plan = _plan(front, boulevard)
        self.assertEqual(_outside(plan, front, boulevard), 0)
        for bed in (front, boulevard):
            self.assertGreaterEqual(
                len(plan.placed_plants) - _outside(plan, bed), 8)
        # The yard's outline is the person's, whatever the plan reached for.
        outline = next(f for f in plan.as_dict()["features"]
                       if f["properties"]["element_type"]
                       == "property_boundary")
        ring = outline["geometry"]["coordinates"][0]
        self.assertFalse(point_in_ring(*P.to_latlng(17, 3), ring))

    def test_no_open_ground_is_said(self):
        from src.plain_messages import plan_failed_text
        with self.assertRaises(LLMError) as caught:
            _plan(_bed(3, 3, 6, 7), _spruce(4.5, 5, 4.0))
        text = plan_failed_text(str(caught.exception))
        self.assertIn("no open ground in your bed", text)
        self.assertIn("evergreen", text)

    def test_a_rain_garden_beside_it_is_still_planted(self):
        garden = _area("Custom", 9, 2, 12, 5, kind="rain_garden")
        plan = _plan(_bed(3, 3, 6, 7), _spruce(4.5, 5, 4.0), garden)
        self.assertGreater(len(plan.placed_plants), 8)
        self.assertEqual(_outside(plan, garden), 0)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class AnywhereInTheYard(unittest.TestCase):
    """F471 (V5.13). A plan for anywhere in the outline is handed the drawn
    ground less the beds, and a rain garden stays, for it is planted by a rule
    of its own. It counts as planted ground, so its four square metres were
    all the ground such a plan measured: it chose the few kinds that fit them
    and stopped when they were full, at 20 plants for a yard of 150 m2."""

    GARDEN = _area("Custom", 4, 3, 6, 5, kind="rain_garden")

    def test_the_yard_is_planted_and_the_garden_too(self):
        without, plan = _plan(), _plan(self.GARDEN)
        self.assertGreater(len(plan.placed_plants),
                           0.8 * len(without.placed_plants))
        self.assertGreater(len({r["id"] for r in _rows(plan)}), 15)
        inside = len(plan.placed_plants) - _outside(plan, self.GARDEN)
        self.assertGreaterEqual(inside, 4)

    def test_what_a_plan_measures(self):
        from src.yard_overview import for_a_plan
        bed, lawn = _bed(1, 1, 4, 4), _lawn(8, 1, 14, 9)
        self.assertEqual(for_a_plan([bed, self.GARDEN, lawn]),
                         [bed, self.GARDEN, lawn])
        self.assertEqual(for_a_plan([self.GARDEN, lawn]), [lawn])
        self.assertEqual(for_a_plan(None), [])

    def test_a_bed_drawn_on_a_lawn_is_planted_too(self):
        """The beds were taken out of what such a plan is handed, and the
        lawn a bed is drawn on stayed lawn: a real yard's back bed was left
        bare by a plan for the whole of the yard."""
        lawn, bed = _lawn(1, 1, 14, 9), _bed(4, 3, 9, 7)
        self.assertEqual(
            len(_plan(*[f for f in (lawn, bed) if f is lawn]).placed_plants)
            - _outside(_plan(lawn), bed), 0, "with no bed the lawn is lawn")
        ground = exclusion.opened([lawn, bed], lambda f: f is bed)
        self.assertNotIn(bed, ground)
        self.assertEqual(exclusion.opened_rings(ground),
                         bed["geometry"]["coordinates"])
        plan = _plan(*ground)
        inside = len(plan.placed_plants) - _outside(plan, bed)
        self.assertGreater(inside, 20)
        self.assertGreater(_outside(plan, bed), 20, "and the ground round it")
        for p in plan.placed_plants:
            on_lawn = point_in_ring(p["lat"], p["lng"],
                                    lawn["geometry"]["coordinates"][0])
            self.assertTrue(not on_lawn or point_in_ring(
                p["lat"], p["lng"], bed["geometry"]["coordinates"][0]))
        kinds = {(f.get("properties") or {}).get("element_type")
                 for f in plan.as_dict()["features"]}
        self.assertNotIn(exclusion.OPENED, kinds, "a note to the planner")

    def test_paving_gives_way_to_a_raised_one_alone(self):
        deck = _area("Patio / Deck", 1, 1, 14, 9)
        for raised in (False, True):
            bed = _bed(4, 3, 9, 7, kind="bed", raised_cm=45 * raised)
            keep = exclusion.keepout_areas({"features": exclusion.opened(
                [deck, bed], lambda f, b=bed: f is b)})
            self.assertEqual(exclusion.is_clear(*P.to_latlng(6.5, 5), keep),
                             raised)

    def test_a_garden_and_no_outline_is_a_plan_of_it_alone(self):
        from src.llm_design import generate_design_offline
        garden = _area("Custom", 4, 3, 8, 6, kind="rain_garden")
        plan = generate_design_offline(
            site_config=SITE, boundary=None, match_site=False,
            existing_features=[garden], cover=0.7)
        self.assertGreater(len(plan.placed_plants), 8)
        self.assertEqual(_outside(plan, garden), 0)


if __name__ == "__main__":
    unittest.main()
