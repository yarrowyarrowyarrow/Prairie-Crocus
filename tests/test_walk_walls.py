"""
tests/test_walk_walls.py — Walk the garden gets past the house, and starts
outside it (V3.43).

A building was a circle to the walker, reaching 90% of the way to its farthest
corner (``buildWalkObstacles``, html/scene3d/08-modes.js). On the review's lot
the house is 10.8 x 12 m on a lot 15.2 m wide: a circle 7.3 m in radius, centred
7.6 m from each side line. With his own 0.35 m there was no way down either side
yard, so nothing led from the front yard to the back. And he started at the
centre of the stage, which on that lot is inside the house.

A building stops him at its walls now, and in a yard he starts where a neighbour
stands (``scene.views.street``, src/scene_views.py). A walk through a wild
community has no street and keeps its centre, which its layout leaves clear for
him (src/reference_layout.py). This runs the viewer's own functions in node, the
way tests/test_bee_spawn.py runs ``clearOfCrowns``.
"""

import json
import math
import pathlib
import re
import unittest
from tests._support import (  # noqa: E402
    run_node, skip_without_node, viewer_function as _function)

_JS = pathlib.Path(__file__).resolve().parent.parent / "html" / "scene3d"

HOUSE = {"kind": "building", "height_m": 6.5,
         "ring": [[-5.4, -9.3], [5.4, -9.3], [5.4, 2.7], [-5.4, 2.7]]}
#: Scene y is north; the viewer's z is south. A point (x, y) is (x, -y) to it.


def _walker_radius():
    src = (_JS / "08-modes.js").read_text(encoding="utf-8")
    return float(re.search(r"const _WALKER_R = ([\d.]+);", src).group(1))


def _consts(*names):
    """The ``const`` lines of 08-modes.js that declare ``names``."""
    src = (_JS / "08-modes.js").read_text(encoding="utf-8")
    out = []
    for name in names:
        match = re.search(r"^const [^\n]*\b%s\b[^\n]*;$" % name, src, re.M)
        if not match:
            raise AssertionError(f"08-modes.js no longer declares {name}")
        out.append(match.group(0))
    return "\n".join(out)


def _run(scene, tail, extra=""):
    script = "\n".join([
        "var lastSceneObj = %s;" % json.dumps(scene),
        "var walkObstacles = [];",
        "const _WALKER_R = %r;" % _walker_radius(),
        _consts("_WALK_LINES", "_WALK_LINE_MIN_M", "_WALK_THINGS"),
        extra,
        _function("standing", "01-core.js"),
        _function("takesRoom", "01-core.js"),
        _function("buildWalkObstacles", "08-modes.js"),
        _function("ringNearest", "08-modes.js"),
        _function("resolveWalkCollision", "08-modes.js"),
        _function("_blocked", "08-modes.js"),
        _function("roomToStand", "08-modes.js"),
        "buildWalkObstacles();",
        tail,
    ])
    return run_node(script)


def _resolve(scene, x, y):
    """Where the walker ends up when he tries to stand at scene (x, y)."""
    nx, nz = _run(scene, "console.log(JSON.stringify(resolveWalkCollision(%r, %r)));"
                  % (x, -y))
    return round(nx, 3), round(-nz, 3)


def _tree(x, y, **more):
    return {"x": x, "y": y, "plant_type": "tree", "height_m": 8.0, **more}


