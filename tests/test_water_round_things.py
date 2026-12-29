"""
tests/test_water_round_things.py — a downspout's water round what stands on
the ground, and a person steering it (V3.87, F297, F298).

The owner (V3.87): the water "currently runs through other buildings and
things", and they need "to be able to functionally implement water into the
design". The heights are bare earth (the City draws its contours with the
houses taken out), so V3.83's trace ran through the house it came off, the
garage and the house next door. These hold the routing (``src/hydrology.py``:
nothing steps onto a blocked cell or slips between two, a pocket closed off
is said, a roof's water arrives at its downspout), the walk
(``src/runoff_ground.py``: round a garage, the house and the house next door,
against a wall, carried by a swale that falls, held by a level one, caught by
a rain garden with its overflow followed, over paving, and out by which side),
the landing (an extension's length, stopped short of a building and inside
the lot line), the words, the Water page's rows, Plan My Yard's wet ground,
the map's water overlay and the window's extension box.
"""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp  # noqa: E402
from src import hydrology as H  # noqa: E402
from src import runoff as R  # noqa: E402
from src import runoff_words as W  # noqa: E402
from src import runoff_ground as G  # noqa: E402
from src import yard_kinds as Y  # noqa: E402
from src.geometry import point_in_polygon  # noqa: E402
from tests.test_runoff import (  # noqa: E402
    EAST_SLOPE, HOUSE, KX, LAT0, LNG0, LOT, _Main, building, downspout,
    grid, pt, ring_of)

#: The house's east wall at 10 m; a downspout on it, facing east.
SPOUT = (10.2, 12, 90)


def en(p):
    """``(lat, lng)`` as metres east and north of the fixtures' origin."""
    return ((p[1] - LNG0) * KX, (p[0] - LAT0) * 111320)


def area(key, e0, n0, e1, n1, **options):
    return {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [
        ring_of([pt(e0, n0), pt(e1, n0), pt(e1, n1), pt(e0, n1)])]},
        "properties": Y.drawn_props(key, **options)}


def line(key, pts, **options):
    return {"type": "Feature", "geometry": {
        "type": "LineString",
        "coordinates": [[pt(*p)[1], pt(*p)[0]] for p in pts]},
        "properties": Y.drawn_props(key, **options)}


def named(feature, words):
    feature["properties"]["label"] = words
    return feature


def inside(path, feature):
    """The points of ``path`` inside ``feature``'s outline."""
    ring = Y.footprint_ring(feature)
    return [p for p in path if point_in_polygon(p[0], p[1], [ring])]


def follow(extra=(), elev=EAST_SLOPE, spout=SPOUT, street=None, house=HOUSE):
    feats = [house, downspout(*spout)] + list(extra)
    (r,) = R.follow(feats, LOT, elev, street=street)
    return r


# ── the routing ────────────────────────────────────────────────────────────

def _ramp(rows=12, cols=12, fall_east=0.1, fall_south=0.0):
    return {"grid": [[100.0 - fall_east * c - fall_south * r
                      for c in range(cols)] for r in range(rows)],
            "rows": rows, "cols": cols,
            "bbox": {"south": 53.5, "north": 53.5 + rows * 1e-5,
                     "west": -113.5, "east": -113.5 + cols * 1.7e-5}}


def _down(flow, rc, limit=500):
    out = [rc]
    while len(out) < limit:
        rc = flow["receivers"][rc[0]][rc[1]]
        if rc is None:
            return out
        out.append(rc)
    return out


