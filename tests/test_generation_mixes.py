"""
tests/test_generation_mixes.py — the planner drives the app's placement
modes end-to-end (V2.23).

The manual app can repeat a community N times in a pattern, scatter a
weighted MIX of communities as pockets, and interleave a weighted MIX of
species through one stand (the Communities tab / Place Mix gestures).
These tests pin the layout engine's equivalents — a community group's
``count`` + ``layout``, ``community_mixes`` and ``plant_mixes`` — placed
deterministically with no network, and the planner's own picks of them
(``TestOfflinePlanners``, ``TestOfflineEndToEnd``).

Until V3.92 the engine was reached through the language-model planner with a
fake client; it is now driven directly, with the shapes the planner hands it.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP_DIR = tempfile.mkdtemp(prefix="permadesign_mixes_test_")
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

_EDM = {"latitude": 53.5461, "longitude": -113.4938}


def _smallest_communities(n: int) -> list[dict]:
    """The n seeded communities with the smallest natural footprint —
    keeps multi-pocket placements comfortably inside the default boundary."""
    from src.db.polycultures import (
        community_natural_radius, get_polyculture_by_id,
    )
    comms = [c for c in _api.list_polycultures() if c.get("id") is not None]
    # Only communities this site can take (V2.85): since F154 a community with
    # a member not native to the yard's province is not offered, and the
    # smallest seeded one ("Prairie Pollinator Garden") carries Canada
    # Goldenrod, which VASCAN records for Saskatchewan and not Alberta.
    comms = llm._communities_for_site(comms, llm._site_filters(_EDM), 0.0)
    comms.sort(key=lambda c: community_natural_radius(
        get_polyculture_by_id(c["id"]) or {}))
    return comms[:n]


def _community_instances(project) -> dict[str, set]:
    """polyculture_name → set of distinct center anchors among placed plants."""
    out: dict[str, set] = {}
    for p in project.placed_plants:
        name = p.get("polyculture_name")
        clat, clng = (p.get("polyculture_center_lat"),
                      p.get("polyculture_center_lng"))
        if name and clat is not None:
            out.setdefault(name, set()).add((round(clat, 7), round(clng, 7)))
    return out


class TestMixCounts(unittest.TestCase):

    def test_expected_mix_counts_match_even_split(self):
        counts = llm._expected_mix_counts([(1, 2), (2, 1)], 6)
        self.assertEqual(counts, {1: 4, 2: 2})


def _place(groups=(), community_mixes=(), plant_mixes=()):
    """Place community groups and mixes around the Edmonton pin, the way the
    planner hands them to the layout engine."""
    from src.permadesign_api import Project
    project = Project.create("t", site_config=_EDM)
    llm._place_within_boundary(
        project, [], list(groups), None,
        (_EDM["latitude"], _EDM["longitude"]),
        community_mixes=list(community_mixes), plant_mixes=list(plant_mixes))
    return project


class TestMixPlacement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _use_our_db()

    def test_community_count_places_n_instances(self):
        comm = _smallest_communities(1)[0]
        project = _place(groups=[{"id": comm["id"], "count": 2, "layout": ""}])
        instances = _community_instances(project)
        self.assertIn(comm["name"], instances)
        self.assertEqual(len(instances[comm["name"]]), 2,
                         "count: 2 should yield two distinct anchors")

    def test_community_row_layout_places_n_instances(self):
        comm = _smallest_communities(1)[0]
        project = _place(groups=[{"id": comm["id"], "count": 3,
                                  "layout": "row"}])
        instances = _community_instances(project)
        self.assertEqual(len(instances.get(comm["name"], set())), 3)

    def test_community_mix_honours_weight_ratio(self):
        a, b = _smallest_communities(2)
        project = _place(community_mixes=[{
            "members": [(a["id"], 2), (b["id"], 1)], "count": 6,
            "layout": ""}])
        instances = _community_instances(project)
        self.assertEqual(len(instances.get(a["name"], set())), 4,
                         "2:1 over six pockets = 4 of the heavier type")
        self.assertEqual(len(instances.get(b["name"], set())), 2)

    def test_plant_mix_interleaves_by_ratio(self):
        yarrow = _api.query_plants(query="yarrow")[0]["id"]
        bergamot = _api.query_plants(query="wild bergamot")[0]["id"]
        project = _place(plant_mixes=[{
            "members": [(yarrow, 3), (bergamot, 1)], "quantity": 8,
            "layout": "grid"}])
        counts: dict[int, int] = {}
        for p in project.placed_plants:
            counts[p["plant_id"]] = counts.get(p["plant_id"], 0) + 1
        self.assertEqual(counts.get(yarrow, 0), 6,
                         "3:1 over eight positions = six of the heavier")
        self.assertEqual(counts.get(bergamot, 0), 2)
        for p in project.placed_plants:
            self.assertAlmostEqual(p["lat"], _EDM["latitude"], delta=0.01)
            self.assertAlmostEqual(p["lng"], _EDM["longitude"], delta=0.01)

    def test_mix_placement_is_deterministic(self):
        a, b = _smallest_communities(2)
        yarrow = _api.query_plants(query="yarrow")[0]["id"]
        gaillardia = _api.query_plants(query="gaillardia")[0]["id"]

        def _coords():
            project = _place(
                plant_mixes=[{"members": [(yarrow, 2), (gaillardia, 1)],
                              "quantity": 9, "layout": "drift"}],
                community_mixes=[{"members": [(a["id"], 1), (b["id"], 1)],
                                  "count": 4, "layout": ""}])
            return sorted((p["plant_id"], round(p["lat"], 9),
                           round(p["lng"], 9))
                          for p in project.placed_plants)

        first = _coords()
        self.assertTrue(first)
        self.assertEqual(first, _coords())


class TestOfflinePlanners(unittest.TestCase):
    """The no-LLM path builds the same mix/count structures deterministically
    from the ranked pool + site capacity (V2.23) — pure planner units."""

    @classmethod
    def setUpClass(cls):
        _use_our_db()

    def _pool(self, *types):
        return [{"id": i + 1, "plant_type": t} for i, t in enumerate(types)]

    def test_meadow_mix_is_matrix_dominant(self):
        pool = self._pool("wildflower", "grass", "wildflower", "shrub",
                          "wildflower")
        mix = llm._offline_plant_mix(pool, capacity=120, frac=0.6)
        self.assertIsNotNone(mix)
        self.assertEqual(mix["members"][0], (2, 3),
                         "the first grass leads at weight 3")
        self.assertEqual([m[1] for m in mix["members"]], [3, 1, 1])
        self.assertEqual(mix["layout"], "drift")
        self.assertEqual(mix["quantity"], min(48, int(120 * 0.6 * 0.35)))

    def test_forb_blend_without_grass_needs_three(self):
        self.assertIsNone(llm._offline_plant_mix(
            self._pool("wildflower", "wildflower"), 100, 0.6))
        mix = llm._offline_plant_mix(
            self._pool("wildflower", "herb", "wildflower"), 100, 0.6)
        self.assertIsNotNone(mix)
        self.assertEqual([m[1] for m in mix["members"]], [1, 1, 1])

    def test_quantity_clamped_small_site(self):
        mix = llm._offline_plant_mix(
            self._pool("grass", "wildflower"), capacity=6, frac=0.3)
        self.assertEqual(mix["quantity"], 8, "floor keeps a visible stand")

    def test_community_plan_shapes(self):
        self.assertEqual(llm._offline_community_plan([], 100), ([], []))
        groups, mixes = llm._offline_community_plan([7], capacity=30)
        self.assertEqual(groups, [{"id": 7, "count": 2, "layout": ""}])
        self.assertEqual(mixes, [])
        groups, mixes = llm._offline_community_plan([7], capacity=10)
        self.assertEqual(groups[0]["count"], 1)
        groups, mixes = llm._offline_community_plan([7, 8, 9], capacity=60)
        self.assertEqual(groups, [])
        self.assertEqual(mixes[0]["members"], [(7, 2), (8, 1), (9, 1)])
        self.assertEqual(mixes[0]["count"], 5)   # len(ids) + 2 (roomy site)

    def test_shared_budget_trim_drops_communities_first(self):
        a, b = _smallest_communities(2)
        p_items = [(_api.query_plants(query="yarrow")[0]["id"], 2, "")]
        c_mixes = [{"members": [(a["id"], 1), (b["id"], 1)], "count": 4,
                    "layout": ""}]
        p2, pm2, cg2, cm2, dropped = llm._trim_spec_to_budget(
            list(p_items), [], [], list(c_mixes), budget=5.0)
        self.assertEqual(cm2, [], "a $5 budget can't afford pockets")
        self.assertTrue(p2, "plants must survive to carry the design")
        self.assertGreaterEqual(dropped, 1)
        # No budget → everything passes through untouched.
        res = llm._trim_spec_to_budget(list(p_items), [], [], list(c_mixes),
                                       budget=None)
        self.assertEqual(res[3], c_mixes)


class TestOfflineEndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _use_our_db()

    def test_offline_design_places_community_pockets_and_analyzes(self):
        project = llm.generate_design_offline(
            site_config=_EDM, goals=["pollinator"])
        instances = _community_instances(project)
        total_pockets = sum(len(v) for v in instances.values())
        self.assertGreaterEqual(
            total_pockets, 2,
            "offline pollinator goals should yield a community mosaic "
            f"(got {instances})")
        self.assertGreaterEqual(len(project.placed_plants), 8)
        self.assertIn("habitat_score", project.analyze())

    def test_offline_is_deterministic(self):
        def _coords():
            p = llm.generate_design_offline(site_config=_EDM,
                                            goals=["pollinator"])
            return sorted((r["plant_id"], round(r["lat"], 9),
                           round(r["lng"], 9)) for r in p.placed_plants)
        self.assertEqual(_coords(), _coords())


if __name__ == "__main__":
    unittest.main()
