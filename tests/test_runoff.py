"""
tests/test_runoff.py — where a downspout's water runs, and the rain garden
offered on its way (V3.83, F281).

The tester (V3.69) wanted "possible recommendations where to place things
based on location of water (downspouts and rain gardens)". These hold the
trace (steepest way down over the depression-filled ground, until it leaves
the yard, pools, is caught or runs on), what it refuses to guess (ground too
flat, heights too coarse), the roof a downspout drains, the spot (the setback
from every building, inside the lot line, clear of what is there), the words,
the heights' fallbacks, and the window's side: one click adds the rain garden
as one undo step, and nothing is added unasked.
"""

import math
import os
import sys
import unittest
from contextlib import contextmanager
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp  # noqa: E402
from src import runoff as R  # noqa: E402
from src import runoff_words as W  # noqa: E402
from src import yard_kinds as Y  # noqa: E402

LAT0, LNG0 = 53.5207, -113.5304
KX = 111320 * math.cos(math.radians(LAT0))


def pt(east, north):
    return (LAT0 + north / 111320, LNG0 + east / KX)


def ring_of(pts):
    r = [[p[1], p[0]] for p in pts]
    return r + [r[0]]


def building(e0, n0, e1, n1):
    props = Y.drawn_props("building")
    props["element_type"] = "canopy_footprint"
    return {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [
        ring_of([pt(e0, n0), pt(e1, n0), pt(e1, n1), pt(e0, n1)])]},
        "properties": props}


def downspout(east, north, facing):
    lat, lng = pt(east, north)
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": {"element_type": "structure",
                           "struct_id": "downspout", "facing_deg": facing,
                           "struct_def": {"id": "downspout", "on_wall": True}}}


def grid(fn, west=-10, south=-10, size=40, res=1.0):
    """A ``size`` m square grid at ``res`` whose height is ``fn(east, north)``."""
    n = int(size / res) + 1
    sw, ne = pt(west, south), pt(west + size, south + size)
    g = [[fn(west + c * res, south + size - r * res) for c in range(n)]
         for r in range(n)]
    return {"grid": g, "rows": n, "cols": n,
            "bbox": {"south": sw[0], "north": ne[0], "west": sw[1],
                     "east": ne[1]}}


#: A house 8 x 8 m with its east wall at 10 m, in a lot 25 x 20 m.
HOUSE = building(2, 10, 10, 18)
LOT = [pt(0, 0), pt(25, 0), pt(25, 20), pt(0, 20)]
EAST_SLOPE = grid(lambda e, n: 100.0 - 0.02 * e - 0.005 * n)


class TheDownspout(unittest.TestCase):
    def test_the_roof_is_shared_among_the_downspouts_on_it(self):
        one = [HOUSE, downspout(10.2, 12, 90)]
        self.assertAlmostEqual(R.roof_share_m2(*pt(10.2, 12), one), 64.0,
                               delta=0.5)
        two = one + [downspout(1.8, 16, 270)]
        self.assertAlmostEqual(R.roof_share_m2(*pt(10.2, 12), two), 32.0,
                               delta=0.5)
        self.assertIsNone(R.roof_share_m2(*pt(20, 2), one))

    def test_the_garden_is_sized_by_the_roof(self):
        self.assertAlmostEqual(R.garden_area_m2(64.0), 4.8)
        self.assertEqual(R.garden_area_m2(None), R.DEFAULT_GARDEN_M2)
        self.assertEqual(R.garden_area_m2(10.0), R.MIN_GARDEN_M2)
        self.assertEqual(R.garden_area_m2(900.0), R.MAX_GARDEN_M2)


