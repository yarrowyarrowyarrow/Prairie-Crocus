"""
tests/test_scene_ground.py — the ground the 3D preview stands a design on
(V4.26, F341).

Until V4.26 the 3D read only the coarse model (30 m, sampled every 10 m)
over the outline's own box, and kept the first ground it read for the whole
session. The example park, on the lip of a ravine, stood on a tilted plane,
the forest down its bank on a flat shelf at the lot's height, and a design
opened after another stood on the other one's ground. These hold the new
reading: the fine heights over a box that reaches what stands round the
outline (up to ``zoning.SCENE_REACH_M``), Plan My Yard's ground where there
are none, and a window that reads the ground again when the design moves,
lets another place's go at once, and after a failed read asks again at the
next edit rather than at once, for ever.
"""

import math
import os
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from src import site_heights, zoning

LAT0, LNG0 = 53.5170, -113.4760
KX = 111320 * math.cos(math.radians(LAT0))


def pt(east, north, lat0=LAT0):
    """``(lat, lng)`` of a spot ``east``, ``north`` metres from the corner."""
    return (lat0 + north / 111320, LNG0 + east / KX)


#: A 40 x 60 m lot.
RING = [pt(0, 0), pt(40, 0), pt(40, 60), pt(0, 60)]
#: The same lot five kilometres north: another design, another place.
FAR = [pt(0, 0, LAT0 + 0.045), pt(40, 0, LAT0 + 0.045),
       pt(40, 60, LAT0 + 0.045), pt(0, 60, LAT0 + 0.045)]


def tree(lat, lng):
    return {"type": "Feature", "properties": {"element_type": "existing_tree"},
            "geometry": {"type": "Point", "coordinates": [lng, lat]}}


def ground(rows=4, cols=4):
    return {"grid": [[650.0] * cols for _ in range(rows)], "rows": rows,
            "cols": cols, "bbox": site_heights.bbox_round(RING)}


class TheBox(unittest.TestCase):

    def test_points_lines_and_outlines_are_read_lat_first(self):
        project = {"features": [
            tree(*pt(5, 5)),
            {"geometry": {"type": "LineString",
                          "coordinates": [[pt(1, 2)[1], pt(1, 2)[0]],
                                          [pt(3, 4)[1], pt(3, 4)[0]]]}},
            {"geometry": {"type": "Polygon", "coordinates": [[
                [p[1], p[0]] for p in RING]]}},
            {"geometry": {"type": "Point", "coordinates": []}},
            {"geometry": None}]}
        got = zoning.scene_points(project)
        self.assertEqual(got[0], pt(5, 5))
        self.assertEqual(got[1:3], [pt(1, 2), pt(3, 4)])
        self.assertEqual(got[3:], RING)

    def test_the_outline_alone_is_its_box_and_the_margin(self):
        self.assertEqual(zoning.scene_box(RING, {}),
                         site_heights.bbox_round(RING))

    def test_it_reaches_a_tree_down_the_bank(self):
        far_tree = pt(40 + 50, 30)            # 50 m east of the lot
        box = zoning.scene_box(RING, {}, [far_tree])
        self.assertEqual(box, site_heights.bbox_round(RING + [far_tree]))
        self.assertGreater(box["east"], far_tree[1])
        self.assertEqual(box["west"], site_heights.bbox_round(RING)["west"])

    def test_not_a_tree_beyond_its_reach(self):
        lost = pt(40 + zoning.SCENE_REACH_M + 30, 30)
        self.assertEqual(zoning.scene_box(RING, {}, [lost]),
                         site_heights.bbox_round(RING))

    def test_with_no_outline_round_the_pin(self):
        lat, lng = pt(20, 30)
        box = zoning.scene_box([], {"latitude": lat, "longitude": lng})
        pin = zoning._pin_bbox({"latitude": lat, "longitude": lng})
        self.assertLess(box["south"], pin["south"])
        self.assertGreater(box["north"], pin["north"])

    def test_nowhere_is_none(self):
        self.assertIsNone(zoning.scene_box([], {}))
        self.assertIsNone(zoning.scene_elevation_grid([], {}))


