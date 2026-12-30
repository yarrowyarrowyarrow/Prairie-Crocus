"""
tests/test_plan_leaves_out.py: what a plan never plants (F410, V5.05).

The review of V5.04 planned seven yards as the window opens, and each of 106 m²
or more held Spreading Dogbane, rated highly poisonous to people. Looking for
the cause found the boxes broken too: with *Leave out plants known to be
poisonous to people* ticked a plan still held Golden Bean, brought by a
community nobody had checked and grown by the fill.
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402

temp_db()

from src import plan_leaves_out as out  # noqa: E402
from src.db.plants import get_plant, search_plants  # noqa: E402
from src.db.polycultures import get_polyculture_by_id  # noqa: E402
from src.design_goals import filters_for_goals  # noqa: E402
from src.llm_design import generate_design_offline  # noqa: E402
from src.permadesign_api import (Project, list_polycultures,  # noqa: E402
                                 query_plants)

EDMONTON = {"latitude": 53.5461, "longitude": -113.4938, "hardiness_zone": 3}
#: The boxes as Plan My Yard opens near Edmonton (the pack's first-run goals).
AS_IT_OPENS = ["local_native", "pollinator", "well_behaved", "low_cost"]


def _yard(area_m2):
    lat, lng = EDMONTON["latitude"], EDMONTON["longitude"]
    w = math.sqrt(area_m2 * 1.5)
    dlat = area_m2 / w / 111_320
    dlng = w / (111_320 * math.cos(math.radians(lat)))
    return [(lat, lng), (lat, lng + dlng), (lat + dlat, lng + dlng),
            (lat + dlat, lng)]


def _plan(area_m2, goals, **kw):
    kw.setdefault("setting", "back")
    return generate_design_offline(site_config=EDMONTON,
                                   boundary=_yard(area_m2), goals=goals,
                                   cover=0.7, **kw)


def _ids(rows):
    return {r["id"] for r in rows}


def _named(name):
    return next(r for r in search_plants(query=name)
                if r["common_name"] == name)


def _community(name):
    return get_polyculture_by_id(next(
        c["id"] for c in list_polycultures() if c["name"] == name))


class TestTheRule(unittest.TestCase):

    def test_it_is_the_rating_for_people(self):
        """Eleven plants, not a list of names, and not Chokecherry: high for
        pets, low for people, its fruit eaten and 138 animals on it."""
        rows = search_plants()
        high = {r["id"] for r in rows if r["toxicity_humans"] == "high"}
        self.assertGreaterEqual(len(high), 11)
        self.assertEqual(_ids(rows) - _ids(search_plants(**out.OWN_RULE)),
                         high)
        self.assertEqual({r["id"] for r in rows if out.rated_high(r)}, high)
        self.assertFalse(out.rated_high(_named("Chokecherry")))

    def test_every_leave_out_box_is_one_of_its_boxes(self):
        """A new box that says *leave out* has to be added to ``BOXES``, or a
        community and a repair would not know it."""
        from src.generate_design_dialog import MUST_HAVES
        for key, words in MUST_HAVES:
            with self.subTest(words):
                self.assertEqual(
                    key in out.BOXES,
                    words.startswith(("Leave out", "Easy to buy")))

    def test_what_travels_with_a_plan(self):
        site = dict(EDMONTON)
        self.assertEqual(out.refusals([], site), out.OWN_RULE)
        self.assertEqual(out.refusals(["pollinator", "food_producing"], site),
                         out.OWN_RULE)
        everything = out.refusals(list(out.BOXES) + ["local_native"], site)
        for key in out.BOXES + ("local_native",):
            for name, value in filters_for_goals([key], site).items():
                self.assertEqual(everything.get(name), value, key)
        self.assertEqual(out.only({"zone": 3, **everything}), everything)
        self.assertEqual(out.only(None), {})

    def test_the_reviews_repairs_search_by_it(self):
        """The design review and the top-ups for goals ask the catalogue
        again, with filters of their own."""
        from src.llm_design import _site_scoped_query
        filters = out.refusals(["local_native", "kid_friendly"], EDMONTON)
        kept = _ids(search_plants(**filters))
        for asks in ({"native_only": True, "bloom_months": [6]},
                     {"pollinator_only": True}):
            with self.subTest(asks):
                self.assertTrue(_ids(query_plants(**asks)) - kept)
                found = _ids(_site_scoped_query(query_plants, filters)(**asks))
                self.assertTrue(found)
                self.assertLessEqual(found, kept)


class TestThePlans(unittest.TestCase):
    """Whole plans, asked by the boxes' own searches."""

    def _holds_nothing_refused(self, project, goals):
        boxes = [g for g in goals if g in out.BOXES]
        kept = _ids(query_plants(**out.OWN_RULE,
                                 **filters_for_goals(boxes, EDMONTON)))
        refused = {get_plant(p["plant_id"])["common_name"]
                   for p in project.placed_plants
                   if p["plant_id"] not in kept}
        self.assertEqual(refused, set())
        self.assertGreater(len(project.placed_plants), 100)

    def test_as_the_window_opens(self):
        self._holds_nothing_refused(_plan(200, AS_IT_OPENS), AS_IT_OPENS)

    def test_with_nothing_ticked(self):
        goals = ["local_native", "pollinator"]
        self._holds_nothing_refused(_plan(200, goals), goals)

    def test_with_every_box_ticked(self):
        goals = AS_IT_OPENS + ["pet_friendly", "kid_friendly"]
        self._holds_nothing_refused(_plan(200, goals, setting="front"), goals)

    def test_the_next_plans_too(self):
        goals = AS_IT_OPENS + ["kid_friendly"]
        self._holds_nothing_refused(_plan(200, goals, variant=2), goals)

    def test_and_a_default_plan_keeps_its_flower_borders(self):
        """Refusing a community for any one member cost the default plan both,
        over three Blanketflowers, and put a berry hedge in their place. Each
        of these holds a kind that spreads, and is planted without it. (The
        second was the Prairie Pollinator Garden until V5.25 called the Late
        Goldenrod a spreader: that is nine of its 21 plants, too many.)"""
        names = {p.get("polyculture_name")
                 for p in _plan(200, AS_IT_OPENS).placed_plants}
        self.assertIn("Easy Pollinator Border", names)
        self.assertIn("Continuous Bloom Pollinator Strip", names)