@skip_without_node
class AHouseHasWalls(unittest.TestCase):

    def test_the_side_yard_is_open(self):
        """1.2 m from the west wall, 1 m inside the lot line: the old circle
        (7.3 m round the house's middle) reached past it."""
        scene = {"plants": [], "buildings": [HOUSE]}
        self.assertEqual(_resolve(scene, -6.6, -3.0), (-6.6, -3.0))

    def test_he_can_walk_from_the_front_yard_to_the_back(self):
        scene = {"plants": [], "buildings": [HOUSE]}
        end = _run(scene, """
          let x = -6.6, z = 15;                       // front yard, y = -15
          for (let i = 0; i < 120; i++) [x, z] = resolveWalkCollision(x, z - 0.25);
          console.log(JSON.stringify([x, -z]));""")
        self.assertAlmostEqual(end[0], -6.6, places=6)
        self.assertGreater(end[1], 10.0, "he was stopped beside the house")

    def test_a_wall_stops_him_a_body_width_out(self):
        scene = {"plants": [], "buildings": [HOUSE]}
        r = _walker_radius()
        x, y = _resolve(scene, 0.0, -9.4)             # 10 cm off the south wall
        self.assertAlmostEqual(y, -9.3 - r, places=3)
        self.assertAlmostEqual(x, 0.0, places=3)

    def test_inside_a_building_he_is_put_outside_its_nearest_wall(self):
        scene = {"plants": [], "buildings": [HOUSE]}
        r = _walker_radius()
        x, y = _resolve(scene, 4.9, -3.0)             # half a metre in from the east wall
        self.assertAlmostEqual(x, 5.4 + r, places=3)
        self.assertAlmostEqual(y, -3.0, places=3)

    def test_walking_into_a_wall_never_lets_him_through(self):
        scene = {"plants": [], "buildings": [HOUSE]}
        end = _run(scene, """
          let x = 0, z = 12;                          // south of the house
          for (let i = 0; i < 80; i++) [x, z] = resolveWalkCollision(x, z - 0.25);
          console.log(JSON.stringify([x, -z]));""")
        self.assertLess(end[1], -9.3, "he walked through the south wall")

    def test_a_drawn_tree_canopy_is_not_a_wall(self):
        """He strolls under a crown; only a trunk stops him."""
        crown = dict(HOUSE, kind="canopy")
        self.assertEqual(_resolve({"plants": [], "buildings": [crown]}, 0.0, -3.0),
                         (0.0, -3.0))

    def test_a_trunk_still_stops_him_and_a_tree_that_is_gone_does_not(self):
        standing = {"plants": [_tree(0.0, 0.0)], "buildings": []}
        x, y = _resolve(standing, 0.1, 0.0)
        self.assertGreater(math.hypot(x, y), 0.45)
        for lost in ({"health_state": "dead", "gone": "shade"},
                     {"gone": "short_lived"}):
            gone = {"plants": [_tree(0.0, 0.0, **lost)], "buildings": []}
            self.assertEqual(_resolve(gone, 0.1, 0.0), (0.1, 0.0), lost)


_SPAWN_STUBS = """
var walkAvatar = { position: { set(x, y, z) { this.x = x; this.y = y; this.z = z; } },
                   rotation: {} };
var walkYaw, walkPitch, walkFacing, walkPrevT;
function groundAt() { return 0; }
var lastBounds = %s, lastViews = %s;
"""


def _spawn(bounds, views):
    out = _run({"plants": [], "buildings": [HOUSE]}, "\n".join([
        _function("walkerTurn", "08-modes.js"),
        _function("walkSpawn", "08-modes.js"),
        "walkSpawn();",
        "console.log(JSON.stringify({x: walkAvatar.position.x,"
        " y: -walkAvatar.position.z, yaw: walkYaw, turned: walkAvatar.rotation.y}));",
    ]), extra=_SPAWN_STUBS % (json.dumps(bounds), json.dumps(views)))
    return out


