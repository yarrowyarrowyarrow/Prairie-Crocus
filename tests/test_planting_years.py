"""
tests/test_planting_years.py — a design planted over several years (V4.37,
F378).

The owner, 19 December 2026: "Desperately need an option that takes a design
and spreads the planting/placement of elements over the course of X years.
Currently the design is all planted on year 1." These hold the rule
(``src/planting_years.py``: what is built and every tree first, then place by
place, the slowest to grow in first, whole places, about the same number each
year), what it writes and takes away through the store, the table read back
from the design, the design as it stands in a year and the 3D scene made from
it, the page's flow with one undo step each, and, on the real map page in
headless Chromium (``html/turn_probe.html``), a year picked and a selection
named.
"""

import contextlib
import json
import math
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import planting_years as py  # noqa: E402
from src.project_store import ProjectStore  # noqa: E402
from tests._support import qapp  # noqa: E402

_ROOT = Path(__file__).resolve().parent.parent
_LAT, _LNG = 53.5461, -113.4938
_KX = 111320.0 * math.cos(math.radians(_LAT))

#: A catalogue of five: a tree, a shrub, two flowers and a spreader.
_PLANTS = {
    1: {"id": 1, "common_name": "Trembling Aspen", "plant_type": "tree",
        "years_to_maturity": 20, "mature_height_meters": 12.0},
    2: {"id": 2, "common_name": "Saskatoon", "plant_type": "shrub",
        "years_to_maturity": 6, "mature_height_meters": 3.0},
    3: {"id": 3, "common_name": "Wild Bergamot", "plant_type": "herb",
        "years_to_maturity": 2, "mature_height_meters": 0.9},
    4: {"id": 4, "common_name": "Blue Grama", "plant_type": "grass",
        "years_to_maturity": 3, "mature_height_meters": 0.4},
    5: {"id": 5, "common_name": "Wild Strawberry", "plant_type": "groundcover",
        "years_to_maturity": 1, "spread_habit": "aggressive_rhizomatous",
        "mature_height_meters": 0.1},
}


def _at(east, north):
    return _LAT + north / 111320.0, _LNG + east / _KX


def _area(shape_id, label, east, north, half=4.0, **props):
    ring = []
    for de, dn in ((-half, -half), (half, -half), (half, half), (-half, half),
                   (-half, -half)):
        lat, lng = _at(east + de, north + dn)
        ring.append([lng, lat])
    base = {"element_type": "custom_shape", "shape_id": shape_id,
            "label": label, "kind": "bed", "shape_type": "Garden Bed"}
    base.update(props)
    return {"type": "Feature", "properties": base,
            "geometry": {"type": "Polygon", "coordinates": [ring]}}


def _design(*, areas=True):
    """Three places 20 m apart (a woodland of shrubs with a tree, a meadow
    of grass, a border of flowers), a path, a bench, and two strawberries in
    no area."""
    project = {"type": "FeatureCollection", "properties": {}, "features": []}
    if areas:
        project["features"] += [
            _area("woods", "Woodland edge", 0.0, 0.0),
            _area("meadow", "Meadow", 20.0, 0.0),
            _area("border", "Border", 40.0, 0.0),
            _area("border2", "Border", 40.0, 20.0),
            _area("path", "Walk", 20.0, 20.0, kind="path",
                  shape_type="Pathway"),
            _area("raised", "Vegetables", 0.0, 20.0, raised_cm=60),
        ]
        lat, lng = _at(20.0, 30.0)
        project["features"].append({
            "type": "Feature", "geometry": {"type": "Point",
                                            "coordinates": [lng, lat]},
            "properties": {"element_type": "structure", "struct_id": "bench",
                           "name": "Bench"}})
    store = ProjectStore(project)

    def put(pid, east, north):
        lat, lng = _at(east, north)
        store.add_plant(pid, _PLANTS[pid]["common_name"], lat, lng)

    put(1, 0.0, 0.0)                                   # the tree, in the woods
    for i in range(10):
        put(2, -3.0 + 0.6 * i, 2.0)                    # 10 shrubs, the woods
    for i in range(12):
        put(4, 17.0 + 0.5 * i, 0.0)                    # 12 grasses, the meadow
    for i in range(6):
        put(3, 38.0 + 0.5 * i, 0.0)                    # 6 flowers, the border
    for i in range(4):
        put(3, 38.0 + 0.5 * i, 20.0)                   # 4 more, its other piece
    put(1, 41.0, 21.0)                                 # a tree in the border
    put(5, 80.0, 0.0)                                  # two in no area
    put(5, 81.0, 0.0)
    return project, store