class TheRouting(unittest.TestCase):
    def test_nothing_steps_onto_a_blocked_cell(self):
        elev = _ramp(fall_south=0.05)
        wall = {(r, 6) for r in range(0, 9)}          # a gap in rows 9 to 11
        flow = H.flow_accumulation(elev, blocked=wall)
        for r in range(12):
            for c in range(12):
                self.assertNotIn(flow["receivers"][r][c], wall)
        self.assertTrue(all(flow["accum"][r][c] == 0 for r, c in wall))
        path = _down(flow, (2, 2))
        self.assertFalse(set(path) & wall)
        # Along the wall and round its end, then on east of it.
        self.assertTrue(any(c == 6 and r >= 9 for r, c in path))
        self.assertGreater(path[-1][1], 6)

    def test_a_wall_on_a_slant_holds(self):
        """Water may not slip diagonally between two blocked cells."""
        elev = _ramp()
        wall = {(i, i) for i in range(12)}
        self.assertFalse(H.passable(H.blocked_grid(12, 12, wall),
                                    5, 4, -1, 1))
        flow = H.flow_accumulation(elev, blocked=wall)
        for rc in _down(flow, (9, 2)):
            self.assertLess(rc[1], rc[0])             # stays south-west

    def test_a_pocket_closed_off_is_said(self):
        elev = _ramp()
        ring = {(r, c) for r in range(3, 8) for c in range(3, 8)
                if r in (3, 7) or c in (3, 7)}
        flow = H.flow_accumulation(elev, blocked=ring)
        pocket = {(r, c) for r in range(4, 7) for c in range(4, 7)}
        self.assertEqual(flow["sealed"], pocket)
        self.assertTrue(all(flow["ponding"][r][c] for r, c in pocket))
        self.assertEqual(H.flow_accumulation(elev)["sealed"], set())

    def test_a_roofs_water_arrives_where_it_lands(self):
        elev = _ramp()
        bare = H.flow_accumulation(elev)
        fed = H.flow_accumulation(elev, extra={(5, 3): 100.0})
        for r, c in _down(bare, (5, 3)):
            self.assertAlmostEqual(fed["accum"][r][c] - bare["accum"][r][c],
                                   100.0)
        self.assertEqual(fed["accum"][2][2], bare["accum"][2][2])

    def test_without_anything_on_it_the_answer_is_the_old_one(self):
        elev = _ramp(fall_south=0.03)
        old = H.flow_accumulation(elev)
        new = H.flow_accumulation(elev, blocked=set(), extra={})
        self.assertEqual(old["receivers"], new["receivers"])
        self.assertEqual(old["accum"], new["accum"])

    def test_the_routing_grid_is_finer_over_the_same_box(self):
        rg = H.routing_grid(EAST_SLOPE)
        self.assertEqual(rg["step_m"], 0.5)
        self.assertEqual(rg["bbox"], EAST_SLOPE["bbox"])
        self.assertEqual(rg["rows"], 2 * EAST_SLOPE["rows"] - 1)
        g, f = EAST_SLOPE["grid"], rg["grid"]
        self.assertAlmostEqual(f[2][3], (g[1][1] + g[1][2]) / 2, places=9)
        # A grid already as fine is handed back as it is.
        self.assertIs(H.routing_grid(rg)["grid"], rg["grid"])

    def test_a_cell_on_an_outline_is_inside_it(self):
        rg = H.routing_grid(EAST_SLOPE)
        ring = Y.footprint_ring(HOUSE)
        plain = H.cells_in_ring(rg, ring)
        edged = H.cells_in_ring(rg, ring, 0.05)
        self.assertGreater(len(edged), len(plain))
        self.assertLessEqual(len(edged), 17 * 17)     # an 8 m square


# ── the walk ───────────────────────────────────────────────────────────────

