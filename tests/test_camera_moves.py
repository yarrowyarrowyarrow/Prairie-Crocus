"""
tests/test_camera_moves.py — the camera moves and the walker stays (V3.99).

V3.98's outside review of the 3D preview (docs/plans/V3.98-the-3d-polish-review.md):
every named view and Reset view cut to its frame (F309), leaving Walk or a
flight snapped back, the Flyover held the camera until it was switched off; the
walker went through fences and hedges and had a hard wall 20 m out, the flyer
none at all (F310); the nectar beacons' 2.6 m beams stood over a planted bed
as a fence of white posts (F312); and the pale ground ran flat to the horizon
(F313).

This boots the real viewer in headless Chromium with ``html/camera_probe.html``
and reads what it measured. A move is stepped by hand there, at chosen moments
of its own clock, so the render loop cannot step it between two readings.
Self-skips with no Chromium or no WebGL; the source guards at the bottom need
neither.
"""

import json
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import SWIFTSHADER, headless_dom, slow   # noqa: E402
from tests.test_scene3d_render import (  # noqa: E402
    _find_chromium, fail_on_viewer_errors)

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_JS = _ROOT / "html" / "scene3d"


def _run_probe():
    proc = headless_dom("camera_probe.html", *SWIFTSHADER, budget=45000)
    fail_on_viewer_errors(proc.stdout)
    match = re.search(r"MEASURED (\{.*?\})</title>", proc.stdout, re.S)
    if not match:
        raise unittest.SkipTest(
            "the probe never reported — no WebGL in this environment "
            f"(chromium exit {proc.returncode})")
    got = json.loads(match.group(1))
    if "error" in got:
        raise AssertionError("camera probe: " + got["error"])
    return got