def _years(project):
    return [py.stage_of(f["properties"]) for f in project["features"]
            if f["properties"].get("element_type") == "plant"]


def _names(project):
    return [f["properties"]["common_name"] for f in project["features"]
            if f["properties"].get("element_type") == "plant"]


class TheRule(unittest.TestCase):

    def setUp(self):
        self.project, self.store = _design()
        self.plan = py.split(self.project, 3, get_plant=_PLANTS.get)

    def _year_of(self, name):
        years = {self.plan.plant_years[id(f)]
                 for f in self.project["features"]
                 if f["properties"].get("common_name") == name}
        return sorted(years)

    def test_every_tree_goes_in_in_year_one(self):
        self.assertEqual(self._year_of("Trembling Aspen"), [1])

    def test_the_slowest_place_first(self):
        # The woods (shrubs, six years) before the meadow (three) before the
        # border (two) and the strawberries (one).
        self.assertEqual(self.plan.place_years["Woodland edge"], 1)
        self.assertLessEqual(self.plan.place_years["Meadow"],
                             self.plan.place_years["Border"])
        self.assertLess(self.plan.place_years["Woodland edge"],
                        self.plan.place_years["Border"])

    def test_a_place_is_never_split(self):
        """Both pieces of the Border, 20 m apart, go in together."""
        self.assertEqual(len(self._year_of("Wild Bergamot")), 1)
        self.assertEqual(len(self._year_of("Saskatoon")), 1)
        self.assertFalse(self.plan.by_steps)

    def test_every_plant_has_a_year(self):
        plants = [f for f in self.project["features"]
                  if f["properties"].get("element_type") == "plant"]
        self.assertEqual(len(self.plan.plant_years), len(plants))
        self.assertEqual(self.plan.years, 3)
        self.assertEqual(sorted(set(self.plan.plant_years.values())),
                         [1, 2, 3])

    def test_about_the_same_number_each_year(self):
        from collections import Counter
        n = Counter(self.plan.plant_years.values())
        # 36 plants, 2 of them trees: 10 + 12 + 12 dealt, and the trees.
        self.assertEqual((n[1], n[2], n[3]), (12, 12, 12))

    def test_nothing_is_written_by_asking(self):
        self.assertEqual(py.years_of(self.project), 0)
        self.assertEqual(set(_years(self.project)), {None})

    def test_what_stands_in_no_area_is_the_rest_of_the_yard(self):
        names = py.place_names(self.project)
        self.assertEqual(names.count(py.REST), 2)
        self.assertEqual(names.count("Border"), 11)      # ten flowers, a tree

    def test_fewer_places_than_years_splits_a_place_into_the_plans_steps(self):
        """A yard that is one bed: structure, then matrix, then fill, the
        three steps the planting plan has always printed."""
        project, _store = _design(areas=False)
        plan = py.split(project, 3, get_plant=_PLANTS.get)
        self.assertTrue(plan.by_steps)
        year = {}
        for f in project["features"]:
            year.setdefault(f["properties"]["common_name"], set()).add(
                plan.plant_years[id(f)])
        self.assertEqual(year["Trembling Aspen"], {1})
        self.assertEqual(year["Saskatoon"], {1})
        self.assertEqual(year["Wild Strawberry"], {plan.years})
        self.assertLess(max(year["Saskatoon"]), max(year["Wild Bergamot"]) + 1)
        self.assertGreater(min(year["Wild Strawberry"]),
                           max(year["Saskatoon"]))

    def test_too_few_parts_fills_fewer_years_and_says_so(self):
        project, store = _design(areas=False)
        plan = py.split(project, 10, get_plant=_PLANTS.get)
        self.assertEqual(plan.asked, 10)
        self.assertLessEqual(plan.years, 3)
        self.assertEqual(sorted(set(plan.plant_years.values())),
                         list(range(1, plan.years + 1)))
        words = py.said(plan, 36)
        self.assertIn("You asked for 10", words)

    def test_the_years_asked_for_are_kept_in_range(self):
        self.assertEqual(py.split(self.project, 0, get_plant=_PLANTS.get).asked,
                         py.MIN_YEARS)
        self.assertEqual(py.split(self.project, 99,
                                  get_plant=_PLANTS.get).asked, py.MAX_YEARS)

    def test_a_design_with_no_plants(self):
        plan = py.split({"features": []}, 3, get_plant=_PLANTS.get)
        self.assertEqual((plan.years, plan.plant_years), (1, {}))
        self.assertIn("no plants", py.said(plan, 0))


