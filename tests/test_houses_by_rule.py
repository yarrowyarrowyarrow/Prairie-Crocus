"""
tests/test_houses_by_rule.py — your house dressed by rule, the neighbours
quieter, the roofs the City's LiDAR saw (V4.17, F331;
``docs/plans/V4.17-houses-by-rule.md``).

* ``lidar_features.roof_shape`` reads a roof's form off the survey: flat, a
  gable with its ridge's bearing, a hip whose ridge stops short.
* A scan keeps that on the building, and ``scene_site.roof_for`` honours it.
* ``scene_house.dress``: whose each building is (by the outline; nobody's
  without one) and your house's paint, a stable rule of its shape.
* The viewer draws the three looks with nothing to choose, and the flyer
  keeps off a hip roof's ends.
"""

import math
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None

from src import scene_house as H  # noqa: E402
from src import scene_site as S  # noqa: E402
from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL = 0.4


def _read(rel):
    with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
        return f.read()


def _function(src, name):
    """One top-level JS function's text, to its closing brace at column 0."""
    start = src.index("function " + name + "(")
    return src[start:src.index("\n}\n", start) + 3]


# ── the survey's roofs ──────────────────────────────────────────────────────

def _roof(kind, rows=24, cols=34, rise=2.4, turn=False):
    """A roof's mean surface over a grid a little larger than it, with every
    cell planar: ``kind`` "flat", "gable" or "hip". Rows run north to south,
    so the ridge of an unturned gable runs east-west (bearing 90)."""
    n_r, n_c = (cols, rows) if turn else (rows, cols)
    z = np.zeros((n_r + 6, n_c + 6))
    inside = np.zeros_like(z, bool)
    inside[3:3 + n_r, 3:3 + n_c] = True
    r, c = np.mgrid[0:z.shape[0], 0:z.shape[1]].astype(float)
    mr, mc = 3 + (n_r - 1) / 2, 3 + (n_c - 1) / 2
    across = np.abs((c - mc) if turn else (r - mr)) * CELL
    along = np.abs((r - mr) if turn else (c - mc)) * CELL
    half = (min(n_r, n_c) / 2) * CELL
    run = (max(n_r, n_c) / 2) * CELL
    fall = across / half
    if kind == "hip":
        fall = np.maximum(fall, (along - (run - half)) / half)
    height = 3.0 if kind == "flat" else 3.0 + rise * (1 - np.clip(fall, 0, 1))
    z[inside] = height[inside] if kind != "flat" else 3.0
    return z, inside, inside.copy()


@unittest.skipIf(np is None, "numpy is missing")
class TheSurveysRoofs(unittest.TestCase):

    def setUp(self):
        from src import lidar_features
        self.lf = lidar_features

    def test_a_flat_roof_is_flat(self):
        got = self.lf.roof_shape(*_roof("flat"), CELL)
        self.assertEqual(got["roof_form"], "flat")
        self.assertNotIn("roof_ridge_deg", got)

    def test_a_low_garage_is_no_flat_roof(self):
        """A roof is flat by how it slopes, and not by how high it comes: over
        six metres of garage the City's low hips rise half a metre, and were
        all flat (V5.13). One that falls 5 cm in a metre, for the rain, is."""
        low = self.lf.roof_shape(*_roof("hip", rows=12, cols=12, rise=0.55),
                                 CELL)
        self.assertEqual(low["roof_form"], "hip")
        rain = self.lf.roof_shape(*_roof("gable", rows=24, cols=34, rise=0.3),
                                  CELL)
        self.assertEqual(rain["roof_form"], "flat")

    def test_a_gable_and_which_way_its_ridge_runs(self):
        got = self.lf.roof_shape(*_roof("gable"), CELL)
        self.assertEqual(got["roof_form"], "gable")
        self.assertEqual(got["roof_ridge_deg"], 90.0, "east-west")
        self.assertGreater(got["roof_rise_m"], 1.5)
        turned = self.lf.roof_shape(*_roof("gable", turn=True), CELL)
        self.assertIn(turned["roof_ridge_deg"], (0.0, 180.0), "north-south")

    def test_a_hips_ridge_stops_short(self):
        got = self.lf.roof_shape(*_roof("hip"), CELL)
        self.assertEqual(got["roof_form"], "hip")
        self.assertEqual(got["roof_ridge_deg"], 90.0)

    def test_too_little_seen_is_no_answer(self):
        z, inside, planar = _roof("gable")
        planar[:] = False
        self.assertIsNone(self.lf.roof_shape(z, inside, planar, CELL))

    def test_a_scan_measures_the_roof_with_the_height(self):
        """The suite's surveyed block (tests/test_lidar_features): its gabled
        house's ridge runs east-west, its garage is flat."""
        from tests import test_lidar_features as T
        h = T.block()
        got = self.lf.measure(h, [T.outline(h, T.HOUSE, east_m=2.0)])
        house, garage = got["buildings"]
        self.assertEqual((house["roof_form"], house["roof_ridge_deg"]),
                         ("gable", 90.0))
        self.assertEqual(garage["roof_form"], "flat")


