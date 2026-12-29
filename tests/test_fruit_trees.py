"""
tests/test_fruit_trees.py — the fruit trees a yard can hold (V5.21, F527;
docs/plans/V5.21-a-second-park.md).

The owner, 29 December 2026, of the park: "orchard style fruit trees (apple,
pear, plum, cherry). These fruit trees will need to be rendered properly in 3D."
How each looks is held by the models' own tests (tests/test_woody_parts.py).
Here is what a person would miss: a tree to plant starts as a young one and one
that stands already does not change; the shade, the wind and the picture of the
years go by the size it is that summer; it is on the printed plan, in the costs
and in the year's work; and a garden apple never counts as a native plant.
"""

import json
import os
import shutil
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
_TMP = temp_db()
import src.db.plants as _plants                                # noqa: E402

from src import fruit_trees as ft                              # noqa: E402
from src import region                                         # noqa: E402
from src.permadesign_api import Project, query_plants          # noqa: E402

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

LAT, LNG = 53.5461, -113.4938
#: Metres to degrees, near enough for a yard of 20 m.
DLAT, DLNG = 1 / 111320.0, 1 / 66150.0


def setUpModule():
    _plants.init_db()


def tearDownModule():
    shutil.rmtree(_TMP, ignore_errors=True)


def _yard(*trees, plants=6) -> dict:
    """A yard 20 m square with ``trees`` (properties) in a row, and some
    native flowers in front of them."""
    ring = [(LAT + n * DLAT, LNG + e * DLNG)
            for e, n in ((-10, -10), (10, -10), (10, 10), (-10, 10))]
    p = Project.create("Orchard", boundary=ring)
    pid = next(r["id"] for r in query_plants(query="Wild Bergamot"))
    for i in range(plants):
        p.place_plant(pid, LAT - 6 * DLAT, LNG + (i - 3) * DLNG)
    design = p.as_dict()
    for i, props in enumerate(trees):
        design["features"].append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [
                LNG + (i * 6 - 6) * DLNG, LAT + 3 * DLAT]},
            "properties": dict(props)})
    return design


def _standing(species: str, name: str) -> dict:
    """A tree that was there before the design."""
    return {"element_type": "existing_tree", "tree_species": species,
            "label": name, "tree_foliage": "deciduous", "height_m": 5.0,
            "canopy_radius_m": 2.0, "size_m": 4.0, "struct_id": "existing_tree"}


def _trees_in(design: dict, year: int, month: int = 7) -> list:
    from datetime import datetime

    from src.scene_contract import build_scene
    scene = build_scene(design, year=year, when=datetime(2026, month, 15, 13))
    return [p for p in scene["plants"] if p["plant_type"] == "tree"]


class TheRecords(unittest.TestCase):

    def test_the_file_passes_the_data_gate(self):
        self.assertEqual(ft.faults(), [])
        self.assertEqual([t["key"] for t in ft.trees()],
                         ["apple", "pear", "plum", "cherry"])

    def test_the_gate_sees_a_faulty_row(self):
        rows = [dict(t) for t in ft.trees()]
        rows[0]["flower_form"] = "blossom"
        rows[1]["bears_from"] = 0
        rows[2]["key"] = "cherry"
        with mock.patch.object(ft, "trees", return_value=tuple(rows)):
            said = " / ".join(ft.faults())
        for word in ("flower_form", "bears_from", "one key"):
            self.assertIn(word, said)

    def test_none_is_a_plant_of_the_catalogue(self):
        """The catalogue is of native plants since V2.80: no garden apple."""
        here = {p["scientific_name"] for p in _plants.get_all_plants()}
        self.assertFalse(here & {t["scientific_name"] for t in ft.trees()})

    def test_each_says_what_to_know_before_choosing(self):
        for rec in ft.trees():
            said = ft.needs(rec)
            self.assertIn("It bears after about", said)
            self.assertIn("poisonous to pets", said, rec["key"])
        self.assertIn("sets fruit alone", ft.needs(ft.by_key("cherry")))
        self.assertIn("only with", ft.needs(ft.by_key("apple")))

    def test_the_hardy_kinds_are_the_places_own(self):
        pack = region.default()
        self.assertEqual(ft.hardy_words(ft.by_key("apple"), pack),
                         "Hardy around Edmonton: Goodland, Norkent and "
                         "Norland.")
        elsewhere = mock.Mock(fruit_trees={}, short="Elsewhere")
        self.assertEqual(ft.hardy_words(ft.by_key("apple"), elsewhere), "")
        self.assertTrue(region.fruit_errors({"mango": ["Alphonso"]}))
        self.assertTrue(region.fruit_errors({"apple": []}))
        self.assertTrue(region.fruit_errors(["apple"]))