@slow("moves the camera in the real viewer")
@unittest.skipIf(_find_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class TheCameraMoves(unittest.TestCase):
    m = None

    @classmethod
    def setUpClass(cls):
        cls.m = _run_probe()

    def test_a_named_view_is_a_move_and_ends_where_the_cut_did(self):
        v = self.m["view"]
        self.assertTrue(v["tweened"], "From above cut instead of moving")
        self.assertEqual(v["at_once_m"], 0.0, "the camera jumped before moving")
        self.assertTrue(450 <= v["ms"] <= 650, v)
        self.assertGreater(v["mid_from_start_m"], 1.0, v)
        self.assertGreater(v["mid_from_end_m"], 1.0, v)
        self.assertLess(v["end_vs_instant_m"], 1e-3, v)
        self.assertLess(v["target_vs_instant_m"], 1e-3, v)

    def test_it_never_sets_out_the_other_way(self):
        """V5.30: the loop steps a move by when its frame began, and on a busy
        computer that can be before the move was asked for. With half a second
        of work in the click that asked, the first frame was from four times
        the way off on the wrong side."""
        for name in ("view", "plant"):
            self.assertEqual(self.m[name]["early_m"], 0.0, self.m[name])

    def test_a_long_move_rises_over_the_house(self):
        v = self.m["view"]
        self.assertGreater(v["mid_lift_m"], 1.0, v)
        self.assertLessEqual(v["mid_lift_m"], 12.0, v)

    def test_without_ease_the_view_is_placed_at_once(self):
        """The stills, the before/after page and every probe place the camera
        and read it back in the same breath."""
        self.assertGreater(self.m["instant_moved_m"], 1.0)

    def test_a_hand_on_the_camera_ends_a_move(self):
        self.assertEqual(self.m["hand_kept_m"], 0.0)

    def test_the_chosen_plant_is_a_move_to_it(self):
        """V4.22: the plant whose page is open over the map, eased, ending
        where the instant pose does, the pivot 0.45 of its height over it
        (world z is minus scene y)."""
        p = self.m["plant"]
        self.assertTrue(p["tweened"], p)
        self.assertEqual(p["at_once_m"], 0.0, p)
        self.assertLess(p["end_vs_instant_m"], 1e-3, p)
        self.assertLess(p["target_vs_instant_m"], 1e-3, p)
        for got, want in zip(p["target"], [3.0, 0.315, 5.0]):
            self.assertAlmostEqual(got, want, places=2)

    def test_a_cut_ends_a_glide(self):
        """V4.23: Share's still and before/after place their camera at once
        and take the picture 450 ms later. Opened with a plant's page over the
        map, the glide to that plant went on under them: the first panel was
        a close-up of one plant."""
        self.assertEqual(self.m["cut_kept_m"], 0.0)

    def test_the_before_and_after_pictures_give_the_view_back(self):
        """F485 (V5.13): it stayed at the street, whatever one had been
        looking at."""
        self.assertGreater(self.m["preset_away_m"], 5.0)
        self.assertEqual(self.m["preset_back_m"], 0.0)
        self.assertEqual(self.m["preset_none_m"], 0.0, "nothing was kept")

    def test_r_is_reset_view_but_not_in_a_text_field(self):
        r = self.m["r_key"]
        self.assertTrue(r["tweened"], "R did nothing")
        self.assertLess(r["end_vs_reset_m"], 1e-3)
        self.assertFalse(self.m["r_in_a_field_moves"],
                         "typing an R in a field moved the camera")

    def test_a_move_takes_half_a_second_or_a_little_more(self):
        lo, mid, hi = self.m["ease_ms"]
        self.assertEqual((lo, hi), (450, 650))
        self.assertTrue(lo < mid < hi)

    def test_the_wheel_goes_to_what_the_pointer_is_on(self):
        """V5.13 (F439): it went to the middle of the yard, and the pan is on
        the middle button. The picture does not turn, a notch is the same
        share of the way whatever is pointed at, and it never goes through."""
        p = self.m["wheel"]["plant"]
        self.assertTrue(p["follows"], p)
        self.assertAlmostEqual(p["far"], self.m["wheel"]["true_far"], delta=0.6)
        self.assertLess(p["turned"], 1e-4, "the picture turned")
        self.assertAlmostEqual(p["one"] / p["far"], 0.05, delta=0.012)
        self.assertLess(p["left"], p["far"] * 0.35, p)
        self.assertGreater(p["left"], 0.3, p)
        self.assertLess(p["back"], 0.05, "the way back is another way")

    def test_over_the_sky_the_wheel_goes_to_the_middle_as_it_did(self):
        s = self.m["wheel"]["sky"]
        self.assertEqual(s["far"], 0)
        self.assertFalse(s["follows"])
        self.assertLess(s["turned"], 1e-4)
        self.assertGreater(s["one"], 0.1)

    def test_a_name_goes_when_the_picture_moves_on_under_the_pointer(self):
        """A new design's 3D had the last one's "Shrubby Cinquefoil" in the
        middle of every view, until the pointer was moved over it (V5.13)."""
        self.assertEqual(self.m["tip"], {"up": True, "moved_on": False,
                                         "another_yard": False})

    def test_the_flyover_says_its_keys_pauses_and_waits_for_a_hand(self):
        c = self.m["cine"]
        self.assertIn("Space", c["hint"])
        self.assertTrue(c["paused"])
        self.assertIn("Paused", c["paused_hint"])
        self.assertTrue(c["resumed"])
        self.assertEqual(c["held_moved_m"], 0.0, "the orbit fought the hand")
        self.assertGreater(c["after_hand_moved_m"], 0.0,
                           "the orbit never took up again after the hand let go")

    def test_after_a_hand_it_goes_on_as_the_hand_left_it(self):
        """V5.13: as far off and as high as the person put it; until then it
        was drawn back up to a height of its own."""
        share, risen = self.m["cine"]["as_the_hand_left_it"]
        self.assertAlmostEqual(share, 1.0, delta=0.02)
        self.assertAlmostEqual(risen, 0.0, delta=0.05)

    def test_the_flyover_has_all_of_the_flowers_and_is_nearer(self):
        """V5.13 (F452): a turntable 1.24 times the lot's length away, with a
        neighbour's wall before the garden for half of each round."""
        c = self.m["course"]
        for key in ("open", "beside_a_house"):
            self.assertLessEqual(c[key]["out"], 1.0,
                                 "a flower is behind a bar")
            self.assertLess(c[key]["far"], c["turntable_m"] * 0.85, key)

    def test_the_flyover_looks_over_a_house_and_does_not_begin_there(self):
        """Azimuths go from the south towards the east, ten degrees a place;
        the tall house stands to the south, where the open yard is seen
        best."""
        c = self.m["course"]
        free, house = c["open"], c["beside_a_house"]
        off = min(house["az"], 360 - house["az"])
        self.assertGreaterEqual(off, 40, house["az"])
        self.assertGreater(house["up"][0], free["up"][0] + 3)
        self.assertGreater(house["pace"][0], house["pace"][house["az"] // 10])

    def test_between_close_houses_it_goes_in_to_each_bed(self):
        """V5.13 (F470): on a real lot of eleven metres the whole yard was
        held from thirty metres off, and from the sides that is a street of
        roofs with the garden at the edge of it."""
        n = self.m["narrow"]
        self.assertLess(n["start"]["far"], 20)
        self.assertEqual(n["start"]["front"], 1, "it begins on a whole bed")
        self.assertGreater(n["years"]["front"], 0.95, "the years, from there")
        self.assertGreater(n["seasons"]["shown"], 0.85, n["seasons"])
        # The shower stood before the house, and the tour went on where it was.
        self.assertGreater(n["night"]["back"], 0.95, "it never came to the "
                           "back garden in the tour's own minute")

    def test_it_goes_over_the_roofs_and_not_through_them(self):
        n = self.m["narrow"]
        for part in ("years", "seasons", "way", "swaying", "again", "night"):
            self.assertEqual(n[part]["inside"], 0, (part, "through a house"))
            self.assertLess(n[part]["quickest"], 20, part)

    def test_the_shower_is_seen_from_where_its_water_is(self):
        """It came as the camera passed behind the neighbour's roofs, with its
        words over the house (F470)."""
        rain = self.m["narrow"]["rain"]
        self.assertGreater(rain["water"], 0.8, "most of the front's water")
        self.assertLess(rain["say"], 140, "sentences over the picture")
        self.assertLess(rain["after_m"], 0.5, "it leaps when the rain is over")

    def test_from_above_the_words_lie_on_none_of_the_yard(self):
        """V5.13: they stand at the picture's top left, and lay on the back
        garden of a yard longer from north to south than from east to west."""
        a = self.m["above"]
        self.assertGreater(a["words"][1], 0, "no words over the picture")
        self.assertTrue(a["nw"][1] >= a["words"][1] or a["nw"][0] >= a["words"][0], a)
        self.assertLessEqual(a["se"][1], a["page"][1], "off the bottom")
        self.assertGreaterEqual(a["nw"][0], 0)

    def test_leaving_the_flyover_leaves_the_camera_where_it_is(self):
        c = self.m["cine"]
        self.assertEqual(c["left_moved_m"], 0.0)
        self.assertEqual(c["hint_after"], "")

    def test_a_fence_and_a_hedge_are_walls(self):
        w = self.m["walk"]
        self.assertEqual(w["walls"], 2)
        # 10 cm south of the fence at y = 10: out to its face and his body.
        self.assertAlmostEqual(w["fence"][1], 10 - 0.05 - 0.35, places=2)

    def test_the_stage_draws_him_back(self):
        x, y = self.m["walk"]["stage"]
        self.assertAlmostEqual(x, 33.0, delta=0.5)
        self.assertAlmostEqual(y, 33.0, delta=0.5)

    def test_a_flower_in_bloom_has_a_halo_and_no_beam(self):
        b = self.m["bee"]
        self.assertEqual(b["beacons"], 3)
        self.assertEqual(b["marks"], {"markers": 3})

    def test_w_held_in_a_flight_goes_back_over_the_garden(self):
        """F574 (V5.33): it went on past it, twenty-five metres out over the neighbours' roofs."""
        for way, got in zip(("north-east", "east", "south", "west"), self.m["home"]):
            with self.subTest(way):
                self.assertLess(got["out"], 10)
                self.assertGreater(got["over"], 0.4)
                self.assertGreater(got["leans"], 0.2, "it leans into the turn")
                self.assertTrue(got["says"])

    def test_who_hovers_out_there_or_turns_the_view_is_left_to_it(self):
        self.assertLess(self.m["home_left"]["turned"], 0.02)
        self.assertGreater(self.m["home_left"]["out"], 5)

    def test_the_ground_and_the_street_fade_and_their_shader_compiles(self):
        g = self.m["ground"]
        self.assertEqual(g["meshes"], 3, f"ground, road and sidewalk, not {g['names']}")
        self.assertGreaterEqual(g["programs"], 1)
        self.assertEqual(g["broken"], 0, "the stage-ground shader failed")
        inner, outer = g["uniform_r"]
        self.assertAlmostEqual(outer, inner * 4, places=1)


class TheSourceHoldsIt(unittest.TestCase):
    """Guards that need no browser."""

    def test_only_the_windows_buttons_ease(self):
        """A probe or a still that places the camera and reads it back must
        get the pose at once: the builders' defaults say nothing of ease."""
        from src import map3d_js
        self.assertEqual(map3d_js.show_view("above"),
                         'window.permaShowView && window.permaShowView("above");')
        self.assertTrue(map3d_js.show_view("above", ease=True)
                        .endswith('window.permaShowView("above", true);'))
        self.assertEqual(map3d_js.reset_view(),
                         "window.permaResetView && window.permaResetView();")
        self.assertTrue(map3d_js.reset_view(ease=True).endswith(
            "window.permaResetView(true);"))
        self.assertTrue(map3d_js.set_walk_mode(False, ease=True).endswith(
            "window.permaSetWalkMode(false, true);"))
        self.assertTrue(map3d_js.set_bee_mode(True, ease=True).endswith(
            "window.permaSetBeeMode(true, true);"))

    def test_the_camera_chunk_loads_last(self):
        """29-camera.js listens on the controls and the keys, and calls into
        06-fly, 08-modes and 27-views: it has to come after them."""
        chunks = (_ROOT / "html" / "scene3d" / "chunks.js").read_text(
            encoding="utf-8")
        names = re.findall(r"'scene3d/([\w-]+\.js)'", chunks)
        self.assertEqual(names[-1], "29-camera.js")

    def test_the_beam_is_gone(self):
        src = (_JS / "06-fly.js").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"\.beam\b|\bbeam\s*[:,}]", src))

    def test_no_hard_clamp_on_the_walker(self):
        """The clamp 20 m out is the stage's spring now (keepOnStage)."""
        src = (_JS / "08-modes.js").read_text(encoding="utf-8")
        self.assertNotIn("const pad = 20;", src)
        self.assertIn("keepOnStage(walkAvatar.position", src)
        self.assertIn("keepOnStage(camera.position",
                      (_JS / "06-fly.js").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
