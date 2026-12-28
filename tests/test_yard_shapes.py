"""
tests/test_yard_shapes.py — the shape of what is drawn in a yard (F431, F432,
V5.12; src/scene_kinds.py; docs/plans/V5.12-the-yards-things-made-real.md).

A pond somebody clicks in eight points was drawn with eight straight sides, a
rain garden was a dark patch on a level lawn, and a rock garden lost every rock
it had when it was planted. What is held here is what would undo that and fail
nothing else, and the two things the change may not do: **move a corner that
somebody built or that lies against something**, and **touch the drawing**, from
which every sum in the app is made. Pure: no Qt, no database, no browser.
"""

import copy
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import scene_kinds as K                              # noqa: E402
from src import scene_site as S                               # noqa: E402
from src.geometry import in_ring, signed_area                 # noqa: E402
from tests.test_scene_site import (                           # noqa: E402
    _building, _line, _ll, _outline, _project, _scene,
)


def _clicked(points, kind="bed", **props):
    """An area drawn corner by corner on Placement › Yard, in metres."""
    ring = [_ll(x, y) for x, y in points]
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring + ring[:1]]},
            "properties": {"element_type": "custom_shape", "kind": kind,
                           "fill_color": "#4caf50", "shape_id": "a", **props}}


def _oval(x, y, wide, deep, n=8, turn=0.2):
    return [(x + wide / 2 * math.cos(2 * math.pi * i / n + turn),
             y + deep / 2 * math.sin(2 * math.pi * i / n + turn))
            for i in range(n)]


def _turns(ring):
    """How far each corner turns, in degrees."""
    out = []
    for i, (x, y) in enumerate(ring):
        (px, py), (qx, qy) = ring[i - 1], ring[(i + 1) % len(ring)]
        ax, ay, bx, by = x - px, y - py, qx - x, qy - y
        out.append(abs(math.degrees(math.atan2(ax * by - ay * bx,
                                               ax * bx + ay * by))))
    return out


def _row(scene, kind, n=0):
    return [s for s in scene["surfaces"]
            if s["kind"] == kind and not s.get("base")][n]


class AnOutlineIsACurve(unittest.TestCase):
    """``soft``: through the points, where nobody built a corner."""

    def test_eight_clicks_are_a_round_pond(self):
        drawn = _oval(0, 0, 4, 3)
        ring = K.soft(drawn)
        self.assertGreater(max(_turns(drawn)), 40)
        self.assertLess(max(_turns(ring)), 17)
        # Inside what was drawn, and hardly less of it.
        self.assertTrue(all(in_ring(x * 0.999, y * 0.999, drawn)
                            for x, y in ring))
        self.assertGreater(abs(signed_area(ring)),
                           0.94 * abs(signed_area(drawn)))

    def test_what_is_square_was_meant(self):
        for ring in ([(0, 0), (6, 0), (6, 2.4), (0, 2.4)],
                     [(0, 0), (6, 0), (6, 2), (2, 2), (2, 5), (0, 5)]):
            self.assertEqual([tuple(p) for p in K.soft(ring)], ring)

    def test_a_round_one_with_a_square_corner_by_chance_is_round(self):
        """Between two short sides of an outline clicked by hand: kept, a rock
        garden had two sharp points."""
        ring = [(-2.2, 0.1), (-1.6, -0.9), (-0.4, -1.4), (1.0, -1.3), (1.9, -0.7),
                (1.9, 0.3), (1.2, 1.2), (0.0, 1.4), (-1.4, 1.2)]
        self.assertTrue(any(78 <= t <= 102 for t in _turns(
            [(-1, 0), (0, 0), (0, 1), (-1, 1)])))
        self.assertLess(max(_turns(K.soft(ring))), 20)

    def test_the_ends_of_a_line_stay(self):
        line = [(0, 0), (3, 0), (5, 2), (5, 6)]
        got = K.soft(line, False)
        self.assertEqual((tuple(got[0]), tuple(got[-1])), (line[0], line[-1]))
        self.assertGreater(len(got), len(line))

    def test_a_corner_that_lies_against_something_stays(self):
        pond = _oval(0, 0, 4, 3)
        alone = K.soft(pond, True, K.against([]))
        self.assertGreater(len(alone), 3 * len(pond))
        beside = K.soft(pond, True, K.against([([(2.05, -4), (2.05, 4)], 0.0)]))
        kept = [p for p in pond if any(math.hypot(p[0] - x, p[1] - y) < 1e-6
                                       for x, y in beside)]
        self.assertTrue(kept)
        self.assertTrue(all(x > 1.2 for x, _y in kept), kept)


