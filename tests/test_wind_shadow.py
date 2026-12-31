"""
tests/test_wind_shadow.py — porosity-aware wind-shadow geometry (V1.68).

Headless: pure geometry + shapely. Skips the shapely-dependent cases when
shapely is absent (it's an optional dep, like the footprint/shadow tests), and
the map's own copy of the geometry when Node is.
"""

import json
import math
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import wind_shadow as ws
from src.shadow_geometry import _HAVE_SHAPELY
from tests._support import run_node, skip_without_node

LAT, LNG = 53.5, -113.5
_KX = 111320.0 * math.cos(math.radians(LAT))


def ll(x, y):
    """``[lat, lng]`` of a place so many metres east and north of the yard's."""
    return [LAT + y / 111320.0, LNG + x / _KX]


def crown(x=0.0, y=0.0, h=2.0, hw=1.0, por=0.5):
    lat, lng = ll(x, y)
    return {"id": 1, "lat": lat, "lng": lng, "height_m": h,
            "half_width_m": hw, "porosity": por}


def house(x=0.0, y=0.0, ew=8.0, ns=16.0, h=6.0):
    lat, lng = ll(x, y)
    return {"id": None, "lat": lat, "lng": lng, "height_m": h,
            "half_width_m": max(ew, ns) / 2.0, "porosity": 0.0,
            "building": True,
            "ring": [ll(x + a * ew / 2, y + b * ns / 2)
                     for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]}