class WrittenAndTakenAway(unittest.TestCase):

    def setUp(self):
        self.project, self.store = _design()
        self.plan = py.split(self.project, 3, get_plant=_PLANTS.get)
        self.n = py.apply(self.project, self.store, self.plan)

    def test_every_plant_carries_its_year_and_the_year_before(self):
        self.assertEqual(self.n, 36)
        for f in self.project["features"]:
            props = f["properties"]
            if props.get("element_type") != "plant":
                continue
            self.assertEqual(props["planted_year"], props["stage_year"] - 1)
        self.assertEqual(py.years_of(self.project), 3)
        self.assertTrue(py.is_staged(self.project))

    def test_the_index_and_the_features_agree(self):
        self.assertEqual(self.store.check_consistency(), [])
        rec = self.store.placed_plants[0]
        self.assertEqual((rec["stage_year"], rec["planted_year"]), (1, 0))
        # And after a save and an open.
        again = ProjectStore(json.loads(json.dumps(self.project)))
        self.assertEqual([p.get("stage_year") for p in again.placed_plants],
                         [p.get("stage_year") for p in
                          self.store.placed_plants])

    def test_a_bed_goes_in_with_its_place_and_built_things_have_no_year(self):
        by_id = {f["properties"].get("shape_id"): f["properties"]
                 for f in self.project["features"]}
        self.assertNotIn("stage_year", by_id["woods"])     # year 1: from the start
        self.assertEqual(by_id["border"]["stage_year"],
                         self.plan.place_years["Border"])
        self.assertEqual(by_id["border2"]["stage_year"],
                         by_id["border"]["stage_year"])
        for built in ("path", "raised"):
            self.assertNotIn("stage_year", by_id[built], built)

    def test_all_in_one_year_takes_every_year_away(self):
        before = json.dumps(_design()[0], sort_keys=True)
        self.assertEqual(py.clear(self.project, self.store), 36)
        self.assertEqual(py.years_of(self.project), 0)
        # Byte for byte the design it was, but for the ids made fresh.
        def bare(text):
            import re
            return re.sub(r'"feature_id": "[^"]+"', '"feature_id": ""', text)
        self.assertEqual(bare(json.dumps(self.project, sort_keys=True)),
                         bare(before))
        self.assertEqual(self.store.check_consistency(), [])

    def test_a_plant_dated_another_way_keeps_its_date(self):
        """One planted in the 3D at year 12 (V2.44) is not a staged plant:
        taking the years away leaves its own."""
        lat, lng = _at(90.0, 0.0)
        self.store.add_plant(3, "Wild Bergamot", lat, lng, planted_year=12)
        py.clear(self.project, self.store)
        self.assertEqual(self.store.placed_plants[-1]["planted_year"], 12)

    def test_splitting_again_deals_again(self):
        py.apply(self.project, self.store,
                 py.split(self.project, 2, get_plant=_PLANTS.get))
        self.assertEqual(py.years_of(self.project), 2)
        self.assertEqual(sorted(set(_years(self.project))), [1, 2])


