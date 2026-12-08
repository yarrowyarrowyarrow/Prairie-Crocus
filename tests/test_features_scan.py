"""
tests/test_features_scan.py — Site › Features › Scan this area (F207, V3.10).

Buildings and trees in one go, added as one undo step, then a review that takes
out whatever the person unticks. The sources (the map, a city's LiDAR and tree
records, the tree detector) need the network, which the suite does not have, so
what they found is stood in for here; what is tested is the scan's own part:
joining them, the review, and the removal. ``tests/test_scan_sources.py`` holds
the read itself.
"""

import os
import sys
import unittest
from contextlib import contextmanager
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp  # noqa: E402
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


def _tree(lng, lat, label="Tree (canopy height)"):
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": {"element_type": "existing_tree", "height_m": 11.0,
                           "canopy_radius_m": 3.0, "label": label}}


def _building(lng, lat):
    d = 0.0001
    ring = [[lng, lat], [lng + d, lat], [lng + d, lat + d], [lng, lat + d],
            [lng, lat]]
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring]},
            "properties": {"element_type": "canopy_footprint", "height_m": 6.0,
                           "label": "Building (OSM)", "source": "osm"}}


class _Main:
    def __init__(self):
        self._project = {"type": "FeatureCollection", "features": [],
                         "properties": {}}
        self.status, self.checkpoints, self.framed = [], [], []
        self.modified = self.shade_refreshed = 0
        main = self

        class _Persistence:
            @contextmanager
            def checkpoint(self, label):
                main.checkpoints.append(label)
                yield

            def render_project_to_map(self):
                pass

        class _Events:
            def _reload_existing_features(self):
                pass

            def _refresh_shade_if_active(self):
                main.shade_refreshed += 1

        class _Site:
            def set_osm_status(self, text):
                main.status.append(text)

        class _Map:
            def fit_bounds(self, *box):
                main.framed.append(box)

        self._persistence = _Persistence()
        self._map_events = _Events()
        self.site_panel = _Site()
        self.map_widget = _Map()

    def _mark_modified(self):
        self.modified += 1

    def _sync_planning_panel(self):
        pass


class TestTheWords(unittest.TestCase):

    def test_rows_and_centres(self):
        from src import features_scan_flow as scan
        tree, bldg = _tree(-113.5, 53.5), _building(-113.5, 53.5)
        self.assertEqual(scan.describe(tree),
                         "Tree (canopy height) · kind not known · crown 6 m · "
                         "11 m tall")
        self.assertEqual(scan.describe(bldg), "Building (OSM) · 6 m tall")
        self.assertEqual(scan.centre(tree), (53.5, -113.5))
        lat, lng = scan.centre(bldg)
        self.assertAlmostEqual(lat, 53.50005, places=5)
        self.assertAlmostEqual(lng, -113.49995, places=5)

    def test_what_a_scan_added_is_what_was_not_there_before(self):
        from src import features_scan_flow as scan
        old = _tree(-113.5, 53.5)
        project = {"features": [old]}
        before = {id(f) for f in project["features"]}
        new = _tree(-113.6, 53.6)
        note = {"properties": {"element_type": "annotation"}}
        project["features"] += [new, note]
        self.assertEqual(scan.found_since(project, before), [new])

    def test_the_status_line(self):
        from src import features_scan_flow as scan
        found = [_tree(0, 0), _tree(1, 1), _building(2, 2)]
        self.assertIn("1 building and 2 trees", scan.summary(found, {}, {}))
        self.assertEqual(
            scan.summary([], {"message": "OSM was offline."},
                         {"message": "No trees."}),
            "The scan added nothing new. OSM was offline. No trees.")

    def test_buildings_that_did_not_come_are_not_called_none(self):
        # V3.37: trees came, the buildings' fetch failed, and the line read
        # "found 0 buildings and 4 trees", which is a yard with no buildings.
        from src import features_scan_flow as scan
        from src.osm_features import BUSY, Unanswered
        osm = {"failed": [Unanswered("overpass-api.de", BUSY, "HTTP 429")],
               "message": "OpenStreetMap didn't answer"}
        line = scan.summary([_tree(0, 0), _tree(1, 1)], osm, {})
        self.assertNotIn("0 buildings", line)
        self.assertIn("2 trees", line)
        self.assertIn("busy", line)
        # "mapped": the LiDAR's own roofs may still have come (V3.95).
        self.assertIn("no mapped buildings came", line)


#: The box the stood-in scan read.
_BBOX = {"south": 53.49, "north": 53.51, "west": -113.51, "east": -113.49}

