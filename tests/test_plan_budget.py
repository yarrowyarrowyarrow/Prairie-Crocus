"""
A plan keeps to the money it is given (F466, V5.13; ``src/plan_budget.py``).

Found by the use test of December 2026: $100 typed into *Budget* came back as
131 plants at $1,065 to $2,130, and $5,000 bought fewer plants than no budget at
all. The parts by themselves, then whole plans, then the window's words.
"""

import os
import sys
import unittest
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()

from src import plan_budget as B, plan_cover, why_here  # noqa: E402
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


def _bed(*box, shape_type="Garden Bed", **props):
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [_ring(*box)]},
            "properties": dict(props, element_type="custom_shape",
                               shape_type=shape_type)}


def _plan(budget, *features, **answers):
    from src.llm_design import generate_design_offline
    answers.setdefault("cover", 0.7)
    return generate_design_offline(
        site_config=SITE, boundary=LOT, match_site=False, budget=budget,
        existing_features=list(features), **answers)


def _notes(plan) -> dict:
    return {n.get("code"): n for n in
            plan.as_dict()["properties"].get("generation_notes") or []}


def _spots(plan) -> list:
    return [(p["plant_id"], round(p["lat"], 7), round(p["lng"], 7))
            for p in plan.placed_plants]


def _row(i, kind="wildflower", dollars=12.0, height=0.5, **more):
    return dict({"id": i, "common_name": f"Plant {i}",
                 "scientific_name": f"Genus{i} species", "plant_type": kind,
                 "price_low_cad": dollars, "price_high_cad": dollars,
                 "mature_height_meters": height, "spacing_meters": 0.5}, **more)


class TheParts(unittest.TestCase):

    def test_the_money_goes_by_the_ground(self):
        self.assertEqual(B.split(300.0, 20.0, 10.0), (200.0, 100.0))
        self.assertEqual(B.split(300.0, 20.0, 0.0), (300.0, 0.0))
        self.assertEqual(B.split(None, 20.0, 10.0), (None, None))
        self.assertEqual(B.split(300.0, 0.0), (300.0,))

    def test_the_largest_plan_the_money_buys(self):
        asked = []

        def sized(share):
            asked.append(share)
            return ("plan", share, 1000.0 * share)
        plan, edge = B.afford(sized, 300.0)
        self.assertLessEqual(plan[-1], 300.0)
        self.assertGreaterEqual(plan[-1], B.NEAR * 300.0)
        self.assertEqual(edge, 0.0)
        self.assertLessEqual(len(asked), B.TRIES + 1)

    def test_money_enough_plans_once_and_whole(self):
        asked = []

        def sized(share):
            asked.append(share)
            return (share, 1000.0 * share)
        for money in (None, 1200.0):
            self.assertEqual(B.afford(sized, money, 150.0)[0][0], 1.0)
        self.assertEqual(asked, [1.0, 1.0])

    def test_the_street_edge_takes_its_share_and_no_more(self):
        plan, edge = B.afford(lambda s: (s, 1000.0 * s), 300.0, 400.0)
        self.assertAlmostEqual(edge, 300.0 * B.EDGE_SHARE)
        self.assertLessEqual(plan[-1] + edge, 300.0)
        # A short edge asks for what it costs.
        self.assertEqual(B.afford(lambda s: (s, 1000.0 * s), 300.0, 36.0)[1],
                         36.0)

    def test_the_smallest_budgets_buy_drifts_of_low_flowers(self):
        rows = ([_row(1, "shrub", 37.5, 3.0), _row(2, "grass"),
                 _row(3, height=1.6)]
                + [_row(i, bloom_period="July") for i in range(4, 12)]
                + [_row(12, "groundcover", height=0.1)])
        (*_none, kinds, n, woody, cost), edge = B.few(rows, 100.0)
        self.assertEqual((n, woody, edge), (8, {}, 0.0))
        self.assertLessEqual(cost, 100.0)
        self.assertEqual(len(kinds), 3)
        self.assertFalse({1, 2, 3} & {r["id"] for r in kinds})
        self.assertIsNone(B.few(rows, None))
        self.assertIsNone(B.few(rows, 400.0))

    def test_tall_kinds_enough_for_their_share(self):
        rows = [_row(i, height=1.5) for i in range(1, 9)] + [
            _row(i) for i in range(9, 20)]
        tall = [r["id"] for r in B.not_too_tall(rows, 300.0) if r["id"] < 9]
        self.assertEqual(tall, [1, 2])          # 25 plants, a fifth of them
        self.assertEqual(len(B.not_too_tall(rows, 5000.0)), len(rows))

    def test_one_plant_is_not_a_fifth_of_the_money(self):
        rows = [_row(1, "tree", 82.5), _row(2), _row(3, "shrub", 37.5)]
        self.assertEqual([r["id"] for r in B.cheap_only(rows, 300.0)], [2, 3])
        self.assertEqual([r["id"] for r in B.cheap_first(rows, 300.0)],
                         [2, 3, 1])
        self.assertEqual(B.cheap_only(rows, None), rows)
        # Only a tree does what was asked: it is offered.
        self.assertEqual(B.cheap_only(rows[:1], 300.0), rows[:1])

    def test_the_fill_stops_when_the_money_does(self):
        cheap, dear = _row(1), _row(2, "shrub", 37.5)
        room = B.room([dear], 60.0, [cheap])
        self.assertTrue(room(cheap))
        self.assertFalse(room(dear))
        room.note(cheap)
        self.assertTrue(room.out())
        self.assertFalse(room(cheap))
        free = B.room([dear], None, [cheap])
        self.assertTrue(free(dear) and not free.out())


