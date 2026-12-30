"""
tests/test_move_selection.py — a drag moves everything selected (V3.85, F279).

The V3.69 tester (item 5): "Can't select all items for moving around such as
water feature, brush pile." The owner (V3.77, item 6): fences, hedges and walls
selectable, movable and editable like everything else, and the map's notes
were not selectable. These hold, in Python, what one drag writes into the
design (every kind, the plants through the store, one undo step, the words for
what stayed) and a line's new corners; and in the real map page in headless
Chromium (``html/move_probe.html``), that a press on the pond or on a plant
moves every kind by the same amount and leaves a building, a tree already
there, a door and the lot line, that plants alone keep their own call, that a
drawn area moves only once picked, that a note is picked, boxed, deleted and
its own drag reaches Python, and that a line's corners move.
"""

import contextlib
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import selection_move as sm  # noqa: E402
from src.project_store import ProjectStore  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _point(props, lat, lng):
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Point", "coordinates": [lng, lat]}}


def _design():
    ring = [[-113.49, 53.54], [-113.489, 53.54], [-113.489, 53.541],
            [-113.49, 53.54]]
    return {"type": "FeatureCollection", "properties": {}, "features": [
        _point({"element_type": "plant", "plant_id": 7, "common_name": "Aster",
                "feature_id": "p1"}, 53.5405, -113.4895),
        _point({"element_type": "structure", "struct_id": "pond",
                "name": "Pond"}, 53.5402, -113.4898),
        _point({"element_type": "existing_tree", "struct_id": "existing_tree"},
               53.5408, -113.4892),
        {"type": "Feature", "geometry": {"type": "Polygon",
                                         "coordinates": [ring]},
         "properties": {"element_type": "custom_shape", "shape_id": "path1",
                        "centre_line": [[53.5401, -113.4899],
                                        [53.5401, -113.4891]]}},
        {"type": "Feature", "geometry": {"type": "Polygon",
                                         "coordinates": [ring]},
         "properties": {"element_type": "canopy_footprint",
                        "shape_id": "house", "cast_shade": True}},
        {"type": "Feature", "geometry": {
            "type": "LineString",
            "coordinates": [[-113.4899, 53.5404], [-113.4891, 53.5404]]},
         "properties": {"element_type": "hedgerow", "hedge_id": "fence1",
                        "length_m": 53.0}},
        {"type": "Feature", "geometry": {
            "type": "LineString",
            "coordinates": [[-113.4899, 53.5403], [-113.4895, 53.5403]]},
         "properties": {"element_type": "measurement",
                        "measurement_id": "m1"}},
        _point({"element_type": "annotation", "annotation_id": "n1",
                "text": "Wet here"}, 53.5406, -113.4893),
    ]}


D_LAT, D_LNG = 0.0001, -0.0002


def _payload(**over):
    p = {"dlat": D_LAT, "dlng": D_LNG,
         "plants": {"originals": [{"markerId": "a", "plantId": 7,
                                   "lat": 53.5405, "lng": -113.4895}],
                    "moved": [{"markerId": "a", "plantId": 7,
                               "lat": 53.5405 + D_LAT,
                               "lng": -113.4895 + D_LNG}]},
         "structures": [["pond", 53.5402, -113.4898]], "shapes": ["path1"],
         "lines": ["fence1"], "measurements": ["m1"], "notes": ["n1"],
         "stayed": {"building": 1, "tree": 1, "boundary": 0, "wall": []}}
    p.update(over)
    return p


def _by(project, key, value):
    return next(f for f in project["features"]
                if f["properties"].get(key) == value)


