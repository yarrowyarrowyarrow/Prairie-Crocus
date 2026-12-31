"""
tests/test_3d_at_chosen_plant.py — the 3D opens at the plant chosen on the
map (V4.22, the last of F308).
"""

import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import scene3d_chosen as C  # noqa: E402
from src import map3d_js  # noqa: E402
from src.projection import Projector  # noqa: E402

LAT0, LNG0 = 53.5, -113.5


def _scene():
    return {"origin": {"lat": LAT0, "lng": LNG0}, "plants": [
        {"plant_id": 7, "x": 0.0, "y": 0.0, "height_m": 2.0},
        {"plant_id": 7, "x": 4.0, "y": 0.0, "height_m": 2.5},
        {"plant_id": 7, "x": 4.2, "y": 0.1, "height_m": 3.0, "gone": True},
        {"plant_id": 9, "x": 4.0, "y": 0.2, "height_m": 0.6},
    ]}


def _at(x, y, pid=7):
    lat, lng = Projector(LAT0, LNG0).to_latlng(x, y)
    return {"plant_id": pid, "lat": lat, "lng": lng}


class _Fly:
    def __init__(self, visible=True):
        self.visible = visible

    def isVisible(self):
        return self.visible


class _Main:
    def __init__(self, visible=True):
        self.species_flyout = _Fly(visible)


class WhereItStands(unittest.TestCase):

    def test_the_nearest_of_its_kind_to_the_spot_clicked(self):
        t = C.target(_scene(), _at(3.9, 0.1))
        self.assertEqual((t["plant_id"], t["x"], t["y"], t["h"]),
                         (7, 4.0, 0.0, 2.5))

    def test_not_one_that_is_gone_nor_another_kind(self):
        t = C.target(_scene(), _at(4.2, 0.1))
        self.assertEqual(t["x"], 4.0, "the gone one is passed over")
        t = C.target(_scene(), _at(4.0, 0.2, pid=9))
        self.assertEqual((t["plant_id"], t["h"]), (9, 0.6))

    def test_too_far_or_no_origin_is_nowhere(self):
        self.assertIsNone(C.target(_scene(), _at(10, 10)))
        self.assertIsNone(C.target({"plants": _scene()["plants"]}, _at(0, 0)))
        self.assertIsNone(C.target(_scene(), {}))


class WhatIsChosen(unittest.TestCase):

    def test_only_while_its_page_is_open(self):
        main = _Main()
        self.assertIsNone(C.chosen(main))
        C.remember(main, 7, 53.5, -113.5)
        self.assertEqual(C.chosen(main)["plant_id"], 7)
        main.species_flyout.visible = False
        self.assertIsNone(C.chosen(main), "the page put away another way")
        main.species_flyout.visible = True
        C.forget(main)
        self.assertIsNone(C.chosen(main))

    def test_a_click_on_the_map_chooses_and_a_close_forgets(self):
        from src import species_flyout
        with open(os.path.join(ROOT, "src", "species_flyout.py"),
                  encoding="utf-8") as f:
            src = f.read()
        click = src[src.index("def on_plant_clicked"):]
        click = click[:click.index("\ndef ")]
        self.assertIn("scene3d_chosen.remember(main, plant_id, lat, lng)",
                      click)
        for fn, does in (("def put_away", "scene3d_chosen.forget(main)"),
                         ("def _on_close", "put_away(main)"),
                         ("def _on_page_requested",
                          "scene3d_chosen.forget(main)")):
            body = src[src.index(fn):]
            end = body.find("\ndef ")
            body = body if end < 0 else body[:end]
            self.assertIn(does, body, fn)
        self.assertTrue(callable(species_flyout.on_plant_clicked))


class _Btn:
    def __init__(self, on):
        self.on = on

    def isChecked(self):
        return self.on

    def setChecked(self, v):
        self.on = v


class TheWindow(unittest.TestCase):

    def _win(self):
        win = mock.Mock()
        win.isMinimized.return_value = False
        win._scene = _scene()
        win._fly_btn = _Btn(True)
        return win

    def test_the_camera_goes_there_in_the_look_door(self):
        main, win = _Main(), self._win()
        C.remember(main, 7, *Projector(LAT0, LNG0).to_latlng(0.1, 0))
        with mock.patch("src.scene3d_doors_flow.enter") as enter:
            self.assertTrue(C.look(main, win))
        enter.assert_called_once_with(win, "look")
        self.assertFalse(win._fly_btn.on, "a flight is ended")
        win.viewer.look_at_plant.assert_called_once_with(
            {"plant_id": 7, "x": 0.0, "y": 0.0, "h": 2.0}, ease=True)

    def test_nothing_chosen_moves_nothing(self):
        win = self._win()
        with mock.patch("src.scene3d_doors_flow.enter") as enter:
            self.assertFalse(C.look(_Main(), win))
        enter.assert_not_called()
        win.viewer.look_at_plant.assert_not_called()
        self.assertTrue(win._fly_btn.on)

    def test_open_3d_view_looks_unless_a_view_is_asked_for(self):
        from src import scene3d_window as W
        win = self._win()
        with mock.patch.object(W, "window_for", return_value=win), \
                mock.patch("src.scene3d_chosen.look") as look:
            W.open_3d_view("main")
            look.assert_called_once_with("main", win)
            look.reset_mock()
            W.open_3d_view("main", view="street")
            look.assert_not_called()
            win._show_view.assert_called_with("street")
            W.open_3d_view("main", chosen=False)
            look.assert_not_called()

    def test_share_places_its_own_camera(self):
        """V4.23: before/after places its camera at once and takes the picture
        450 ms later, and a 3D picture is of the view the person finds (F485);
        opened with a plant's page over the map, the glide to it went on under
        them, and its card stayed open over the picture."""
        from src import scene3d_window as W
        from src import share_panel
        win = self._win()
        with mock.patch.object(W, "window_for", return_value=win), \
                mock.patch("src.scene3d_chosen.look") as look, \
                mock.patch("src.scene3d_picture_flow.find_a_view") as find:
            share_panel._open_picture("main")
            share_panel._open_before_after("main")
        look.assert_not_called()
        find.assert_called_once_with(win)
        win._on_before_after.assert_called_once_with()


class ThePage(unittest.TestCase):

    def test_the_call(self):
        js = map3d_js.look_at_plant({"plant_id": 7, "x": 1, "y": 2, "h": 3},
                                    ease=True)
        self.assertEqual(
            js, 'window.permaLookAtPlant && window.permaLookAtPlant('
                '{"plant_id": 7, "x": 1, "y": 2, "h": 3}, true);')

    def test_the_viewer_looks_and_opens_the_card(self):
        with open(os.path.join(ROOT, "html", "scene3d", "29-camera.js"),
                  encoding="utf-8") as f:
            js = f.read()
        fn = js[js.index("window.permaLookAtPlant"):]
        fn = fn[:fn.index("\n};")]
        self.assertIn("moveCamera(", fn)
        self.assertIn("terrainHeightAt(t.x, t.y, lastTerrain)", fn,
                      "the pivot is on the ground")
        self.assertIn("-t.y", fn, "world z is minus scene y")
        self.assertIn("openCard('plant', t.plant_id, true)", fn)


if __name__ == "__main__":
    unittest.main()
