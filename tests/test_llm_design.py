"""
tests/test_llm_design.py

The planner (``src.llm_design.generate_design_offline``) end to end: goals,
budget, communities, animals, the notes it writes, and how it spreads a plan
across the ground. Runs headless (no PyQt6, no network).

Until V3.92 most of this module drove the language-model planner through a
fake client, and tested its brief, its reply parser and its client's
configuration. That planner was retired (V3.90's plan, C4); what it shared with
the app's planner is tested here on the app's planner.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Sandbox + pin the DB (same pattern as the other facade tests).
_TMP_DIR = tempfile.mkdtemp(prefix="permadesign_llm_test_")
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
from src.errors import LLMError  # noqa: E402

_EDM = {"latitude": 53.5461, "longitude": -113.4938}


class TestThePlan(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        _use_our_db()

    def test_a_planned_design_is_analyzable(self):
        project = llm.generate_design_offline(site_config=_EDM)
        result = project.analyze()
        self.assertIn("habitat_score", result)
        self.assertIsNotNone(result["habitat_score"])

    def test_boundary_supplies_center_without_site_config(self):
        # A 30 m lot: until V3.90 this was 1.1 km by 0.66 km (73 ha), and the
        # planner's elevation lookup for it took nearly five minutes of the
        # suite. What it checks does not depend on the size.
        boundary = [(53.55, -113.5), (53.55, -113.49955),
                    (53.54973, -113.49955), (53.54973, -113.5)]
        project = llm.generate_design_offline(boundary=boundary)
        # A boundary alone anchors placement (no site_config needed); plants are
        # placed inside it. (Count is density-driven in V1.50, so don't pin it.)
        self.assertGreaterEqual(len(project.placed_plants), 1)
        poly = llm._boundary_polygon(boundary)
        from src.geometry import point_in_polygon
        for p in project.placed_plants:
            self.assertTrue(point_in_polygon(p["lat"], p["lng"], poly))


class TestGoalsAndOffline(unittest.TestCase):
    """Design-goal wiring, budget, communities and animals."""

    @classmethod
    def setUpClass(cls):
        _use_our_db()

    def test_unbacked_goal_recorded_as_warning(self):
        # year_round_interest is still unbacked (no data backs it). Only the
        # CLI and MCP can ask for it: the app does not offer it. Until V3.92
        # the note said it was "applied as guidance to the AI".
        project = llm.generate_design_offline(site_config=_EDM,
                                              goals=["year_round_interest"])
        warnings = project.as_dict()["properties"].get("generation_warnings", [])
        unbacked = [w for w in warnings if w.startswith("No plant data backs")]
        self.assertEqual(len(unbacked), 1, warnings)
        self.assertIn("Visually interesting all year", unbacked[0])
        self.assertNotRegex(" ".join(warnings), r"\bAI\b")

    def test_offline_budget_trims_and_notes(self):
        # A tight budget still yields a usable design and records a cost note.
        project = llm.generate_design_offline(
            site_config=_EDM, goals=["native_only"], budget=20)
        self.assertGreaterEqual(len(project.placed_plants), 1)
        warnings = project.as_dict()["properties"].get("generation_warnings", [])
        self.assertTrue(any("Estimated plant cost" in w for w in warnings),
                        f"cost note missing from {warnings}")

    def test_offline_no_budget_has_no_cost_note(self):
        project = llm.generate_design_offline(
            site_config=_EDM, goals=["native_only"])
        warnings = project.as_dict()["properties"].get("generation_warnings", [])
        self.assertFalse(any("Estimated plant cost" in w for w in warnings))

    def test_offline_places_multiple_communities(self):
        # D2: a pollinator design now lays down >=2 distinct seeded communities
        # as grouped units (previously a single default).
        project = llm.generate_design_offline(
            site_config=_EDM, goals=["pollinator"])
        names = set()
        for f in project.as_dict().get("features", []):
            props = f.get("properties", {})
            if props.get("element_type") == "plant":
                pn = (props.get("polyculture_name") or "").strip()
                if pn:
                    names.add(pn)
        self.assertGreaterEqual(
            len(names), 2, f"expected >=2 communities placed, got {names}")

    def test_offline_fauna_targeting_places_supporters(self):
        # Designing for the Monarch must include a plant that supports it
        # (milkweed); the offline path leads with such plants.
        from src.db.fauna import list_fauna
        from src.permadesign_api import query_plants
        mon = next(f for f in list_fauna() if f["common_name"] == "Monarch")
        project = llm.generate_design_offline(
            site_config=_EDM, goals=["native_only"], fauna_ids=[mon["id"]])
        placed = {p.get("plant_id") for p in project.placed_plants}
        supporters = {p["id"] for p in query_plants(supports_fauna_id=mon["id"])}
        self.assertTrue(supporters)
        self.assertTrue(placed & supporters,
                        "expected a Monarch-supporting plant in the design")

    def test_fauna_feedback_adds_supporter_when_missing(self):
        # A design holding only an unrelated plant; the wildlife step should
        # add a Monarch supporter so the chosen animal is actually served.
        # Called on its own (V3.26): in a whole run the design review's
        # keystone and bloom-gap additions now lead with Chokecherry and
        # Joe-Pye Weed, both Monarch food, and leave this step nothing to do.
        from src.db.fauna import list_fauna
        from src.permadesign_api import Project, query_plants
        mon = next(f for f in list_fauna() if f["common_name"] == "Monarch")
        spruce = query_plants(query="white spruce")[0]
        lat, lng = _EDM["latitude"], _EDM["longitude"]
        project = Project.create("x", site_config=_EDM)
        project.place_plant(spruce["id"], lat, lng, quantity=1)
        llm._apply_fauna_feedback(project, [mon["id"]], query_plants,
                                  (lat, lng), spot=lambda _row: (lat, lng))
        placed = {p.get("plant_id") for p in project.placed_plants}
        supporters = {p["id"] for p in query_plants(supports_fauna_id=mon["id"])}
        self.assertTrue(placed & supporters)
        warnings = project.as_dict()["properties"].get("generation_warnings", [])
        self.assertTrue(any("wildlife" in w.lower() for w in warnings))

    def test_safety_goal_caveat_recorded(self):
        # Pet friendly is now backed by a denylist filter, but carries an
        # honest "not a guarantee" caveat in the generation warnings.
        project = llm.generate_design_offline(site_config=_EDM,
                                              goals=["pet_friendly"])
        warnings = project.as_dict()["properties"].get("generation_warnings", [])
        self.assertTrue(any("guarantee" in w.lower() for w in warnings),
                        f"safety caveat missing from {warnings}")
        # And it should NOT be mislabelled as unbacked.
        self.assertFalse(any(w.startswith("No plant data backs")
                             for w in warnings))

    def test_apply_goal_feedback_repairs_unsatisfied_hard_goal(self):
        from src.permadesign_api import Project, query_plants
        from src.db.plants import get_plant
        non_native = next((p for p in query_plants()
                           if not p.get("native_to_alberta")), None)
        if non_native is None:
            self.skipTest("no non-native plants in catalogue")
        project = Project.create("t", site_config=_EDM)
        project.place_plant(non_native["id"], _EDM["latitude"], _EDM["longitude"])
        llm._apply_goal_feedback(project, ["native_only"], query_plants,
                                 (_EDM["latitude"], _EDM["longitude"]))
        placed = project.placed_plants
        # The repair adds at least one native to honour the goal (exact count
        # isn't pinned — the invariant is that a native was added).
        self.assertGreaterEqual(len(placed), 2)
        self.assertTrue(any(get_plant(p["plant_id"]).get("native_to_alberta")
                            for p in placed))
        warnings = project.as_dict()["properties"]["generation_warnings"]
        self.assertTrue(any("honour" in w.lower() for w in warnings))

    def test_a_food_producing_plan_places_plants(self):
        project = llm.generate_design_offline(site_config=_EDM,
                                              goals=["food_producing"])
        self.assertGreaterEqual(len(project.placed_plants), 1)

    def test_offline_with_no_goals_still_produces_design(self):
        project = llm.generate_design_offline(site_config=_EDM)
        self.assertGreaterEqual(len(project.placed_plants), 1)

    def test_offline_requires_site_location(self):
        with self.assertRaises(LLMError):
            llm.generate_design_offline(goals=["native_only"])


class TestPlacementSpread(unittest.TestCase):
    """V2.20 — a generated design must use the whole boundary and mass each
    species as repeated modest drifts, not one blob. Guards the regression
    where every group crammed along the boundary's north edge (row-major
    cell consumption + cohesion pull) leaving ~80% of the lot empty."""

    @classmethod
    def setUpClass(cls):
        _use_our_db()

    @staticmethod
    def _boundary():
        """~90 m × 54 m rectangle at Edmonton, as (lat, lng) corners."""
        import math
        lat0, lng0 = 53.5461, -113.4938
        dlat = 90.0 / 111320.0
        dlng = 54.0 / (111320.0 * math.cos(math.radians(lat0)))
        return [(lat0, lng0), (lat0 + dlat, lng0),
                (lat0 + dlat, lng0 + dlng), (lat0, lng0 + dlng)]

    def _generate(self):
        """18 yarrow and 4 willow through the layout engine the planner runs:
        the density pass, then placement. (Until V3.92 a fake model handed
        the language-model planner this list.)"""
        from src.layout import default_layout_for
        from src.permadesign_api import Project
        b = self._boundary()
        items = []
        for name, qty in (("yarrow", 18), ("willow", 4)):
            row = _api.query_plants(query=name)[0]
            items.append((row["id"], qty, default_layout_for(row.get("plant_type"))))
        project = Project.create("spread", boundary=b)
        items = llm._apply_density(items, b, "balanced", [])
        llm._place_within_boundary(project, items, [], b,
                                   llm._design_center(b, None))
        return project

    def test_design_covers_the_boundary(self):
        project = self._generate()
        placed = project.placed_plants
        self.assertGreater(len(placed), 10)
        b = self._boundary()
        b_lat_span = max(p[0] for p in b) - min(p[0] for p in b)
        b_lng_span = max(p[1] for p in b) - min(p[1] for p in b)
        lat_span = (max(p["lat"] for p in placed)
                    - min(p["lat"] for p in placed))
        lng_span = (max(p["lng"] for p in placed)
                    - min(p["lng"] for p in placed))
        self.assertGreaterEqual(
            lat_span / b_lat_span, 0.5,
            f"plants cover only {lat_span / b_lat_span:.0%} of the "
            f"boundary's north–south span — the top-band regression")
        self.assertGreaterEqual(
            lng_span / b_lng_span, 0.5,
            f"plants cover only {lng_span / b_lng_span:.0%} of the "
            f"boundary's east–west span")

    def test_species_repeat_as_separated_drifts(self):
        import math
        project = self._generate()
        yid = _api.query_plants(query="yarrow")[0]["id"]
        pts = [(p["lat"], p["lng"]) for p in project.placed_plants
               if p.get("plant_id") == yid]
        self.assertGreater(len(pts), 9, "density expansion should have "
                                        "grown the yarrow beyond one drift")
        cos_lat = math.cos(math.radians(pts[0][0]))
        max_d = 0.0
        for i, a in enumerate(pts):
            for c in pts[i + 1:]:
                dx = (c[1] - a[1]) * 111320.0 * cos_lat
                dy = (c[0] - a[0]) * 111320.0
                max_d = max(max_d, (dx * dx + dy * dy) ** 0.5)
        self.assertGreater(max_d, 20.0,
                           "one species should spread as repeated drifts "
                           "across the lot, not pool in a single blob")

    def test_split_into_drifts_caps_group_size(self):
        yid = _api.query_plants(query="yarrow")[0]["id"]
        out = llm._split_into_drifts([(yid, 20, "")])
        self.assertEqual(sum(q for _, q, _ in out), 20)
        self.assertTrue(all(q <= llm._DRIFT_MAX_DEFAULT for _, q, _ in out))
        self.assertGreaterEqual(len(out), 3)

    def test_generation_is_deterministic(self):
        p1 = self._generate()
        p2 = self._generate()
        pts1 = sorted((p["plant_id"], round(p["lat"], 9), round(p["lng"], 9))
                      for p in p1.placed_plants)
        pts2 = sorted((p["plant_id"], round(p["lat"], 9), round(p["lng"], 9))
                      for p in p2.placed_plants)
        self.assertEqual(pts1, pts2)


if __name__ == "__main__":
    unittest.main()