class WhereTheWaterGoes(unittest.TestCase):
    def test_round_a_garage_in_its_way(self):
        garage = building(15, 8, 20, 16)
        r = follow([garage])
        self.assertEqual(r.ends, R.LEAVES)
        self.assertEqual(inside(r.path, garage), [])
        self.assertGreater(max(en(p)[0] for p in r.path), 20)

    def test_round_the_house_it_comes_off(self):
        """Off the west wall with the ground falling east, it goes round."""
        west = grid(lambda e, n: 100.0 - 0.02 * e - 0.005 * n, res=3.0)
        r = follow(elev=west, spout=(1.95, 14, 270))
        self.assertEqual(r.ends, R.LEAVES)
        self.assertEqual(inside(r.path, HOUSE), [])
        self.assertGreater(en(r.path[-1])[0], 24)

    def test_round_the_house_next_door(self):
        next_door = named(building(20, 6, 34, 18), "House next door")
        r = follow([next_door])
        self.assertEqual(inside(r.path, next_door), [])
        self.assertEqual(G.thing_words(next_door), "the house next door")

    def test_against_a_wall_it_is_said(self):
        bowl = grid(lambda e, n: 100.0 + 0.05 * abs(e - 10.5)
                    + 0.02 * abs(n - 14))
        r = follow(elev=bowl)
        self.assertEqual(r.ends, R.AGAINST)
        self.assertTrue(r.against)
        text = " ".join(W.words(r))
        self.assertIn("stands against", text)
        self.assertIn("falls toward it", text)

    def test_along_a_wall_it_is_said(self):
        """The ground falls west, toward the house, and south: the water
        comes back to the wall it left and runs south beside it."""
        back = grid(lambda e, n: 100.0 + 0.03 * e + 0.02 * n, res=3.0)
        r = follow(elev=back, spout=(10.2, 16, 90))
        self.assertEqual(r.ends, R.LEAVES)
        self.assertEqual(inside(r.path, HOUSE), [])
        ((thing, metres),) = r.along
        self.assertEqual(thing, G.thing_words(HOUSE))
        self.assertGreaterEqual(metres, G.ALONG_MIN_M)
        text = " ".join(W.words(r))
        self.assertIn(f"It runs along {thing} for about", text)
        self.assertIn(W.ADVICE, text)
        # Water that runs away from the house says nothing of the kind.
        away = follow()
        self.assertEqual(away.along, [])
        self.assertNotIn(W.ADVICE, " ".join(W.words(away)))

    def test_a_swale_that_falls_carries_it_to_its_lower_end(self):
        r = follow([line("swale", [(14, 3), (14, 19)])])
        ((words, metres),) = r.carried
        self.assertEqual(words, "swale")
        self.assertAlmostEqual(metres, 7.0, delta=1.0)  # 12 m north to 19 m
        self.assertIn((14.0, 19.0), [tuple(round(v, 1) for v in en(p))
                                     for p in r.path])
        self.assertIn("The swale carries it about", " ".join(W.words(r)))

    def test_a_level_swale_holds_it(self):
        level = grid(lambda e, n: 100.0 - 0.02 * e)
        r = follow([line("swale", [(14, 3), (14, 19)])], elev=level)
        self.assertEqual((r.ends, r.caught_by), (R.CAUGHT, "swale"))

    def test_a_narrow_swale_on_a_slant_is_not_stepped_over(self):
        """Half a metre wide, on a slant along the contour: a step from cell
        to corner never jumps it."""
        along = grid(lambda e, n: 100.0 - 0.02 * (e - 0.25 * n))
        r = follow([line("swale", [(13, 4), (17, 20)], width_m=0.5)],
                   elev=along)
        self.assertEqual((r.ends, r.caught_by), (R.CAUGHT, "swale"))

    def test_a_rain_garden_catches_it_and_its_overflow_is_followed(self):
        r = follow([area("rain_garden", 14, 10, 17, 14)])
        self.assertEqual((r.ends, r.caught_by), (R.CAUGHT, "rain garden"))
        self.assertEqual(r.overflow["ends"], R.LEAVES)
        self.assertIn("When it fills in a heavy rain, the overflow runs",
                      " ".join(W.words(r)))
        self.assertIn("overflow", r.as_map())

    def test_what_it_spills_next_door_is_said_as_that(self):
        """The Yard tab warned about the neighbour under "Its water runs into
        the rain garden", and did not say what of (V5.13)."""
        from dataclasses import replace
        r = follow([area("rain_garden", 14, 10, 17, 14)])
        self.assertEqual(r.ends, R.CAUGHT)
        aside = replace(r, overflow=dict(r.overflow, exit="north"))
        said = " ".join(W.short(aside))
        self.assertIn("When it fills in a heavy rain, the overflow leaves "
                      "onto the neighbour's yard to the north", said)
        self.assertNotIn(W.NEIGHBOUR, said)
        self.assertIn(W.NEIGHBOUR, W.words(aside))
        street = replace(r, overflow=dict(r.overflow, exit="street"))
        self.assertNotIn("neighbour", " ".join(W.short(street)))

    def test_what_it_spills_back_at_the_house_is_said(self):
        """Behind the ⓘ alone until F478 (V5.13): the row said the water runs
        into the rain garden, and nothing of the garden's running back."""
        from dataclasses import replace
        r = follow([area("rain_garden", 14, 10, 17, 14)])
        back = replace(r, overflow=dict(r.overflow, ends=R.AGAINST, exit="",
                                        against="the house"))
        self.assertIn("When it fills in a heavy rain, the overflow stands "
                      "against the house: lead that away from it, with a "
                      "swale.", W.short(back))
        self.assertNotIn("stands against", " ".join(W.short(r)))

    def test_over_paving_it_is_said(self):
        r = follow([area("patio", 12, 9, 16, 15, surface="concrete")])
        self.assertEqual(r.crosses, ["the patio"])
        self.assertIn("freeze in a thaw", " ".join(W.words(r)))
        gravel = follow([area("path", 12, 9, 16, 15, surface="gravel")])
        self.assertEqual(gravel.crosses, [])

    def test_which_side_it_leaves_by(self):
        said = {}
        for street in (90, 270, 180, None):
            r = follow(street=street)
            said[street] = (r.exit, " ".join(W.words(r)))
        self.assertEqual(said[90][0], G.TO_STREET)
        self.assertIn("leaves the yard toward the street.", said[90][1])
        self.assertIn("leaves the yard out the back.", said[270][1])
        self.assertIn("onto the neighbour's yard to the east", said[180][1])
        self.assertIn(W.NEIGHBOUR, said[180][1])
        self.assertIn("east and leaves the yard.", said[None][1])
        self.assertNotIn(W.NEIGHBOUR, said[None][1])

    def test_with_no_heights_nothing_is_walked(self):
        r = follow(elev=None)
        self.assertEqual((r.ends, r.path), (R.UNKNOWN, []))