class WhatOneDragWrites(unittest.TestCase):
    def setUp(self):
        self.project = _design()
        self.store = ProjectStore(self.project)
        self.moved = sm.apply_drag(self.project, self.store, _payload())

    def test_every_kind_it_names_moves_by_the_same_amount(self):
        self.assertEqual(self.moved, 6)
        pond = _by(self.project, "struct_id", "pond")["geometry"]["coordinates"]
        self.assertAlmostEqual(pond[1], 53.5402 + D_LAT)
        self.assertAlmostEqual(pond[0], -113.4898 + D_LNG)
        fence = _by(self.project, "hedge_id", "fence1")
        self.assertAlmostEqual(fence["geometry"]["coordinates"][0][0],
                               -113.4899 + D_LNG)
        note = _by(self.project, "annotation_id", "n1")["geometry"]
        self.assertAlmostEqual(note["coordinates"][1], 53.5406 + D_LAT)
        m1 = _by(self.project, "measurement_id", "m1")["geometry"]
        self.assertAlmostEqual(m1["coordinates"][1][1], 53.5403 + D_LAT)

    def test_a_path_drawn_as_a_line_keeps_its_middle_with_it(self):
        path = _by(self.project, "shape_id", "path1")["properties"]
        self.assertAlmostEqual(path["centre_line"][0][0], 53.5401 + D_LAT)
        self.assertAlmostEqual(path["centre_line"][0][1], -113.4899 + D_LNG)

    def test_the_plants_go_through_the_store(self):
        plant = _by(self.project, "element_type", "plant")
        self.assertAlmostEqual(plant["geometry"]["coordinates"][1],
                               53.5405 + D_LAT)
        self.assertEqual(len(self.store.placed_plants), 1)
        self.assertAlmostEqual(self.store.placed_plants[0]["lat"],
                               53.5405 + D_LAT)

    def test_what_the_map_left_is_not_touched(self):
        fresh = _design()
        for key, value in (("shape_id", "house"),
                           ("element_type", "existing_tree")):
            self.assertEqual(_by(self.project, key, value)["geometry"],
                             _by(fresh, key, value)["geometry"])

    def test_a_drag_that_went_nowhere_writes_nothing(self):
        project = _design()
        n = sm.apply_drag(project, ProjectStore(project),
                          _payload(dlat=0, dlng=0, plants={}))
        self.assertEqual(n, 0)
        self.assertEqual(project, _design())


class TheWords(unittest.TestCase):
    def test_what_stayed_and_why(self):
        self.assertEqual(
            sm.moved_words(5, {"building": 1, "tree": 2, "boundary": 1,
                               "wall": ["Door"]}),
            "Moved 5 things. The building, 2 trees, the lot line and the door "
            "stay where they are: they mark what is really there. Move one on "
            "its own if it is out of place.")
        self.assertEqual(sm.stayed_words({"tree": 1}),
                         "The tree stays where it is: it marks what is "
                         "really there. Move it on its own if it is out of "
                         "place.")

    def test_nothing_stayed_says_only_what_moved(self):
        self.assertEqual(sm.moved_words(1, {}), "Moved 1 thing.")
        self.assertEqual(sm.stayed_words(None), "")


class ALinesCorners(unittest.TestCase):
    def test_its_geometry_and_length_follow(self):
        project = _design()
        pts = [[53.5404, -113.4899], [53.5410, -113.4899]]
        self.assertTrue(sm.set_line_corners(project, "fence1", pts))
        fence = _by(project, "hedge_id", "fence1")
        self.assertEqual(fence["geometry"]["coordinates"],
                         [[-113.4899, 53.5404], [-113.4899, 53.541]])
        self.assertAlmostEqual(fence["properties"]["length_m"], 66.8, delta=0.3)

    def test_an_unknown_line_or_one_point_changes_nothing(self):
        project = _design()
        self.assertFalse(sm.set_line_corners(project, "nope", [[1, 2], [3, 4]]))
        self.assertFalse(sm.set_line_corners(project, "fence1", [[1, 2]]))
        self.assertEqual(project, _design())


class _Bar:
    def __init__(self):
        self.said = []

    def showMessage(self, text, _ms=0):
        self.said.append(text)


class _Persistence:
    def __init__(self):
        self.steps = 0

    @contextlib.contextmanager
    def checkpoint(self, _label=""):
        self.steps += 1
        yield