@skip_without_node
class WhereHeStarts(unittest.TestCase):
    BOUNDS = {"min_x": -25, "min_y": -25, "max_x": 25, "max_y": 25}

    def test_in_a_yard_he_starts_where_a_neighbour_stands_facing_in(self):
        street = {"eye": [-0.8, -22.3], "look": [-2.3, -13.2], "bearing": 180.0}
        got = _spawn(self.BOUNDS, {"street": street})
        self.assertEqual((got["x"], got["y"]), (-0.8, -22.3))
        # Forward is (sin yaw, cos yaw) in scene (east, north): toward the look.
        want = math.atan2(-2.3 - -0.8, -13.2 - -22.3)
        self.assertAlmostEqual(got["yaw"], want, places=6)
        # And his body faces it too (V4.29, F343): his front is −z in his own
        # frame, which a turn r takes to (−sin r, cos r) in (east, north).
        # Until V4.29 this held his turn equal to the yaw, which mirrored him
        # east for west.
        self.assertAlmostEqual(-math.sin(got["turned"]), math.sin(want), places=6)
        self.assertAlmostEqual(math.cos(got["turned"]), math.cos(want), places=6)
        self.assertGreater(math.cos(got["yaw"]), 0.9, "he faces away from the yard")

    def test_the_street_can_be_to_the_east(self):
        street = {"eye": [11.6, 0.0], "look": [3.0, 0.0], "bearing": 90.0}
        got = _spawn(self.BOUNDS, {"street": street})
        self.assertAlmostEqual(math.sin(got["yaw"]), -1.0, places=6)   # facing west

    def test_a_wild_landscape_keeps_its_centre(self):
        """No outline, no street: the walk's layout leaves the middle clear for
        him, and he starts there facing north as he always did."""
        for views in ({}, None):
            got = _spawn({"min_x": -30, "min_y": -20, "max_x": 20, "max_y": 30},
                         views)
            self.assertEqual((got["x"], got["y"], got["yaw"]), (-5, 5, 0))


#: The review lot's back fence, 1.8 m, along y = 20 from x = -8 to 8, and a
#: hedge 1.2 m across with a gap at x = 0 (V3.99, F310).
FENCE = {"kind": "fence", "points": [[-8.0, 20.0], [8.0, 20.0]],
         "width_m": 0.1, "height_m": 1.8}
HEDGE = {"kind": "hedge", "points": [[2.0, -14.0], [2.0, -20.0]],
         "width_m": 1.2, "height_m": 1.4}


@skip_without_node
class AFenceAndAHedgeAreWalls(unittest.TestCase):
    """He walked through the review lot's back fence and its hedge."""

    def test_a_fence_stops_him_a_body_width_out(self):
        scene = {"plants": [], "buildings": [], "lines": [FENCE]}
        x, y = _resolve(scene, 0.0, 19.9)
        self.assertAlmostEqual(y, 20.0 - 0.05 - _walker_radius(), places=3)
        self.assertAlmostEqual(x, 0.0, places=3)

    def test_walking_into_a_fence_never_lets_him_through(self):
        scene = {"plants": [], "buildings": [], "lines": [FENCE]}
        end = _run(scene, """
          let x = 3, z = -15;                          // y = 15, walking north
          for (let i = 0; i < 80; i++) [x, z] = resolveWalkCollision(x, z - 0.25);
          console.log(JSON.stringify([x, -z]));""")
        self.assertLess(end[1], 20.0, "he walked through the fence")

    def test_he_goes_round_the_end_of_a_fence(self):
        scene = {"plants": [], "buildings": [], "lines": [FENCE]}
        self.assertEqual(_resolve(scene, 9.0, 20.0), (9.0, 20.0))

    def test_a_hedge_is_as_wide_as_it_is_drawn(self):
        scene = {"plants": [], "buildings": [], "lines": [HEDGE]}
        x, _y = _resolve(scene, 2.8, -17.0)
        self.assertAlmostEqual(x, 2.0 + 0.6 + _walker_radius(), places=3)

    def test_what_lies_on_the_ground_is_stepped_over(self):
        """A swale's strip, a bed's edging, a line with no height: not walls."""
        for line in (dict(FENCE, kind="swale"), dict(FENCE, height_m=0.2),
                     {k: v for k, v in FENCE.items() if k != "height_m"}):
            scene = {"plants": [], "buildings": [], "lines": [line]}
            self.assertEqual(_resolve(scene, 0.0, 19.9), (0.0, 19.9), line)

    def test_he_never_starts_inside_a_hedge(self):
        """The neighbour's spot is clear of trunks and buildings (scene_views)
        but not of a hedge grown over it: he starts at the nearest clear spot."""
        scene = {"plants": [], "buildings": [], "lines": [HEDGE]}
        x, z = _run(scene, "console.log(JSON.stringify(roomToStand(2.0, 17.0)));")
        self.assertGreaterEqual(abs(x - 2.0), 0.6 + _walker_radius() - 1e-6)
        self.assertLess(math.hypot(x - 2.0, z - 17.0), 1.5)