class TheLanding(unittest.TestCase):
    def test_an_extension_leads_it_out(self):
        spout = downspout(*SPOUT)
        spout["properties"]["extension_m"] = 6.0
        (r,) = R.follow([HOUSE, spout], LOT, EAST_SLOPE)
        self.assertAlmostEqual(r.lead_m, 6.0, delta=0.05)
        self.assertAlmostEqual(en(r.start)[0], 16.2, delta=0.05)
        self.assertIn("An extension leads it 6 m out.", W.words(r))
        self.assertEqual(r.as_map()["lead"][0], list(r.spout))

    def test_the_length_is_kept_in_range(self):
        self.assertEqual(R.lead_of({}), R.DISCHARGE_M)
        self.assertEqual(R.lead_of({"extension_m": 99}), R.LEAD_RANGE_M[1])
        self.assertEqual(R.lead_of({"extension_m": 0}), R.LEAD_RANGE_M[0])
        self.assertEqual(R.lead_of({"extension_m": "far"}), R.DISCHARGE_M)

    def test_stopped_short_of_a_building(self):
        r = follow([named(building(11.2, 8, 14, 16), "Garage")])
        self.assertLess(r.lead_m, 1.0)
        self.assertEqual(r.lead_stop, "the garage")
        self.assertIn("There is room to lead it only", " ".join(W.words(r)))

    def test_stopped_inside_the_lot_line(self):
        r = follow(spout=(1.95, 14, 270))
        self.assertEqual(r.lead_stop, "the lot line")
        self.assertGreater(en(r.start)[0], 0.0)
        self.assertLess(r.lead_m, 2.0)

    def test_a_garden_straight_out_is_never_past_a_building(self):
        """Ground falling to the wall and a garage straight out: no garden
        is offered on the far side of the garage."""
        bowl = grid(lambda e, n: 100.0 + 0.05 * abs(e - 10.5)
                    + 0.02 * abs(n - 14))
        r = follow([building(14, 8, 18, 16)], elev=bowl)
        if r.spot is not None and r.straight_out:
            self.assertLess(en(r.spot[:2])[0], 14)

    def test_the_extension_that_reaches_a_garden_straight_out(self):
        bowl = grid(lambda e, n: 100.0 + 0.05 * abs(e - 10.5)
                    + 0.02 * abs(n - 14))
        r = follow(elev=bowl)
        self.assertTrue(r.straight_out)
        lead = R.lead_to_spot(r)
        self.assertAlmostEqual(lead, en(r.spot[:2])[0] - 10.2, delta=0.1)
        self.assertIn("Adding it sets the extension.", " ".join(W.words(r)))
        self.assertIsNone(R.lead_to_spot(follow()))