@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestWhatTheScanWaitsFor(unittest.TestCase):
    """V3.95: where no city LiDAR is, the canopy-height map is asked at the
    same time as the rest (as before V3.95); where there is one, only when it
    measured nothing."""

    def test_no_lidar_both_at_once(self):
        from src.features_scan_flow import Waiting
        w = Waiting(lidar=False)
        self.assertTrue(w.trees_now)
        self.assertIsNone(w.arrive("trees", {"mode": "chm"}))
        self.assertEqual(w.arrive("gathered", {"measured": False}), w.APPLY)
        self.assertEqual(set(w.results), {"gathered", "trees"})

    def test_lidar_measured_needs_nothing_more(self):
        from src.features_scan_flow import Waiting
        w = Waiting(lidar=True)
        self.assertFalse(w.trees_now)
        self.assertEqual(w.arrive("gathered", {"measured": True}), w.APPLY)

    def test_lidar_unread_then_the_canopy_height_map(self):
        from src.features_scan_flow import Waiting
        w = Waiting(lidar=True)
        self.assertEqual(w.arrive("gathered", {"measured": False}), w.TREES)
        self.assertEqual(w.arrive("trees", {"mode": "chm"}), w.APPLY)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestTheScanRunsOnItsThreads(unittest.TestCase):
    """``scan_area``'s Qt glue, on real threads: each case applies once,
    after what it waits for. The sources are stand-ins (no network)."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _scan(self, *, survey, measured):
        from PyQt6.QtCore import QEventLoop, QObject, QTimer, pyqtSignal
        from src import features_scan_flow as scan

        class Window(QObject, _Main):
            def __init__(self):
                QObject.__init__(self)
                _Main.__init__(self)
                self._map_events._project_boundary_latlng = lambda: None
                self.site_panel.osm_neighbour_margin = lambda: 30.0
                self.site_panel.tree_min_height = lambda: 3.0

        asked = []

        class Trees(QObject):
            done = pyqtSignal(object)

            def __init__(self, *_a):
                super().__init__()

            def run(self):
                asked.append("trees")
                self.done.emit({"mode": "chm", "trees": []})

        def gather(bbox, **_kw):
            asked.append("gather")
            return {"map": {"buildings": [], "roads": [], "from": "tiles"},
                    "buildings": [], "updates": [], "trees": [],
                    "measured": measured, "survey": survey,
                    "lidar_why": None if survey is None else (
                        "" if measured else "unreachable")}
        main = Window()
        applied = []
        real_apply = scan._apply
        with mock.patch("src.city_lidar.survey_for", return_value=survey), \
                mock.patch("src.city_lidar.cache_dir", return_value="/nowhere"), \
                mock.patch("src.scan_sources.gather", side_effect=gather), \
                mock.patch("src.osm_features.bbox_with_area_note",
                           return_value=(_BBOX, "60 m round the pin")), \
                mock.patch("src.tree_detect_flow._TreeDetectWorker", Trees), \
                mock.patch("src.tree_detect_flow._building_anchors",
                           return_value=[]), \
                mock.patch("src.tree_detect_flow.import_tree_result",
                           return_value={"added": 0, "message": ""}), \
                mock.patch.object(scan, "_apply", side_effect=lambda m, r, **k: (
                    applied.append(sorted(r)), real_apply(m, r, **k))):
            scan.scan_area(main)
            loop = QEventLoop()
            poll = QTimer()
            poll.timeout.connect(
                lambda: loop.quit() if main._scan_jobs is None else None)
            poll.start(10)
            QTimer.singleShot(5000, loop.quit)
            loop.exec()
            poll.stop()
        self.assertIsNone(main._scan_jobs, "the scan never finished")
        return asked, applied, main

    def test_measured_by_the_lidar(self):
        class Survey:
            name, flown = "the test survey", "June 2025"
        asked, applied, main = self._scan(survey=Survey(), measured=True)
        self.assertEqual(asked, ["gather"])
        self.assertEqual(applied, [["gathered"]])
        self.assertIn("the test survey", main.status[0])
        self.assertEqual(main.checkpoints, ["scan this area"])

    def test_no_lidar_here_both_at_once(self):
        asked, applied, _main = self._scan(survey=None, measured=False)
        self.assertEqual(sorted(asked), ["gather", "trees"])
        self.assertEqual(applied, [["gathered", "trees"]])

    def test_lidar_unread_then_the_canopy_height_map(self):
        class Survey:
            name, flown = "the test survey", "June 2025"
        asked, applied, _main = self._scan(survey=Survey(), measured=False)
        self.assertEqual(asked, ["gather", "trees"])
        self.assertEqual(applied, [["gathered", "trees"]])


#: The catalogue's trees, as the review's form lists them (no database here).
_TREES = [("Betula papyrifera", "Paper Birch", "deciduous"),
          ("Picea glauca", "White Spruce", "evergreen")]


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestScanThenReview(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def setUp(self):
        patcher = mock.patch("src.existing_trees.catalogue_trees",
                             return_value=_TREES)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _apply(self, main, *, measured=True):
        """Every source answered (V3.95: one read, ``scan_sources.gather``):
        one building and one tree, measured; or, when no LiDAR measured the
        trees, the canopy-height map's tree."""
        from src import features_scan_flow as scan
        d = 0.0001
        ring = [[-113.5, 53.5], [-113.5 + d, 53.5], [-113.5 + d, 53.5 + d],
                [-113.5, 53.5 + d], [-113.5, 53.5]]
        building = {"kind": "building", "lat": 53.50005, "lng": -113.49995,
                    "height_m": 6.0, "radius_m": 5.0, "footprint": ring,
                    "height_measured": True}
        tree = {"kind": "tree", "lat": 53.5003, "lng": -113.5003,
                "height_m": 11.0, "radius_m": 3.0, "source": "lidar",
                "label": "Tree (LiDAR)", "foliage": None}
        gathered = {"map": {"buildings": [building], "roads": [],
                            "from": "tiles"},
                    "buildings": [building], "updates": [],
                    "trees": [tree] if measured else [],
                    "measured": measured, "survey": None, "lidar_why": None}
        results = {"gathered": gathered}

        def add_trees(main_, _payload, **_kw):
            main_._project["features"].append(_tree(-113.5003, 53.5003))
            return {"added": 1, "message": "1 tree"}

        if not measured:
            results["trees"] = {"mode": "chm"}
        with mock.patch("src.tree_detect_flow.import_tree_result",
                        side_effect=add_trees) as chm:
            scan._apply(main, results, boundary=None, margin=30.0,
                        area_note="", bbox=_BBOX)
        self.assertEqual(chm.called, not measured)
        review = main._scan_review
        self.addCleanup(review.close)
        return review

    def test_without_lidar_the_trees_are_the_canopy_height_maps(self):
        main = _Main()
        review = self._apply(main, measured=False)
        self.assertEqual(main.checkpoints, ["scan this area"])
        self.assertEqual(review.list.count(), 2)

    def test_both_sources_land_as_one_undo_step_and_are_reviewed(self):
        main = _Main()
        review = self._apply(main)
        self.assertEqual(main.checkpoints, ["scan this area"])
        self.assertEqual(len(main._project["features"]), 2)
        self.assertEqual(review.list.count(), 2)
        self.assertIn("1 building and 1 tree", main.status[-1])
        # A row frames its find on the map.
        review.list.setCurrentRow(1)
        self.assertTrue(main.framed)

    def test_keep_the_ticked_takes_out_the_rest_as_one_undo_step(self):
        from PyQt6.QtCore import Qt
        main = _Main()
        review = self._apply(main)
        review.list.item(0).setCheckState(Qt.CheckState.Unchecked)
        review.accept()
        kinds = [f["properties"]["element_type"]
                 for f in main._project["features"]]
        self.assertEqual(kinds, ["existing_tree"])
        self.assertEqual(main.checkpoints,
                         ["scan this area", "remove scanned features"])

    def test_a_tree_is_said_and_saved_with_the_review(self):
        """V3.81, F276: a tree's kind and height are answered in the review,
        and saved with what it takes out, as one undo step."""
        from PyQt6.QtCore import Qt
        main = _Main()
        review = self._apply(main)
        rows = {review.list.item(i).text(): i
                for i in range(review.list.count())}
        tree_row = next(i for t, i in rows.items() if t.startswith("Tree"))
        building_row = next(i for t, i in rows.items()
                            if t.startswith("Building"))
        review.list.setCurrentRow(building_row)
        self.assertFalse(review.details.isVisibleTo(review))
        review.list.setCurrentRow(tree_row)
        self.assertTrue(review.details.isVisibleTo(review))
        form = review.details
        form.what.setCurrentIndex(form.what.findData("Betula papyrifera"))
        form.height.setValue(14.0)
        self.assertIn("Paper Birch", review.list.item(tree_row).text())
        review.list.item(building_row).setCheckState(Qt.CheckState.Unchecked)
        review.accept()
        trees = [f["properties"] for f in main._project["features"]]
        self.assertEqual(len(trees), 1)
        self.assertEqual(trees[0]["tree_species"], "Betula papyrifera")
        self.assertEqual(trees[0]["tree_foliage"], "deciduous")
        self.assertEqual(trees[0]["height_m"], 14.0)
        self.assertEqual(main.checkpoints,
                         ["scan this area", "remove scanned features"])

    def test_answers_are_kept_with_keep_all(self):
        main = _Main()
        review = self._apply(main)
        row = next(i for i in range(review.list.count())
                   if review.list.item(i).text().startswith("Tree"))
        review.list.setCurrentRow(row)
        review.details.what.setCurrentIndex(
            review.details.what.findData("conifer"))
        review.reject()
        tree = next(f["properties"] for f in main._project["features"]
                    if f["properties"]["element_type"] == "existing_tree")
        self.assertEqual(tree["tree_foliage"], "evergreen")
        self.assertEqual(main.checkpoints, ["scan this area", "tree details"])

    def test_keep_all_takes_nothing_out(self):
        from PyQt6.QtCore import Qt
        main = _Main()
        review = self._apply(main)
        review.list.item(0).setCheckState(Qt.CheckState.Unchecked)
        review.reject()
        self.assertEqual(len(main._project["features"]), 2)


if __name__ == "__main__":
    unittest.main()