class _Main:
    def __init__(self):
        self._project = _design()
        self._placed_plants = ProjectStore(self._project).placed_plants
        self._persistence = _Persistence()
        self._bar = _Bar()
        self.modified = 0

    def statusBar(self):
        return self._bar

    def _mark_modified(self):
        self.modified += 1

    def _sync_planning_panel(self):
        pass


class TheWindowsSide(unittest.TestCase):
    def test_one_drag_is_one_undo_step_and_says_what_stayed(self):
        import json
        main = _Main()
        n = sm.on_dragged(main, json.dumps(_payload()))
        self.assertEqual(n, 6)
        self.assertEqual(main._persistence.steps, 1)
        self.assertEqual(main.modified, 1)
        self.assertIn("The building and the tree stay where they are",
                      main._bar.said[-1])

    def test_corners_are_one_step_too(self):
        import json
        main = _Main()
        self.assertTrue(sm.on_line_corners(
            main, "fence1", json.dumps([[53.5404, -113.4899],
                                        [53.5404, -113.4880]])))
        self.assertEqual(main._persistence.steps, 1)

    def test_the_bridge_and_the_window_carry_it(self):
        with open(os.path.join(ROOT, "src", "map_widget.py"),
                  encoding="utf-8") as fh:
            widget = fh.read()
        with open(os.path.join(ROOT, "src", "app.py"), encoding="utf-8") as fh:
            app = fh.read()
        for name in ("onSelectionDragged", "onLineGeomChanged"):
            self.assertIn(f"def {name}(", widget)
        self.assertIn("selection_move.on_dragged(self, p)", app)
        self.assertIn("selection_move.on_line_corners(self, i, p)", app)


from tests.test_scene3d_render import _find_chromium  # noqa: E402