class TheGround(unittest.TestCase):

    def test_the_fine_heights_over_the_scene_box(self):
        around = [pt(90, 30)]
        with mock.patch.object(site_heights, "fine_grid",
                               return_value=(ground(), "City", 3.0)) as fg, \
                mock.patch.object(zoning, "plan_elevation_grid") as plan:
            elev = zoning.scene_elevation_grid(RING, {}, around)
        plan.assert_not_called()
        (box,), _kw = fg.call_args
        self.assertEqual(box, zoning.scene_box(RING, {}, around))
        self.assertTrue(elev["fine"])
        self.assertEqual((elev["source"], elev["resolution_m"]), ("City", 3.0))

    def test_where_there_are_none_the_plans_ground_as_before(self):
        coarse = dict(ground(), source="coarse")
        with mock.patch.object(site_heights, "fine_grid",
                               return_value=(None, "coarse", None)), \
                mock.patch.object(zoning, "plan_elevation_grid",
                                  return_value=coarse) as plan:
            elev = zoning.scene_elevation_grid(RING, {"x": 1}, [pt(90, 30)])
        plan.assert_called_once_with(RING, {"x": 1})
        self.assertIs(elev, coarse)

    def test_a_failure_is_the_plans_ground_too(self):
        with mock.patch.object(site_heights, "fine_grid",
                               side_effect=OSError("offline")), \
                mock.patch.object(zoning, "plan_elevation_grid",
                                  return_value=None) as plan:
            self.assertIsNone(zoning.scene_elevation_grid(RING, {}))
        plan.assert_called_once()


class WhenToReadItAgain(unittest.TestCase):

    def test_the_first_time(self):
        box, keep = zoning.ground_wanted(None, RING, {})
        self.assertEqual(box, zoning.scene_box(RING, {}))
        self.assertFalse(keep)

    def test_the_same_design_again_reads_nothing(self):
        box, _ = zoning.ground_wanted(None, RING, {}, [pt(10, 10)])
        self.assertIsNone(zoning.ground_wanted(box, RING, {}, [pt(10, 10)]))
        # A plant or tree taken away needs no new ground either.
        self.assertIsNone(zoning.ground_wanted(box, RING, {}))

    def test_a_scan_farther_out_keeps_the_ground_until_its_own_comes(self):
        box, _ = zoning.ground_wanted(None, RING, {})
        wider, keep = zoning.ground_wanted(box, RING, {}, [pt(90, 30)])
        self.assertTrue(zoning.box_covers(wider, box))
        self.assertTrue(keep)

    def test_another_place_lets_go_of_the_ground(self):
        box, _ = zoning.ground_wanted(None, RING, {})
        other, keep = zoning.ground_wanted(box, FAR, {})
        self.assertEqual(other, zoning.scene_box(FAR, {}))
        self.assertFalse(keep)

    def test_box_covers(self):
        box = zoning.scene_box(RING, {})
        self.assertTrue(zoning.box_covers(box, box))
        self.assertFalse(zoning.box_covers(None, box))
        self.assertFalse(zoning.box_covers(box, zoning.scene_box(FAR, {})))


def _have_qt():
    try:
        from PyQt6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except Exception:                                      # noqa: BLE001
        return False


