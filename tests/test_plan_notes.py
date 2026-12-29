"""
tests/test_plan_notes.py: what a plan says it could not do, and why
(``src/plan_notes.py``; F448 and F449, V5.13).

Found by planning a pie lot, a narrow lot between two tall houses and a family
yard: "no open ground left for the plants it uses" was the answer to all three,
and the reason in none of them.
"""

import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src import plan_notes  # noqa: E402
from src.plan_cover import COVER_TARGETS  # noqa: E402


class _Plan:
    def __init__(self, *ids):
        self.placed_plants = [{"plant_id": i} for i in ids]
        self._d: dict = {}

    def as_dict(self):
        return self._d

    @property
    def said(self) -> list:
        notes = (self._d.get("properties") or {}).get("generation_notes", [])
        return plan_notes.could_not(notes)


class ShortOfItsCover(unittest.TestCase):

    def _said(self, cover, stopped, under=None, target=0.70):
        plan = _Plan()
        done = {"added": 0, "cover": cover, "stopped": stopped}
        if under is not None:
            done["under"] = under
        plan_notes.note_cover(plan, done, target)
        return plan.said

    def test_the_most_a_plan_holds(self):
        self.assertEqual(self._said(0.38, "limit"), [
            "It covers about 38% of the ground once grown, not 70%: the most "
            "plants a plan holds."])

    def test_the_tree_it_was_kept_from(self):
        """The pie lot: a quarter of its beds lie under the spruce, and the
        rest is as full as was asked."""
        self.assertEqual(self._said(0.56, "full", under=0.26), [
            "It covers about 56% of the ground once grown, not 70%: about 25% "
            "of it is under a tree already here, where nothing was planted."])

    def test_a_tree_is_no_excuse_for_the_rest(self):
        """With a sliver under a tree and a third of the open bed bare, the
        tree is not why."""
        said = self._said(0.48, "full", under=0.05)
        self.assertEqual(len(said), 1)
        self.assertTrue(said[0].endswith(
            "none of the plants that do what you asked fits what is left."))
        self.assertNotIn("tree", said[0])

    def test_nothing_to_say(self):
        for cover, stopped in ((0.70, "target"), (0.69, "full"),
                               (0.66, "limit")):
            self.assertEqual(self._said(cover, stopped), [])
        plan = _Plan()
        plan_notes.note_cover(plan, None, 0.70)       # a plan with a budget
        self.assertEqual(plan.said, [])


class WhatWasAskedFor(unittest.TestCase):
    """F483 (V5.13): two answers of the window that the plan never came back
    to: how full, and berries."""

    def _first(self, asked):
        plan = _Plan()
        plan_notes.note_cover(plan, {"added": 9, "cover": 0.41,
                                     "stopped": "target"},
                              COVER_TARGETS[asked])
        notes = plan.as_dict().get("properties", {}).get("generation_notes", [])
        project = {"features": [{
            "type": "Feature", "geometry": {"type": "Point",
                                            "coordinates": [-113.5, 53.5]},
            "properties": {"element_type": "plant", "plant_id": 1,
                           "common_name": "Yarrow"}}]}
        row = {"id": 1, "common_name": "Yarrow", "plant_type": "wildflower"}
        return plan_notes.summary(project, notes, where="beds",
                                  get_plant=lambda _i: row)["lines"][0]

    def test_a_light_plan_is_thin_on_purpose(self):
        self.assertEqual(
            self._first("summers"),
            "In your beds. Room is left between the plants to fill in over "
            "two or three summers: mulch it until then.")

    def test_no_other_is(self):
        for asked in ("now", "sparse", "balanced"):
            self.assertEqual(self._first(asked), "In your beds.", asked)

    def test_the_window_hands_on_the_share_and_not_its_words(self):
        """The note was written for the word "summers", which nothing in the
        app ever sends: seen by planning a yard and reading the box."""
        import inspect
        from src import generate_design_dialog as window
        self.assertIn("return COVER_TARGETS[self._fullness()]",
                      inspect.getsource(window.GenerateDesignDialog.cover))

    def test_what_was_asked_for_comes_before_the_reasons(self):
        """Two lines at most say what the plan did: a plan asked for berries
        spent one on the ground under a tree and one on the shade."""
        notes = [{"code": "shade_swap", "what": "a building",
                  "names": ["Arctic Aster"]},
                 {"code": "under_tree", "where": "the tree already here",
                  "names": ["Dwarf Raspberry"], "whose": "its"},
                 {"code": "berries", "berries": ["Saskatoon"]}]
        said = plan_notes.could_not(notes, plan_notes.DID)
        self.assertEqual([s[:15] for s in said],
                         ["Fruit or nuts t", "Under the tree "])

    def test_the_berries_by_name(self):
        def said(berries, flowers):
            plan = _Plan()
            plan_notes.note_berries(plan, berries, flowers)
            return plan_notes.could_not(plan.as_dict().get(
                "properties", {}).get("generation_notes", []), plan_notes.DID)
        two = said(["Saskatoon", "Wild Strawberry"], ["Wild Bergamot"])
        self.assertEqual(two, [
            "Fruit or nuts to pick: Saskatoon and Wild Strawberry. Check a "
            "plant with a book or a person before you eat it. Flowers fill "
            "the ground between, for the bees that berries need: Wild "
            "Bergamot."])
        alone = said(["Saskatoon"], [])
        self.assertEqual(alone, [
            "Fruit or nuts to pick: Saskatoon. Check a plant with a book or a "
            "person before you eat it."])
        self.assertEqual(said([], ["Wild Bergamot"]), [])
        many = said([f"Berry {i}" for i in range(9)], [])[0]
        self.assertIn("Berry 4 and 4 more kinds.", many)
        self.assertIn("Berry 5.", said([f"Berry {i}" for i in range(6)], [])[0])