# ── the Water page, Plan My Yard and the map's overlay ─────────────────────

class TheWaterPage(unittest.TestCase):
    def test_where_it_goes_in_the_pages_words_and_order(self):
        from src import water_budget as wb

        def run(ends, **kw):
            return R.Runoff(key=f"{ends}{kw}", start=(0, 0), ends=ends,
                            roof_m2=10.0, **kw)
        got = wb.roof_water([
            run(R.LEAVES, exit="east"), run(R.UNKNOWN),
            run(R.LEAVES, exit=G.TO_STREET), run(R.AGAINST,
                                                 against="the house"),
            run(R.CAUGHT, caught_by="rain garden"), run(R.POOLS)], 300.0)
        self.assertEqual([w for w, _l in got["rows"]], [
            "Into the rain garden", "Pools in a low spot in the yard",
            "Stands against the house", "Leaves the yard toward the street",
            "Leaves the yard onto a neighbour's",
            "Where it runs is not known (Placement › Yard › Downspout)"])


#: A yard falling south with a draw down its middle (east 12.5 m), and a
#: house across the draw.
DRAW = grid(lambda e, n: 100.0 + 0.04 * n + 0.06 * abs(e - 12.5), west=-10,
            south=-10, size=45, res=3.0)
ACROSS = building(8, 6, 17, 14)


class PlanMyYardsWetGround(unittest.TestCase):
    def setUp(self):
        self.elev = dict(DRAW, fine=True)

    def _centres_in(self, cells, feature):
        from src import zoning
        ring = Y.footprint_ring(feature)
        return [rc for rc in cells if point_in_polygon(
            *zoning.cell_latlng(self.elev, *rc), [ring])]

    def test_the_bare_ground_ran_the_draw_under_the_house(self):
        from src import zoning
        self.assertTrue(self._centres_in(zoning._fine_wet(self.elev), ACROSS))

    def test_round_the_house_no_wet_ground_is_under_it(self):
        from src import zoning
        wet = zoning._fine_wet(self.elev, [ACROSS], LOT)
        self.assertTrue(wet)
        self.assertEqual(self._centres_in(wet, ACROSS), [])

    def test_a_roofs_water_is_counted_where_it_lands(self):
        spout = downspout(17.2, 10, 90)
        on = R.ground([ACROSS, spout], LOT, DRAW)
        bare = R.ground([ACROSS], LOT, DRAW)
        (key, lat, lng, props), = R.downspouts([spout])
        (la, ln), _l, _s = R.landing(lat, lng, props, [ACROSS, spout], LOT)
        r, c = H.cell_at(on.elev, la, ln)
        roof = R.roof_share_m2(lat, lng, [ACROSS, spout])
        self.assertAlmostEqual(on.flow["accum"][r][c]
                               - bare.flow["accum"][r][c], roof, delta=0.5)

    def test_the_planner_hands_the_zones_the_drawn_house(self):
        from src import llm_design, shade, zoning
        with mock.patch.object(zoning, "plan_elevation_grid",
                               return_value=self.elev), \
                mock.patch.object(shade, "shade_grid_for_design",
                                  return_value=None):
            _e, zones, *_rest = llm_design._zone_context(
                LOT, {"latitude": LAT0, "longitude": LNG0},
                {"features": []}, [ACROSS])
        wet = {rc for rc, z in zones.items() if z == zoning.WET}
        self.assertTrue(wet)
        self.assertEqual(self._centres_in(wet, ACROSS), [])

    def test_zones_take_the_wet_cells_they_are_handed(self):
        from src import zoning
        zones = zoning.classify_zones(self.elev, wet=set())
        self.assertNotIn(zoning.WET, set(zones.values()))