class TheTable(unittest.TestCase):

    def setUp(self):
        self.project, self.store = _design()
        py.apply(self.project, self.store,
                 py.split(self.project, 3, get_plant=_PLANTS.get))
        self.rows = py.summary(self.project, get_plant=_PLANTS.get)

    def test_a_row_a_year_and_none_when_it_is_one_year(self):
        self.assertEqual([r.year for r in self.rows], [1, 2, 3])
        project, _store = _design()
        self.assertEqual(py.summary(project, get_plant=_PLANTS.get), [])

    def test_the_rows_add_up_to_the_design(self):
        self.assertEqual(sum(r.plants for r in self.rows), 36)
        self.assertEqual(sum(r.trees for r in self.rows), 2)
        self.assertEqual(self.rows[0].trees, 2)

    def test_the_cost_is_the_overviews_and_adds_up(self):
        from src.sourcing import estimate_cost
        whole = estimate_cost(self.store.placed_plants,
                              get_plant=_PLANTS.get)
        self.assertGreater(whole[1], 0)
        self.assertAlmostEqual(sum(r.cost[0] for r in self.rows), whole[0],
                               places=1)
        self.assertAlmostEqual(sum(r.cost[1] for r in self.rows), whole[1],
                               places=1)

    def test_year_one_says_what_is_built(self):
        words = py.row_words(self.rows[0])
        self.assertTrue(words.startswith("What is built: "), words)
        for thing in ("1 path", "1 raised bed", "1 bench"):
            self.assertIn(thing, words)
        self.assertIn("2 trees", words)
        self.assertIn("Woodland edge (10)", words)
        self.assertNotIn("What is built", py.row_words(self.rows[1]))

    def test_it_is_read_from_the_design_after_a_move(self):
        lat, lng = _at(80.0, 0.0)                         # a strawberry
        payload = {"plants": {"originals": [{"plantId": 5, "lat": lat,
                                             "lng": lng}]},
                   "shapes": ["meadow"], "structures": [], "lines": []}
        self.assertEqual(py.set_years(self.project, self.store, payload, 1), 2)
        rows = py.summary(self.project, get_plant=_PLANTS.get)
        self.assertEqual(rows[0].plants, self.rows[0].plants + 1)
        self.assertEqual(sum(r.plants for r in rows), 36)

    def test_long_rows_are_cut_and_say_how_many_more(self):
        row = py.YearRow(2, plants=9, places=[(f"Place {i}", 9 - i)
                                              for i in range(7)])
        words = py.row_words(row)
        self.assertIn("Place 0 (9)", words)
        self.assertIn("3 more places", words)
        row = py.YearRow(2, places=[("A", 1)] * 5)
        self.assertIn("1 more place.", py.row_words(row))
        self.assertEqual(py.row_words(py.YearRow(4)), "Nothing new.")


