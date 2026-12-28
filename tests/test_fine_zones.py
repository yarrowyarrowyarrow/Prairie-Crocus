"""
tests/test_fine_zones.py — Plan My Yard's wet and dry ground from the fine
heights (F295, V3.86).

Until V3.86 the plan asked the coarse elevation model at 10 m even in
Edmonton, where the City's LiDAR contours the downspouts read (V3.83) are to
be had, and called the lowest quarter of whatever grid it got wet. These hold
the new reading: the fine heights first (the same source and box as the
downspouts), wet where the ground's water gathers (a basin, or a draw that
gathers a lot's runoff), never the low end of an even slope; ground the
contours read as level has no wet or dry spot by its height, and the
downspouts say it is too flat; the scored cells read their moisture from the
zones; the Design notes say which heights were read. Outside the fine
heights nothing changes.
"""

import math
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP_DIR = tempfile.mkdtemp(prefix="sp_fine_zones_")
import src.db.plants as _plants_mod  # noqa: E402
import src.permadesign_api as _api  # noqa: E402

from src import site_heights, terrain, zoning  # noqa: E402

LAT0, LNG0 = 53.4520, -113.4880
KX = 111320 * math.cos(math.radians(LAT0))


def pt(east, north):
    return (LAT0 + north / 111320, LNG0 + east / KX)


def grid(fn, size=60, res=3.0, fine=True):
    """A ``size`` m square at ``res`` whose height is ``fn(east, north)``,
    marked fine as ``plan_elevation_grid`` marks the City's."""
    n = int(size / res) + 1
    sw, ne = pt(0, 0), pt(size, size)
    g = [[fn(c * res, size - r * res) for c in range(n)] for r in range(n)]
    out = {"grid": g, "rows": n, "cols": n,
           "bbox": {"south": sw[0], "north": ne[0], "west": sw[1],
                    "east": ne[1]}}
    if fine:
        out.update(fine=True, source=terrain.CONTOUR_GRID_SOURCE,
                   resolution_m=res)
    return out


#: An even 1.5% fall to the south: a lot graded to drain.
EVEN = grid(lambda e, n: 670.0 + 0.015 * n)
#: The same with a 30 cm dip round (40, 40).
DIP = grid(lambda e, n: 670.0 + 0.015 * n
           - 0.3 * max(0.0, 1.0 - math.hypot(e - 40, n - 40) / 6.0))
#: A draw: both sides fall 4% to a line down the middle, which falls south.
DRAW = grid(lambda e, n: 670.0 + 0.04 * abs(e - 30) + 0.01 * n)


def wet_cells(elev):
    return {rc for rc, z in zoning.classify_zones(elev).items()
            if z == zoning.WET}


class WhereTheWaterGathers(unittest.TestCase):

    def test_the_low_end_of_an_even_slope_is_not_wet(self):
        self.assertEqual(wet_cells(EVEN), set())
        # The coarse rule called its lowest quarter wet, whatever the fall.
        coarse = {k: v for k, v in EVEN.items() if k != "fine"}
        self.assertGreater(len(wet_cells(coarse)), 50)

    def test_a_dip_is_wet(self):
        wet = wet_cells(DIP)
        self.assertTrue(wet)
        for r, c in wet:
            lat, lng = zoning.cell_latlng(DIP, r, c)
            east, north = (lng - LNG0) * KX, (lat - LAT0) * 111320
            self.assertLess(math.hypot(east - 40, north - 40), 7.0)

    def test_a_draw_that_gathers_a_lots_runoff_is_wet(self):
        wet = wet_cells(DRAW)
        self.assertTrue(wet)
        cols = {c for _r, c in wet}
        self.assertEqual(cols, {10})                 # the middle, at 30 m
        # Its upper end has not gathered enough yet.
        self.assertGreater(min(r for r, _c in wet), 0)

    def test_level_ground_has_no_wet_or_dry_spot(self):
        level = site_heights.level_grid(EVEN["bbox"], 670.0, 3.0)
        level["fine"] = True
        zones = zoning.classify_zones(level)
        self.assertEqual(set(zones.values()), {zoning.NEUTRAL})

    def test_a_steep_high_slope_is_still_dry(self):
        bank = grid(lambda e, n: 670.0 + (0.2 * (n - 40) if n > 40 else 0.0))
        dry = {rc for rc, z in zoning.classify_zones(bank).items()
               if z == zoning.DRY}
        self.assertTrue(dry)


