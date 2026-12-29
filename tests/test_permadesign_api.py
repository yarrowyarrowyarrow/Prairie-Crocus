"""
tests/test_permadesign_api.py

Tests for the Qt-free public scripting facade (src/permadesign_api.py) —
the surface AI agents / CLI / MCP server drive. These run under bare
python (no PyQt6), proving the dual-user goal: the whole place →
analyze → save flow works without a QApplication.

Uses the temp-DB seed pattern so the real seeded catalogue backs the
queries and scoring.
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Redirect the DB to a temp dir BEFORE importing the API (which inits it).
_TMP_DIR = tempfile.mkdtemp(prefix="permadesign_api_test_")
import src.db.plants as _plants_mod  # noqa: E402
_plants_mod._DATA_DIR = _TMP_DIR
_plants_mod._DB_PATH = os.path.join(_TMP_DIR, "permadesign_test.db")

from src.permadesign_api import (  # noqa: E402
    Project,
    query_plants,
    list_polycultures,
    list_structures,
    run_analysis,
)
from src.errors import (  # noqa: E402
    PermaDesignError,
    ProjectError,
    PlantNotFoundError,
    PolycultureNotFoundError,
)


_EDM = (53.5461, -113.4938)
_BOUNDARY = [
    (53.55, -113.50), (53.55, -113.49),
    (53.54, -113.49), (53.54, -113.50),
]


class TestQueries(unittest.TestCase):

    def test_query_plants_returns_rows(self):
        plants = query_plants()
        self.assertGreater(len(plants), 0)
        self.assertIn("id", plants[0])
        self.assertIn("common_name", plants[0])

    def test_query_plants_filter(self):
        native = query_plants(native_only=True)
        all_plants = query_plants()
        self.assertLessEqual(len(native), len(all_plants))
        # every returned plant is actually native
        self.assertTrue(all(p.get("native_to_alberta") for p in native))

    def test_list_polycultures(self):
        polys = list_polycultures()
        self.assertIsInstance(polys, list)
        if polys:
            self.assertIn("id", polys[0])

    def test_list_structures(self):
        structs = list_structures()
        self.assertGreater(len(structs), 0)
        self.assertIn("id", structs[0])


class TestProjectLifecycle(unittest.TestCase):

    def test_create_empty(self):
        p = Project.create("Test Yard")
        self.assertEqual(p.name, "Test Yard")
        self.assertEqual(p.placed_plants, [])
        self.assertEqual(p.structures, [])

    def test_create_with_boundary(self):
        p = Project.create("Bounded", boundary=_BOUNDARY)
        d = p.as_dict()
        kinds = [f["properties"].get("element_type") for f in d["features"]]
        self.assertIn("property_boundary", kinds)

    def test_place_plant(self):
        p = Project.create("Planted", boundary=_BOUNDARY)
        plant = query_plants()[0]
        p.place_plant(plant["id"], *_EDM)
        placed = p.placed_plants
        self.assertEqual(len(placed), 1)
        self.assertEqual(placed[0]["plant_id"], plant["id"])

    def test_place_plant_unknown_id_raises(self):
        p = Project.create("X")
        with self.assertRaises(PlantNotFoundError):
            p.place_plant(10_000_000, *_EDM)
        # and PlantNotFoundError is a PermaDesignError
        self.assertTrue(issubclass(PlantNotFoundError, PermaDesignError))

    def test_place_structure(self):
        p = Project.create("S")
        p.place_structure("pond", *_EDM)
        structs = p.structures
        self.assertEqual(len(structs), 1)
        self.assertEqual(structs[0].get("id"), "pond")

    def test_place_polyculture_unknown_raises(self):
        p = Project.create("X")
        with self.assertRaises(PolycultureNotFoundError):
            p.place_polyculture(10_000_000, *_EDM)

    def test_place_polyculture_real(self):
        polys = list_polycultures()
        if not polys:
            self.skipTest("no seeded polycultures")
        p = Project.create("Community")
        p.place_polyculture(polys[0]["id"], *_EDM)
        # A community expands into ≥1 plant feature.
        self.assertGreaterEqual(len(p.placed_plants), 1)

    def test_save_load_round_trip(self):
        tmp = Path(_TMP_DIR) / "round_trip.perma.geojson"
        p = Project.create("RoundTrip", boundary=_BOUNDARY)
        plant = query_plants()[0]
        p.place_plant(plant["id"], *_EDM)
        p.save(str(tmp))

        loaded = Project.load(str(tmp))
        self.assertEqual(loaded.name, "RoundTrip")
        self.assertEqual(len(loaded.placed_plants), 1)
        self.assertEqual(loaded.as_dict(), p.as_dict())

    def test_load_missing_file_raises_project_error(self):
        with self.assertRaises(ProjectError):
            Project.load("/no/such/path/x.perma.geojson")

    def test_load_garbage_raises_project_error(self):
        bad = Path(_TMP_DIR) / "bad.json"
        bad.write_text("{ not json", encoding="utf-8")
        with self.assertRaises(ProjectError):
            Project.load(str(bad))

    def test_load_non_project_json_raises(self):
        notproj = Path(_TMP_DIR) / "notproj.json"
        notproj.write_text('{"hello": "world"}', encoding="utf-8")
        with self.assertRaises(ProjectError):
            Project.load(str(notproj))


class TestSiteSettingsKept(unittest.TestCase):
    """A setting given is a setting saved (F339, V4.38). ``Project.create``
    kept eight ``site_config`` keys until then and dropped the rest the app
    writes: a scripted design saved without its street, and the app assumed
    south (the V4.24 park lost its street that way)."""

    #: A value of each kind for every key the app itself writes into
    #: ``site_config``: the pin (``map_events``), what the site lookup brings
    #: (``map_events``, ``soil_flow``, ``wind_flow``), Plan My Yard's answers
    #: (``controllers/generation.py``) and ``new_project``'s own fields.
    GIVEN = {
        "latitude": 53.5461, "longitude": -113.4938,
        "pin_label": "10423 82 Ave NW",
        "street_side": "north-east", "yard_setting": "back",
        "plan_mulch_rings": True, "plan_fullness": "summers",
        "priorities": ["pollinators", "birds"],
        "soil_ph": 6.8, "soil_texture": "Loam",
        "soil": {"summary": {"ph_top": 6.8, "texture_class": "Loam"}},
        "rainfall": {"annual_mm": 456}, "elevation": 668.0,
        "hardiness": {"zone": "4a"}, "winter": {"snow_days": 120},
        "data_fetched_at": "2026-12-20T00:00:00+00:00",
        "wind_prevailing_deg": 292.5, "wind_mean_kmh": 14.2,
        "wind_exposure": "exposed",
        "area_m2": 150.0, "hardiness_zone": "4a", "soil_type": "loam",
        "sun_exposure": "full",
    }

    def test_every_setting_the_app_writes_is_kept(self):
        sc = Project.create("Kept", site_config=dict(self.GIVEN)
                            ).as_dict()["properties"]["site_config"]
        for key, value in self.GIVEN.items():
            self.assertEqual(sc.get(key), value, key)

    def test_a_setting_nothing_writes_yet_is_kept_too(self):
        # The rule is every key, not a longer list: the next setting the
        # app learns to store reaches a scripted design without an edit here.
        sc = Project.create("Kept", site_config={"some_future_key": [1, 2]}
                            ).as_dict()["properties"]["site_config"]
        self.assertEqual(sc["some_future_key"], [1, 2])

    def test_the_name_names_the_design_and_is_not_a_setting(self):
        p = Project.create("Named", site_config={"street_side": "west"})
        self.assertEqual(p.name, "Named")
        self.assertNotIn("name", p.as_dict()["properties"]["site_config"])

    def test_the_callers_dict_is_copied_not_shared(self):
        given = {"priorities": ["pollinators"]}
        p = Project.create("Copied", site_config=given)
        given["priorities"].append("birds")
        self.assertEqual(p.as_dict()["properties"]["site_config"]
                         ["priorities"], ["pollinators"])

    def test_the_settings_survive_a_save_and_a_load(self):
        path = Path(_TMP_DIR) / "site_settings.perma.geojson"
        Project.create("Saved", site_config=dict(self.GIVEN),
                       boundary=_BOUNDARY).save(str(path))
        sc = Project.load(str(path)).as_dict()["properties"]["site_config"]
        for key, value in self.GIVEN.items():
            self.assertEqual(sc.get(key), value, key)


class TestAnalysis(unittest.TestCase):

    def test_run_analysis_shape(self):
        p = Project.create("Analyzed", boundary=_BOUNDARY)
        for plant in query_plants(native_only=True)[:5]:
            p.place_plant(plant["id"], _EDM[0], _EDM[1])
        result = run_analysis(p)
        self.assertIn("habitat_score", result)
        self.assertIn("warnings", result)
        hs = result["habitat_score"]
        self.assertIsNotNone(hs)
        self.assertGreaterEqual(hs["total"], 0)
        self.assertLessEqual(hs["total"], 100)
        self.assertIn("components", hs)

    def test_run_analysis_empty_project(self):
        p = Project.create("Empty")
        result = run_analysis(p)
        # Nothing placed → no score, but warnings list the gaps.
        self.assertIsNone(result["habitat_score"])
        self.assertTrue(result["warnings"])

    def test_analyze_method_matches_run_analysis(self):
        p = Project.create("M", boundary=_BOUNDARY)
        plant = query_plants()[0]
        p.place_plant(plant["id"], *_EDM)
        self.assertEqual(p.analyze(), run_analysis(p))

    def test_structures_count_in_score(self):
        p = Project.create("Struct")
        p.place_structure("pond", *_EDM)
        p.place_structure("bee_hotel", 53.55, -113.49)
        hs = run_analysis(p)["habitat_score"]
        self.assertIsNotNone(hs)
        # Each kind by what it does (F256, V3.79): a pond 4, a bee hotel 2.
        self.assertEqual(hs["components"]["structures"]["score"], 6)


class TestNoQtImport(unittest.TestCase):
    """The whole point of the facade: it must import and run without
    PyQt6 even being installed. We check the *import statements* (via
    AST), not the source text — the module docstring legitimately
    mentions "PyQt6" in prose explaining why it avoids it.

    The transitive closure matters too: importing permadesign_api must
    not pull PyQt6 into sys.modules. This test runs in a CI env without
    PyQt6, so a stray Qt import would already crash the module import
    above — but we assert it explicitly for clarity."""

    def test_module_import_statements_have_no_qt(self):
        import ast
        import src.permadesign_api as api
        tree = ast.parse(open(api.__file__, encoding="utf-8").read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertFalse(
                        alias.name.startswith("PyQt6"),
                        f"unexpected `import {alias.name}`",
                    )
            elif isinstance(node, ast.ImportFrom):
                self.assertFalse(
                    (node.module or "").startswith("PyQt6"),
                    f"unexpected `from {node.module} import …`",
                )

    def test_import_does_not_pull_in_pyqt6(self):
        """In a fresh interpreter (V3.90). In the suite's own process another
        module had always imported PyQt6 first, so this skipped on every run,
        CI's included, and proved nothing."""
        import subprocess
        root = str(Path(__file__).resolve().parent.parent)
        out = subprocess.run(
            [sys.executable, "-c",
             "import sys; import src.permadesign_api; print('PyQt6' in sys.modules)"],
            cwd=root, capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr[-2000:])
        self.assertEqual(out.stdout.split()[-1], "False",
                         "importing the facade imported PyQt6")


if __name__ == "__main__":
    unittest.main()
