"""
Per-plant age and nursery stock (V2.44, V4.99).

Author's report: *"I'd like it for a plant planted at any year to start as a
young small plant not immediately at the same age as all the others that have
been planted. To this end though, trees and shrubs should start as small
versions (3 years for shrubs, 5 years for trees as noone will be planting these
from seed)."*

And on 26 December 2026: *"The growth rate of the trees in particular I believe
is a bit faster than it is in reality. They are a bit more slow growing I think.
And also start smaller than year 1 indicates."* V2.44 had made a nursery tree
"five years old" on a curve that ended at its full size: a poplar came to 6.5 m
on planting day. Since V4.99 a tree or a shrub starts at the height it is sold
at (``src/woody_growth.py``; ``tests/test_woody_growth.py`` holds its pace), and
this file holds *whose* age a plant is drawn at.

**The test that matters is the first class.** A plant with no ``planted_year``
is drawn at the design's age: year 1 is its first summer. If that breaks, every
saved design changes silently.
"""

from __future__ import annotations

import unittest

from src.scene3d import (first_summer, growth_scale_factor, plant_3d_state,
                         summers_standing)
from src.woody_growth import START_M

_TREE = {"plant_type": "tree", "years_to_maturity": 20,
         "mature_height_meters": 8.0, "growth_curve": "steady",
         "growth_rate": "moderate"}
_SHRUB = {"plant_type": "shrub", "years_to_maturity": 5,
          "mature_height_meters": 2.0, "growth_curve": "steady"}
_HERB = {"plant_type": "herb", "years_to_maturity": 2,
         "mature_height_meters": 0.5, "growth_curve": "steady"}


def _state(plant, year, **kw):
    return plant_3d_state(plant, 51.0, -114.0, year, **kw)


class TestAPlantWithNoDateIsAsOldAsTheDesign(unittest.TestCase):

    def test_no_planted_year_means_the_design_year(self):
        for year in (0, 1, 3, 5, 12, 25, 40):
            self.assertEqual(summers_standing(year, None), year)

    def test_a_flower_grows_as_it_did(self):
        """Computed against growth_scale_factor directly rather than against a
        recorded snapshot, so this keeps holding if the curve itself is ever
        legitimately retuned. (Trees and shrubs have had their own since
        V4.99.)"""
        for year in (0, 1, 4, 12, 30):
            expected = round(0.5 * growth_scale_factor(year, 2, "steady"), 3)
            self.assertEqual(_state(_HERB, year)["height_m"], expected)

    def test_year_zero_is_still_the_mature_reference_for_everyone(self):
        """Year 0 has meant "the design at maturity" since the growth timeline
        shipped. A plant carrying a planting date must not quietly redefine the
        one position a designer uses to see the endpoint they are aiming at."""
        for plant in (_TREE, _SHRUB, _HERB):
            self.assertEqual(summers_standing(0, 12), 0)
            st = _state(plant, 0, planted_year=12)
            self.assertEqual(st["scale_factor"], 1.0)
            self.assertEqual(st["height_m"], plant["mature_height_meters"])


class TestNurseryStock(unittest.TestCase):
    """You do not plant a tree from seed, and nobody sells one 6 m tall."""

    def test_a_tree_goes_in_as_tall_as_it_is_sold(self):
        st = _state(_TREE, 1)
        self.assertAlmostEqual(st["height_m"], START_M["leafy"], places=2)
        spruce = dict(_TREE, deciduous_evergreen="evergreen")
        self.assertAlmostEqual(_state(spruce, 1)["height_m"],
                               START_M["evergreen"], places=2)

    def test_a_shrub_goes_in_as_a_pot_sized_plant(self):
        self.assertAlmostEqual(_state(_SHRUB, 1)["height_m"],
                               START_M["shrub"], places=2)

    def test_one_planted_later_goes_in_the_same_size(self):
        for plant in (_TREE, _SHRUB):
            self.assertEqual(_state(plant, 12, planted_year=12)["height_m"],
                             _state(plant, 1)["height_m"])


class TestItActuallyGrows(unittest.TestCase):

    def test_a_new_tree_catches_up_over_the_timeline(self):
        heights = [_state(_TREE, y, planted_year=12)["height_m"]
                   for y in (12, 15, 20, 27, 40, 90)]
        self.assertEqual(heights, sorted(heights), heights)
        self.assertLess(heights[0], heights[1])
        self.assertEqual(heights[-1], 8.0)          # mature, eventually

    def test_a_new_plant_is_smaller_than_its_established_neighbours(self):
        """The whole visible point of the feature."""
        self.assertLess(_state(_TREE, 12, planted_year=12)["height_m"],
                        _state(_TREE, 12)["height_m"])

    def test_before_it_went_in_it_is_as_it_came(self):
        """Viewing a year before the plant went in: the size it was sold at,
        never a summer nought, which means fully grown."""
        for plant in (_TREE, _SHRUB, _HERB):
            self.assertEqual(summers_standing(5, 12), 1)
            self.assertEqual(_state(plant, 5, planted_year=12)["height_m"],
                             _state(plant, 1)["height_m"])

    def test_a_flower_planted_this_year_is_a_first_summers_flower(self):
        """Until V4.99 it was aged nought in the year on show, which is fully
        grown, and shrank the year after."""
        sizes = [_state(_HERB, y, planted_year=12)["height_m"]
                 for y in (12, 13, 14)]
        self.assertEqual(sizes, sorted(sizes))
        self.assertLess(sizes[0], sizes[-1])

    def test_the_same_age_drives_growth_spread_and_succession(self):
        """One age for all three time-varying properties. Feeding two of them
        the design's age and one the plant's would put a young plant in an old
        plant's succession arc."""
        spreader = dict(_HERB, spread_habit="aggressive_rhizomatous")
        young = _state(spreader, 20, planted_year=20)
        old = _state(spreader, 20)
        self.assertLess(young["spread_factor"], old["spread_factor"])
        self.assertEqual((young["patch"], old["patch"]), (0.0, 1.0))