class WhereItRuns(unittest.TestCase):
    def follow(self, elev, extra=()):
        feats = [HOUSE, downspout(10.2, 12, 90)] + list(extra)
        (r,) = R.follow(feats, LOT, elev)
        return r

    def test_downhill_until_it_leaves_the_yard(self):
        r = self.follow(EAST_SLOPE)
        self.assertEqual(r.ends, R.LEAVES)
        self.assertGreater(r.length_m, 10)
        self.assertGreater(r.fall_m, R.MIN_FALL_M)
        self.assertEqual(W._direction(r.path), "east")

    def test_into_a_dip_it_pools(self):
        def dip(e, n):
            d = math.hypot(e - 18, n - 12)
            return 100.0 - 0.02 * e + (0.0 if d > 2.5 else -0.3 + 0.12 * d)
        r = self.follow(grid(dip))
        self.assertEqual(r.ends, R.POOLS)

    def test_a_hollow_whose_bottom_is_off_the_lot_is_a_way_out(self):
        """The street's gutter (F478, V5.13): the walk went down to the bottom
        of the hollow without asking whose ground it was on, and 32,570 L of a
        summer's roof water "pooled in a low spot in the yard"."""
        def gutter(e, n):
            d = math.hypot(e - 27.5, n - 12)
            return 100.0 - 0.02 * e + (0.0 if d > 4 else -0.6 + 0.15 * d)
        elev = grid(gutter)
        r = self.follow(elev)
        self.assertEqual(r.ends, R.LEAVES)
        self.assertTrue(11 < r.length_m < 15, r.length_m)
        self.assertTrue(R.in_ring(*r.path[-2], LOT))
        self.assertFalse(R.in_ring(*r.path[-1], LOT), "one step past the line")
        feats = [HOUSE, downspout(10.2, 12, 90)]
        (told,) = R.follow(feats, LOT, elev, street=90.0)
        self.assertEqual(told.exit, "street")
        self.assertIn("leaves the yard toward the street.", W.route(told))
        (open_ground,) = R.follow(feats, None, elev)
        self.assertEqual(open_ground.ends, R.POOLS, "no outline, no way out")

    def test_a_rain_garden_on_its_way_catches_it(self):
        ring = [[pt(17 + 1.5 * math.cos(t), 12 + 1.5 * math.sin(t))[1],
                 pt(17 + 1.5 * math.cos(t), 12 + 1.5 * math.sin(t))[0]]
                for t in (i / 24 * math.tau for i in range(24))]
        garden = {"type": "Feature",
                  "geometry": {"type": "Polygon",
                               "coordinates": [ring + [ring[0]]]},
                  "properties": Y.drawn_props("rain_garden")}
        r = self.follow(EAST_SLOPE, [garden])
        self.assertEqual((r.ends, r.caught_by), (R.CAUGHT, "rain garden"))
        self.assertIsNone(r.spot)                  # nothing more to offer

    def garden(self, east, north=12, radius=1.5):
        ring = [[pt(east + radius * math.cos(t),
                    north + radius * math.sin(t))[i] for i in (1, 0)]
                for t in (i / 24 * math.tau for i in range(24))]
        return {"type": "Feature",
                "geometry": {"type": "Polygon",
                             "coordinates": [ring + [ring[0]]]},
                "properties": Y.drawn_props("rain_garden")}

    def test_a_garden_it_is_led_into_needs_no_heights(self):
        # Offline, the garden the app had just added was not known to catch
        # anything, and a second one was offered beyond it (V5.13).
        spout = downspout(10.2, 12, 90)
        spout["properties"]["extension_m"] = 5.0
        (r,) = R.follow([HOUSE, spout, self.garden(15.2)], LOT, None,
                        "unreachable")
        self.assertEqual((r.ends, r.caught_by), (R.CAUGHT, "rain garden"))
        self.assertIsNone(r.spot)
        self.assertEqual(W.short(r), ["Its water runs into the rain garden."])
        said = " ".join(W.words(r))
        self.assertIn("Its water runs into the rain garden.", said)
        self.assertIn("Which way it spills", said)
        # On heights too flat to tell, the same.
        (r,) = R.follow([HOUSE, spout, self.garden(15.2)], LOT,
                        grid(lambda e, n: 100.0))
        self.assertEqual(r.ends, R.CAUGHT)
        self.assertEqual(r.why_unknown, "")

    def test_a_garden_already_there_is_used_before_another_is_offered(self):
        spout = downspout(10.2, 12, 90)
        feats = [HOUSE, spout, self.garden(16.2)]
        (r,) = R.follow(feats, LOT, None, "unreachable")
        self.assertIsNone(r.spot)
        self.assertFalse(r.no_room)
        self.assertAlmostEqual(r.reach_m, 6.0, delta=0.3)
        self.assertIn("would lead it into the rain garden there",
                      " ".join(W.short(r)))
        spout["properties"]["extension_m"] = r.reach_m      # and it does
        (r,) = R.follow(feats, LOT, None, "unreachable")
        self.assertEqual(r.ends, R.CAUGHT)
        # A pond is not one, nor is a garden with a house in the way.
        pond = self.garden(16.2)
        pond["properties"] = Y.drawn_props("pond")
        plain = downspout(10.2, 12, 90)
        (r,) = R.follow([HOUSE, plain, pond], LOT, None, "unreachable")
        self.assertIsNone(r.reach_m)
        shed = building(13, 11, 14, 13)
        (r,) = R.follow([HOUSE, plain, shed, self.garden(16.2)], LOT, None,
                        "unreachable")
        self.assertIsNone(r.reach_m)

    def test_a_run_of_no_length_is_still_a_sentence(self):
        for ends, says in ((R.LEAVES, "Its water leaves the yard."),
                           (R.POOLS, "Its water pools in a low spot."),
                           (R.AGAINST, "Its water stands against the house."),
                           (R.CAUGHT, "Its water runs into the pond.")):
            r = R.Runoff("k", pt(12, 12), ends=ends, caught_by="pond",
                         against="the house")
            self.assertEqual(W.route(r), says)

    def test_too_flat_to_tell_is_said_not_guessed(self):
        r = self.follow(grid(lambda e, n: 100.0))
        self.assertEqual(r.ends, R.FLAT)
        self.assertEqual(r.path, [])
        self.assertIn("too flat", " ".join(W.words(r)))

    def test_with_no_fine_heights_it_says_so(self):
        feats = [HOUSE, downspout(10.2, 12, 90)]
        (r,) = R.follow(feats, LOT, None, "coarse")
        self.assertEqual(r.ends, R.UNKNOWN)
        self.assertIn("no heights fine enough", " ".join(W.words(r)))
        (r,) = R.follow(feats, LOT, None, "unreachable")
        self.assertIn("could not be fetched", " ".join(W.words(r)))
        # Straight out from the downspout, and said so.
        self.assertTrue(r.straight_out)
        self.assertIn("extension", " ".join(W.words(r)))