class TestReachAndPorosity(unittest.TestCase):
    def test_reach_peaks_at_half_porosity(self):
        peak = ws.reach_h_factor(0.5)
        self.assertGreater(peak, ws.reach_h_factor(0.0))   # solid shelters less
        self.assertGreater(peak, ws.reach_h_factor(1.0))   # open shelters less
        self.assertAlmostEqual(ws.reach_h_factor(0.0), ws.reach_h_factor(1.0))

    def test_porosity_trait_overrides_default(self):
        self.assertAlmostEqual(ws.porosity_for({"wind_porosity": 0.4}), 0.4)

    def test_conifer_denser_than_deciduous(self):
        self.assertLess(ws.porosity_for({"plant_type": "tree", "evergreen": 1}),
                        ws.porosity_for({"plant_type": "tree"}))
        self.assertEqual(ws.porosity_for({"plant_type": "shrub"}), 0.5)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TestMergedShelter(unittest.TestCase):

    def _caster(self, lat=53.5, lng=-113.5, h=6.0, hw=1.5, por=0.5):
        return {"lat": lat, "lng": lng, "height_m": h,
                "half_width_m": hw, "porosity": por}

    def test_projects_downwind(self):
        # Wind from the north (0°) → shelter extends SOUTH (lat decreases).
        out = ws.merged_shelter([self._caster()], wind_from_deg=0.0)
        self.assertTrue(out["bands"])
        ring = out["bands"][-1]["rings"][0][0]      # strong band, 1st poly, exterior
        clat = sum(p[0] for p in ring) / len(ring)
        self.assertLess(clat, 53.5)                 # centroid south of the plant

        # Wind from the south (180°) → shelter extends NORTH.
        north = ws.merged_shelter([self._caster()], wind_from_deg=180.0)
        nring = north["bands"][-1]["rings"][0][0]
        self.assertGreater(sum(p[0] for p in nring) / len(nring), 53.5)

    def test_overlapping_casters_merge(self):
        a = self._caster(lat=53.50000, lng=-113.50000)
        b = self._caster(lat=53.50001, lng=-113.50001)   # ~1 m away → overlap
        out = ws.merged_shelter([a, b], wind_from_deg=270.0)
        strong = [bd for bd in out["bands"] if bd["strength"] == "strong"][0]
        self.assertEqual(len(strong["rings"]), 1)        # merged into one

    def test_distant_casters_stay_separate(self):
        a = self._caster(lat=53.50, lng=-113.50)
        b = self._caster(lat=53.50, lng=-113.49)         # ~700 m away
        out = ws.merged_shelter([a, b], wind_from_deg=270.0)
        strong = [bd for bd in out["bands"] if bd["strength"] == "strong"][0]
        self.assertEqual(len(strong["rings"]), 2)        # two distinct footprints

    def test_bands_ordered_weak_first(self):
        out = ws.merged_shelter([self._caster()], wind_from_deg=0.0)
        strengths = [b["strength"] for b in out["bands"]]
        self.assertEqual(strengths, ["weak", "moderate", "strong"])

    def test_empty_casters(self):
        self.assertEqual(ws.merged_shelter([], 0.0)["bands"], [])


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TestHowFarAThingShelters(unittest.TestCase):
    """V5.13 (F438). The reach was a shelterbelt's for everything: 60 m behind
    one saskatoon, 48 m behind a bungalow. The wind comes in round the ends."""

    def _reach(self, casters, wind, i=0):
        return ws.reach_of(casters[i], ws.belts(casters, wind)[i])

    def test_one_shrub_shelters_its_own_feet_and_ten_in_a_row_a_bed(self):
        one = [crown()]
        self.assertAlmostEqual(self._reach(one, 270), 3.0, places=2)
        row = [crown(y=2.4 * i) for i in range(10)]          # north to south
        self.assertGreater(self._reach(row, 270), 25.0)      # the wind across
        for i in range(10):
            self.assertAlmostEqual(self._reach(row, 0, i), 3.0, places=1)

    def test_a_gap_ends_the_row(self):
        row = [crown(y=2.4 * i) for i in range(4)] \
            + [crown(y=2.4 * i + 12.0) for i in range(4)]
        belts = ws.belts(row, 270)
        self.assertTrue(all(b[1] - b[0] < 9.5 for b in belts), belts)

    def test_what_stands_far_downwind_is_not_beside_it(self):
        """Two sides of a yard are not one belt, though across the wind they
        nearly touch."""
        two = [crown(0, 0), crown(30, 2.2)]
        for lo, hi in ws.belts(two, 270):
            self.assertAlmostEqual(hi - lo, 2.0, places=1)

    def test_a_house_shelters_by_the_side_it_turns_to_the_wind(self):
        home = [house()]                                     # 16 m north to south
        self.assertAlmostEqual(self._reach(home, 270), 24.0, places=1)
        self.assertAlmostEqual(self._reach(home, 0), 12.0, places=1)
        # The calmest band is about the length of a building's wake (Wilson
        # 1979), which is worked out in quite another way.
        wake = 6.0 ** 0.67 * 16.0 ** 0.33
        self.assertAlmostEqual(0.4 * self._reach(home, 270), wake, delta=2.0)

    def test_the_lee_starts_at_its_wall_and_lies_over_no_house(self):
        from shapely.geometry import Point, Polygon
        out = ws.merged_shelter([house(), house(x=14.0)], 270)
        strong = [b for b in out["bands"] if b["strength"] == "strong"][0]
        polys = [Polygon(r[0], r[1:]) for r in strong["rings"]]

        def calm(x, y):
            return any(p.contains(Point(ll(x, y))) for p in polys)
        self.assertTrue(calm(5.0, 0.0))                      # behind the first
        self.assertFalse(calm(0.0, 0.0))                     # in it
        self.assertFalse(calm(14.0, 0.0))                    # in the neighbour's
        self.assertFalse(calm(-5.0, 0.0))                    # in the wind

    def test_a_slanting_fence_shelters_no_ground_on_its_windy_side(self):
        """The first draft squeezed the fence itself, not what lies behind it,
        and drew spikes a metre and more into the wind."""
        from shapely.geometry import Polygon
        fence = {"lat": LAT, "lng": LNG, "height_m": 1.8, "half_width_m": 15.0,
                 "porosity": 0.0, "ring": [ll(-15, -0.1), ll(15, -0.1),
                                           ll(15, 0.1), ll(-15, 0.1)]}
        for wind in (292.5, 315, 20, 68):                # from the north, all
            out = ws.merged_shelter([fence], wind)
            polys = [Polygon(r[0], r[1:]) for b in out["bands"]
                     for r in b["rings"]]
            self.assertTrue(polys)
            top = max(p.bounds[2] for p in polys)        # north: lat is x here
            self.assertLess((top - LAT) * 111320.0, 0.2, wind)

    def test_each_place_is_in_one_band(self):
        """The calmest anything makes it: two tones over each other were a
        fourth that the legend does not have."""
        from shapely.geometry import Polygon
        yard = [house(), house(x=16.0, y=6.0)] + [crown(x=8.0, y=2.1 * i)
                                                  for i in range(6)]
        out = ws.merged_shelter(yard, 280)
        shapes = [[Polygon(r[0], r[1:]) for r in b["rings"]]
                  for b in out["bands"]]
        self.assertEqual(len(shapes), 3)
        for i, ones in enumerate(shapes):
            for others in shapes[i + 1:]:
                over = sum(p.intersection(q).area for p in ones for q in others)
                self.assertLess(over * 111320.0 * _KX, 0.05)

    def test_a_tree_is_not_out_of_the_wind_behind_itself(self):
        """The 3D asks the band under each plant how much it sways."""
        from shapely.geometry import Point, Polygon
        out = ws.merged_shelter([crown(h=8.0, hw=3.0), crown(x=5.0)], 270)
        polys = [Polygon(r[0], r[1:]) for b in out["bands"] for r in b["rings"]]
        self.assertFalse(any(p.contains(Point(ll(0, 0))) for p in polys))
        self.assertTrue(any(p.contains(Point(ll(5, 0))) for p in polys))