class TheGridThePlanReads(unittest.TestCase):

    BOUNDARY = [pt(10, 10), pt(25, 10), pt(25, 45), pt(10, 45)]

    def test_the_fine_heights_first_in_the_downspouts_box(self):
        with mock.patch.object(site_heights, "fine_grid",
                               return_value=(dict(EVEN), "City", 3.0)) as fg, \
                mock.patch.object(zoning, "site_elevation_grid") as coarse:
            elev = zoning.plan_elevation_grid(self.BOUNDARY, {})
        coarse.assert_not_called()
        self.assertTrue(elev["fine"])
        self.assertEqual((elev["source"], elev["resolution_m"]), ("City", 3.0))
        (bbox,), _kw = fg.call_args
        self.assertEqual(bbox, site_heights.bbox_round(self.BOUNDARY))

    def test_elsewhere_the_coarse_model_as_before(self):
        coarse_grid = grid(lambda e, n: 600.0, res=10.0, fine=False)
        with mock.patch.object(site_heights, "fine_grid",
                               return_value=(None, "coarse", None)), \
                mock.patch.object(zoning, "site_elevation_grid",
                                  return_value=coarse_grid) as coarse:
            elev = zoning.plan_elevation_grid(self.BOUNDARY, {})
        coarse.assert_called_once()
        self.assertIs(elev, coarse_grid)
        self.assertNotIn("fine", elev)

    def test_one_contour_level_is_level_ground(self):
        b = site_heights.bbox_round([pt(0, 0), pt(10, 10)])
        line = [{"elevation_m": 671.5,
                 "coords": [[b["south"], b["west"]],
                            [b["north"], b["east"]]]}]
        with mock.patch.object(terrain, "bbox_in_edmonton",
                               return_value=True), \
                mock.patch.object(terrain, "fetch_edmonton_contours",
                                  return_value=line):
            elev, source, res = site_heights.fine_grid(b)
        self.assertTrue(elev["flat"])
        self.assertEqual(source, site_heights.FLAT_SOURCE)
        self.assertEqual(res, terrain.CONTOUR_GRID_M)
        self.assertEqual({v for row in elev["grid"] for v in row}, {671.5})

    def test_no_line_at_all_is_not_called_level(self):
        """The box may be outside the City's survey."""
        b = site_heights.bbox_round([pt(0, 0), pt(10, 10)])
        with mock.patch.object(terrain, "bbox_in_edmonton",
                               return_value=True), \
                mock.patch.object(terrain, "fetch_edmonton_contours",
                                  return_value=[]), \
                mock.patch("src.hrdem.fetch_hrdem_grid", return_value=None):
            self.assertEqual(site_heights.fine_grid(b),
                             (None, "coarse", None))

    def test_the_downspouts_say_level_ground_is_too_flat(self):
        from src import runoff, runoff_words
        house = {"type": "Feature", "geometry": {
            "type": "Polygon", "coordinates": [[
                [pt(e, n)[1], pt(e, n)[0]] for e, n in
                ((20, 20), (28, 20), (28, 28), (20, 28), (20, 20))]]},
            "properties": {"element_type": "canopy_footprint",
                           "shape_type": "Building", "kind": "building"}}
        lat, lng = pt(28.35, 24)
        spout = {"type": "Feature",
                 "geometry": {"type": "Point", "coordinates": [lng, lat]},
                 "properties": {"element_type": "structure",
                                "struct_id": "downspout", "facing_deg": 90}}
        level = site_heights.level_grid(EVEN["bbox"], 670.0, 3.0)
        (r,) = runoff.follow([house, spout], None, level)
        self.assertEqual(r.ends, runoff.FLAT)
        self.assertIn("too flat", " ".join(runoff_words.words(r)))