class MovedByHand(unittest.TestCase):

    def setUp(self):
        self.project, self.store = _design()
        py.apply(self.project, self.store,
                 py.split(self.project, 3, get_plant=_PLANTS.get))

    def _payload(self, **over):
        lat, lng = _at(38.0, 0.0)                         # the first flower
        blat, blng = _at(20.0, 30.0)                      # the bench
        p = {"plants": {"originals": [{"plantId": 3, "lat": lat,
                                       "lng": lng}]},
             "structures": [["bench", blat, blng]],
             "shapes": ["path"], "lines": []}
        p.update(over)
        return p

    def test_a_plant_a_path_and_a_bench_to_year_two(self):
        self.assertEqual(py.set_years(self.project, self.store,
                                      self._payload(), 2), 3)
        rec = next(p for p in self.store.placed_plants
                   if p["common_name"] == "Wild Bergamot")
        self.assertEqual((rec["stage_year"], rec["planted_year"]), (2, 1))
        props = {f["properties"].get("shape_id")
                 or f["properties"].get("struct_id"): f["properties"]
                 for f in self.project["features"]
                 if f["properties"].get("element_type") != "plant"}
        self.assertEqual(props["path"]["stage_year"], 2)
        self.assertEqual(props["bench"]["stage_year"], 2)
        self.assertEqual(self.store.check_consistency(), [])

    def test_only_what_was_named(self):
        before = _years(self.project)
        py.set_years(self.project, self.store, self._payload(), 2)
        after = _years(self.project)
        self.assertEqual(sum(a != b for a, b in zip(before, after)), 1)

    def test_back_to_year_one_is_there_from_the_start(self):
        py.set_years(self.project, self.store, self._payload(), 2)
        py.set_years(self.project, self.store, self._payload(), 1)
        for f in self.project["features"]:
            props = f["properties"]
            if props.get("shape_id") == "path" or \
                    props.get("struct_id") == "bench":
                self.assertNotIn("stage_year", props)

    def test_nothing_named_moves_nothing(self):
        self.assertEqual(py.set_years(self.project, self.store, {}, 2), 0)
        self.assertEqual(py.set_years(
            self.project, self.store,
            {"plants": {"originals": []}, "shapes": ["nowhere"]}, 2), 0)

    def test_a_year_is_kept_in_range(self):
        py.set_years(self.project, self.store, self._payload(), 99)
        self.assertEqual(py.years_of(self.project), py.MAX_YEARS)

    def test_the_map_is_told_what_a_year_is(self):
        spots = py.plant_spots(self.project, 3)
        self.assertEqual(len(spots["plants"]), sum(
            1 for y in _years(self.project) if y == 3))
        self.assertTrue(set(spots["shapes"]) <= {"border", "border2",
                                                 "meadow"})
        self.assertEqual(spots["objects"], [])
        # Year 1's beds are named; its path and its bench are the whole yard.
        first = py.plant_spots(self.project, 1)
        self.assertIn("woods", first["shapes"])
        self.assertNotIn("path", first["shapes"])
        self.assertNotIn("raised", first["shapes"])


class TheDesignAsItStandsInAYear(unittest.TestCase):

    def setUp(self):
        self.project, self.store = _design()

    def test_a_design_in_one_year_is_handed_back_untouched(self):
        for year in (0, 1, 5):
            view, stage = py.present(self.project, year)
            self.assertIs(view, self.project)
            self.assertIsNone(stage)

    def test_only_what_is_in_by_then(self):
        py.apply(self.project, self.store,
                 py.split(self.project, 3, get_plant=_PLANTS.get))
        seen = []
        for year in (1, 2, 3):
            view, stage = py.present(self.project, year)
            plants = [f for f in view["features"]
                      if f["properties"].get("element_type") == "plant"]
            seen.append(len(plants))
            self.assertEqual(stage["waiting"], 36 - len(plants))
            self.assertEqual(stage["of"], 36)
            self.assertEqual((stage["years"], stage["year"]), (3, year))
            self.assertTrue(all(py.stage_of(f["properties"]) <= year
                                for f in plants))
        self.assertEqual(seen, [12, 24, 36])
        # The design itself is not changed by being looked at.
        self.assertEqual(len(self.project["features"]), 43)

    def test_fully_grown_and_later_years_hold_everything(self):
        py.apply(self.project, self.store,
                 py.split(self.project, 3, get_plant=_PLANTS.get))
        for year in (0, 3, 20):
            view, stage = py.present(self.project, year)
            self.assertIs(view, self.project)
            self.assertEqual(stage["waiting"], 0)

    def test_a_bed_is_not_there_before_its_year(self):
        py.apply(self.project, self.store,
                 py.split(self.project, 3, get_plant=_PLANTS.get))
        view, _stage = py.present(self.project, 1)
        ids = {f["properties"].get("shape_id") for f in view["features"]}
        self.assertIn("woods", ids)
        self.assertIn("path", ids)
        self.assertNotIn("border", ids)