@skip_without_node
@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TestTheMapsOwnCopy(unittest.TestCase):
    """While the dial is turned the map draws ``_windWedges``: the same
    polygons, or the shelter jumps as the dial is let go."""

    def _js(self, casters, wind):
        text = (Path(__file__).resolve().parent.parent / "html" / "map"
                / "06-overlays.js").read_text(encoding="utf-8")
        a = text.index("    var _windCasters = [];")
        b = text.index("    function _drawWindGhost()")
        return run_node(text[a:b] + f"""
            _windAngle = {wind};
            var casters = {json.dumps(casters)};
            var belts = _windBelts(casters);
            console.log(JSON.stringify({{ belts: belts,
              wedges: casters.map(function (c, i) {{ return _windWedges(c, belts[i]); }}) }}));
        """)

    def test_it_draws_what_python_does(self):
        from shapely.geometry import Polygon
        yard = [house(), house(x=-3.0, y=14.0, ew=6.0, ns=6.0, h=3.5),
                crown(x=9.0, y=-6.0, h=16.0, hw=3.5, por=0.3)] \
            + [crown(x=14.0 + i * 0.4, y=2.1 * i, h=2.0 + i * 0.2)
               for i in range(7)]
        for wind in (0, 45, 200, 292.5):
            got = self._js(yard, wind)
            belts = ws.belts(yard, wind)
            for c, mine, theirs, wedges in zip(yard, belts, got["belts"],
                                               got["wedges"]):
                self.assertAlmostEqual(mine[0], theirs[0], places=3)
                self.assertAlmostEqual(mine[1], theirs[1], places=3)
                bands = ws.bands_of(c, wind, mine)
                self.assertEqual([s for s, _p in bands],
                                 [w["strength"] for w in wedges])
                for (_s, poly), w in zip(bands, wedges):
                    k = 111320.0 * math.cos(math.radians(c["lat"]))
                    js = Polygon([((p[1] - c["lng"]) * k,
                                   (p[0] - c["lat"]) * 111320.0)
                                  for p in w["poly"]]).buffer(0)
                    self.assertLess(js.symmetric_difference(poly).area,
                                    0.01 * poly.area + 0.01)


