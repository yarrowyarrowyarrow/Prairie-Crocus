"""
tests/test_rust_hosts.py — junipers beside saskatoons (F169, V3.79).

A juniper carries the rusts that spot a saskatoon's and a hawthorn's berries,
and the spores travel far enough that no yard keeps the two apart. The owner's
rule (V3.77's decisions): Plan My Yard never puts both in one design, and when
a person places both, the design says why that is a risk, without refusing.
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
import src.db.plants as _plants_mod  # noqa: E402

_TMP = temp_db("rust.db")

from src import rust_hosts as R  # noqa: E402

LAT0, LNG0 = 53.5232, -113.5263
KX = 111320 * math.cos(math.radians(LAT0))
KY = 111320.0

ROWS = {
    1: {"id": 1, "common_name": "Common Juniper",
        "scientific_name": "Juniperus communis", "plant_type": "shrub",
        "sun_requirement": "full_sun", "mature_height_meters": 1.0},
    2: {"id": 2, "common_name": "Saskatoon Berry",
        "scientific_name": "Amelanchier alnifolia", "plant_type": "shrub",
        "sun_requirement": "full_sun,partial_shade",
        "mature_height_meters": 4.0},
    3: {"id": 3, "common_name": "Round-leaved Hawthorn",
        "scientific_name": "Crataegus chrysocarpa", "plant_type": "shrub",
        "sun_requirement": "full_sun", "mature_height_meters": 4.0},
    4: {"id": 4, "common_name": "Wild Rose",
        "scientific_name": "Rosa woodsii", "plant_type": "shrub",
        "sun_requirement": "full_sun,partial_shade",
        "mature_height_meters": 1.2},
    5: {"id": 5, "common_name": "Wild Bergamot",
        "scientific_name": "Monarda fistulosa", "plant_type": "wildflower",
        "sun_requirement": "full_sun", "mature_height_meters": 0.8},
}


def _get(pid):
    return ROWS.get(pid)


class _Project:
    def __init__(self, d):
        self._d = d

    def as_dict(self):
        return self._d


def _plan(*pids):
    from src.project_store import ProjectStore
    store = ProjectStore()
    for i, pid in enumerate(pids):
        store.add_plant(pid, ROWS[pid]["common_name"], LAT0 + i / KY,
                        LNG0 + i / KX, plan_run="run1")
    return _Project(store.project)


def _person(*pids):
    return [{"type": "Feature",
             "geometry": {"type": "Point",
                          "coordinates": [LNG0 + 9 / KX, LAT0 + i / KY]},
             "properties": {"element_type": "plant", "plant_id": pid,
                            "common_name": ROWS[pid]["common_name"]}}
            for i, pid in enumerate(pids)]


def _kinds(project):
    from src.project_store import ProjectStore
    return sorted({p["plant_id"]
                   for p in ProjectStore(project.as_dict()).placed_plants})


class TheSides(unittest.TestCase):

    def test_genera(self):
        self.assertEqual(R.side(ROWS[1]), R.JUNIPER)
        self.assertEqual(R.side(ROWS[2]), R.HOST)
        self.assertEqual(R.side(ROWS[3]), R.HOST)
        self.assertEqual(R.side(ROWS[4]), "")
        self.assertEqual(R.side({}), "")

    def test_risk_is_said_only_for_both(self):
        self.assertEqual(R.risk([ROWS[1], ROWS[4]]), "")
        self.assertEqual(R.risk([ROWS[2], ROWS[3]]), "")
        words = R.risk([ROWS[4], ROWS[2], ROWS[1]])
        self.assertTrue(words.startswith("Common Juniper and Saskatoon Berry: "
                                         "junipers carry a rust"), words)

    def test_the_traded_side(self):
        self.assertEqual(R.traded([]), R.JUNIPER)
        self.assertEqual(R.traded([ROWS[1]]), R.HOST)       # the person's
        self.assertEqual(R.traded([ROWS[1], ROWS[2]]), R.JUNIPER)


class PlanMyYardNeverPutsBoth(unittest.TestCase):

    def test_the_plans_juniper_becomes_a_shrub_where_it_stands(self):
        plan = _plan(1, 1, 2, 5)
        before = [(p["lat"], p["lng"]) for p in
                  __import__("src.project_store", fromlist=["x"])
                  .ProjectStore(plan.as_dict()).placed_plants]
        done = R.part(plan, [], list(ROWS.values()), get_plant=_get)
        self.assertEqual(done["traded"], R.JUNIPER)
        self.assertEqual(done["swapped"], {"Common Juniper": "Wild Rose"})
        self.assertEqual(_kinds(plan), [2, 4, 5])
        from src.project_store import ProjectStore
        placed = ProjectStore(plan.as_dict()).placed_plants
        self.assertEqual([(p["lat"], p["lng"]) for p in placed], before)
        rose = [p for p in placed if p["plant_id"] == 4]
        self.assertTrue(all("rust" in " ".join(p.get("why_here") or [])
                            for p in rose))

    def test_a_juniper_the_person_planted_keeps_the_plan_off_saskatoons(self):
        plan = _plan(2, 3, 5)
        done = R.part(plan, _person(1), list(ROWS.values()), get_plant=_get)
        self.assertEqual(done["traded"], R.HOST)
        self.assertEqual(_kinds(plan), [4, 5])

    def test_nothing_to_do_leaves_the_plan_alone(self):
        plan = _plan(2, 5)
        self.assertEqual(R.part(plan, [], list(ROWS.values()),
                                get_plant=_get), {})
        self.assertEqual(_kinds(plan), [2, 5])

    def test_the_fill_is_kept_off_the_side_the_plan_is_not_on(self):
        """V5.25: a plan's fill plants the widest kinds first, and a creeping
        juniper is the widest it has."""
        rows = list(ROWS.values())

        def refused(plan, *person):
            return R.refused(plan, _person(*person), rows, get_plant=_get)
        self.assertEqual(refused(_plan(5)), set())
        self.assertEqual(refused(_plan(2, 5)), {1})             # a saskatoon
        self.assertEqual(refused(_plan(5), 1), {2, 3})          # the person's
        self.assertEqual(refused(_plan(2), 1), {1})
        self.assertEqual(refused(_plan(5), 1, 2), {1})          # both theirs

    def test_nothing_that_fits_is_left_out(self):
        plan = _plan(1, 2)
        done = R.part(plan, [], [ROWS[1], ROWS[2], ROWS[5]], get_plant=_get)
        self.assertEqual(done["dropped"], ["Common Juniper"])
        self.assertEqual(_kinds(plan), [2])

    def test_both_the_persons_own_are_named(self):
        plan = _plan(5)
        done = R.part(plan, _person(1, 2), list(ROWS.values()),
                      get_plant=_get)
        self.assertEqual(done["kept"], ["Common Juniper", "Saskatoon Berry"])
        self.assertEqual(_kinds(plan), [5])

    def test_the_notes_have_simple_words(self):
        from src import plan_notes
        for code in ("rust_swap", "rust_left", "rust_kept"):
            self.assertIn(code, plan_notes.known_codes())
        lines = plan_notes.could_not(
            [{"code": "rust_swap", "names": ["Wild Rose"],
              "old": ["Common Juniper"]}], plan_notes.DID)
        self.assertEqual(lines, ["It planted Wild Rose instead of Common "
                                 "Juniper: junipers carry a rust that spots "
                                 "saskatoon and hawthorn berries."])


class AGeneratedPlanHoldsOneSide(unittest.TestCase):
    """The real generator, asked for a yard whose ranked list holds both."""

    @classmethod
    def setUpClass(cls):
        _plants_mod.init_db()

    def test_no_generated_plan_holds_both(self):
        """Measured in V3.79 with the rule switched off: 8 of 72 plans (two
        yard sizes, every goal, three variants) put Creeping Juniper beside
        Saskatoon Berry, these three among them. Each is planned with the rule
        off and on, so what the generator happens to pick in a long run cannot
        make the test pass for nothing."""
        from unittest import mock
        from src import llm_design
        from src.db.plants import get_plant
        from src.project_store import ProjectStore
        site = {"latitude": LAT0 + 7 / KY, "longitude": LNG0 + 10 / KX}

        def plan(*args):
            (w, h), goals, variant = args
            boundary = [[LAT0 + n / KY, LNG0 + e / KX]
                        for e, n in ((0, 0), (w, 0), (w, h), (0, h))]
            p = llm_design.generate_design_offline(
                site_config=site, boundary=boundary, goals=goals,
                variant=variant).as_dict()
            rows = [get_plant(x["plant_id"]) for x in
                    ProjectStore(p).placed_plants]
            codes = [n.get("code") for n in
                     p["properties"].get("generation_notes", [])]
            return rows, codes
        cases = (((20, 15), ["food_producing"], 1),
                 ((20, 15), ["low_cost"], 2),
                 ((40, 30), ["local_native"], 0))
        paired = 0
        for case in cases:
            with mock.patch.object(llm_design, "_part_rust_hosts",
                                   lambda *a, **k: {}):
                off, _codes = plan(*case)
            on, codes = plan(*case)
            self.assertFalse(R.both(on), case)
            if R.both(off):
                paired += 1
                self.assertIn("rust_swap", codes, case)
        self.assertGreater(paired, 0, "no case paired them with the rule "
                                      "off: the test would prove nothing")

    def test_what_the_rule_took_is_planted_again(self):
        """V5.25 (F551): the rule was the plan's last step. With *Food for
        people* ticked, 300 m² were filled with creeping junipers beside
        hawthorns, which came out again: half of the ground was covered where
        70% was asked for, and nothing was said."""
        from src import yard_overview
        from src.llm_design import generate_design_offline
        from src.onboarding import FIRST_RUN_GOALS
        from src.project_store import ProjectStore
        made = generate_design_offline(
            site_config={"latitude": LAT0, "longitude": LNG0},
            boundary=[[LAT0 + n / KY, LNG0 + e / KX]
                      for e, n in ((0, 0), (20, 0), (20, 15), (0, 15))],
            goals=list(FIRST_RUN_GOALS) + ["food_producing"],
            setting="back", cover=0.70).as_dict()
        rows = [_plants_mod.get_plant(p["plant_id"])
                for p in ProjectStore(made).placed_plants]
        self.assertFalse(R.both(rows))
        self.assertGreater(yard_overview.cover(made)["share"], 0.65)


class TheOverviewSaysIt(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        _plants_mod.init_db()

    def _item(self, *names):
        from src.db.plants import get_connection
        from src.project import new_project
        from src.project_store import ProjectStore
        from src.yard_overview_items import overview
        conn = get_connection()
        project = new_project("rust")
        project["properties"]["site_config"] = {"latitude": LAT0,
                                                "longitude": LNG0}
        store = ProjectStore(project)
        for i, name in enumerate(names):
            pid = conn.execute("SELECT id FROM plants WHERE common_name = ?",
                               (name,)).fetchone()[0]
            store.add_plant(pid, name, LAT0 + i / KY, LNG0)
        conn.close()
        return {i.key: i for i in overview(store.project)}["native"]

    def test_both_is_worth_a_look_with_a_swap_for_the_juniper(self):
        item = self._item("Saskatoon Berry", "Creeping Juniper",
                          "Wild Bergamot")
        self.assertTrue(any("junipers carry a rust" in line
                            for line in item.lines), item.lines)
        self.assertEqual(item.action, "Swap Creeping Juniper")
        self.assertEqual(item.status_word, "Worth a look")

    def test_one_side_says_nothing(self):
        item = self._item("Saskatoon Berry", "Wild Bergamot")
        self.assertFalse(any("rust" in line for line in item.lines))


class TheBarOverTheMapSaysIt(unittest.TestCase):

    def test_placing_the_second_side_says_why(self):
        from src.landing_check import rust_words
        new = [{"plant_id": 1}]
        self.assertEqual(rust_words(new, [{"plant_id": 4}], get_plant=_get),
                         "")
        words = rust_words(new, [{"plant_id": 2}], get_plant=_get)
        self.assertIn("one yard cannot keep them apart", words)
        self.assertEqual(rust_words([{"plant_id": 5}], [{"plant_id": 1},
                                                        {"plant_id": 2}],
                                    get_plant=_get), "")


if __name__ == "__main__":
    unittest.main()
