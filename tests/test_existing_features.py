"""
tests/test_existing_features.py

V1.49 — marking EXISTING on-site trees / buildings as shade casters for the
design generator. These ride the existing structure placement pipeline via
reserved ids (existing_tree / existing_building) and are written as their own
project feature types (NOT placeable structures, NOT habitat-score structures).

Covers the data + controller logic without Qt: the synthetic struct-defs, the
controller routing (structure callback → existing_* feature), shade-model
pickup, removal, save/reload round-trip, and that they don't leak into the
structure catalogue or habitat score. A Qt smoke test for the panel buttons
skips gracefully when PyQt6 is unavailable.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import qapp  # noqa: E402
from src.db.structures import (  # noqa: E402
    existing_feature_def, get_all_structures, get_structure,
    EXISTING_TREE_ID, EXISTING_BUILDING_ID, EXISTING_FEATURE_IDS,
)
from src.project import new_project, project_to_map_data  # noqa: E402


class _FakeStatus:
    def showMessage(self, *a, **k):
        pass


class _FakeMain:
    """Minimal MainWindow stand-in for the map-event handlers."""

    def __init__(self):
        self._project = new_project("t")
        self._existing_feature_height_m = None
        self._undo = []
        self._modified = False

    def _push_undo(self, e):
        self._undo.append(e)

    def _mark_modified(self):
        self._modified = True

    def statusBar(self):
        return _FakeStatus()

    def _sync_planning_panel(self):
        pass


def _router(main):
    from src.controllers.map_events import MapEventRouter
    return MapEventRouter(main)


class TestExistingFeatureDefs(unittest.TestCase):
    def test_tree_is_circle_building_is_rectangle(self):
        t = existing_feature_def(EXISTING_TREE_ID, size_m=8.0, height_m=10.0)
        b = existing_feature_def(EXISTING_BUILDING_ID, size_m=6.0, height_m=5.0)
        self.assertEqual(t["shape"], "circle")
        self.assertEqual(t["height_m"], 10.0)
        self.assertEqual(b["shape"], "rectangle")
        self.assertEqual(b["width_m"], 6.0)

    def test_reserved_ids_not_in_structure_catalogue(self):
        # Existing features must NOT appear among placeable structures, and
        # must NOT resolve via get_structure (so they never count for habitat
        # score or show in the browser).
        ids = {s["id"] for s in get_all_structures()}
        self.assertFalse(EXISTING_FEATURE_IDS & ids)
        self.assertIsNone(get_structure(EXISTING_TREE_ID))
        self.assertIsNone(get_structure(EXISTING_BUILDING_ID))

    def test_not_in_habitat_structure_ids(self):
        from src.habitat_score import HABITAT_STRUCTURE_IDS
        self.assertFalse(EXISTING_FEATURE_IDS & HABITAT_STRUCTURE_IDS)


class TestControllerRouting(unittest.TestCase):
    def test_marking_writes_existing_feature_with_height(self):
        main = _FakeMain()
        main._existing_feature_height_m = 11.0   # stashed by mode controller
        _router(main)._on_structure_placed(
            EXISTING_TREE_ID, "Existing tree", 53.5, -113.5, 8.0)
        feats = [f for f in main._project["features"]
                 if f["properties"]["element_type"] == "existing_tree"]
        self.assertEqual(len(feats), 1)
        p = feats[0]["properties"]
        self.assertEqual(p["height_m"], 11.0)
        self.assertEqual(p["canopy_radius_m"], 4.0)   # size 8 → radius 4
        self.assertTrue(main._modified)

    def test_existing_tree_undo_entry_carries_full_render_def(self):
        # Regression (V1.82): redo must redraw the GREEN CIRCLE, not the
        # default box — so the undo entry carries the full existing_feature_def
        # (shape + colours), not a bare {id,name,size_m} stub.
        main = _FakeMain()
        main._existing_feature_height_m = 10.0
        _router(main)._on_structure_placed(
            EXISTING_TREE_ID, "Existing tree", 53.5, -113.5, 8.0)
        self.assertTrue(main._undo)
        sd = main._undo[-1]["struct_def"]
        self.assertEqual(sd["shape"], "circle")
        self.assertEqual(sd["fill_color"], "#7cb342")
        self.assertEqual(sd["name"], "Existing tree")
        self.assertEqual(sd["height_m"], 10.0)

    def test_existing_building_undo_entry_is_rectangle(self):
        main = _FakeMain()
        _router(main)._on_structure_placed(
            EXISTING_BUILDING_ID, "Existing building", 53.5, -113.5, 6.0)
        sd = main._undo[-1]["struct_def"]
        self.assertEqual(sd["shape"], "rectangle")

    def test_building_default_height_when_unstashed(self):
        main = _FakeMain()  # height stash left at None
        _router(main)._on_structure_placed(
            EXISTING_BUILDING_ID, "Existing building", 53.5, -113.5, 6.0)
        p = [f["properties"] for f in main._project["features"]
             if f["properties"]["element_type"] == "existing_building"][0]
        self.assertEqual(p["height_m"], 5.0)          # building default

    def test_real_structure_still_writes_structure(self):
        main = _FakeMain()
        _router(main)._on_structure_placed(
            "bee_hotel", "Bee Hotel", 53.5, -113.5, 0.6)
        ets = {f["properties"]["element_type"]
               for f in main._project["features"]}
        self.assertIn("structure", ets)
        self.assertNotIn("existing_tree", ets)

    def test_removal_drops_existing_feature(self):
        main = _FakeMain()
        main._existing_feature_height_m = 8.0
        r = _router(main)
        r._on_structure_placed(EXISTING_TREE_ID, "Existing tree",
                               53.5, -113.5, 6.0)
        r._on_structure_removed("m1", EXISTING_TREE_ID, 53.5, -113.5)
        left = [f for f in main._project["features"]
                if f["properties"]["element_type"] == "existing_tree"]
        self.assertEqual(left, [])


class TestShadeIntegration(unittest.TestCase):
    def test_shade_model_reads_marked_features(self):
        from src.shade import casters_from_project
        main = _FakeMain()
        main._existing_feature_height_m = 9.0
        r = _router(main)
        r._on_structure_placed(EXISTING_TREE_ID, "Tree", 53.5, -113.5, 7.0)
        casters = casters_from_project(main._project)
        self.assertEqual(len(casters), 1)
        self.assertEqual(casters[0]["height_m"], 9.0)
        self.assertAlmostEqual(casters[0]["radius_m"], 3.5)


class TestReloadRoundTrip(unittest.TestCase):
    def test_existing_feature_renders_on_reload(self):
        # project_to_map_data must reconstruct a struct_def so the map can draw
        # marked features through the normal loadStructure path.
        p = new_project("t")
        p["features"].append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [-113.5, 53.5]},
            "properties": {"element_type": "existing_tree", "height_m": 9.0,
                           "canopy_radius_m": 4.0, "label": "Big spruce",
                           "struct_id": "existing_tree", "size_m": 8.0},
        })
        md = project_to_map_data(p)
        self.assertEqual(len(md["structures"]), 1)
        sd = md["structures"][0]["struct_def"]
        self.assertEqual(sd["shape"], "circle")
        self.assertEqual(sd["name"], "Big spruce")

    def test_save_reload_preserves_feature(self):
        import tempfile
        from src.project import save_project, load_project
        p = new_project("t")
        p["features"].append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [-113.5, 53.5]},
            "properties": {"element_type": "existing_building", "height_m": 6.0,
                           "canopy_radius_m": 5.0, "struct_id":
                           "existing_building", "size_m": 10.0},
        })
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.perma.geojson")
            save_project(p, path)
            reloaded = load_project(path)
        ets = [f["properties"]["element_type"] for f in reloaded["features"]]
        self.assertIn("existing_building", ets)


def _qt_available():
    try:
        import PyQt6  # noqa: F401
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except Exception:
        return False


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestSitePanelHasNoFeaturesTab(unittest.TestCase):
    """V3.81 (F278): Site › Features retired. Its hand tools are the Yard
    tab's Building and Tree (tests/test_yard_palette.py), and what Scan this
    area shows under it is built here and held by the Yard tab."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls._app = qapp()

    def test_no_features_tab_and_the_scan_extras(self):
        from src.site_panel import SitePanel
        panel = SitePanel()
        self.addCleanup(panel.deleteLater)
        labels = [panel._tabs.tabText(i) for i in range(panel._tabs.count())]
        self.assertNotIn("Features", labels)
        self.assertFalse(hasattr(panel, "features_page"))
        self.assertFalse(hasattr(panel, "_existing_box"))
        extras = panel.already_here_extras
        for name in ("_osm_status", "_features_more", "_sat_align_box",
                     "_caster_summary"):
            self.assertTrue(extras.isAncestorOf(getattr(panel, name)), name)
        panel.set_osm_status("Scanning")
        self.assertEqual(panel._osm_status.text(), "Scanning")

    def test_the_scans_settings_are_folded_and_its_old_imports_gone(self):
        """V3.96, the owner: the page "is a bit verbose and I believe could
        be tremendously simplified"."""
        from PyQt6.QtWidgets import QPushButton
        from src.site_panel import SitePanel
        panel = SitePanel()
        self.addCleanup(panel.deleteLater)
        words = [b.text() for b in
                 panel.already_here_extras.findChildren(QPushButton)]
        self.assertNotIn("Import Building Outlines", words)
        self.assertNotIn("Import Tree Outlines", words)
        fold = panel._scan_settings
        self.assertTrue(fold.isAncestorOf(panel._sat_align_box))
        self.assertTrue(fold.isAncestorOf(panel._tree_min_height))
        self.assertTrue(fold.isHidden())
        panel._scan_settings_btn.setChecked(True)
        self.assertFalse(fold.isHidden())
        self.assertTrue(panel._scan_settings_btn.text().startswith("▾"))

    def test_on_a_small_laptop_the_scans_settings_scroll(self):
        """F519 (V5.20): with more in it than the page has room for, the list
        above gave way to its last row and the satellite's alignment, the last
        of the settings, was drawn no pixel tall."""
        from PyQt6.QtWidgets import QAbstractSpinBox, QLabel, QPushButton
        from src.site_panel import SitePanel
        from src.yard_palette import YardPalette
        panel, page = SitePanel(), YardPalette()
        self.addCleanup(panel.deleteLater)
        self.addCleanup(page.deleteLater)
        page.set_scan_extras(panel.already_here_extras)
        page.resize(390, 464)                # beside the map at 1280 × 672
        page.show()
        page.choose("scan")
        panel._scan_settings_btn.setChecked(True)
        for _ in range(6):
            self._app.processEvents()
        inside = panel._scan_settings.widget()
        self.assertTrue(panel._sat_align_box.isVisible())
        for kind in (QLabel, QPushButton, QAbstractSpinBox):
            for w in inside.findChildren(kind):
                if w.isVisible():
                    needs = (w.heightForWidth(w.width())
                             if w.hasHeightForWidth()
                             else w.sizeHint().height())
                    self.assertGreaterEqual(w.height(), needs,
                                            w.text() or type(w).__name__)
        self.assertGreater(
            panel._scan_settings.verticalScrollBar().maximum(), 0)
        self.assertGreater(panel._scan_settings.height(), 100)
        page.resize(390, 900)                # and where there is room, whole
        for _ in range(6):
            self._app.processEvents()
        self.assertEqual(
            panel._scan_settings.verticalScrollBar().maximum(), 0)


if __name__ == "__main__":
    unittest.main()