class InTheScene(unittest.TestCase):

    def test_soil_and_water_are_curves_and_what_is_built_is_not(self):
        points = _oval(0, 0, 4, 3)
        for kind in ("bed", "pond", "rain_garden", "rock_garden", "mulch"):
            ring = _scene(_project(_outline(), _clicked(points, kind)))["surfaces"][1]["ring"]
            self.assertGreater(len(ring), 20, kind)
        for kind, props in (("patio", {}), ("deck", {}), ("bed", {"raised_cm": 45})):
            ring = _scene(_project(_outline(), _clicked(points, kind, **props)))["surfaces"][1]["ring"]
            self.assertEqual(len(ring), 8, (kind, props))

    def test_two_beds_side_by_side_go_on_meeting(self):
        """Rounded, the park's beds were notched with lawn where they meet
        (F403's seams, V4.94)."""
        left = [(-4, 0), (-2, -1.5), (0, -1.2), (0, 1.8), (-2, 2.2)]
        right = [(0, -1.2), (2, -1.6), (4, 0.2), (2, 2.4), (0, 1.8)]
        scene = _scene(_project(_outline(), _clicked(left), _clicked(right, shape_id="b")))
        for n in (0, 1):
            ring = _row(scene, "bed", n)["ring"]
            for x, y in ((0, -1.2), (0, 1.8)):
                self.assertLess(min(math.hypot(x - a, y - b) for a, b in ring),
                                0.02, (n, x, y))
            self.assertGreater(len(ring), 8, "its other corners are free")

    def test_a_bed_against_a_house_or_a_fence_keeps_that_side(self):
        bed = [(-3, 0), (3, 0), (3.6, -1.6), (0, -2.6), (-3.6, -1.6)]
        for beside in (_building((-4, 0.1, 4, 7)),
                       _line("fence", [(-5, 0.1), (5, 0.1)], kind="fence",
                             fence_kind="board")):
            ring = _row(_scene(_project(_outline(), beside, _clicked(bed))),
                        "bed")["ring"]
            for x, y in ((-3, 0), (3, 0)):
                self.assertLess(min(math.hypot(x - a, y - b) for a, b in ring), 0.02)
        ring = _row(_scene(_project(_outline(), _clicked(bed))), "bed")["ring"]
        self.assertGreater(min(math.hypot(3 - a, 0 - b) for a, b in ring), 0.02)

    def test_the_drawing_is_never_touched(self):
        project = _project(_outline(), _clicked(_oval(0, 0, 4, 3), "pond"),
                           _line("swale", [(-6, -8), (0, -6), (6, -9)],
                                 kind="swale"))
        was = copy.deepcopy(project)
        _scene(project)
        self.assertEqual(project, was)


class DipsAndMounds(unittest.TestCase):

    def test_a_dip_is_never_a_hole(self):
        for width in (0.6, 1.0, 1.5, 3.0, 6.0, 20.0):
            deep, bank = K.dip(width)
            self.assertLessEqual(deep, K.DIP_M)
            self.assertLessEqual(deep, K.DIP_SHARE * width / 2 + 0.005)
            self.assertLessEqual(bank, width / 2, "its sides meet, at the most")
            self.assertGreater(bank, 1.8 * deep, "a side somebody could mow")

    def test_what_is_wet_goes_down_and_what_is_dry_goes_up(self):
        scene = _scene(_project(
            _outline(), _clicked(_oval(-3, 8, 4, 3), "rain_garden"),
            _clicked(_oval(3, 8, 4, 3), "rock_garden", shape_id="b"),
            _clicked(_oval(-3, 0, 4, 3), "bed", shape_id="c"),
            _clicked(_oval(3, 0, 4, 3), "pond", shape_id="d"),
            _line("swale", [(-6, -8), (0, -6), (6, -9)], kind="swale")))
        rain, rock = _row(scene, "rain_garden"), _row(scene, "rock")
        self.assertGreater(rain["sunk_m"], 0.1)
        self.assertGreater(rain["bank_m"], 0.3)
        self.assertGreater(rock["mound_m"], 0.1)
        # Soil that was dug is heaped a little, far less than a rock garden.
        bed = _row(scene, "bed")
        self.assertNotIn("sunk_m", bed)
        self.assertGreater(bed["mound_m"], 0.05)
        self.assertLessEqual(bed["mound_m"], K.HEAP_M)
        self.assertLess(bed["mound_m"], rock["mound_m"] / 2)
        self.assertLessEqual(bed["bank_m"], 1.5, "it does not meet in a ridge")
        # The top of water is level.
        self.assertFalse({"sunk_m", "mound_m", "bank_m"}
                         & set(_row(scene, "water")))
        ditch = next(ln for ln in scene["lines"] if ln.get("look") == "swale")
        self.assertGreater(ditch["sunk_m"], 0.1)
        self.assertLess(ditch["floor_m"], ditch["width_m"])

    def test_a_raised_bed_is_level_in_its_frame(self):
        scene = _scene(_project(_outline(), _clicked(
            [(-2, -1), (2, -1), (2, 1), (-2, 1)], "bed", raised_cm=45)))
        row = _row(scene, "bed")
        self.assertGreater(row["lift_m"], 0.3)
        self.assertFalse({"sunk_m", "mound_m", "bank_m"} & set(row))

    def test_a_deck_is_one_step_up_with_boards_round_it(self):
        deck = _row(_scene(_project(_outline(), _clicked([(-2, -2), (2, -2), (2, 1), (-2, 1)], "deck"))), "deck")
        self.assertEqual((deck["lift_m"], deck["edge"]), (K.DECK_M, "boards"))
        self.assertLess(K.DECK_M, 0.22, "a step, and no storey")


