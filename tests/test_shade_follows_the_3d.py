"""
tests/test_shade_follows_the_3d.py — what the map's shade counts (V3.81, F293).

The owner (V3.77): the map's shade and the 3D disagreed. A shrub under 2 m
grown cast nothing on the map and a shadow in 3D; a snag, a bee hotel, a rain
barrel cast nothing on the map, because the objects' catalogue gave them no
height; and the design's own plants were always counted fully grown. The
owner's D6: the design's plants count **at the year the 3D view shows**, the
fifth summer when it is not open, and the words say which.

These hold: one height for an object, read by the map's shade and drawn by the
3D (the model's own); the design's trees and shrubs from 1 m, herbaceous plants
never; the plants sized as the 3D sizes them at a year; Plan My Yard still
reading them fully grown; and the year coming from the 3D window.
"""

import json
import math
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from src import scene_structures, shade  # noqa: E402

_ROOT = Path(__file__).resolve().parent.parent
_LAT, _LNG = 53.5, -113.5
_KX = 111320.0 * math.cos(math.radians(_LAT))

_PLANTS = {
    1: {"plant_type": "shrub", "mature_height_meters": 1.5,
        "mature_canopy_m": 1.2, "years_to_maturity": 5,
        "growth_curve": "steady", "deciduous_evergreen": "deciduous"},
    2: {"plant_type": "wildflower", "mature_height_meters": 2.5,
        "mature_canopy_m": 1.0, "years_to_maturity": 2,
        "growth_curve": "steady", "deciduous_evergreen": "herbaceous"},
    3: {"plant_type": "tree", "mature_height_meters": 15.0,
        "mature_canopy_m": 8.0, "years_to_maturity": 25,
        "growth_curve": "steady", "deciduous_evergreen": "deciduous"},
    4: {"plant_type": "shrub", "mature_height_meters": 0.6,
        "mature_canopy_m": 0.8, "years_to_maturity": 3,
        "growth_curve": "steady", "deciduous_evergreen": "deciduous"},
}


def _plant(pid, east=0.0):
    return {"type": "Feature",
            "geometry": {"type": "Point",
                         "coordinates": [_LNG + east / _KX, _LAT]},
            "properties": {"element_type": "plant", "plant_id": pid}}


def _object(sid, size, east=0.0, **extra):
    sd = {"id": sid, "size_m": size}
    sd.update(extra)
    return {"type": "Feature",
            "geometry": {"type": "Point",
                         "coordinates": [_LNG + east / _KX, _LAT]},
            "properties": {"element_type": "structure", "struct_id": sid,
                           "struct_def": sd}}


def _casters(*features, **kw):
    return shade.casters_from_project({"features": list(features)},
                                      get_plant=_PLANTS.get, **kw)


class OneHeightForAnObject(unittest.TestCase):
    def _manifest(self):
        return json.loads((_ROOT / "html" / "assets" / "models"
                           / "manifest.json").read_text(encoding="utf-8")
                          )["structures"]

    def test_the_height_is_the_model_s(self):
        spec = self._manifest()
        for sid in ("snag", "bee_hotel", "rain_barrel", "compost_bin"):
            props = _object(sid, spec[sid]["size_m"])["properties"]
            self.assertAlmostEqual(scene_structures.drawn_height(props),
                                   spec[sid]["height_m"], places=3)

    def test_a_uniform_model_grows_with_its_size_as_the_3d_scales_it(self):
        spec = self._manifest()["snag"]
        self.assertEqual(spec["scale_mode"], "uniform")
        props = _object("snag", spec["size_m"] * 2)["properties"]
        self.assertAlmostEqual(scene_structures.drawn_height(props),
                               spec["height_m"] * 2, places=3)
        # A footprint model keeps its authored height (09-models.js).
        fp = self._manifest()["raised_bed"]
        self.assertEqual(fp["scale_mode"], "footprint")
        props = _object("raised_bed", fp["size_m"] * 2)["properties"]
        self.assertAlmostEqual(scene_structures.drawn_height(props),
                               fp["height_m"], places=3)
        # What the viewer draws itself casts at its own height (V4.29): the
        # fire pit's grate post, a bench's back, at any size.
        for sid, spec in scene_structures.VIEWER_DRAWN.items():
            props = _object(sid, spec["size_m"] * 1.5)["properties"]
            self.assertAlmostEqual(scene_structures.drawn_height(props),
                                   spec["height_m"], places=3)

    def test_objects_a_metre_tall_cast_at_that_height(self):
        got = _casters(_object("snag", 1.0), _object("bee_hotel", 0.6, 5),
                       _object("fire_pit", 2.0, 10),
                       _object("native_bee_log", 1.2, 15))
        self.assertEqual(sorted(round(c["height_m"], 2) for c in got),
                         [1.6, 3.5])
        for c in got:
            self.assertEqual(c["kind"], "building")
            self.assertTrue(c.get("footprint"))

    def test_an_object_on_a_wall_is_the_building_s(self):
        self.assertEqual(_casters(_object("door", 1.2, on_wall=True)), [])

    def test_the_shadow_is_cast_from_the_outline_the_map_draws(self):
        from src import yard_kinds
        feat = _object("bee_hotel", 0.6)
        feat["properties"]["bearing_deg"] = 45.0
        (c,) = _casters(feat)
        self.assertEqual(c["footprint"], yard_kinds.footprint_ring(feat))