class ATreeToPlant(unittest.TestCase):

    def test_it_starts_young_and_grows_to_the_size_given(self):
        apple = ft.props_for("apple", 4.5, 4.0)
        sizes = [ft.size_in(apple, y) for y in (1, 3, 5, 10)]
        self.assertLess(sizes[0][0], 1.6)
        self.assertEqual(sizes, sorted(sizes))
        self.assertEqual(ft.size_in(apple, 0), (4.5, 4.0))
        later = dict(apple, stage_year=4)
        self.assertLess(ft.size_in(later, 5)[0], sizes[2][0])

    def test_in_3d_it_is_itself_at_its_age(self):
        design = _yard(ft.props_for("apple", 4.5, 4.5))
        young, = _trees_in(design, 1)
        grown, = _trees_in(design, 0)
        self.assertEqual(young["species"], "malus domestica")
        self.assertLess(young["height_m"], 0.4 * grown["height_m"])
        self.assertEqual(grown["height_m"], 4.5)
        self.assertTrue(young["yard_tree"])
        self.assertIsNone(young["plant_id"])       # nobody lifts it as a plant
        self.assertNotIn("existing", young)

    def test_it_flowers_and_fruits_when_it_is_old_enough(self):
        design = _yard(ft.props_for("apple", 4.5, 4.5))
        for year, bears in ((1, False), (3, False), (5, True), (0, True)):
            tree, = _trees_in(design, year)
            self.assertEqual(bool(tree["bloom_start"]), bears, year)
            self.assertEqual(bool(tree["fruit_start"]), bears, year)

    def test_one_that_stands_already_never_changes(self):
        design = _yard(_standing("Malus domestica", "Apple tree"))
        first, last = (_trees_in(design, y)[0] for y in (1, 0))
        self.assertEqual((first["height_m"], first["canopy_m"]), (5.0, 4.0))
        self.assertEqual(last["height_m"], 5.0)
        self.assertTrue(first["existing"])
        self.assertEqual(first["species"], "malus domestica")

    def test_its_shade_is_the_size_it_is_that_summer(self):
        from src.shade import casters_from_project
        design = _yard(ft.props_for("pear", 5.0, 3.2), plants=0)

        def tall(year):
            return casters_from_project(design, plants_year=year)[0]["height_m"]

        self.assertLess(tall(1), 2.0)
        self.assertLess(tall(1), tall(5))
        self.assertEqual(tall(0), 5.0)
        self.assertEqual(casters_from_project(design)[0]["height_m"], 5.0)

    def test_the_shade_over_the_years_grows_it_too(self):
        from src.succession_engine import (SuccessionEngine,
                                           static_casters_from_project)
        design = _yard(ft.props_for("apple", 4.5, 4.5),
                       _standing("Malus domestica", "Apple tree"))
        engine = SuccessionEngine(
            [], _plants.get_plant,
            static_casters=static_casters_from_project(design))
        statics = {bool(s["grows"]): i for i, s in enumerate(engine._statics)}
        planted, standing = statics[True], statics[False]
        self.assertLess(engine._dims("s", planted, 1)[0],
                        engine._dims("s", planted, 9)[0])
        self.assertEqual(engine._dims("s", standing, 1)[:2], (5.0, 2.0))

    def test_the_wind_goes_by_it_too(self):
        from src.wind_shadow import casters_from_project
        design = _yard(ft.props_for("apple", 4.5, 4.5), plants=0)
        young = casters_from_project(design, year=1)
        grown = casters_from_project(design, year=0)
        self.assertEqual(grown[0]["height_m"], 4.5)
        self.assertTrue(not young or young[0]["height_m"] < 2.0)