class TestCastersFromProject(unittest.TestCase):
    def test_only_trees_and_shrubs_with_height(self):
        project = {"type": "FeatureCollection", "properties": {}, "features": [
            {"type": "Feature",
             "geometry": {"type": "Point", "coordinates": [-113.5, 53.5]},
             "properties": {"element_type": "plant", "plant_id": 1}},
            {"type": "Feature",
             "geometry": {"type": "Point", "coordinates": [-113.5, 53.501]},
             "properties": {"element_type": "plant", "plant_id": 2}},
        ]}
        db = {1: {"plant_type": "tree", "mature_height_meters": 8.0,
                  "mature_canopy_m": 6.0},
              2: {"plant_type": "herb", "mature_height_meters": 0.4}}
        casters = ws.casters_from_project(project, year=0,
                                          get_plant=lambda pid: db.get(pid))
        self.assertEqual(len(casters), 1)               # herb excluded
        self.assertEqual(casters[0]["id"], 1)
        self.assertGreater(casters[0]["height_m"], 1.0)
        self.assertGreater(casters[0]["half_width_m"], 0.3)

    def _yard(self, *features):
        project = {"type": "FeatureCollection", "properties": {},
                   "features": list(features)}
        return ws.casters_from_project(project, get_plant=lambda _i: None)

    @staticmethod
    def _shape(props, pts, kind="Polygon"):
        ring = [[p[1], p[0]] for p in pts]
        return {"type": "Feature", "properties": props,
                "geometry": {"type": kind, "coordinates":
                             [ring + ring[:1]] if kind == "Polygon" else ring}}

    def test_the_house_and_the_board_fence_keep_the_wind_off(self):
        """V5.13 (F438): only the design's own trees and shrubs did, on a city
        lot where the house does most of it."""
        corners = [ll(-4, -8), ll(4, -8), ll(4, 8), ll(-4, 8)]
        got = self._yard(self._shape(
            {"element_type": "canopy_footprint", "caster_kind": "building",
             "height_m": 6.0}, corners))
        self.assertEqual(len(got), 1)
        self.assertTrue(got[0]["building"])
        self.assertEqual(got[0]["porosity"], ws.SOLID)
        self.assertAlmostEqual(got[0]["half_width_m"], 8.0, delta=0.1)
        line = [ll(-7, 12), ll(7, 12)]
        for kind, stands in (("board", 1), ("chain_link", 0), ("rail", 0)):
            got = self._yard(self._shape(
                {"element_type": "hedgerow", "style": "fence",
                 "fence_kind": kind}, line, "LineString"))
            self.assertEqual(len(got), stands, kind)
            if got:
                self.assertNotIn("building", got[0])     # its lee is drawn to it

    def test_a_tree_already_there_does_and_a_rain_barrel_does_not(self):
        point = {"type": "Point", "coordinates": [LNG, LAT]}
        spruce = {"type": "Feature", "geometry": point, "properties": {
            "element_type": "existing_tree", "height_m": 16.0,
            "canopy_radius_m": 3.5, "tree_foliage": "evergreen"}}
        got = self._yard(spruce)
        self.assertEqual([c["porosity"] for c in got], [ws.NEEDLED])
        from src import scene_structures
        from src.db.structures import get_all_structures
        barrel = next(s for s in get_all_structures() if s["id"] == "rain_barrel")
        thing = {"type": "Feature", "geometry": point, "properties": {
            "element_type": "structure", "struct_def": barrel}}
        self.assertGreaterEqual(scene_structures.drawn_height(
            thing["properties"]), ws.FROM_M, "a barrel is tall enough")
        self.assertEqual(self._yard(thing), [], "and too narrow")

    def test_a_planted_spruce_is_an_evergreen_by_the_catalogues_word(self):
        self.assertEqual(ws.porosity_for(
            {"plant_type": "tree", "deciduous_evergreen": "Evergreen"}),
            ws.NEEDLED)


if __name__ == "__main__":
    unittest.main()