class WhereTheGardenGoes(unittest.TestCase):
    def _gap(self, r, feats):
        lat, lng, radius = r.spot
        to_xy, _ = R._xy(lat, lng)
        out = []
        for f in feats:
            if Y.is_building_footprint(f["properties"]):
                xy = [to_xy(p[1], p[0]) for p in Y.footprint_ring(f)]
                out.append(R._dist_to_ring(0, 0, xy) - radius)
        return min(out)

    def test_three_metres_from_every_building_and_inside_the_lot(self):
        shed = building(16, 2, 19, 5)
        feats = [HOUSE, shed, downspout(10.2, 12, 90)]
        (r,) = R.follow(feats, LOT, EAST_SLOPE)
        self.assertIsNotNone(r.spot)
        self.assertGreaterEqual(self._gap(r, feats), R.SETBACK_M - 0.01)
        lat, lng, radius = r.spot
        to_xy, _ = R._xy(lat, lng)
        lot = [to_xy(p[0], p[1]) for p in LOT] + [to_xy(*LOT[0])]
        self.assertGreaterEqual(R._dist_to_ring(0, 0, lot) - radius,
                                R.LOT_LINE_M - 0.01)
        self.assertIn("would catch it", " ".join(W.words(r)))

    def test_clear_of_a_path_and_of_plants(self):
        from src.exclusion import is_clear, keepout_areas
        path = {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [
            ring_of([pt(14, 0), pt(15, 0), pt(15, 20), pt(14, 20)])]},
            "properties": Y.drawn_props("path")}
        feats = [HOUSE, path, downspout(10.2, 12, 90)]
        (r,) = R.follow(feats, LOT, EAST_SLOPE)
        self.assertIsNotNone(r.spot)                # past the path
        self.assertTrue(is_clear(r.spot[0], r.spot[1],
                                 keepout_areas({"features": [path]}),
                                 extra_margin_m=r.spot[2] - 0.01))
        east = (r.spot[1] - LNG0) * KX
        self.assertGreater(east - r.spot[2], 15.0 - 0.01)

    def test_a_smaller_one_where_the_size_asked_for_has_no_room(self):
        def on(east):
            lot = [pt(0, 0), pt(east, 0), pt(east, 20), pt(0, 20)]
            (r,) = R.follow([HOUSE, downspout(10.2, 12, 90)], lot, EAST_SLOPE)
            return r
        r = on(16.3)                    # the guides' least, 5% of the roof
        self.assertEqual((r.area_m2, r.small), (3.2, False))
        r = on(15.9)                    # only the smallest: said so
        self.assertEqual((r.area_m2, r.small), (R.MIN_GARDEN_M2, True))
        self.assertIn("overflow in a heavy rain", " ".join(W.words(r)))
        self.assertEqual(R.sizes_m2(64.0), [4.8, 3.2, 2.0])

    def test_no_room_is_said(self):
        tight = [pt(0, 0), pt(14, 0), pt(14, 20), pt(0, 20)]
        (r,) = R.follow([HOUSE, downspout(10.2, 12, 90)], tight, EAST_SLOPE)
        self.assertIsNone(r.spot)
        self.assertTrue(r.no_room)
        self.assertIn("no room", " ".join(W.words(r)))

    def test_its_outline_is_the_size_offered(self):
        ring = R.ring_for((LAT0, LNG0, 1.5))
        self.assertAlmostEqual(Y.ring_area_m2(ring), math.pi * 2.25,
                               delta=0.2)