class ComingOut(unittest.TestCase):
    """``keep_to``: which plants come back out."""

    def _project(self, *kinds):
        """``(row, how many, why)`` for each kind."""
        from src.permadesign_api import Project
        project = Project.create("P", site_config=SITE, boundary=LOT)
        self.rows, k = {}, 0
        store = project.as_dict()
        for row, n, why in kinds:
            self.rows[row["id"]] = row
            for _ in range(n):
                la, ln = P.to_latlng(1 + 0.6 * (k % 20), 1 + 0.6 * (k // 20))
                k += 1
                store["features"].append(
                    {"type": "Feature", "geometry": {
                        "type": "Point", "coordinates": [ln, la]},
                     "properties": {"element_type": "plant",
                                    "plant_id": row["id"],
                                    "why_here": [why] if why else []}})
        return project

    def _left(self, project) -> dict:
        return dict(Counter(
            f["properties"]["plant_id"] for f in project.as_dict()["features"]
            if f["properties"].get("element_type") == "plant"))

    def test_out_of_the_biggest_drift_first(self):
        project = self._project((_row(1), 9, ""), (_row(2), 5, ""),
                                (_row(3), 1, why_here.FOR_GOAL))
        self.assertEqual(B.keep_to(project, 12.0 * 11, self.rows.get), 4)
        self.assertEqual(self._left(project), {1: 5, 2: 5, 3: 1})

    def test_what_was_asked_for_by_name_goes_last(self):
        goal = why_here.FOR_GOAL
        animal = why_here.FOR_ANIMAL.format(name="Monarch")
        project = self._project((_row(1), 3, ""), (_row(2), 1, goal),
                                (_row(3), 1, animal))
        B.keep_to(project, 30.0, self.rows.get)
        self.assertEqual(self._left(project), {2: 1, 3: 1})

    def test_one_that_is_enough_before_a_dearer_one(self):
        project = self._project((_row(1), 3, ""),
                                (_row(2, "shrub", 37.5), 1, ""))
        self.assertEqual(B.keep_to(project, 70.0, self.rows.get), 1)
        self.assertEqual(self._left(project), {1: 2, 2: 1})

    def test_never_the_last_plant_and_nothing_without_a_budget(self):
        project = self._project((_row(1, "tree", 82.5), 1, ""))
        self.assertEqual(B.keep_to(project, 20.0, self.rows.get), 0)
        self.assertEqual(B.keep_to(project, None, self.rows.get), 0)
        self.assertEqual(self._left(project), {1: 1})


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheStreetEdge(unittest.TestCase):

    def test_few_drifts_are_spread_along_it(self):
        from src.street_band import DRIFT, Band
        band = Band(LOT, "south")
        whole = band.drifts()
        self.assertGreater(len(whole), 8)
        self.assertEqual(band.drifts(10_000), whole)
        three = band.drifts(3 * DRIFT)
        self.assertEqual(len(three), 3)
        east = sorted(P.to_xy(*d[0])[0] for d in three)
        self.assertLess(east[0], 5.0)
        self.assertTrue(5.0 < east[1] < 10.0, east)
        self.assertGreater(east[-1], 10.0)
        self.assertEqual(band.drifts(1), [])


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class WholePlans(unittest.TestCase):

    BED = _bed(1, 1, 9, 6)

    def test_the_middle_of_the_price_is_within_it(self):
        spruce = {"type": "Feature", "properties": {
            "element_type": "existing_tree", "canopy_radius_m": 1.5,
            "height_m": 6.0, "tree_foliage": "deciduous"},
            "geometry": {"type": "Point", "coordinates":
                         list(reversed(P.to_latlng(4, 3)))}}
        garden = _bed(10, 5, 14, 9, shape_type="Custom", kind="rain_garden")
        for features in ((), (self.BED,), (self.BED, spruce),
                         (self.BED, garden)):
            for budget in (60.0, 100.0, 300.0, 700.0):
                for answers in ({}, {"setting": "front",
                                     "goals": ["pollinator"]}):
                    with self.subTest(n=len(features), budget=budget,
                                      **answers):
                        plan = _plan(budget, *features, **answers)
                        self.assertLessEqual(
                            B.middle(plan.placed_plants), budget + 0.01)
                        self.assertGreaterEqual(
                            B.middle(plan.placed_plants), 0.6 * budget)
                        self.assertNotIn("over_budget", _notes(plan))

    def test_a_budget_that_covers_it_changes_nothing(self):
        for answers in ({}, {"setting": "front", "goals": ["pollinator"]},
                        {"setting": "back"}):
            with self.subTest(**answers):
                free = _plan(None, self.BED, **answers)
                self.assertEqual(_spots(_plan(5000.0, self.BED, **answers)),
                                 _spots(free))

    def test_a_small_budget_buys_drifts(self):
        """Not one of everything: $100 had come to five plants of five
        kinds."""
        plan = _plan(100.0, self.BED)
        each = Counter(p["plant_id"] for p in plan.placed_plants)
        self.assertGreaterEqual(len(plan.placed_plants), 7)
        self.assertLessEqual(len(each), 4)
        self.assertGreaterEqual(sum(1 for n in each.values() if n > 1), 2)

    def test_it_says_what_the_money_leaves_open(self):
        from src.plan_notes import could_not
        notes = _notes(_plan(300.0, self.BED))
        self.assertIn("cover_short", notes)
        said = " ".join(could_not(list(notes.values())))
        self.assertIn("that is what your budget buys", said)
        self.assertNotIn("cover_short", _notes(_plan(5000.0, self.BED)))


class TheWindow(unittest.TestCase):

    def test_what_a_budget_buys(self):
        self.assertEqual(plan_cover.plants_for(150.0, 0.7, None), 0)
        self.assertEqual(plan_cover.plants_for(150.0, 0.7, 50_000.0), 0)
        self.assertEqual(plan_cover.plants_for(0.0, 0.7, 100.0), 0)
        n = plan_cover.plants_for(150.0, 0.7, 300.0)
        self.assertTrue(15 <= n <= 30, n)

    def test_the_line_comes_and_goes_with_the_number(self):
        try:
            from tests._support import qapp
            type(self)._app = qapp()
            from src.generate_design_dialog import GenerateDesignDialog
        except ImportError:
            self.skipTest("PyQt6 not installed")
        dlg = GenerateDesignDialog(has_boundary=True, has_pin=True,
                                   areas={"yard_m2": 150.0})
        self.assertTrue(dlg._buys.isHidden())
        dlg._budget.setValue(300)
        self.assertFalse(dlg._buys.isHidden())
        self.assertRegex(dlg._buys.text(),
                         r"^Your \$300 buys about \d+ of the \d+ plants\.$")
        before = dlg._buys.text()
        dlg._full["summers"].setChecked(True)
        self.assertNotEqual(dlg._buys.text(), before)
        dlg._budget.setValue(0)
        self.assertTrue(dlg._buys.isHidden())


if __name__ == "__main__":
    unittest.main()