@unittest.skipUnless(_have_qt(), "PyQt6/WebEngine not installed")
class TheWindow(unittest.TestCase):
    """The window's own three steps, on a stand-in for it: what is decided
    is decided in ``zoning``; these hold that the window asks at the right
    moments and keeps what comes back for the box it asked for."""

    def setUp(self):
        from src import scene3d_window as W
        self.W = W
        self.project = {"features": [tree(*pt(90, 30))]}
        self.ring = RING
        win = types.SimpleNamespace(
            _thread=None, _worker=None, _elevation=None, _terrain_box=None,
            _fetch_box=None, _fetch_ok=False, _ground_early=False,
            _main=types.SimpleNamespace(_project=self.project),
            _boundary_latlng=lambda _project=None: self.ring,
            _site_config=lambda _project=None: {},
            _push_scene=mock.Mock(), isVisible=lambda: self.visible,
            _standing=None)                                # no scene yet
        self.visible = True
        win._ground_to_read = lambda again=False: W.Scene3DWindow._ground_to_read(win, again)
        win._start_terrain_fetch = lambda: W.Scene3DWindow._start_terrain_fetch(win)
        win._on_terrain_done = lambda e: W.Scene3DWindow._on_terrain_done(win, e)
        win._cleanup_thread = lambda: W.Scene3DWindow._cleanup_thread(win)
        self.win = win
        patches = [mock.patch.object(W, "QThread"),
                   mock.patch.object(W, "_TerrainWorker")]
        self.worker = patches[1].start()
        patches[0].start()
        for p in patches:
            self.addCleanup(p.stop)

    def _read(self, elevation):
        """The worker's read ends: ``done``, then the thread's ``finished``."""
        self.win._on_terrain_done(elevation)
        self.win._cleanup_thread()

    def test_it_reads_out_to_what_stands_round_and_keeps_it(self):
        self.win._start_terrain_fetch()
        self.worker.assert_called_once_with(
            RING, {}, zoning.scene_points(self.project))
        g = ground()
        self._read(g)
        self.assertIs(self.win._elevation, g)
        self.assertEqual(self.win._terrain_box,
                         zoning.scene_box(RING, {}, [pt(90, 30)]))
        self.win._push_scene.assert_called_once()
        # The same design again: nothing more is read.
        self.win._start_terrain_fetch()
        self.assertEqual(self.worker.call_count, 1)

    def test_another_design_lets_go_of_the_ground_at_once(self):
        self.win._start_terrain_fetch()
        self._read(ground())
        self.ring = FAR
        self.project["features"] = []
        self.win._start_terrain_fetch()
        self.assertIsNone(self.win._elevation)
        self.assertEqual(self.worker.call_count, 2)

    def test_a_design_opened_while_the_ground_was_read_is_read_after(self):
        self.win._start_terrain_fetch()
        self.ring = FAR                       # opened meanwhile
        self.project["features"] = []
        self.win._start_terrain_fetch()       # busy: one at a time
        self.assertEqual(self.worker.call_count, 1)
        self._read(ground())                  # the first lot's comes back
        self.assertEqual(self.worker.call_count, 2)
        self.assertIsNone(self.win._elevation,
                          "the second design stood on the first one's ground")

    def test_a_window_closed_while_it_was_read_has_it_the_next_time(self):
        """And builds no scene that nobody will see (V4.88)."""
        self.win._start_terrain_fetch()
        self.visible = False
        g = ground()
        self._read(g)
        self.assertIs(self.win._elevation, g)
        self.win._push_scene.assert_not_called()

    def test_a_design_with_neither_outline_nor_pin_stands_on_no_other_ones(self):
        self.win._start_terrain_fetch()
        self._read(ground())
        self.ring = None
        self.win._start_terrain_fetch()
        self.assertIsNone(self.win._elevation)
        self.assertEqual(self.worker.call_count, 1)

    def test_after_a_failed_read_the_next_edit_asks_again(self):
        self.win._start_terrain_fetch()
        self._read(None)                       # offline
        self.assertEqual(self.worker.call_count, 1, "asked again at once")
        self.win._start_terrain_fetch()        # the next edit
        self.assertEqual(self.worker.call_count, 2)

    def test_the_worker_reads_the_scenes_ground(self):
        from src.scene3d_workers import TerrainWorker
        got = []
        w = TerrainWorker(RING, {"a": 1}, [pt(90, 30)])
        w.done.connect(got.append)
        with mock.patch.object(zoning, "scene_elevation_grid",
                               return_value={"grid": [[1.0]]}) as seg:
            w.run()
        seg.assert_called_once_with(RING, {"a": 1}, [pt(90, 30)])
        self.assertEqual(got, [{"grid": [[1.0]]}])


if __name__ == "__main__":
    unittest.main()