class ARockGardenKeepsItsRocks(unittest.TestCase):
    """F432: a rock was kept 0.6 m from every plant, and there was none left."""

    RING = [list(p) for p in _oval(0, 0, 2.6, 2.0, 12)]

    def _planted(self, gap):
        n = int(3 / gap)
        return [(i * gap + 0.13, j * gap - 0.07) for i in range(-n, n + 1)
                for j in range(-n, n + 1)
                if in_ring(i * gap + 0.13, j * gap - 0.07, self.RING)]

    def test_planted_at_any_spacing(self):
        bare = K.rocks(self.RING, "one")
        self.assertGreater(len(bare), 8)
        self.assertGreater(max(r for _x, _y, r in bare), 0.2)
        for gap in (0.6, 0.45, 0.35):
            plants = self._planted(gap)
            self.assertGreater(len(plants), 8)
            rocks = K.rocks(self.RING, "one", plants)
            self.assertGreater(len(rocks), len(bare) / 2, gap)
            self.assertGreater(max(r for _x, _y, r in rocks), 0.09, gap)

    def test_none_is_on_a_plant_or_over_the_edge(self):
        plants = self._planted(0.45)
        for x, y, r in K.rocks(self.RING, "one", plants):
            self.assertTrue(in_ring(x, y, self.RING))
            self.assertGreater(K._edge_distance(x, y, self.RING), r + 0.02)
            self.assertGreaterEqual(min(math.hypot(x - a, y - b) for a, b
                                        in plants), r + K.ROCK_PLANT_M - 0.02)

    def test_the_same_design_has_the_same_rocks(self):
        self.assertEqual(K.rocks(self.RING, "one"), K.rocks(self.RING, "one"))
        self.assertNotEqual(K.rocks(self.RING, "one"), K.rocks(self.RING, "two"))

    def test_one_more_plant_moves_what_is_in_its_way(self):
        bare = K.rocks(self.RING, "one")
        x, y, _r = bare[0]
        got = K.rocks(self.RING, "one", [(x, y)])
        same = [r for r in bare if r in got]
        self.assertGreater(len(same), 0.6 * len(bare))
        self.assertNotIn(bare[0], got)

    def test_a_large_one_is_not_a_quarry(self):
        big = [list(p) for p in _oval(0, 0, 40, 30, 24)]
        self.assertLessEqual(len(K.rocks(big, "big")), K.ROCK_MAX)
        self.assertEqual(K.rocks([[0, 0], [0.3, 0], [0.3, 0.3]], "tiny"), [])


class AShedHasARoof(unittest.TestCase):

    RING = [[0, 0], [2.4, 0], [2.4, 1.8], [0, 1.8]]

    def test_only_where_the_person_says_it_is_one(self):
        self.assertEqual(S.roof_for(self.RING, 2.4)["form"], "flat")
        roof = S.roof_for(self.RING, 2.4, shed=True)
        self.assertEqual(roof["form"], "gable")
        self.assertEqual(roof["over_m"], S.SHED_OVERHANG_M)
        self.assertGreaterEqual(2.4 - roof["rise_m"], S.SHED_MIN_WALL_M - 0.005,
                                "somebody can stand under its eaves")

    def test_it_reaches_the_scene_and_a_house_has_none_of_it(self):
        for what, height in (("Shed", 2.4), ("House", 5.0)):
            scene = _scene(_project(_outline(), {
                "type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": [
                    [_ll(x, y) for x, y in ((0, 0), (7, 0), (7, 6), (0, 6), (0, 0))]
                    if what == "House" else
                    [_ll(x, y) for x, y in self.RING + self.RING[:1]]]},
                "properties": {"element_type": "canopy_footprint", "kind": "building",
                               "building": what.lower(), "shape_type": what,
                               "height_m": height}}))
            roof = scene["buildings"][0]["roof"]
            self.assertEqual(roof["form"], "gable", what)
            self.assertEqual("over_m" in roof, what == "Shed")


if __name__ == "__main__":
    unittest.main()