class InThe3D(unittest.TestCase):

    def setUp(self):
        from src.scene_contract import build_scene, standing_plants
        self.build, self.standing = build_scene, standing_plants
        self.project, self.store = _design()

    def _scene(self, year):
        return self.build(self.project, year=year, get_plant=_PLANTS.get,
                          wind=False)

    def test_a_design_in_one_year_says_nothing(self):
        self.assertIsNone(self._scene(3)["stage"])

    def test_the_slider_shows_what_is_in_the_ground(self):
        py.apply(self.project, self.store,
                 py.split(self.project, 3, get_plant=_PLANTS.get))
        counts = []
        for year in (1, 2, 3, 0):
            scene = self._scene(year)
            counts.append(len([p for p in scene["plants"]
                               if p.get("plant_id") is not None]))
            self.assertEqual(scene["stage"]["year"], year)
        self.assertEqual(counts, [12, 24, 36, 36])
        self.assertEqual(self._scene(1)["stage"]["waiting"], 24)

    def test_a_plant_in_its_first_summer_is_as_big_as_any_in_theirs(self):
        """A flower that goes in in year 3 is, in the third summer, the size
        an unstaged design's flower is in the first: not full grown (which a
        plant aged nought is drawn as), and not a year behind."""
        first = self._scene(1)
        size = {p["common_name"]: p["scale_factor"] for p in first["plants"]}
        py.apply(self.project, self.store,
                 py.split(self.project, 3, get_plant=_PLANTS.get))
        year = max(py.stage_of(f["properties"])
                   for f in self.project["features"]
                   if f["properties"].get("common_name") == "Wild Bergamot")
        scene = self._scene(year)
        now = {p["common_name"]: p["scale_factor"] for p in scene["plants"]}
        self.assertEqual(now["Wild Bergamot"], size["Wild Bergamot"])
        self.assertLess(now["Wild Bergamot"], 1.0)

    def test_a_staged_tree_goes_in_as_nursery_stock(self):
        """As tall as it is sold, in its own first summer, whichever year of
        the plan that is (V4.99)."""
        from src.woody_growth import START_M
        py.apply(self.project, self.store,
                 py.split(self.project, 3, get_plant=_PLANTS.get))
        tree = next(p for p in self._scene(1)["plants"]
                    if p["common_name"] == "Trembling Aspen")
        self.assertAlmostEqual(tree["height_m"], START_M["leafy"], places=2)

    def test_the_line_over_the_picture_says_so(self):
        core = (_ROOT / "html" / "scene3d" / "01-core.js").read_text(
            encoding="utf-8")
        self.assertIn("' of planting'", core)
        self.assertIn("' still to go in'", core)
        self.assertIn("st.year <= st.years", core)


class _Bar:
    def __init__(self):
        self.said = []

    def showMessage(self, text, _ms=0):                     # noqa: N802
        self.said.append(text)


class _Persistence:
    def __init__(self):
        self.steps = []

    @contextlib.contextmanager
    def checkpoint(self, label=""):
        self.steps.append(label)
        yield


class _Map:
    def __init__(self):
        self.ran = []

    def run_js(self, js):
        self.ran.append(js)

    def clear_selection(self):
        self.ran.append("clearSelection")


class _Main:
    def __init__(self):
        self._project, self._store = _design()
        self._persistence = _Persistence()
        self._bar = _Bar()
        self.map_widget = _Map()
        self.modified = 0
        self.synced = 0

    def statusBar(self):                                    # noqa: N802
        return self._bar

    def _mark_modified(self):
        self.modified += 1

    def _sync_planning_panel(self):
        self.synced += 1