class TheDesignsPlants(unittest.TestCase):
    def test_woody_plants_from_a_metre_herbaceous_never(self):
        got = _casters(_plant(1), _plant(2, 5), _plant(4, 10))
        self.assertEqual([round(c["height_m"], 1) for c in got], [1.5])
        self.assertEqual(got[0]["foliage"], "deciduous")

    def test_fully_grown_unless_a_year_is_given(self):
        (grown,) = _casters(_plant(3))
        self.assertEqual(grown["height_m"], 15.0)
        (young,) = _casters(_plant(3), plants_year=5)
        self.assertLess(young["height_m"], 15.0)
        from src.scene3d import plant_3d_state
        st = plant_3d_state(_PLANTS[3], _LAT, _LNG, 5)
        self.assertAlmostEqual(young["height_m"], st["height_m"], places=3)
        self.assertAlmostEqual(young["radius_m"], st["canopy_m"] / 2,
                               places=3)
        (zero,) = _casters(_plant(3), plants_year=0)
        self.assertAlmostEqual(zero["height_m"], 15.0, places=3)

    def test_a_shrub_too_small_that_year_casts_nothing_yet(self):
        self.assertEqual(_casters(_plant(1), plants_year=1), [])
        self.assertEqual(len(_casters(_plant(1))), 1)

    def test_plan_my_yard_reads_them_fully_grown(self):
        """It plans for the long run: ``_zone_context`` passes no year."""
        src = (_ROOT / "src" / "llm_design.py").read_text(encoding="utf-8")
        # Since V4.38 (F296) what is drawn casts too, still with no year
        # (tests/test_zones_see_the_lot.py spies on the call itself).
        self.assertIn('shade.shade_grid_for_design({"features": drawn}, elev)',
                      src)

    def test_the_words(self):
        self.assertEqual(shade.plants_year_words(5),
                         "your trees and shrubs as they will be in the fifth "
                         "summer")
        self.assertIn("fully grown", shade.plants_year_words(0))
        self.assertIn("the 3D window's year",
                      shade.plants_year_words(3, from_3d=True))


class TheYearComesFromThe3D(unittest.TestCase):
    class _Win:
        def __init__(self, year, visible=True):
            self._visible = visible

            class _S:
                def value(self_inner):
                    return year
            self._year = _S()

        def isVisible(self):
            return self._visible

    class _Main:
        pass

    def test_the_fifth_summer_with_no_window(self):
        from src.follow_design import shade_plants_year
        self.assertEqual(shade_plants_year(self._Main()), (5, False))

    def test_the_window_s_year_while_it_is_open(self):
        from src.follow_design import shade_plants_year
        main = self._Main()
        main._scene3d_window = self._Win(10)
        self.assertEqual(shade_plants_year(main), (10, True))
        main._scene3d_window = self._Win(10, visible=False)
        self.assertEqual(shade_plants_year(main), (5, False))

    def test_every_map_shade_request_passes_it(self):
        src = (_ROOT / "src" / "controllers" / "map_events.py").read_text(
            encoding="utf-8")
        self.assertEqual(src.count("plants_year="), 3)
        self.assertIn("shade_plants_year(self._main)", src)

    def test_the_3d_window_tells_the_map(self):
        src = (_ROOT / "src" / "scene3d_window.py").read_text(
            encoding="utf-8")
        self.assertIn("follow_design.watch_3d_year(main, win)", src)


class TheTimelineCountsObjects(unittest.TestCase):
    def test_a_snag_is_a_fixed_caster(self):
        from src.succession_engine import static_casters_from_project
        got = static_casters_from_project(
            {"features": [_object("snag", 1.0), _plant(3, 5)]})
        self.assertEqual([round(c["height_m"], 1) for c in got], [3.5])


if __name__ == "__main__":
    unittest.main()


class APlanSurvivesItsOwnObjects(unittest.TestCase):
    """Once objects cast (V3.81), a plan's own bee hotel can shade a plant:
    the back yard's objects are seated clear of plants already there, and the
    shade fit counts the plan's objects and looks again at what it swapped."""

    def test_objects_are_seated_clear_of_plants_already_there(self):
        from src.llm_design import _seat_structures

        class _Plan:
            def __init__(self):
                self.placed_plants = []
                self.seated = []

            def place_structure(self, sid, lat, lng):
                self.seated.append((sid, lat, lng))

        ky, kx = 111320.0, _KX
        ring = [[_LAT, _LNG], [_LAT, _LNG + 6 / kx],
                [_LAT + 6 / ky, _LNG + 6 / kx], [_LAT + 6 / ky, _LNG]]
        # Plants already over the west half: the open ground is the east.
        before = []
        for e in (0.5, 1.5, 2.5):
            for n in (0.5, 1.5, 2.5, 3.5, 4.5, 5.5):
                f = _plant(1, east=e)
                f["geometry"]["coordinates"][1] = _LAT + n / ky
                before.append(f)
        plan = _Plan()
        _seat_structures(plan, ("bee_hotel",), ring, [], [], before)
        (_sid, lat, lng), = plan.seated
        nearest = min(math.hypot((lat - f["geometry"]["coordinates"][1]) * ky,
                                 (lng - f["geometry"]["coordinates"][0]) * kx)
                      for f in before)
        self.assertGreaterEqual(nearest, 2.5)
        # Without them, nothing was taken and the first cell won.
        plan = _Plan()
        _seat_structures(plan, ("bee_hotel",), ring, [], [], [])
        self.assertEqual(len(plan.seated), 1)

    def test_the_fit_counts_the_plan_s_own_objects(self):
        src = (_ROOT / "src" / "plan_shade.py").read_text(encoding="utf-8")
        self.assertIn('"element_type") == "structure"]', src)
        from src import plan_shade
        self.assertGreaterEqual(plan_shade.PASSES, 2)
