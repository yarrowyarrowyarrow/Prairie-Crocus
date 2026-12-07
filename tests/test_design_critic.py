"""
tests/test_design_critic.py — the evaluate→repair loop (V1.62).

evaluate_design + apply_repairs against the real seeded catalogue in a
sandboxed temp DB, and the repairs reaching a planned design. (Until V3.92 it
also tested ``critique_lines`` and the revision round in which the
language-model planner was shown its own plan's issues; both went with that
planner.)

Headless: no Qt, no network.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP_DIR = tempfile.mkdtemp(prefix="permadesign_critic_test_")
_DB_PATH = os.path.join(_TMP_DIR, "permadesign_test.db")
import src.db.plants as _plants_mod  # noqa: E402
import src.permadesign_api as _api  # noqa: E402


def _use_our_db() -> None:
    from src.db.plants import init_db
    _plants_mod._DATA_DIR = _TMP_DIR
    _plants_mod._DB_PATH = _DB_PATH
    init_db()
    _api._DB_READY = True


import src.llm_design as llm  # noqa: E402
from src.design_critic import apply_repairs, evaluate_design  # noqa: E402

_EDM = {"latitude": 53.5461, "longitude": -113.4938}


def _habitat(**overrides):
    """A baseline 'everything is fine' habitat dict; overrides poke holes."""
    comp = {
        "native": {"ratio": 1.0, "score": 20, "max": 20},
        "keystone": {"species": ["willow"], "score": 10, "max": 15},
        "host": {"species": ["willow"], "score": 8, "max": 10},
        "bird_food": {"species": ["saskatoon"], "score": 6, "max": 10},
        "layers": {"present": ["overstory", "shrub_layer", "herbaceous"],
                   "score": 9, "max": 15},
        "structures": {"types": ["bee_hotel"], "score": 5, "max": 10},
        "bloom": {"months": [5, 6, 7, 8, 9], "gap_months": [],
                  "score": 18, "max": 20},
    }
    comp.update(overrides)
    return {"total": 70, "grade": "Solid habitat", "components": comp}


class TestEvaluateAndRepair(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        _use_our_db()

    def _project_with(self, queries):
        from src.permadesign_api import Project, query_plants
        proj = Project.create("critic-test", site_config=_EDM)
        for q in queries:
            rows = query_plants(query=q)
            self.assertTrue(rows, f"catalogue should match {q!r}")
            proj.place_plant(rows[0]["id"],
                             _EDM["latitude"], _EDM["longitude"])
        return proj

    def test_evaluate_design_returns_breakdown(self):
        proj = self._project_with(["yarrow"])
        h = evaluate_design(proj)
        self.assertIsNotNone(h)
        self.assertIn("total", h)
        self.assertIn("bloom", h["components"])

    def test_evaluate_empty_project_is_none(self):
        from src.permadesign_api import Project
        self.assertIsNone(evaluate_design(Project.create("e",
                                                         site_config=_EDM)))

    def test_repairs_fill_keystone_and_host_gaps(self):
        from src.permadesign_api import query_plants
        proj = self._project_with(["yarrow"])
        before = len(proj.placed_plants)
        msgs = apply_repairs(
            proj, query_plants,
            lambda row: (_EDM["latitude"], _EDM["longitude"]))
        after = len(proj.placed_plants)
        self.assertGreater(after, before)
        self.assertTrue(msgs)
        self.assertLessEqual(after - before, 3)   # repair cap
        # The repairs actually move the relevant scores off zero.
        h = evaluate_design(proj)
        self.assertGreater(h["components"]["keystone"]["score"], 0)

    def test_repairs_respect_cap(self):
        from src.permadesign_api import query_plants
        proj = self._project_with(["yarrow"])
        msgs = apply_repairs(
            proj, query_plants,
            lambda row: (_EDM["latitude"], _EDM["longitude"]),
            max_additions=1)
        self.assertLessEqual(len(msgs), 1)

    def test_healthy_design_needs_no_repairs(self):
        from src.permadesign_api import query_plants
        proj = self._project_with(["yarrow"])
        healthy = _habitat()
        msgs = apply_repairs(
            proj, query_plants,
            lambda row: (_EDM["latitude"], _EDM["longitude"]),
            habitat=healthy)
        self.assertEqual(msgs, [])

    def test_repairs_ask_where_to_put_the_plant_they_are_placing(self):
        # V2.91 (F183): where a plant goes depends on the plant, so
        # position_for is handed the row. Each spot asked for is used.
        from src.permadesign_api import query_plants
        proj = self._project_with(["yarrow"])
        before = {p["plant_id"] for p in proj.placed_plants}
        asked = []

        def spot(row):
            asked.append(row["id"])
            return (_EDM["latitude"] + 0.00002 * len(asked), _EDM["longitude"])

        msgs = apply_repairs(proj, query_plants, spot)
        self.assertTrue(msgs)
        added = {p["plant_id"] for p in proj.placed_plants} - before
        self.assertEqual(set(asked), added)

    def test_repairs_never_add_a_plant_that_needs_standing_water(self):
        # V2.91 (F183): the host-plant search led with Buckbean, a bog plant,
        # and the critic put it in a dry yard. It takes the next one now.
        from src.permadesign_api import query_plants
        rows = {r["common_name"]: r for r in query_plants()}
        wet, dry = rows["Buckbean"], rows["Wild Bergamot"]
        proj = self._project_with(["yarrow"])
        gaps = _habitat(keystone={"score": 0}, host={"score": 0})
        msgs = apply_repairs(proj, lambda **f: [wet, dry],
                             lambda row: (_EDM["latitude"], _EDM["longitude"]),
                             habitat=gaps)
        names = {p["common_name"] for p in proj.placed_plants}
        self.assertNotIn("Buckbean", names)
        self.assertIn("Wild Bergamot", names)
        self.assertEqual(len(msgs), 1)       # one plant, not the same twice


class TestThePlanIsRepaired(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        _use_our_db()

    def test_offline_designs_get_critic_repairs(self):
        # The deterministic critic runs on every plan: a planned design
        # should carry repair notes or already cover the gaps.
        project = llm.generate_design_offline(site_config=_EDM)
        h = evaluate_design(project)
        self.assertIsNotNone(h)
        self.assertGreater(h["components"]["keystone"]["score"], 0)


if __name__ == "__main__":
    unittest.main()