class TestWhichSummerIsItsFirst(unittest.TestCase):

    def test_a_date_of_its_own(self):
        self.assertEqual(first_summer({"planted_year": 12}), 12)
        self.assertIsNone(first_summer({}))
        self.assertIsNone(first_summer({"planted_year": None}))

    def test_a_plan_spread_over_years_says_it_by_its_stage(self):
        """``set_stage_years`` writes the year before the stage as the planting
        year (V4.22), so the stage is read first: a plant that goes in in year
        3 has its first summer in year 3, not in year 2."""
        self.assertEqual(first_summer({"planted_year": 2, "stage_year": 3}), 3)


class TestItRoundTrips(unittest.TestCase):
    """planted_year is project data — it must survive a save/load."""

    def test_it_survives_the_geojson_feature(self):
        from src.project_store import (plant_feature, plant_record_from_feature)
        rec = {"plant_id": 7, "common_name": "Aspen",
               "lat": 51.0, "lng": -114.0, "planted_year": 12}
        back = plant_record_from_feature(plant_feature(dict(rec)))
        self.assertEqual(back["planted_year"], 12)

    def test_the_store_stamps_it_and_keeps_the_two_views_in_step(self):
        from src.project_store import ProjectStore
        store = ProjectStore({"type": "FeatureCollection", "features": []})
        store.add_plant(7, "Aspen", 51.0, -114.0, planted_year=12)
        self.assertEqual(store.placed_plants[0]["planted_year"], 12)
        self.assertEqual(store.check_consistency(), [])

    def test_omitting_it_leaves_no_trace(self):
        """An undated plant must not acquire a key at all — a `planted_year:
        null` in the feature would be a second way to say 'absent'."""
        from src.project_store import ProjectStore, plant_feature
        store = ProjectStore({"type": "FeatureCollection", "features": []})
        store.add_plant(7, "Aspen", 51.0, -114.0)
        self.assertNotIn("planted_year", store.placed_plants[0])
        self.assertNotIn("planted_year",
                         store.features[0]["properties"])

    def test_redo_restores_the_date_rather_than_re_stamping_it(self):
        """A plant put back by an undo is the same plant. Re-dating it would
        make it younger every time the user changed their mind."""
        from src.project_store import ProjectStore
        store = ProjectStore({"type": "FeatureCollection", "features": []})
        rec = store.add_plant(7, "Aspen", 51.0, -114.0, planted_year=4)
        fid = rec["feature_id"]
        store.remove_plant(7, 51.0, -114.0, feature_id=fid)
        store.add_plant(7, "Aspen", 51.0, -114.0,
                        feature_id=fid, planted_year=4)
        self.assertEqual(store.placed_plants[0]["planted_year"], 4)
        self.assertEqual(store.placed_plants[0]["feature_id"], fid)


class TestTheSceneCarriesIt(unittest.TestCase):

    def test_no_plant_is_drawn_at_the_designs_age_by_accident(self):
        """Read as text: exercising build_scene needs the catalogue, and the
        thing worth pinning is the wiring — a ``plant_3d_state`` call that
        forgot the kwarg would silently ignore every planting date.

        The rule is precise rather than blanket, because there are two honest
        ways to give a plant its own age and ``scene_contract`` uses both:

        * **placed plants** pass the design's ``year`` plus ``planted_year``,
          and :func:`summers_standing` resolves the two;
        * **regeneration recruits** pass their own age directly
          (``int(rc["age"]) + 1``) — a self-seeded volunteer really did come
          from seed, so it needs no nursery age and no planting date.

        What must never appear is a call passing the bare ``year`` with no
        planting date: that is a placed plant drawn at the design's age.
        """
        import ast
        import pathlib
        src = (pathlib.Path(__file__).resolve().parent.parent
               / "src" / "scene_contract.py").read_text(encoding="utf-8")
        calls = [n for n in ast.walk(ast.parse(src))
                 if isinstance(n, ast.Call)
                 and getattr(n.func, "id", "") == "plant_3d_state"]
        self.assertTrue(calls, "scene_contract no longer calls plant_3d_state")
        for call in calls:
            age_arg = call.args[3] if len(call.args) > 3 else None
            passes_bare_year = (isinstance(age_arg, ast.Name)
                                and age_arg.id == "year")
            has_planted = "planted_year" in [kw.arg for kw in call.keywords]
            self.assertFalse(
                passes_bare_year and not has_planted,
                f"plant_3d_state at line {call.lineno} draws a placed plant at "
                f"the design's age — it needs planted_year=")

    def test_the_sandbox_stamps_what_it_plants(self):
        import ast
        import pathlib
        src = (pathlib.Path(__file__).resolve().parent.parent
               / "src" / "reference_edit_flow.py").read_text(encoding="utf-8")
        fn = next(n for n in ast.walk(ast.parse(src))
                  if isinstance(n, ast.FunctionDef)
                  and n.name == "on_plant_requested")
        self.assertIn("planted_year", ast.dump(fn))


if __name__ == "__main__":
    unittest.main()