class TheRoofsKept(unittest.TestCase):

    def test_a_scanned_building_keeps_its_roof(self):
        from src import osm_features
        feat = osm_features._osm_building_feature({
            "kind": "building", "lat": 53.5, "lng": -113.5, "height_m": 6.0,
            "footprint": [[-113.5, 53.5], [-113.4999, 53.5],
                          [-113.4999, 53.5001], [-113.5, 53.5]],
            "height_measured": True, "roof_form": "hip",
            "roof_ridge_deg": 0.0, "roof_rise_m": 2.0, "source": "osm"})
        props = feat["properties"]
        self.assertEqual((props["roof_form"], props["roof_ridge_deg"],
                          props["roof_rise_m"]), ("hip", 0.0, 2.0))

    def test_a_rescan_writes_the_roof_onto_the_outline_already_there(self):
        from src import scan_sources as ss
        feat = {"type": "Feature", "geometry": {"type": "Polygon",
                "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 0]]]},
                "properties": {"element_type": "canopy_footprint",
                               "height_m": 5.0}}
        gathered = {"map": {"buildings": [], "roads": [], "from": "tiles"},
                    "buildings": [], "trees": [], "measured": False,
                    "updates": [(0, 7.5, None, {"roof_form": "gable",
                                                "roof_ridge_deg": 45.0})]}
        box = {"south": -1, "north": 2, "west": -1, "east": 2}
        ss.apply_to_project({"features": [feat]}, gathered, bbox=box,
                            outline_feats=[feat])
        props = feat["properties"]
        self.assertEqual((props["height_m"], props["roof_form"],
                          props["roof_ridge_deg"]), (7.5, "gable", 45.0))

    def test_the_scene_carries_it_to_the_roof_and_no_further(self):
        bld = {"ring": [[0, 0], [12, 0], [12, 8], [0, 8]], "height_m": 6.0,
               "kind": "building", "roof_form": "flat", "roof_rise_m": 0.1}
        S.add_roofs([bld])
        self.assertEqual(bld["roof"], {"form": "flat"})
        self.assertNotIn("roof_form", bld)


class TheRoofDrawn(unittest.TestCase):

    HOUSE = [[0, 0], [12, 0], [12, 8], [0, 8]]           # long side east-west

    def test_nothing_measured_is_the_old_rule(self):
        roof = S.roof_for(self.HOUSE, 6.0)
        self.assertEqual(roof["form"], "gable")
        self.assertEqual(sorted(roof["ridge"]), [[0.0, 4.0], [12.0, 4.0]])

    def test_measured_flat_is_flat_on_a_house_shape(self):
        self.assertEqual(S.roof_for(self.HOUSE, 6.0, {"roof_form": "flat"}),
                         {"form": "flat"})

    def test_a_measured_ridge_picks_its_sides(self):
        roof = S.roof_for(self.HOUSE, 6.0, {"roof_form": "gable",
                                            "roof_ridge_deg": 0.0,
                                            "roof_rise_m": 1.8})
        (x0, y0), (x1, y1) = roof["ridge"]
        self.assertEqual((x0, x1), (6.0, 6.0), "north-south, as measured")
        self.assertEqual(roof["rise_m"], 1.8, "the rise the survey saw")

    def test_a_measured_rise_is_held_to_the_limits(self):
        roof = S.roof_for(self.HOUSE, 4.0, {"roof_form": "gable",
                                            "roof_ridge_deg": 90.0,
                                            "roof_rise_m": 5.0})
        self.assertLessEqual(roof["rise_m"], 4.0 - S.GABLE_MIN_WALL_M + 1e-6)

    def test_a_hip(self):
        roof = S.roof_for(self.HOUSE, 6.0, {"roof_form": "hip",
                                            "roof_ridge_deg": 90.0,
                                            "roof_rise_m": 2.0})
        self.assertEqual(roof["form"], "hip")
        self.assertEqual(sorted(roof["ridge"]), [[0.0, 4.0], [12.0, 4.0]])
        self.assertEqual(roof["hip_m"], 4.0, "half the end's width")
        square = S.roof_for([[0, 0], [8, 0], [8, 8], [0, 8]], 6.0,
                            {"roof_form": "hip", "roof_ridge_deg": 90.0})
        self.assertEqual(square["hip_m"], 4.0, "comes to a point")

    def test_a_hips_ridge_runs_the_long_way_whatever_was_read(self):
        """A house of 8.2 m by 15 in a real street was flat: its ridge was read
        at 128 degrees, which made it 15 m across (V5.13)."""
        for deg in (0.0, 90.0, 128.0):
            roof = S.roof_for([[0, 0], [8.2, 0], [8.2, 15], [0, 15]], 8.7,
                              {"roof_form": "hip", "roof_ridge_deg": deg,
                               "roof_rise_m": 1.6})
            self.assertEqual((roof["form"], roof["hip_m"]), ("hip", 4.1), deg)
            self.assertEqual(sorted(roof["ridge"]), [[4.1, 0.0], [4.1, 15.0]])

    def test_a_wide_house_the_survey_saw_pitched_is_pitched(self):
        ring = [[0, 0], [17, 0], [17, 16], [0, 16]]
        self.assertEqual(S.roof_for(ring, 7.0)["form"], "flat")
        self.assertEqual(S.roof_for(ring, 7.0, {
            "roof_form": "hip", "roof_ridge_deg": 0.0,
            "roof_rise_m": 2.4})["form"], "hip")

    def test_walls_stop_under_a_hip_as_under_a_gable(self):
        bld = {"height_m": 6.0, "roof": {"form": "hip", "rise_m": 2.0}}
        self.assertEqual(H.wall_top(bld), 4.0)


# ── whose house, and its paint ──────────────────────────────────────────────

class _Flat:
    def to_xy(self, lat, lng):
        return lng, lat


OUTLINE = [[-10, -10], [20, -10], [20, 30], [-10, 30]]


def _bld(x, y, w=10, d=8, h=5.5):
    return {"ring": [[x, y], [x + w, y], [x + w, y + d], [x, y + d]],
            "height_m": h, "kind": "building", "roof": {"form": "flat"}}


class WhoseHouse(unittest.TestCase):

    def test_inside_the_outline_is_yours_outside_is_a_neighbours(self):
        house, garage, next_door = _bld(0, 0), _bld(0, 15, 6, 6, 3.5), \
            _bld(30, 0)
        H.dress([house, garage, next_door], {"features": []}, _Flat(),
                OUTLINE)
        self.assertEqual([house["own"], garage["own"], next_door["own"]],
                         [True, True, False])
        self.assertNotIn("paint", next_door)
        self.assertEqual(house["paint"], garage["paint"],
                         "one household, one paint")

    def test_with_no_outline_nobody_is_known(self):
        house = _bld(0, 0)
        H.dress([house], {"features": []}, _Flat(), None)
        self.assertNotIn("own", house)
        self.assertNotIn("paint", house)

    def test_the_paint_is_a_stable_rule_of_the_shape(self):
        a, b = _bld(0, 0), _bld(0, 0)
        self.assertEqual(H.palette_for(a), H.palette_for(b))
        moved = _bld(3, 4)
        self.assertEqual(H.palette_for(a), H.palette_for(moved),
                         "where the house is does not change it")
        names = {H.palette_for(_bld(0, 0, w, 8))["name"]
                 for w in range(8, 20)}
        self.assertGreater(len(names), 2, "houses are not all one colour")

    def test_the_palettes_are_quiet(self):
        """Mid-tones: no white siding, nothing saturated (P13); a roof
        clearly darker than the walls as seen (the lap texture's ~0.9), as
        tests/test_yard_render holds of any house."""
        rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]  # noqa: E731
        for p in H.PALETTES:
            wall, roof = rgb(p["siding"]), rgb(p["roof"])
            self.assertLess(max(wall), 215, p["name"])
            self.assertLess((max(wall) - min(wall)) * 0.9, 30, p["name"])
            self.assertGreater(sum(wall) * 0.85, sum(roof) + 150, p["name"])

    def test_the_example_house_and_garage_are_yours(self):
        from tests.test_yard_overview import _db
        _db()
        from src import onboarding, scene_contract
        project = onboarding.build_example_project()[0]
        got = scene_contract.build_scene(project)["buildings"]
        own = [b.get("own") for b in got]
        self.assertEqual(own, [True, True, False, False, False, False,
                               False])
        self.assertEqual({b["paint"]["name"] for b in got if b["own"]},
                         {"slate"})


