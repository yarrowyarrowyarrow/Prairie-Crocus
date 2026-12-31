"""
tests/test_planted_areas_switch.py — the planted areas switched off the map
(V4.37, F379).

The owner, 19 December 2026, on the example park: the areas "interfere a bit
with selecting a plant as they lay over top so they should be able to be
toggled off." These hold which areas the switch takes (ground the plants
stand in, never a raised bed, a path or a patio: ``src/planted_areas.py``),
that the map is told for each area it draws, that the switch is in the View
menu and changes nothing in the design, and, on the real map page in headless
Chromium (``html/turn_probe.html``), that an area off the map is in no box and
no Select All, that one loaded while they are off stays off, and that all of
them come back.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import planted_areas  # noqa: E402
from src import yard_kinds  # noqa: E402
from tests._support import qapp  # noqa: E402


def _area(kind, **options):
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [[]]},
            "properties": yard_kinds.drawn_props(kind, **options)}


class WhichAreas(unittest.TestCase):

    def test_ground_the_plants_stand_in(self):
        for kind in ("bed", "mulch", "rock_garden"):
            self.assertTrue(planted_areas.is_planted_area(_area(kind)), kind)

    def test_never_a_raised_bed(self):
        self.assertFalse(planted_areas.is_planted_area(
            _area("bed", raised_cm=60)))
        self.assertTrue(planted_areas.is_planted_area(
            _area("bed", raised_cm=0)))

    def test_never_what_was_built_or_kept(self):
        for kind in ("path", "patio", "deck", "lawn", "pond", "building"):
            self.assertFalse(planted_areas.is_planted_area(_area(kind)), kind)

    def test_only_a_drawn_area(self):
        self.assertFalse(planted_areas.is_planted_area(
            {"properties": {"element_type": "plant"}}))
        self.assertFalse(planted_areas.is_planted_area({}))
        self.assertFalse(planted_areas.is_planted_area(
            {"properties": {"element_type": "structure",
                            "struct_id": "raised_bed"}}))

    def test_every_kind_the_table_calls_fill_is_asked_of_the_table(self):
        """The one question is yard_kinds': a kind added to the table as
        ground the plan plants is a planted area with no change here."""
        for kind in yard_kinds.KINDS:
            if kind.verb != yard_kinds.AREA or kind.struct_ids:
                continue
            want = kind.planting == yard_kinds.FILL
            self.assertEqual(planted_areas.is_planted_area(_area(kind.key)),
                             want, kind.key)


class TheMapIsTold(unittest.TestCase):

    def test_each_area_says_whether_it_is_planted(self):
        from src.project import feature_to_shape
        ring = [[-113.49, 53.54], [-113.489, 53.54], [-113.489, 53.541],
                [-113.49, 53.54]]
        for kind, options, want in (("bed", {}, True),
                                    ("bed", {"raised_cm": 90}, False),
                                    ("path", {}, False)):
            f = _area(kind, **options)
            f["geometry"]["coordinates"] = [ring]
            f["properties"]["shape_id"] = "s1"
            self.assertIs(feature_to_shape(f)["planted"], want, kind)

    def test_the_parks_areas(self):
        """The park the owner was looking at: its meadows and edges go, its
        twenty raised beds, its paths and the fire circle stay."""
        from src import onboarding
        from src.db.plants import init_db
        init_db()
        project, _missing = onboarding.build_example_project(
            example=onboarding.example_for("ravine_park"))
        gone, kept = [], []
        for f in project["features"]:
            props = f.get("properties") or {}
            if props.get("element_type") != "custom_shape":
                continue
            (gone if planted_areas.is_planted_area(f) else kept).append(
                props.get("label") or "")
        self.assertEqual(sum("Raised bed" in name for name in kept), 20)
        self.assertFalse(any("Raised bed" in name for name in gone))
        self.assertIn("Flower ring", gone)
        self.assertIn("Meadow", gone)
        self.assertIn("Fire circle", kept)
        self.assertIn("Ring path", kept)
        self.assertEqual(len(gone), 33)

    def test_the_script(self):
        from src import map_js
        self.assertEqual(map_js.set_planted_areas_visible(False),
                         "setPlantedAreasVisible(false);")
        self.assertEqual(map_js.set_planted_areas_visible(True),
                         "setPlantedAreasVisible(true);")


class TheViewMenu(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls._app = qapp()

    def _window(self):
        from PyQt6.QtWidgets import QMenu

        class _Map:
            is_ready = True
            ran = []

            def run_js(self, js):
                self.ran.append(js)

            def set_north_arrow(self, *_a): pass
            def set_scale_bar(self, *_a): pass

            class bridge:                         # noqa: N801
                class _Sig:
                    def connect(self, *_a): pass
                scale_unit_changed = _Sig()
                map_ready = _Sig()

        class _Main:
            map_widget = _Map()
        main = _Main()
        main.map_widget.ran = []
        menu = QMenu()
        self.addCleanup(menu.deleteLater)
        from src import map_furniture_flow
        map_furniture_flow.install(main, menu)
        return main, menu

    def test_it_is_in_the_view_menu_and_starts_on(self):
        main, menu = self._window()
        names = [a.text().replace("&", "") for a in menu.actions()]
        self.assertIn("Planted Areas", names)
        self.assertTrue(main._act_planted_areas.isChecked())
        self.assertEqual(main.map_widget.ran, [])

    def test_it_tells_the_map_and_nothing_else(self):
        main, _menu = self._window()
        main._act_planted_areas.setChecked(False)
        main._act_planted_areas.setChecked(True)
        self.assertEqual(main.map_widget.ran,
                         ["setPlantedAreasVisible(false);",
                          "setPlantedAreasVisible(true);"])

    def test_a_reloaded_page_is_told_again(self):
        main, _menu = self._window()
        main._act_planted_areas.setChecked(False)
        main.map_widget.ran.clear()
        from src import map_furniture_flow
        map_furniture_flow.apply(main, force=True)
        self.assertEqual(main.map_widget.ran,
                         ["setPlantedAreasVisible(false);"])


class TheOutlineButton(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls._app = qapp()

    def test_drawing_an_outline_brings_the_outlines_back(self):
        """What is being drawn is there to be seen (V5.13, F497)."""
        from src.toolbar import MainToolbar
        bar, said = MainToolbar(), []
        self.addCleanup(bar.deleteLater)
        bar.boundary_toggled.connect(said.append)
        bar._act_boundary_layer.setChecked(False)
        bar.activate_boundary_tool()
        self.assertEqual(said, [False, True])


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

    def test_only_the_planted_area_goes(self):
        a = self.m["areas"]
        self.assertEqual(a["before"], [True, True])
        self.assertEqual(a["off"], [False, True])

    def test_off_the_map_it_is_in_no_box_and_no_select_all(self):
        a = self.m["areas"]
        beds = ["alone", "bed1", "bed2", "bed3"]
        self.assertEqual(a["select_all"], beds)
        self.assertEqual(a["in_box"], beds)

    def test_one_loaded_while_they_are_off_stays_off(self):
        self.assertFalse(self.m["areas"]["loaded_off"])

    def test_they_all_come_back(self):
        self.assertEqual(self.m["areas"]["on_again"], [True, True, True])

    # ── the outlines (V5.13, F497) ───────────────────────────────────────────
    # The owner, on the example park: "there are also smaller boundary outlines
    # that I would like to be able to toggle off in the same way."

    def test_outline_takes_off_every_line_and_no_colour(self):
        """A bed's and a meadow's go with the yard's. A house is its walls,
        and what is filled too faintly to see keeps its line."""
        m = self.m["lines"]
        self.assertEqual(m["on"], [True] * 4)
        self.assertEqual(m["yard_on"], [True] * 3)
        self.assertEqual(m["off"], [False, False, True, True])
        self.assertEqual(m["yard_off"], [False] * 3)
        self.assertEqual(m["colour_stays"], [True, 0.25])

    def test_what_is_picked_or_moved_shows_its_line(self):
        m = self.m["lines"]
        self.assertEqual(m["picked"], [True, "#fdd835", False])
        self.assertFalse(m["let_go"])
        self.assertTrue(m["corners"])
        self.assertFalse(m["corners_done"])

    def test_they_stay_off_when_the_design_is_drawn_again(self):
        """Until V5.13 an undo drew the yard's outline back while the button
        said it was off."""
        m = self.m["lines"]
        self.assertEqual(m["redrawn"], [False, False])
        self.assertEqual(m["yard_redrawn"], [False] * 3)
        self.assertEqual(m["back"], [True, True])
        self.assertEqual(m["yard_back"], [True] * 3)


if __name__ == "__main__":
    unittest.main()