class TheWords(unittest.TestCase):
    def test_the_roof_in_litres_and_the_guidance(self):
        (r,) = R.follow([HOUSE, downspout(10.2, 12, 90)], LOT, EAST_SLOPE)
        text = " ".join(W.words(r))
        self.assertIn("64 m² of roof", text)
        self.assertIn("1,600 litres", text)
        self.assertIn("5 to 10% of the roof", text)
        for words in ("3 m from a house", "2 m from the house",
                      "neighbour", "buried lines"):
            self.assertIn(words, W.GUIDANCE)

    def test_no_word_a_homeowner_is_not_given(self):
        from src import vocabulary
        (r,) = R.follow([HOUSE, downspout(10.2, 12, 90)], LOT, EAST_SLOPE)
        text = " ".join(W.words(r)) + " " + W.GUIDANCE
        for word in tuple(vocabulary.NEVER) + tuple(vocabulary.ADVANCED_ONLY):
            self.assertNotIn(f" {word} ", f" {text.lower()} ", word)


class ARainBarrel(unittest.TestCase):
    """V3.69 asked for a rain garden *or* a barrel (V3.86): a barrel offered
    at the downspout's foot, against the wall beside it, and one already
    there counted instead."""

    def follow(self, extra=()):
        feats = [HOUSE, downspout(10.2, 12, 90)] + list(extra)
        (r,) = R.follow(feats, LOT, EAST_SLOPE)
        return r, feats

    def test_offered_against_the_wall_beside_the_downspout(self):
        r, _f = self.follow()
        self.assertEqual(r.barrels, 0)
        lat, lng = r.barrel_spot
        east, north = (lng - LNG0) * KX, (lat - LAT0) * 111320
        # Its back to the east wall (at 10 m), clear of the downspout.
        self.assertAlmostEqual(east, 10.0 + 0.4 + 0.05, delta=0.02)
        self.assertAlmostEqual(abs(north - 12.0), 0.6, delta=0.02)

    def test_the_offer_in_words(self):
        r, _f = self.follow()
        text = W.barrel_words(r)
        self.assertIn("200 litres for watering in a dry week", text)
        # 200 L on 64 m² of roof: about 3 mm of rain fills it.
        self.assertIn("the first 3 mm of a rain", text)
        self.assertIn("lid", text)

    def test_one_there_is_counted_not_offered_again(self):
        r, feats = self.follow()
        barrel = R.barrel_feature(r)
        self.assertEqual(Y.kind_of(barrel).water, "rain_barrels")
        r2, _f = self.follow([barrel])
        self.assertEqual((r2.barrels, r2.barrel_spot), (1, None))
        self.assertEqual(W.barrel_words(r2), "")
        self.assertIn("The rain barrel at its foot holds 200 litres, full "
                      "after about 3 mm of rain on this roof; the rest "
                      "overflows.", W.words(r2))

    def test_it_does_not_stand_in_its_own_water_s_way(self):
        """The barrel the app offers stood 0.2 m from the pipe, and the answer
        became "There is room to lead it only 0 m out, before the rain barrel"
        (V5.13, F495)."""
        r, _f = self.follow()
        r2, _f = self.follow([R.barrel_feature(r)])
        self.assertEqual((r2.lead_m, r2.lead_stop), (r.lead_m, ""))
        self.assertEqual(W.short(r2), [
            "The rain barrel at its foot takes the first 200 litres.",
            *W.short(r)])

    def test_a_barrel_further_out_does(self):
        lat, lng = pt(12.0, 12)
        r, _f = self.follow([{
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": {"element_type": "structure",
                           "struct_id": "rain_barrel", "size_m": 0.8}}])
        self.assertEqual((r.barrels, r.lead_stop), (0, "the rain barrel"))
        self.assertGreater(r.lead_m, 0.5)

    def test_with_no_room_at_all_it_says_so(self):
        r, _f = self.follow()
        r.lead_m, r.lead_stop = 0.0, "the deck"
        self.assertIn("There is no room to lead it out: the deck is in the "
                      "way.", W.short(r))

    def test_a_barrel_across_the_yard_is_not_at_its_foot(self):
        lat, lng = pt(20, 5)
        far = {"type": "Feature",
               "geometry": {"type": "Point", "coordinates": [lng, lat]},
               "properties": {"element_type": "structure",
                              "struct_id": "rain_barrel", "size_m": 0.8}}
        r, _f = self.follow([far])
        self.assertEqual(r.barrels, 0)
        self.assertIsNotNone(r.barrel_spot)

    def test_the_other_side_when_one_side_is_taken(self):
        r, _f = self.follow()
        lat, lng = r.barrel_spot
        taken = {"type": "Feature",
                 "geometry": {"type": "Point", "coordinates": [lng, lat]},
                 "properties": {"element_type": "structure",
                                "struct_id": "bee_hotel", "size_m": 0.5}}
        r2, _f = self.follow([taken])
        lat2, _lng2 = r2.barrel_spot
        # Mirrored along the wall, the downspout between them.
        self.assertAlmostEqual(((lat2 - LAT0) * 111320 - 12.0),
                               -((lat - LAT0) * 111320 - 12.0), delta=0.02)

    def test_a_downspout_on_no_wall_is_offered_none(self):
        lat, lng = pt(20, 5)
        loose = {"type": "Feature",
                 "geometry": {"type": "Point", "coordinates": [lng, lat]},
                 "properties": {"element_type": "structure",
                                "struct_id": "downspout"}}
        (r,) = R.follow([HOUSE, loose], LOT, EAST_SLOPE)
        self.assertIsNone(r.barrel_spot)
        self.assertEqual(W.barrel_words(r), "")