class ThePage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls._app = qapp()

    def setUp(self):
        from unittest import mock
        from src import planting_years_panel as panel
        self.panel = panel
        patch = mock.patch.object(panel, "_get_plant",
                                  return_value=_PLANTS.get)
        patch.start()
        self.addCleanup(patch.stop)
        self.main = _Main()
        self.page = panel.PlantingYears(self.main)
        self.main.planting_years_section = self.page
        self.addCleanup(self.page.deleteLater)

    def test_it_opens_on_three_years_and_no_cards(self):
        self.assertEqual(self.page.years.value(), 3)
        self.assertEqual(self.page.cards, [])
        self.assertIn("one year", self.page.status.text())
        # isHidden, not isVisible: the page itself is not on a screen here.
        self.assertTrue(self.page._move_row.isHidden())
        self.assertTrue(self.page.one_year_button.isHidden())

    def test_split_is_one_undo_step_and_draws_a_card_a_year(self):
        self.page.split_button.click()
        self.assertEqual(self.main._persistence.steps,
                         ["plant it over the years"])
        self.assertEqual((self.main.modified, self.main.synced), (1, 1))
        self.assertEqual([c[0] for c in self.page.cards], [1, 2, 3])
        self.assertIn("Split 36 plants over 3 years", self.main._bar.said[-1])
        head, body = self.page.cards[0][1].text(), self.page.cards[0][2].text()
        self.assertEqual(head, "Year 1: 12 plants of 2 kinds")
        self.assertTrue(body.startswith("About $"), body)
        self.assertIn("What is built", body)
        self.assertFalse(self.page._move_row.isHidden())
        self.assertFalse(self.page.one_year_button.isHidden())
        self.assertIn("first split", self.page.why.toolTip())

    def test_show_on_the_map_selects_that_years_plants(self):
        self.page.split_button.click()
        self.page.cards[1][3].click()
        js = self.main.map_widget.ran[-1]
        self.assertTrue(js.startswith("selectStage(JSON.parse("), js[:40])
        self.assertIn("Year 2's 12 plants are selected", self.main._bar.said[-1])

    def test_move_asks_the_map_and_the_answer_is_one_undo_step(self):
        self.page.split_button.click()
        self.page.move_year.setValue(2)
        self.page.move_button.click()
        self.assertEqual(self.main.map_widget.ran[-1], "stageSelection(2);")
        lat, lng = _at(38.0, 0.0)
        payload = {"stage_year": 2, "dlat": 0, "dlng": 0,
                   "plants": {"originals": [{"plantId": 3, "lat": lat,
                                             "lng": lng}], "moved": []},
                   "structures": [], "shapes": [], "lines": []}
        # As the map answers: through the call a drag makes.
        from src import selection_move
        n = selection_move.on_dragged(self.main, json.dumps(payload))
        self.assertEqual(n, 1)
        self.assertEqual(self.main._persistence.steps[-1],
                         "move to another year of planting")
        self.assertIn("Moved 1 thing to year 2", self.main._bar.said[-1])
        # And lets go of it (V5.13): the next box drawn for the next bed had
        # dragged this one across the yard instead.
        self.assertEqual(self.main.map_widget.ran[-1], "clearSelection")

    def test_nothing_selected_says_what_to_do(self):
        self.page.split_button.click()
        n = self.panel.on_selection_staged(
            self.main, {"stage_year": 2, "plants": {"originals": []}})
        self.assertEqual(n, 0)
        self.assertIn("Nothing is selected on the map", self.main._bar.said[-1])

    def test_all_in_one_year_takes_the_cards_away(self):
        self.page.split_button.click()
        self.page.one_year_button.click()
        self.assertEqual(self.page.cards, [])
        self.assertEqual(py.years_of(self.main._project), 0)
        self.assertEqual(self.main._persistence.steps[-1],
                         "plant it all in one year")

    def test_a_design_opened_already_split_shows_its_years(self):
        py.apply(self.main._project, self.main._store,
                 py.split(self.main._project, 2, get_plant=_PLANTS.get))
        self.page.refresh()
        self.assertEqual(len(self.page.cards), 2)
        self.assertEqual(self.page.years.value(), 2)
        # A year can be added by moving something one past the last.
        self.assertEqual(self.page.move_year.maximum(), 3)

    def test_it_is_a_section_of_over_time(self):
        """Second since V5.03: the page opens on the picture of the yard
        growing, and the years of planting are under it."""
        from src.side_panel_layout import OVER_TIME
        self.assertEqual(OVER_TIME[1], self.panel.HEADING)
        self.assertEqual(self.page.title.text(), self.panel.HEADING)