def _walked(scene, x, y, way, seconds, kinds="fence"):
    """Where he is after ``seconds`` of walking one way from scene (x, y), and
    what he was told. ``way`` is (east, north), a unit vector."""
    script = """
      var said = [];
      function viewerSay(words) { said.push(words); }
      var walkAvatar = { position: { x: %r, y: 0, z: %r } };
      const p = walkAvatar.position, way = { x: %r, z: %r }, dt = 1 / 30;
      for (let i = 0; i < %d; i++) {
        p.x += way.x * 2.0 * dt; p.z += way.z * 2.0 * dt;
        [p.x, p.z] = resolveWalkCollision(p.x, p.z);
        fenceStep(way, dt);
      }
      console.log(JSON.stringify([p.x, -p.z, said,
        walkObstacles.some((o) => o.open)]));""" % (
        x, -y, way[0], -way[1], round(seconds * 30))
    return _run(scene, script, extra="\n".join([
        re.search(r"^const FENCE_OPENS_S = [^\n]*;$", _WALKER, re.M).group(0),
        re.search(r"^let _fenceFor = [^\n]*;$", _WALKER, re.M).group(0),
        _function("_toFence", "20-walker.js"),
        _function("fenceStep", "20-walker.js")]))


_WALKER = (_JS / "20-walker.js").read_text(encoding="utf-8")
#: A back yard fenced on three sides, from one corner of the house round to the
#: other (V5.13).
BACK_FENCE = {"kind": "fence", "width_m": 0.1, "height_m": 1.8,
              "points": [[-7.0, 2.7], [-7.0, 18.0], [7.0, 18.0], [7.0, 2.7]]}
SIDES = [dict(BACK_FENCE, points=[[-7.0, 2.7], [-5.4, 2.7]]),
         dict(BACK_FENCE, points=[[5.4, 2.7], [7.0, 2.7]])]


@skip_without_node
class AFenceIsWalkedThroughOnPurpose(unittest.TestCase):
    """V5.13 (F445): no fence on the map has a gate, so a fenced back yard
    could not be walked into."""

    YARD = {"plants": [], "buildings": [HOUSE], "lines": [BACK_FENCE] + SIDES}

    def test_whoever_goes_on_walking_at_it_is_through(self):
        x, y, said, open_ = _walked(self.YARD, -6.2, -4.0, (0.0, 1.0), 6.0)
        self.assertAlmostEqual(x, -6.2, places=2)
        self.assertGreater(y, 5.0)
        self.assertEqual(len(said), 1)
        self.assertIn("Keep walking", said[0])
        self.assertFalse(open_, "it stands open behind him")

    def test_he_is_held_for_a_moment_first(self):
        # A second and a half to the fence at 2 m/s, and a quarter at it.
        _x, y, _said, _open = _walked(self.YARD, -6.2, -0.7, (0.0, 1.0), 1.8)
        self.assertLess(y, 2.7)

    def test_walking_along_it_does_not_open_it(self):
        # North, half a body from the west fence, for four seconds.
        x, y, said, _open = _walked(self.YARD, -6.6, 4.0, (-0.3, 0.954), 4.0)
        self.assertGreater(x, -7.0)
        self.assertEqual(said, [])
        self.assertGreater(y, 10.0)

    def test_a_wall_a_hedge_and_a_house_stay_shut(self):
        for line in (dict(FENCE, kind="wall"), dict(FENCE, kind="hedge")):
            _x, y, said, _open = _walked(
                {"plants": [], "buildings": [], "lines": [line]},
                0.0, 15.0, (0.0, 1.0), 8.0)
            self.assertLess(y, 20.0, line["kind"])
            self.assertEqual(said, [])
        _x, y, _said, _open = _walked({"plants": [], "buildings": [HOUSE]},
                                      0.0, -14.0, (0.0, 1.0), 8.0)
        self.assertLess(y, -9.3)