# ── the viewer ──────────────────────────────────────────────────────────────

class TheViewer(unittest.TestCase):

    def setUp(self):
        self.js = _read("html/scene3d/02c-site.js")

    def test_three_looks_and_nothing_to_choose(self):
        look = _function(self.js, "_lookOf")
        self.assertIn("bld.own && bld.paint", look)
        self.assertIn("bld.own === false", look)
        self.assertIn("'plain'", look)
        # No control is added: the window's Look door is untouched.
        win = _read("src/scene3d_doors_flow.py")
        self.assertNotRegex(win, r"(?i)siding|paint|palette")

    def test_siding_is_painted_in_code(self):
        self.assertIn("document.createElement('canvas')",
                      _function(self.js, "_siding"))
        self.assertFalse(re.search(r"\.(png|jpe?g|webp)'", self.js),
                         "no image file")

    def test_a_hip_is_drawn_and_its_eaves_reach_the_downspouts(self):
        hip = _function(self.js, "_hip")
        self.assertIn("_EAVES.push", hip)
        self.assertIn("roof.form === 'hip'",
                      _function(self.js, "buildBuildings"))

    @skip_without_node
    def test_no_sun_comes_between_a_roof_and_its_trough(self):
        """The eavestrough hung beside and just under the roof's edge, and the
        slit between them, a centimetre wide, let the sun through: a row of pale
        teeth in the shadow under the eaves (V4.15 to V4.81). The roof runs over
        the trough, and the trough's rim is as high as the roof's edge."""
        sizes = "".join(re.search(r"const %s = [^;]+;" % name, self.js).group(0)
                        for name in ("_ROOF_OVERHANG_M", "_TROUGH"))
        got = run_node(sizes + _function(self.js, "_gable")
                       + _function(self.js, "_hip") + """
let _EAVES = [];
const _faces = (tris) => tris, _trough = (ax, ay, bx, by, h) => ({ ax, ay, bx, by, h });
const ring = [[0, 0], [12, 0], [12, 8], [0, 8]], out = [];
for (const form of ['gable', 'hip']) {
  const roofs = [], troughs = [], roof = { ridge: [[0, 4], [12, 4]], hip_m: 4 };
  if (form === 'gable') _gable(ring, roof, 4, 6, [], roofs, troughs);
  else _hip(ring, roof, 4, 6, roofs, troughs);
  const at = roofs.flat(2), eave = Math.min(...at.map((p) => p[1]));
  for (const t of troughs) {
    const mx = (t.ax + t.bx) / 2 - 6, my = (t.ay + t.by) / 2 - 4, l = Math.hypot(mx, my);
    const edge = Math.max(...at.map((p) => ((p[0] - 6) * mx + (-p[2] - 4) * my) / l));
    out.push([form, edge - (l - _TROUGH / 2), t.h + _TROUGH / 2 - eave]);
  }
}
console.log(JSON.stringify(out));
""")
        self.assertEqual([row[0] for row in got], ["gable"] * 2 + ["hip"] * 4)
        for form, over, rim in got:
            self.assertGreater(over, 0.02, f"a {form} roof stops short of its trough")
            self.assertGreaterEqual(rim, -1e-9, f"a {form} roof's trough hangs below its edge")

    @skip_without_node
    def test_the_flyer_keeps_off_a_hips_end(self):
        modes = _read("html/scene3d/08-modes.js")
        got = run_node(_function(modes, "roofAt") + """
const s = { top: 6, wall: 4, ridge: [0, 4, 0, 1], half: 4,
            hip: [6, 4, 1, 0, 6, 4] };
console.log(JSON.stringify([roofAt(s, 6, 4), roofAt(s, 6, 0),
                            roofAt(s, 12, 4), roofAt(s, 10, 4)]));
""")
        mid, eave, end, part = got
        self.assertAlmostEqual(mid, 6.0)
        self.assertAlmostEqual(eave, 4.0)
        self.assertAlmostEqual(end, 4.0, msg="a hip falls to its end")
        self.assertAlmostEqual(part, 5.0)


if __name__ == "__main__":
    unittest.main()