class TheExamplePark(unittest.TestCase):
    """The design the owner asked about: 2,147 plants."""

    @classmethod
    def setUpClass(cls):
        from src import onboarding
        from src.db.plants import get_plant, init_db
        init_db()
        cls.get_plant = staticmethod(get_plant)
        cls.project, _missing = onboarding.build_example_project(
            example=onboarding.example_for("ravine_park"))
        cls.store = ProjectStore(cls.project)
        cls.plan = py.split(cls.project, 3, get_plant=get_plant)
        py.apply(cls.project, cls.store, cls.plan)
        cls.rows = py.summary(cls.project, get_plant=get_plant)

    def test_three_years_of_whole_places(self):
        self.assertEqual([r.year for r in self.rows], [1, 2, 3])
        self.assertEqual(sum(r.plants for r in self.rows),
                         len(self.store.placed_plants))
        by_place = {}
        for row in self.rows:
            for name, _n in row.places:
                by_place.setdefault(name, []).append(row.year)
        self.assertTrue(all(len(v) == 1 for v in by_place.values()), by_place)
        self.assertEqual(self.rows[0].trees, sum(r.trees for r in self.rows))

    def test_no_year_is_more_than_half_the_planting(self):
        total = sum(r.plants for r in self.rows)
        for row in self.rows:
            self.assertLess(row.plants, total / 2, row.year)
            self.assertGreater(row.plants, total / 6, row.year)

    def test_the_years_costs_add_up_to_the_overviews(self):
        from src.sourcing import estimate_cost
        whole = estimate_cost(self.store.placed_plants,
                              get_plant=self.get_plant)
        self.assertAlmostEqual(sum(r.cost[0] for r in self.rows), whole[0],
                               places=0)
        self.assertAlmostEqual(sum(r.cost[1] for r in self.rows), whole[1],
                               places=0)

    def test_year_one_is_built_first(self):
        words = py.row_words(self.rows[0])
        self.assertIn("20 raised beds", words)
        self.assertIn("paths", words)


def _chromium():
    from tests.test_boundary_press import _find_chromium
    return _find_chromium()


@unittest.skipIf(_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class OnTheRealMap(unittest.TestCase):
    m = None

    @classmethod
    def setUpClass(cls):
        from tests.test_boundary_press import _run_probe
        cls.m = _run_probe("turn_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    def test_a_year_is_picked_by_where_its_plants_stand(self):
        y = self.m["years"]
        # The bergamot, the meadow it stands in and one bench: not the
        # saskatoon, and not a bed that is not on the map.
        self.assertEqual(y["picked"], 3)
        self.assertEqual(y["kinds"], ["plant", "shape", "structure"])
        self.assertEqual(y["plant"], [42])
        self.assertTrue(y["badge"])

    def test_what_is_picked_is_named_with_its_year_and_nothing_moves(self):
        y = self.m["years"]
        self.assertEqual(y["named"], 3)
        p = y["payload"]
        self.assertEqual(p["stage_year"], 2)
        self.assertEqual((p["dlat"], p["dlng"]), (0, 0))
        self.assertEqual(len(p["plants"]["originals"]), 1)
        self.assertEqual(p["plants"]["moved"], [])
        self.assertEqual(p["shapes"], ["meadow"])
        self.assertEqual(p["structures"][0][0], "bench")
        self.assertNotIn("turn", p)
        self.assertEqual(y["where"][:2], y["where"][2:])     # drawn where it was

    def test_nothing_picked_still_answers(self):
        y = self.m["years"]
        self.assertEqual((y["none"], y["none_calls"]), (0, 1))
        self.assertEqual(y["none_payload"]["stage_year"], 3)
        self.assertEqual(y["none_payload"]["plants"]["originals"], [])


if __name__ == "__main__":
    unittest.main()