class TheHeights(unittest.TestCase):
    def test_the_box_round_the_yard(self):
        from src import site_heights
        b = site_heights.bbox_round([pt(0, 0), pt(10, 10)])
        self.assertAlmostEqual((b["north"] - b["south"]) * 111320, 50, delta=1)

    def test_the_coarse_model_is_never_read(self):
        from src import site_heights, terrain
        b = site_heights.bbox_round([pt(0, 0), pt(10, 10)])
        with mock.patch.object(terrain, "fetch_openmeteo_grid") as om, \
                mock.patch.object(terrain, "bbox_in_edmonton",
                                  return_value=False), \
                mock.patch("src.hrdem.fetch_hrdem_grid", return_value=None):
            elev, why, res = site_heights.fine_grid(b)
        om.assert_not_called()
        self.assertEqual((elev, why, res), (None, "coarse", None))

    def test_the_citys_contours_when_they_answer(self):
        from src import site_heights, terrain
        b = site_heights.bbox_round([pt(0, 0), pt(10, 10)])
        lines = [{"elevation_m": 670.0 + 0.5 * i,
                  "coords": [[b["south"] + i * (b["north"] - b["south"]) / 4,
                              b["west"]],
                             [b["south"] + i * (b["north"] - b["south"]) / 4,
                              b["east"]]]} for i in range(5)]
        with mock.patch.object(terrain, "bbox_in_edmonton",
                               return_value=True), \
                mock.patch.object(terrain, "fetch_edmonton_contours",
                                  return_value=lines):
            elev, source, res = site_heights.fine_grid(b)
        self.assertIsNotNone(elev)
        self.assertEqual(res, terrain.CONTOUR_GRID_M)
        self.assertIn("Edmonton", source)

    def test_a_failed_fetch_is_unreachable_and_not_kept(self):
        from src import runoff_flow, site_heights, terrain
        b = site_heights.bbox_round([pt(0, 0), pt(10, 10)])
        runoff_flow._GRIDS.clear()
        with mock.patch.object(terrain, "bbox_in_edmonton",
                               return_value=True), \
                mock.patch.object(terrain, "fetch_edmonton_contours",
                                  return_value=None), \
                mock.patch("src.hrdem.fetch_hrdem_grid", return_value=None):
            got = runoff_flow.heights_for(b)
        self.assertEqual(got[:2], (None, "unreachable"))
        self.assertEqual(runoff_flow._GRIDS, {})

    def test_the_downspouts_read_what_the_slope_page_draws(self):
        """F386: the yard goes with the question (its ground may have been
        dug up when it was flown), and the water's own step is asked for."""
        from src import runoff_flow, site_heights
        b = site_heights.bbox_round([pt(0, 0), pt(10, 10)])
        runoff_flow._GRIDS.clear()
        self.addCleanup(runoff_flow._GRIDS.clear)
        with mock.patch.object(site_heights, "fine_grid", return_value=(
                {"grid": [[1.0]]}, "City", 0.4)) as asked:
            runoff_flow.heights_for(b, LOT)
            runoff_flow.heights_for(b, LOT)              # read once
            asked.assert_called_once()
            self.assertEqual(asked.call_args.kwargs,
                             {"lot": LOT, "for_water": True})
            for k in range(runoff_flow.KEPT + 3):
                runoff_flow.heights_for(b, [pt(k, 0), pt(9, 9), pt(0, 9)])
        self.assertEqual(len(runoff_flow._GRIDS), runoff_flow.KEPT)


