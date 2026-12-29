"""
tests/test_plants_first.py — a plant in a bed can be pointed at (V5.13, F487),
and a right-click on a bed no longer takes it away (F488).

Boots the real map in headless Chromium through ``html/plants_first_probe.html``
and points, presses, drags and right-clicks there. Until V5.13 every drawn area
and every crown of a tree already there lay over the plants in it, by Leaflet's
own stylesheet. The same page on the map of the day before: a plant in the bed
said nothing under the pointer, a click on it opened the bed's corners, two
right-clicks took two areas away, and a drag of the plan's one plant on open
ground moved all five.

What stays as it was is checked beside it: a drag begun in a bed moves the map,
a plant on open ground is dragged at once and with its group, and what is in
the hand is put down wherever it is clicked.

Self-skips with no Chromium.
"""

from __future__ import annotations

import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)

_FIRST = "Click, then drag to move · right-click for options"
_BED = "Planted bed | Area: 353.4 m² | Click to edit outline · right-click for more"


class ThePointerInABed(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.test_boundary_press import _run_probe
        cls.m = _run_probe("plants_first_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    # ── What answers ────────────────────────────────────────────────────────

    def test_a_plant_in_a_bed_says_its_name_and_the_bed_its_own(self):
        h = self.m["hover"]
        self.assertEqual(h["plant"], ["Smooth Aster | " + _FIRST])
        self.assertEqual(h["bed"], [_BED])
        self.assertEqual(h["again"], h["plant"])
        self.assertEqual(h["by_hand"], ["Wild Bergamot | " + _FIRST])
        self.assertEqual(h["open"], [], "open ground says nothing")

    def test_a_loose_plant_and_a_house_say_what_they_did(self):
        h = self.m["hover"]
        self.assertEqual(h["loose"], ["Yarrow | Right-click for options"])
        self.assertEqual(h["house"], [
            "House | Area: 309.3 m² | Casts shade — 5 m tall | "
            "Click to edit outline · right-click for more"])
        self.assertIn("overlay-pane", self.m["panes"]["house"],
                      "a house stands over the plants")

    def test_a_trees_number_is_said_to_be_its_crowns(self):
        """"American Elm · 11 m" read as how tall it is."""
        self.assertEqual(self.m["hover"]["crown"], [
            "🌳 Elm | Crown 12 m across | "
            "Click, then drag to move · right-click to change it"])

    def test_a_drag_that_begins_on_a_tree_moves_the_map(self):
        """A scan lays crowns over half the map, and a hand that took hold of
        the map on one moved the tree, without a word (V5.21, F532). A click
        picks it up, and a click elsewhere, Escape or a plant puts it down."""
        t = self.m["tree"]
        rest = "Click, then drag to move · right-click to change it"
        held = "Drag to move · right-click to change it"
        self.assertEqual(t["at_rest"]["say"], rest)
        self.assertEqual(t["unclicked"],
                         {"panned": True, "moved": False, "told": 0})
        self.assertEqual((t["clicked"]["say"], t["clicked"]["look"]),
                         (held, ["#fdd835", 4, "move"]))
        self.assertIsNone(t["clicked"]["corners"], "the yard's outline opened")
        self.assertEqual(t["clicked"]["map_heard"], 1,
                         "the scan's review reads this click")
        self.assertEqual(t["in_hand"],
                         {"panned": False, "moved": True, "told": 1})
        self.assertEqual(t["still_in_hand"], {"corners": None, "say": held})
        self.assertEqual(t["click_elsewhere"], t["at_rest"])
        self.assertEqual(t["at_rest"]["look"], ["#33691e", 2, "pointer"])
        for what in ("escape", "a_plant_instead"):
            self.assertEqual(t[what], rest, what)
        self.assertEqual(t["after_select"], {"say": rest, "corners": "b1"})
        self.assertEqual(t["with_corners_out"], {"say": held, "corners": None})

    def test_a_fast_hand_leaves_no_name_behind(self):
        """The pointer is handed from the plants' canvas to the bed under it,
        or back, and the browser goes on thinking the first has it. Moved on
        to a third thing before the next move said otherwise, a bed's, a
        path's or a plant's words stood on the map until somebody crossed it
        again (V5.13's own; seen in V5.20, F522)."""
        f = self.m["fast"]
        house = self.m["hover"]["house"]
        self.assertEqual(f["bed"], [_BED])
        self.assertEqual(f["plant"], ["Smooth Aster | " + _FIRST])
        self.assertEqual(f["bed_twice"], [_BED], "still on the bed")
        self.assertEqual(f["bed_then_house"], house)
        self.assertEqual(f["plant_then_house"], house)
        self.assertEqual(f["bed_then_away"], [])
        self.assertEqual(f["plant_then_away"], [])

    def test_a_click_is_the_plants_and_beside_it_the_beds(self):
        """The first the map hears of the pointer may be the click."""
        c = self.m["click"]
        self.assertEqual(c["told"], [1])
        self.assertIsNone(c["corners"])
        self.assertIsNone(c["outline"])
        self.assertEqual(c["tip"], ["Smooth Aster | Drag to move this plant"])
        self.assertEqual(self.m["click_bed"], {"corners": "bed", "told": 0})

    def test_a_click_moves_nothing_however_the_hand_shakes(self):
        """A second click on a bed whose corners are out was a move by
        nothing: the design had changed, and Undo had a step that did
        nothing. A press that slips 3 px is a click everywhere on the map, as
        it was for a plant (V5.20, F523)."""
        s = self.m["still"]
        self.assertEqual(s["bed_open"], "bed")
        self.assertEqual(s["outline_open"], "b1")
        for what in ("bed", "outline", "tree"):
            self.assertEqual(s[what], {"told": [], "same": True}, what)
        self.assertEqual(s["slipped"], "bed")
        # A tree taken by its crown's edge goes as far as the hand does: its
        # middle had jumped to the pointer.
        moved = s["tree_dragged"]
        self.assertEqual((moved["told"], moved["same"]),
                         (["onExistingFeatureMoved"], False))
        self.assertGreater(moved["from"], 8, "it was not taken by its edge")
        self.assertAlmostEqual(moved["by"], 12, delta=1)

    def test_a_click_elsewhere_puts_it_down(self):
        self.assertEqual(self.m["put_down"], {
            "lit": 0, "corners": "b1", "tip": ["Smooth Aster | " + _FIRST]})

    # ── A right-click opens a menu, on all of them ───────────────────────────

    def test_the_right_click_takes_nothing_away(self):
        self.assertEqual(self.m["taken_away"], 0)
        self.assertEqual(self.m["menu_bed"], [
            "✎ Move its corners", "🏷 Name it…", "🗑 Remove the planted bed"])
        self.assertEqual(self.m["menu_house"], [
            "✎ Move its corners", "🏷 Name it…", "↕ Set its height…",
            "🗑 Remove the house"])
        self.assertEqual(self.m["remove_bed"],
                         {"chose": True, "told": ["bed"], "gone": True})

    def test_a_bed_is_named_from_its_menu(self):
        """The window is asked, with the name it has; drawn again with one, the
        bed says it under the pointer and in the menu's own words (F494)."""
        n = self.m["name"]
        self.assertTrue(n["chose"])
        self.assertEqual(n["asked"], [[["bed"], ""]])
        self.assertEqual(n["tip"], [_BED.replace("Planted bed", "Front bed")])
        self.assertEqual(n["menu"], ["✎ Move its corners", "🏷 Name it…",
                                     "🗑 Remove Front bed"])
        self.assertEqual(n["asked_again"], ["", "Front bed"])

    def test_a_menu_is_all_in_sight_and_escape_closes_it(self):
        self.assertEqual(self.m["edge"], {
            "in_sight": True, "serif": False, "open_after_escape": False})

    def test_a_plan_is_named_as_one_and_comes_last(self):
        self.assertEqual(self.m["menu_plant"], [
            "Add a mulch ring", "Add mulch rings to all 5 of this plan",
            "Find a substitute…", "Remove this plant",
            "Delete the whole plan (5 plants)"])
        self.assertEqual(self.m["menu_member"][0],
                         "Turn community 45° clockwise")
        self.assertEqual(self.m["menu_row"][0], "Delete group (3 plants)")

    def test_the_whole_plan_goes_in_one_step(self):
        """One call, one undo step: it was one for each plant."""
        self.assertEqual(self.m["remove_plan"], {
            "chose": True, "told": [5], "one_by_one": 0,
            "left": ["hand", "r1", "r2", "r3", "under"]})

    def test_a_plant_under_a_tree_and_the_smaller_of_two(self):
        """Under the elm its plant; the elm on a lawn drawn after it; the small
        bed under the large crown drawn after it; and the crown beside it."""
        self.assertIn("Remove this plant", self.m["menu_under"])
        self.assertIn("🗑 Remove tree", self.m["menu_elm"])
        self.assertIn("🗑 Remove the planted bed", self.m["menu_small"])
        self.assertIn("🗑 Remove tree", self.m["menu_crown"])

    # ── A press that moves ──────────────────────────────────────────────────

    def test_a_drag_in_a_bed_moves_the_map(self):
        for what in ("drag_unclicked", "drag_plan_open"):
            self.assertEqual(self.m[what]["moved"], [], what)
            self.assertGreater(self.m[what]["panned"], 1, what)
        self.assertEqual(self.m["drag_unclicked"]["page"], 0,
                         "the map moved, and a plant's page opened as well")

    def test_a_clicked_plant_moves_alone_and_stays_in_the_hand(self):
        """USE_TEST_V3.37's U6: one plant dragged moved the whole plan."""
        self.assertEqual(self.m["drag_clicked"],
                         {"panned": 0, "moved": ["a"], "told": 1})
        self.assertEqual(self.m["nudged"], {"moved": ["a"], "told": 1})

    def test_a_second_click_takes_its_community(self):
        c = self.m["community"]
        self.assertEqual(c["tip"], [
            "Blue Grama | Drag to move its community (2 plants) · "
            "click again for this plant"])
        self.assertEqual((c["moved"], c["told"]), (["c", "d"], 1))

    def test_a_row_on_open_ground_and_a_selection_move_as_they_did(self):
        self.assertEqual(self.m["drag_row"], {
            "panned": 0, "moved": ["r1", "r2", "r3"], "told": 1})
        self.assertEqual(self.m["drag_selected"],
                         {"moved": ["a", "b"], "told": 1})

    # ── A tool in the hand, a bed's corners out, the areas switched off ──────

    def test_a_tool_in_the_hand_goes_down_on_a_plant_as_on_a_bed(self):
        t = self.m["tool"]
        self.assertEqual((t["on_plant"], t["page"]), (1, 0))
        self.assertEqual((t["tip"], t["bed_tip"]), (["Smooth Aster"], []),
                         "no word of what a click does without the tool")
        self.assertEqual((t["on_bed"], t["double_click"]), (2, 2),
                         "a double-click's second is not another plant")
        self.assertEqual((t["row_begun"], t["menu"], t["row_given_up"]),
                         (1, None, 0), "a right-click gives the row up")

    def test_a_bed_with_its_corners_out_is_dragged_from_anywhere_in_it(self):
        c = self.m["corners"]
        self.assertTrue(c["bed_moved"])
        self.assertEqual((c["plants"], c["told"]), ([], 1))
        self.assertEqual(c["click"], {"corners": None, "told": 1})

    def test_with_the_areas_off_nothing_lies_there(self):
        """View › Planted Areas (V4.37, F379) goes on doing what it says."""
        self.assertEqual(self.m["areas_off"], {"moved": ["hand"], "hover": []})
        self.assertEqual(self.m["areas_on"], {
            "hover": [_BED], "plant": ["Smooth Aster | " + _FIRST]})


if __name__ == "__main__":
    unittest.main()