class TestTheCommunities(unittest.TestCase):

    def test_still_itself(self):
        peavine = _community("Boreal Peavine & Aster Thicket")
        self.assertTrue(out.still_itself(peavine, frozenset()))
        self.assertFalse(out.still_itself(
            peavine, {peavine["center_plant_id"]}))
        border = _community("Easy Pollinator Border")
        members = [m["plant_id"] for m in border["members"]]
        others = [p for p in dict.fromkeys(members)
                  if p != border["center_plant_id"]]
        self.assertTrue(out.still_itself(border, {others[0]}))
        self.assertFalse(out.still_itself(border, set(others)))

    def test_the_boxes_choose_among_them(self):
        def offered(*goals):
            filters = out.refusals(["local_native", *goals], EDMONTON)
            return {c["name"] for c in out.communities_for_site(
                list_polycultures(), filters, 200.0,
                out.left_out_ids(filters))}
        self.assertIn("Boreal Peavine & Aster Thicket", offered())
        people = offered("kid_friendly")
        self.assertNotIn("Boreal Peavine & Aster Thicket", people)
        self.assertIn("Easy Pollinator Border", people)
        self.assertNotIn("Songbird Berry Patch", people)     # six in ten go

    def test_one_is_planted_without_them(self):
        border = _community("Easy Pollinator Border")
        flower = _named("Blanketflower")["id"]
        project = Project.create("Yard")
        project.place_polyculture(border["id"], 53.5, -113.5,
                                  without={flower})
        placed = [p["plant_id"] for p in project.placed_plants]
        self.assertNotIn(flower, placed)
        self.assertEqual(len(placed), sum(
            1 for m in border["members"] if m["plant_id"] != flower))
        whole = Project.create("Yard")
        whole.place_polyculture(border["id"], 53.5, -113.5)
        self.assertEqual(len(whole.placed_plants), len(border["members"]))