try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


class _Main:
    def __init__(self, features):
        self._project = {"features": list(features)}
        self.checkpoints, self.rendered, self.status = [], 0, []
        self.drawn = []
        main = self

        class _P:
            @contextmanager
            def checkpoint(self, label):
                main.checkpoints.append(label)
                yield

            def render_project_to_map(self):
                main.rendered += 1
        self._persistence = _P()

        class _Map:
            def set_runoff(self, items):
                main.drawn.append(items)
        self.map_widget = _Map()

    def _mark_modified(self):
        pass

    def statusBar(self):
        main = self

        class _B:
            def showMessage(self, t, *_):
                main.status.append(t)
        return _B()


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheWindowsSide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _main(self):
        from src import runoff_flow
        feats = [HOUSE, downspout(10.2, 12, 90)]
        main = _Main(feats)
        results = R.follow(feats, LOT, EAST_SLOPE)
        panel = runoff_flow.RunoffPanel(main)
        self.addCleanup(panel.deleteLater)
        main._runoff_panel = panel
        runoff_flow._show(main, results)
        return main, panel, results

    def test_the_map_is_handed_every_downspout(self):
        main, _panel, results = self._main()
        (items,) = main.drawn
        self.assertEqual(items[0]["key"], results[0].key)
        self.assertIn("spot", items[0])

    def test_one_click_adds_the_rain_garden_as_one_step(self):
        main, panel, results = self._main()
        (btn,) = panel.buttons.values()
        btn.click()
        self.assertEqual(main.checkpoints, ["add a rain garden"])
        added = main._project["features"][-1]
        self.assertEqual(Y.kind_of(added).key, "rain_garden")
        self.assertEqual(Y.own_planting_of(added), Y.WET_AND_DRY)
        self.assertAlmostEqual(added["properties"]["area_m2"],
                               results[0].area_m2, delta=0.3)
        self.assertEqual(main.rendered, 1)
        self.assertIn("Rain garden added", main.status[-1])

    def test_nothing_is_added_unasked(self):
        main, _panel, _results = self._main()
        self.assertEqual(len(main._project["features"]), 2)
        from src import runoff_flow
        self.assertFalse(runoff_flow.accept(main, "nowhere"))

    def test_it_shows_under_the_downspout_and_rain_garden_rows(self):
        from src import runoff_flow
        from src.yard_palette import YardPalette
        p = YardPalette()
        self.addCleanup(p.deleteLater)
        main, panel, _r = self._main()
        p.set_water_extras(panel)
        p.choose("downspout")
        self.assertFalse(panel.isHidden())
        p.choose("rain_garden")
        self.assertFalse(panel.isHidden())
        p.choose("bed")
        self.assertTrue(panel.isHidden())
        self.assertEqual(runoff_flow.facing_words({"facing_deg": 90}),
                         "Downspout facing east")

    def test_two_that_face_the_same_way_are_told_apart(self):
        """A bungalow's four, one at each corner: two said "Downspout facing
        south-east", with different water (V5.13)."""
        from src.projection import Projector
        from src.runoff_flow import names_of
        proj = Projector(53.55, -113.45)

        def rows(*spots):
            return [(name, *proj.to_latlng(x, y),
                     {} if faces is None else {"facing_deg": faces})
                    for name, x, y, faces in spots]
        got = names_of(rows(("a", 6, 4, 160), ("b", -2, -5, 160),
                            ("c", -6, 4, 340), ("d", 3, 3, 90)))
        self.assertEqual(got, {
            "a": "Downspout facing south, the northern one",
            "b": "Downspout facing south, the southern one",
            "c": "Downspout facing north", "d": "Downspout facing east"})
        # Along a wall that runs east and west, and more than two of them.
        got = names_of(rows(("a", -9, 0, 180), ("b", 0, 1, 180), ("c", 9, 0, 180)))
        self.assertEqual([got[k].split(", ")[1] for k in "abc"],
                         ["the western one", "the middle one", "the eastern one"])
        got = names_of(rows(*((str(n), 0, -n, None) for n in range(5))))
        self.assertEqual([got[str(n)] for n in range(5)], [
            f"Downspout, the {w}" for w in (
                "northern one", "2nd from the north", "3rd from the north",
                "4th from the north", "southern one")])

    def test_the_panel_uses_those_names(self):
        """In its headings and for a reader that says the controls."""
        main, panel, _r = self._main()
        spout = next(f for f in main._project["features"]
                     if (f["properties"].get("element_type")) == "structure")
        (lng, lat) = spout["geometry"]["coordinates"][:2]
        twin = {**spout, "geometry": {"type": "Point", "coordinates": [
            lng, lat - 0.00004]}}
        main._project["features"].append(twin)
        panel.show_results(list(main._runoff))
        self.assertIn(", the northern one", panel.said())
        (box,) = panel.extensions.values()
        self.assertIn(", the northern one, in metres", box.accessibleName())

    def test_one_click_adds_the_rain_barrel_as_one_step(self):
        main, panel, results = self._main()
        (btn,) = panel.barrel_buttons.values()
        btn.click()
        self.assertEqual(main.checkpoints, ["add a rain barrel"])
        added = main._project["features"][-1]
        self.assertEqual(Y.kind_of(added).water, "rain_barrels")
        self.assertEqual(main.rendered, 1)
        self.assertIn("Rain barrel added", main.status[-1])
        from src import runoff_flow
        self.assertFalse(runoff_flow.accept_barrel(main, "nowhere"))

    def test_the_water_page_is_handed_the_results(self):
        from src import runoff_flow
        main, _panel, results = self._main()
        got = []

        class _Planning:
            def set_roof_water(self, r):
                got.append(r)
        main.planning_panel = _Planning()
        runoff_flow._show(main, results)
        self.assertEqual(got, [results])

    def test_it_is_short_and_the_rest_is_behind_the_i(self):
        main, panel, results = self._main()
        (r,) = results
        said = panel.said()
        self.assertIn("Downspout facing east", said)
        self.assertIn("litres in a 25 mm rain", said)
        self.assertIn(W.route(r), said)
        # What took a paragraph each is one press away.
        for words in ("5 to 10%", "mosquitoes", "It drains about"):
            self.assertNotIn(words, said)
            self.assertIn(words, panel.whys[r.key].toolTip())
        self.assertLess(len(said.split()), 60)

    def test_what_nobody_can_say_is_said_once(self):
        from src import runoff_flow
        feats = [HOUSE, downspout(10.2, 12, 90), downspout(1.8, 16, 270)]
        main = _Main(feats)
        panel = runoff_flow.RunoffPanel(main)
        self.addCleanup(panel.deleteLater)
        main._runoff_panel = panel
        runoff_flow._show(main, R.follow(feats, LOT, None, "unreachable"))
        said = panel.said()
        self.assertEqual(said.count("could not be fetched"), 1)
        self.assertEqual(said.count("Watch where it goes"), 1)

    def test_four_downspouts_scroll_and_none_is_cut(self):
        from PyQt6.QtCore import QPoint, QRect
        from PyQt6.QtWidgets import QLabel
        from src import runoff_flow
        feats = [HOUSE] + [downspout(*at) for at in (
            (10.2, 12, 90), (10.2, 16, 90), (1.8, 12, 270), (1.8, 16, 270))]
        main = _Main(feats)
        panel = runoff_flow.RunoffPanel(main)
        self.addCleanup(panel.deleteLater)
        main._runoff_panel = panel
        for wide in (340, 460):
            panel.resize(wide, 300)
            panel.show()
            runoff_flow._show(main, R.follow(feats, LOT, EAST_SLOPE))
            for _ in range(5):                 # the words wrap, then it fits
                self._app.processEvents()
            room = panel._room
            self.assertEqual(room.height(), room.MOST_PX)
            self.assertLessEqual(room.sizeHint().height(), room.MOST_PX)
            self.assertGreater(room.verticalScrollBar().maximum(), 0)
            self.assertEqual(room.horizontalScrollBar().maximum(), 0)
            body = room.widget()
            for lab in body.findChildren(QLabel):
                if not lab.isVisibleTo(body):
                    continue
                where = QRect(lab.mapTo(body, QPoint(0, 0)), lab.size())
                self.assertTrue(body.rect().contains(where), lab.text())
                need = lab.heightForWidth(lab.width()) if lab.wordWrap() \
                    else lab.sizeHint().height()
                self.assertGreaterEqual(lab.height(), need, lab.text())

    def test_nobody_is_asked_for_a_downspout_that_is_there(self):
        """V5.21, F533. Until the ground had come, seconds on a real yard, the
        panel said *Place a downspout on the house's wall* of four on it."""
        from src import runoff_flow
        main = _Main([])
        panel = runoff_flow.RunoffPanel(main)
        self.addCleanup(panel.deleteLater)
        main._runoff_panel, main._runoff = panel, []
        self.assertEqual(panel.said(), W.PLACE_ONE)

        class _Timer:                       # the pause after an edit
            on = False

            def start(self):
                self.on = True

            def isActive(self):
                return self.on
        main._runoff_timer = timer = _Timer()
        runoff_flow.request(main)           # an edit in a yard with none
        self.assertEqual(panel.said(), W.PLACE_ONE)
        main._project["features"] += [HOUSE, downspout(10.2, 12, 90)]
        runoff_flow.request(main)
        self.assertEqual(panel.said(), W.WORKING)
        timer.on, main._runoff_job = False, object()     # it has begun
        runoff_flow._show(main, [])
        self.assertEqual(panel.said(), W.WORKING)
        main._runoff_job = None             # it ended with nothing to show
        runoff_flow._show(main, [])
        self.assertEqual(panel.said(), W.FAILED)
        with mock.patch.object(runoff_flow, "thread_for", side_effect=OSError):
            main._map_events = mock.Mock()
            panel.show_results([])
            timer.on = True
            runoff_flow.request(main)
            self.assertEqual(panel.said(), W.WORKING)
            timer.on = False
            runoff_flow._start(main)        # and it could not begin at all
        self.assertEqual(panel.said(), W.FAILED)
        runoff_flow._show(main, R.follow(main._project["features"], LOT,
                                         EAST_SLOPE))
        self.assertIn("Downspout facing east", panel.said())

    def test_with_no_downspout_it_says_what_to_do(self):
        from src import runoff_flow
        main = _Main([])
        panel = runoff_flow.RunoffPanel(main)
        self.addCleanup(panel.deleteLater)
        self.assertEqual(panel.buttons, {})


if __name__ == "__main__":
    unittest.main()