class WhatThePagesSayOfIt(unittest.TestCase):

    def test_the_picture_of_the_years_grows_it_and_counts_no_plant(self):
        from src import growth_picture as gp
        design = _yard(ft.props_for("apple", 4.5, 4.5))
        side = gp.sides_of(design)[0]
        self.assertEqual(side.blocks, ())
        early, late = gp.grown(side, 1), gp.grown(side, 12)
        self.assertEqual(len(early), 7)
        self.assertLess(gp.tallest(early), gp.tallest(late))
        self.assertIn("6 plants stand", gp.words(side, 12, late))

    def test_it_costs_and_asks_for_work(self):
        from src.maintenance_calendar import structure_care
        from src.yard_kinds import structure_defs
        design = _yard(ft.props_for("plum", 4.0, 4.0),
                       _standing("Prunus domestica", "Plum tree"))
        got = structure_defs(design)
        self.assertEqual([s["name"] for s in got], ["Plum tree"])
        self.assertEqual(got[0]["install_cost_cad"], [45, 120])
        job, = structure_care(got)
        self.assertEqual(job["month"], 3)
        self.assertIn("black knot", job["task"])

    def test_it_is_no_plant_of_the_design(self):
        from src.habitat_score import score_for_project
        from src.project_store import ProjectStore
        from src.yard_kinds import structure_defs
        said = []
        for design in (_yard(ft.props_for("apple", 4.5, 4.5)), _yard()):
            placed = ProjectStore(design).placed_plants
            self.assertEqual(len(placed), 6)
            said.append(score_for_project(placed, structure_defs(design),
                                          lat=LAT, lng=LNG))
        self.assertEqual(said[0].total, said[1].total)

    def test_the_printed_plan_names_it_and_not_a_tree_already_standing(self):
        from src.plan_drawing import build_plan_drawing
        design = _yard(ft.props_for("pear", 5.0, 3.2),
                       _standing("Malus domestica", "Apple tree"))
        plan = build_plan_drawing(design)
        self.assertEqual(plan.trees, 1)
        self.assertIn(("Pear tree", "object"),
                      [(e.name, e.what) for e in plan.key])

    def test_the_map_draws_it_as_planted_and_the_other_as_there(self):
        from src.project import project_to_map_data
        design = _yard(ft.props_for("apple", 4.5, 4.5),
                       _standing("Malus domestica", "Apple tree"))
        new, old = (s["struct_def"] for s in
                    project_to_map_data(design)["structures"])
        self.assertTrue(new["to_plant"])
        self.assertEqual((new["name"], new["size_m"]), ("Apple tree", 4.5))
        self.assertNotIn("to_plant", old)
        self.assertNotEqual(new["color"], old["color"])

    def test_it_goes_through_a_saved_file(self):
        design = _yard(ft.props_for("cherry", 4.0, 3.5))
        again = json.loads(json.dumps(design))
        self.assertEqual(ft.to_plant(again["features"][-1]["properties"])["key"],
                         "cherry")


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheRowInTheYardList(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def setUp(self):
        from src.yard_palette import YardPalette
        self.p = YardPalette()
        self.addCleanup(self.p.deleteLater)
        self.sent = []
        self.p.place_object_requested.connect(self.sent.append)
        self.assertTrue(self.p.choose("fruit_tree"))
        self.form = self.p._fruit_form

    def _take(self, key: str) -> None:
        self.form.which.setCurrentIndex(self.form.which.findData(key))

    def test_each_fruit_brings_its_own_size_and_its_own_words(self):
        for rec in ft.trees():
            self._take(rec["key"])
            self.assertEqual(self.form.height.value(),
                             rec["mature_height_meters"])
            self.assertEqual(self.form.crown.value(), rec["mature_canopy_m"])
            self.assertIn(ft.needs(rec), self.form.note.text())
            self.assertIn("Hardy around Edmonton", self.form.note.text())

    def test_the_map_places_the_one_that_is_chosen(self):
        self._take("pear")
        self.form.height.setValue(6.0)
        self.assertEqual(self.sent, [])               # nothing until asked
        self.p._on_verb()
        sd = self.sent[-1]
        self.assertEqual((sd["id"], sd["name"], sd["tree_species"]),
                         ("existing_tree", "Pear tree", "Pyrus communis"))
        self.assertEqual((sd["height_m"], sd["size_m"], sd["to_plant"]),
                         (6.0, 3.2, True))
        self.assertTrue(self.p.is_placing())
        self._take("plum")                            # and goes on with it
        self.assertEqual(self.sent[-1]["name"], "Plum tree")
        self.p.choose("bench")
        self.assertIsNone(self.p._fruit_form)


if __name__ == "__main__":
    unittest.main()