class InOtherSoil(unittest.TestCase):

    ROWS = {1: {"common_name": "Peat Berry", "soil_ph_min": 4.0,
                "soil_ph_max": 5.5},
            2: {"common_name": "Bog Heath", "soil_ph_min": 4.0,
                "soil_ph_max": 5.0},
            3: {"common_name": "Chalk Flower", "soil_ph_min": 7.4,
                "soil_ph_max": 8.5},
            4: {"common_name": "Easy Aster", "soil_ph_min": 5.5,
                "soil_ph_max": 7.5},
            5: {"common_name": "Unrecorded"},
            6: {"common_name": "Half a Step", "soil_ph_min": 4.0,
                "soil_ph_max": 6.0}}

    def _said(self, ph, *ids):
        plan = _Plan(*ids)
        with mock.patch("src.db.plants.get_plant", self.ROWS.get):
            plan_notes.note_soil(plan, ph)
        return plan.said

    def test_one_plant_and_several(self):
        self.assertEqual(self._said(6.5, 4, 1, 1, 1), [
            "Peat Berry is recorded in more acidic soil than the app "
            "estimates here (about pH 6.5). Test yours before you buy."])
        self.assertEqual(self._said(6.5, 1, 2, 4), [
            "Peat Berry and Bog Heath are recorded in more acidic soil than "
            "the app estimates here (about pH 6.5). Test yours before you "
            "buy."])

    def test_the_other_side(self):
        said = self._said(6.5, 3, 1)
        self.assertEqual(len(said), 2)
        self.assertTrue(any("Chalk Flower is recorded in more alkaline" in s
                            for s in said), said)

    def test_nothing_is_said_of_what_fits_or_is_not_recorded(self):
        """Nor of a plant half a step out, which the lists let pass too."""
        self.assertEqual(self._said(6.5, 4, 5, 6), [])

    def test_no_estimate_no_line(self):
        for ph in (None, "", "about 6"):
            self.assertEqual(self._said(ph, 1), [])


class InTheLightThePlantTakes(unittest.TestCase):
    """``OpenGround`` with a light (F448): a spot it shades too much is no
    spot for that plant."""

    ROW = {"id": 1, "common_name": "Sun Flower", "plant_type": "wildflower",
           "mature_canopy_m": 0.5, "spacing_meters": 0.5,
           "sun_requirement": "full_sun"}

    def _ground(self, light):
        from src.open_ground import OpenGround
        from src.permadesign_api import Project
        lat, lng = 53.5, -113.5
        ky, kx = 111320.0, 111320.0 * 0.5948
        box = [(lat, lng), (lat, lng + 6 / kx), (lat + 6 / ky, lng + 6 / kx),
               (lat + 6 / ky, lng)]
        self.middle = lat + 3 / ky
        return OpenGround(Project.create("t", boundary=box), box,
                          (lat + 3 / ky, lng + 3 / kx),
                          spacing_of=lambda _id: 0.5, light=light)

    def test_the_sunny_half_is_where_it_goes(self):
        light = mock.Mock()
        light.suits = lambda row, la, ln: la > self.middle
        for seen in (self._ground(light).spot_for(self.ROW),
                     self._ground(light).fill_spot(self.ROW)):
            self.assertIsNotNone(seen)
            self.assertGreater(seen[0], self.middle)

    def test_nowhere_is_no_spot_for_the_fill(self):
        light = mock.Mock()
        light.suits = lambda row, la, ln: False
        self.assertIsNone(self._ground(light).fill_spot(self.ROW))
        # A repair is still planted: the trade that follows sees to it.
        self.assertIsNotNone(self._ground(light).spot_for(self.ROW))


if __name__ == "__main__":
    unittest.main()