def _things():
    return json.loads(re.sub(r"(\w+):", r'"\1":', re.search(r"const _WALK_THINGS = (\{.*?\});", (_JS / "08-modes.js").read_text(encoding="utf-8")).group(1)))


@skip_without_node
class WhatStandsInAYardIsNotWalkedThrough(unittest.TestCase):
    """V4.98: he waded across the example park's fire pit."""

    def test_he_stops_at_the_fire_pit(self):
        pit = {"struct_id": "fire_pit", "x": 3.0, "y": 4.0, "size_m": 2.0}
        x, y = _resolve({"plants": [], "buildings": [], "structures": [pit]}, 3.2, 4.0)
        # Its ring is half as wide as the footprint on the map, and has a lip (02e-furniture.js).
        self.assertAlmostEqual(math.hypot(x - 3.0, y - 4.0), 0.56 + _walker_radius(), places=3)

    def test_what_hangs_on_a_wall_is_the_walls(self):
        spigot = {"struct_id": "bee_hotel", "x": 3.0, "y": 4.0, "size_m": 0.6, "on_wall": True}
        self.assertEqual(_resolve({"plants": [], "buildings": [], "structures": [spigot]}, 3.1, 4.0), (3.1, 4.0))

    def test_the_list_is_the_yards_own(self):
        """Every object of src/yard_kinds.py that nothing is planted in,
        but for a door, which is a wall's; the bench is
        html/scene3d/20d-bench.js's, and what is walked into (V5.21) is
        html/scene3d/02y-shelter.js's."""
        from src import yard_kinds
        solid = {s for k in yard_kinds.KINDS if k.verb == yard_kinds.OBJECT and k.planting == yard_kinds.KEEP_OUT
                 for s in k.struct_ids}
        self.assertIn("fire_pit", solid)
        gone_into = set(re.findall(r"'(\w+)'", re.search(r"const SHELTERS = new Set\(\[(.*?)\]\);", (_JS / "02y-shelter.js").read_text(encoding="utf-8")).group(1)))
        self.assertEqual(gone_into, {"pergola", "cabana"})
        self.assertEqual(set(_things()), solid - {"bench", "door"} - gone_into)

    def test_none_is_wider_to_him_than_the_map_draws_it(self):
        for name, share in _things().items():
            self.assertTrue(0.2 <= share <= 0.5, name)


def _stage(x, y, seconds):
    """Where the stage's spring has drawn a point held at scene (x, y)."""
    src = (_JS / "08-modes.js").read_text(encoding="utf-8")
    pad = re.search(r"^const _STAGE_PAD_M = [^\n]*;$", src, re.M).group(0)
    out = run_node("\n".join([
        "var lastBounds = {min_x: -25, min_y: -25, max_x: 25, max_y: 25};",
        pad, _function("keepOnStage", "08-modes.js"),
        "const p = {x: %r, z: %r};" % (x, -y),
        "for (let i = 0; i < %d; i++) keepOnStage(p, 1 / 30);" % (seconds * 30),
        "console.log(JSON.stringify([p.x, -p.z]));"]))
    return out


@skip_without_node
class TheStageHasAnEdge(unittest.TestCase):
    """The walker had a hard clamp 20 m out and the flyer none at all; past
    the stage's edge (its bounds and 8 m) a spring draws either back."""

    def test_on_the_stage_nothing_moves(self):
        self.assertEqual(_stage(30.0, -32.0, 1), [30.0, -32.0])

    def test_past_the_edge_he_is_drawn_back_to_it(self):
        x, y = _stage(60.0, 70.0, 2)
        self.assertAlmostEqual(x, 33.0, places=1)
        self.assertAlmostEqual(y, 33.0, places=1)


if __name__ == "__main__":
    unittest.main()