class ThePlanReadsTheZones(unittest.TestCase):

    def test_scored_cells_read_moisture_from_the_zones(self):
        from src import llm_design as llm
        from src.placement_score import CellEnv
        zones = zoning.classify_zones(DIP)
        wet_rc = next(rc for rc, z in zones.items() if z == zoning.WET)
        dry_rc = (0, 0)
        cells = {zoning.cell_latlng(DIP, *rc): CellEnv(0.0, 0.3, 0.0, -1.0,
                                                      False)
                 for rc in (wet_rc, dry_rc)}
        zones[dry_rc] = zoning.DRY
        got = llm._moisture_from_zones(cells, DIP, zones)
        self.assertEqual(got[zoning.cell_latlng(DIP, *wet_rc)].elevation_pct,
                         0.0)
        self.assertEqual(got[zoning.cell_latlng(DIP, *dry_rc)].elevation_pct,
                         1.0)
        zones[dry_rc] = zoning.NEUTRAL
        got = llm._moisture_from_zones(cells, DIP, zones)
        self.assertEqual(got[zoning.cell_latlng(DIP, *dry_rc)].elevation_pct,
                         0.5)

    def test_the_design_notes_say_which_heights(self):
        from src import llm_design as llm
        from src.plan_notes import ADVANCED_ONLY

        class _P:
            def __init__(self):
                self.d = {"properties": {}}

            def as_dict(self):
                return self.d
        p = _P()
        boundary = [pt(5, 5), pt(55, 5), pt(55, 55), pt(5, 55)]
        llm._note_heights(p, DIP, zoning.classify_zones(DIP), boundary)
        (note,) = p.d["properties"]["generation_notes"]
        self.assertEqual(note["code"], "heights_fine")
        self.assertGreater(note["wet"], 0)
        self.assertIn("City of Edmonton",
                      p.d["properties"]["generation_warnings"][0])
        q = _P()
        level = dict(site_heights.level_grid(EVEN["bbox"], 670.0, 3.0),
                     fine=True)
        llm._note_heights(q, level, {}, boundary)
        self.assertEqual(q.d["properties"]["generation_notes"][0]["code"],
                         "heights_level")
        self.assertIn("heights_fine", ADVANCED_ONLY)
        self.assertIn("heights_level", ADVANCED_ONLY)
        r = _P()
        llm._note_heights(r, {k: v for k, v in DIP.items() if k != "fine"},
                          {}, boundary)
        self.assertNotIn("generation_notes", r.d["properties"])


class ThePlanEndToEnd(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from src.db.plants import init_db
        cls._saved = (_plants_mod._DATA_DIR, _plants_mod._DB_PATH,
                      _api._DB_READY)
        _plants_mod._DATA_DIR = _TMP_DIR
        _plants_mod._DB_PATH = os.path.join(_TMP_DIR, "fine.db")
        init_db()
        _api._DB_READY = True

    @classmethod
    def tearDownClass(cls):
        (_plants_mod._DATA_DIR, _plants_mod._DB_PATH,
         _api._DB_READY) = cls._saved

    def test_a_plan_on_the_fine_heights_says_so(self):
        from src import llm_design as llm
        boundary = [pt(5, 5), pt(55, 5), pt(55, 55), pt(5, 55)]
        with mock.patch.object(zoning, "plan_elevation_grid",
                               return_value=DIP):
            project = llm.generate_design_offline(
                site_config={"latitude": LAT0, "longitude": LNG0},
                boundary=boundary, goals=["pollinator"])
        codes = [n.get("code") for n in
                 project.as_dict()["properties"].get("generation_notes", [])]
        self.assertIn("heights_fine", codes)
        self.assertTrue(project.placed_plants)


if __name__ == "__main__":
    unittest.main()