class TheMapsWaterOverlay(unittest.TestCase):
    def test_no_arrow_inside_the_house(self):
        from src import terrain as T
        with mock.patch.object(T, "fetch_edmonton_contours",
                               return_value=None), \
                mock.patch.object(T, "fetch_openmeteo_grid",
                                  return_value=dict(DRAW, source="test")):
            out = T.generate_terrain(DRAW["bbox"], {
                "want_contours": False, "want_slope_overlay": False,
                "want_water": True, "features": [ACROSS], "boundary": LOT,
                "force_source": "copernicus"})
        self.assertTrue(out["ok"])
        ring = Y.footprint_ring(ACROSS)
        arrows = out["water_arrows"]
        self.assertTrue(arrows)
        self.assertEqual([a for a in arrows if point_in_polygon(
            a["lat"], a["lng"], [ring])], [])


# ── the window ─────────────────────────────────────────────────────────────

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheExtensionBox(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _panel(self, feats, elev=EAST_SLOPE):
        from src import runoff_flow
        main = _Main(feats)
        panel = runoff_flow.RunoffPanel(main)
        self.addCleanup(panel.deleteLater)
        main._runoff_panel = panel
        runoff_flow._show(main, R.follow(feats, LOT, elev))
        return main, panel

    def test_a_box_for_each_downspout_on_a_wall(self):
        on_wall = downspout(*SPOUT)
        loose = downspout(20, 4, None)
        loose["properties"].pop("facing_deg")
        main, panel = self._panel([HOUSE, on_wall, loose])
        (key,) = panel.extensions
        self.assertEqual(panel.extensions[key].value(), R.DISCHARGE_M)
        self.assertIn("Extension for the downspout facing east",
                      panel.extensions[key].accessibleName())

    def test_a_change_is_one_step(self):
        spout = downspout(*SPOUT)
        main, panel = self._panel([HOUSE, spout])
        (box,) = panel.extensions.values()
        box.setValue(5.5)
        self.assertEqual(main.checkpoints, ["change a downspout's extension"])
        self.assertEqual(spout["properties"]["extension_m"], 5.5)
        from src import runoff_flow
        (key,) = panel.extensions
        self.assertFalse(runoff_flow.set_extension(main, key, 5.5))
        self.assertEqual(len(main.checkpoints), 1)

    def test_a_garden_straight_out_sets_the_extension_in_the_same_step(self):
        bowl = grid(lambda e, n: 100.0 + 0.05 * abs(e - 10.5)
                    + 0.02 * abs(n - 14))
        spout = downspout(*SPOUT)
        main, panel = self._panel([HOUSE, spout], elev=bowl)
        (btn,) = panel.buttons.values()
        btn.click()
        self.assertEqual(main.checkpoints, ["add a rain garden"])
        lead = spout["properties"]["extension_m"]
        self.assertGreater(lead, R.DISCHARGE_M)
        self.assertIn(f"extension set to {lead:g} m", main.status[-1])

    def test_the_street_is_passed_only_when_known(self):
        from src import runoff_flow
        told = {"properties": {"site_config": {"street_side": "east"}},
                "features": []}
        self.assertEqual(runoff_flow.street_bearing(told), 90.0)
        self.assertIsNone(runoff_flow.street_bearing({"features": []}))


if __name__ == "__main__":
    unittest.main()