class TestAnAnimalAskedFor(unittest.TestCase):
    """The Monarch drinks from thirty plants near Edmonton and lays its eggs
    on one, a milkweed the plan's own rule leaves out."""

    @classmethod
    def setUpClass(cls):
        from src.db.plants import get_connection
        conn = get_connection()
        cls.monarch = conn.execute(
            "SELECT id FROM fauna WHERE common_name = 'Monarch'"
        ).fetchone()[0]
        conn.close()
        cls.milkweed = _named("Oval-leaf Milkweed")["id"]

    def _planted(self, goals):
        project = _plan(60, goals, fauna_ids=[self.monarch])
        self.features = [f["properties"] for f in project.as_dict()["features"]
                         if (f.get("properties") or {}).get("plant_id")]
        notes = [n["code"] for n in project.as_dict()["properties"]
                 .get("generation_notes") or []]
        return [p["plant_id"] for p in project.placed_plants], notes

    def test_its_milkweed_is_planted(self):
        """And the fill does not grow more of it."""
        from src import why_here
        placed, notes = self._planted(AS_IT_OPENS)
        self.assertIn(self.milkweed, placed)
        filled = {p["plant_id"] for p in self.features
                  if why_here.FILL in (p.get("why_here") or [])}
        self.assertTrue(filled)
        self.assertNotIn(self.milkweed, filled)
        self.assertNotIn("animal_left_out", notes)
        self.assertNotIn(_named("Spreading Dogbane")["id"], placed)

    def test_a_ticked_box_is_stronger_and_the_plan_says_so(self):
        placed, notes = self._planted(AS_IT_OPENS + ["kid_friendly"])
        self.assertNotIn(self.milkweed, placed)
        self.assertIn("animal_left_out", notes)

    def test_what_the_note_says(self):
        filters = out.refusals(["local_native", "kid_friendly"], EDMONTON)
        self.assertEqual(
            out.went_without(query_plants, [self.monarch], filters,
                             lambda ids: ["Monarch"]),
            ["Monarch has flowers here but nothing its young eat: that is "
             "among the plants you asked to leave out."])
        filters = out.refusals(["local_native"], EDMONTON)
        self.assertEqual(out.went_without(query_plants, [self.monarch],
                                          filters, lambda ids: ["Monarch"]),
                         [])


class TestWhatTheAppPicksAfterwards(unittest.TestCase):
    """The Overview's *Fill the gaps* and *Swap*, and a rain garden's plants:
    chosen from rows, not by a search, so each asks the rule itself."""

    def test_swap_never_offers_one(self):
        """It had offered Spreading Dogbane for two dozen plants."""
        from src.substitution import substitutes
        high = {r["id"] for r in search_plants() if out.rated_high(r)}
        for name in ("Showy Fleabane", "Wild Bergamot", "Smooth Aster",
                     "Fireweed", "Boreal Yarrow", "Late Goldenrod"):
            rows = [r for r in search_plants(query=name)
                    if r["common_name"] == name]
            for row in rows:
                with self.subTest(name):
                    offered = {s.plant_id for s in substitutes(
                        row["id"], limit=99, site_config=EDMONTON,
                        native_only=True)}
                    self.assertFalse(offered & high)

    def _all_dogbane(self):
        project = Project.create("Yard", site_config=EDMONTON,
                                 boundary=_yard(60))
        dogbane = _named("Spreading Dogbane")["id"]
        for i in range(12):
            project.place_plant(dogbane, 53.5461 + i * 5e-6, -113.4937)
        return project.as_dict(), dogbane

    def test_filling_grows_none_of_the_designs_own(self):
        from src import yard_overview
        design, dogbane = self._all_dogbane()
        picked = _ids(yard_overview._fillers(design, get_plant, "edmonton"))
        self.assertTrue(picked)
        self.assertNotIn(dogbane, picked)

    def test_nor_does_the_plans_own_fill(self):
        from src import plan_cover
        project = Project.create("Yard", site_config=EDMONTON,
                                 boundary=_yard(60))
        dogbane = _named("Spreading Dogbane")
        project.place_plant(dogbane["id"], 53.5461, -113.4937)
        pool = [dogbane] + search_plants(query="Wild Strawberry")
        picked = _ids(plan_cover.fillers(project, pool, get_plant))
        self.assertTrue(picked)
        self.assertNotIn(dogbane["id"], picked)


if __name__ == "__main__":
    unittest.main()