@unittest.skipIf(_find_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class OnTheRealMap(unittest.TestCase):
    m = None

    @classmethod
    def setUpClass(cls):
        from tests.test_boundary_press import _run_probe
        cls.m = _run_probe("move_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    def _moved_together(self, case, along):
        before, after = self.m[case]["before"], self.m[case]["after"]
        i = 1 if along == "lng" else 0
        shift = after["pond"][i] - before["pond"][i]
        self.assertGreater(abs(shift), 1e-6)
        for key in ("brush", "bed", "fence", "measure", "note"):
            self.assertAlmostEqual(after[key][i] - before[key][i], shift,
                                   places=9, msg=key)
        for pid in ("42", "43"):
            self.assertAlmostEqual(after["plants"][pid][i]
                                   - before["plants"][pid][i], shift,
                                   places=9, msg=pid)
        for key in ("tree", "door", "house", "boundary"):
            self.assertEqual(after[key], before[key], key)
        return shift

    def test_a_path_says_its_price_under_the_pointer(self):
        """V5.22 (F534): and nothing is said of what has none."""
        p = self.m["priced"]
        self.assertEqual(p["path"][0], "Path: gravel")
        self.assertRegex(p["path"][1], r"^Area: [\d.]+ m²$")
        self.assertEqual(p["path"][2],
                         "Gravel: about $110–$200, delivery apart")
        self.assertEqual((len(p["path"]), len(p["bed"])), (4, 3))
        # The new words take the old ones' place, and are words.
        self.assertEqual((len(p["told"]), p["markup"]), (4, False))
        self.assertIn("Wood chips", p["told"][2])

    def test_its_menu_asks_what_it_is_made_of(self):
        """V5.22 (F534): of a path or a bed, not of an older drawing whose
        kind has nothing to ask."""
        p = self.m["priced"]
        self.assertTrue(any("Details…" in row for row in p["menu"]), p["menu"])
        self.assertFalse(any("Details…" in row for row in p["bed_menu"]))
        self.assertEqual(p["asked"], [["onAreaDetails", "path1"]])
        self.assertEqual(p["tall"]["said"][2:4],
                         ["Casts shade — 1.5 m tall", "Gravel: about $5"])
        self.assertTrue(any("Details…" in row for row in p["tall"]["menu"]))

    def test_a_reshaped_path_does_not_say_the_old_price(self):
        said = self.m["priced"]["reshaped"]
        self.assertEqual(said["sent"], 1)
        self.assertEqual(len(said["said"]), 3)
        self.assertNotIn("$", " ".join(said["said"]))

    def test_everything_is_selectable(self):
        self.assertEqual(self.m["selected"],
                         ["boundary", "line", "measure", "note", "plant",
                          "plant", "shape", "shape", "structure", "structure",
                          "structure", "structure"])

    def test_a_press_on_the_pond_moves_the_lot_in_one_call(self):
        """Under the canvas or not: the pond's own drawing was under the
        press (``path``), and the plants' canvas covers the rest."""
        pond = self.m["pond"]
        self.assertEqual((pond["calls"], pond["old_call"]), (1, 0))
        self._moved_together("pond", "lng")
        p = pond["payload"]
        self.assertEqual(sorted(s[0] for s in p["structures"]),
                         ["brush_pile", "pond"])
        self.assertEqual((p["shapes"], p["lines"], p["measurements"],
                          p["notes"]), (["bed1"], ["fence1"], ["m1"], ["n1"]))
        self.assertEqual(len(p["plants"]["moved"]), 2)
        self.assertEqual(p["stayed"], {"building": 1, "tree": 1,
                                       "boundary": 1, "wall": ["Door"]})
        self.assertEqual(len(pond["still"]), 12, "the selection is kept")

    def test_a_press_on_a_plant_carries_the_rest(self):
        self.assertEqual(self.m["under_plant"], "CANVAS")
        plant = self.m["plant"]
        self.assertEqual((plant["calls"], plant["old_call"]), (1, 0))
        self._moved_together("plant", "lat")

    def test_plants_alone_keep_their_own_call(self):
        self.assertEqual(self.m["plants_only"], {"dragged": 0, "moved": 1})

    def test_a_growth_ring_goes_with_its_plant(self):
        """V4.23: a drag never redraws the timeline, and the growth sources'
        ring (V4.21) stayed where the plant had stood."""
        r = self.m["ring"]
        self.assertEqual(r["rings"], 1)
        self.assertLess(r["plant"][1], -113.4938 + 0.0002 - 1e-7,
                        "the plant was dragged west")
        self.assertEqual(r["ring"], r["plant"])
        self.assertEqual(r["cleared"], 0)
        self.assertEqual(r["old_ring"], r["plant"],
                         "a ring cleared away still followed its plant")

    def test_a_plant_is_as_wide_as_it_is_in_any_summer(self):
        """V5.13 (F516): held at 60 cm across, a wildflower of 30 cm was
        drawn twice as wide in its first summer as it ever gets, and the same
        for twenty years; so was its growth source's ring."""
        w = self.m["wide"]
        self.assertEqual((w["drawn"], w["again"]), (30, 30))
        self.assertEqual([w[y] for y in ("1", "2", "3", "20")],
                         [[10, 15], [15, 21], [24, 27], [45, 41]])
        self.assertEqual(w["redrawn"], [0, 0],
                         "a design drawn again keeps the rings of the last")

    def test_a_plant_let_go_of_is_as_faint_as_its_summer(self):
        """V5.13 (F516): one Esc made every young plant of a chosen summer as
        strong as a grown one, and filled in those that had given way."""
        f = self.m["faint"]
        self.assertEqual(f["young"][:2], [15, 42])
        self.assertEqual(f["picked"], [55, 100, "#fdd835"])
        for then in ("let_go", "dragged", "after_the_bee"):
            self.assertEqual(f[then], f["young"], then)
        self.assertEqual(f["drawn"], [35, 100, f["young"][2]])
        self.assertEqual(f["drawn_let_go"], f["drawn"])

    def test_a_summers_rings_go_with_the_plants(self):
        """V5.13 (F516): with Plants switched off, they stood round nothing."""
        h = self.m["hidden"]
        self.assertEqual([h[k] for k in ("chosen_after", "back", "chosen_before")],
                         [[1, False], [1, True], [1, False]])
        self.assertEqual(h["drawn"], 0)

    def test_canopy_is_each_plants_full_grown_width(self):
        """V5.13 (F516): a metre for everything small, half its spacing for
        the rest, and a ring stayed where a plant had been."""
        c = self.m["crowns"]
        self.assertEqual(c["told"], [[350], [45]])
        self.assertEqual(c["untold"], [[300]], "one and a half spacings")
        # A bed on the plain map is light green, as the ring was: it is dark
        # there, and light over the photo, as an outline is.
        self.assertEqual(c["inks"], [["#2e7d32"], ["#c0d8c2"], ["#2e7d32"]])
        self.assertEqual(c["one_more"], [[45], [45]])
        self.assertEqual(c["one_less"][0], c["one_less"][1])
        self.assertEqual(c["moved"], [[45]])
        # A park's two thousand lay on its flowers like a hatch: one that
        # would lie on its plant's own edge waits for a closer zoom.
        self.assertEqual(c["far"], [[350], []])
        self.assertEqual(c["near"], [[350], [45]])
        self.assertEqual(c["off"], [0, False])
        self.assertEqual(c["still_off"], 0)

    def test_a_drawn_area_moves_only_once_picked(self):
        self.assertEqual(self.m["bed_unpicked"]["dragged"], 0)
        picked = self.m["bed_picked"]
        self.assertEqual(picked["calls"], 1)
        self.assertEqual(picked["payload"]["shapes"], ["bed1"])
        self.assertIsNone(picked["edit"],
                          "the click a drag ends with opened its outline")

    def test_a_note_is_picked_boxed_deleted_and_its_drag_heard(self):
        n = self.m["note"]
        self.assertEqual(n["clicked"], ["note"])
        self.assertTrue(n["lit"] and n["in_all"] and n["in_box"])
        self.assertEqual(n["deleted"], ["n1"])
        self.assertEqual(n["own_drag"]["notes"], ["n1"])
        self.assertGreater(n["own_drag"]["dlat"], 0)

    def test_a_lines_corners_move(self):
        c = self.m["corners"]
        self.assertEqual((c["first_click"], c["handles_after_one"]),
                         (["line"], 0))
        self.assertEqual(c["handles"], 3, "one handle a corner")
        hedge_id, pts = c["call"]
        self.assertEqual(hedge_id, "fence1")
        self.assertEqual(pts, c["drawn"])
        self.assertAlmostEqual(pts[1][0], 53.5461 + 0.0002 * 0.6, places=9)
        self.assertEqual(c["still_editing"], 3)
        self.assertEqual(c["after_escape"], 0)
        self.assertIn("Move its corners", c["menu"])

    def test_what_a_menu_takes_away_is_not_selected_any_more(self):
        """V5.13 (F512): pick a bed, a pond, a fence, a plant or the outline,
        take it away by its own menu, and "1 selected · Delete · Clear" stayed
        over the map, with a fence's handles on it."""
        gone = dict(self.m["gone"])
        two = gone.pop("one_of_two")
        for kind, said in gone.items():
            with self.subTest(kind):
                self.assertEqual(said["was"]["badge"][:1],
                                 "" if kind == "line_unpicked" else "1")
                self.assertEqual(said["left"],
                                 {"badge": "", "picked": 0, "handles": 0})
        self.assertGreater(gone["line"]["was"]["handles"], 0)
        self.assertGreater(gone["line_unpicked"]["was"]["handles"], 0)
        self.assertEqual((two["badge"][:1], two["picked"]), ("1", 1))

    def test_a_trees_label_follows_what_is_done_to_it(self):
        """Its sign and its crown were what they had been, until the design
        was opened again (F512)."""
        t = self.m["tree"]
        self.assertIn("🌲", t["conifer"])
        self.assertIn("🌳", t["leafy"])
        self.assertIn("Crown 6 m across", t["leafy"])
        self.assertGreater(t["crown"], 6)
        self.assertIn(f"Crown {t['crown']:g} m across", t["wider"])


if __name__ == "__main__":
    unittest.main()
