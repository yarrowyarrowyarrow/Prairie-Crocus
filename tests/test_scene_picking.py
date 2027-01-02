"""
tests/test_scene_picking.py — the click-to-learn pick contract (V2.30).

Three things went wrong at once, and the user experienced them as one symptom:
"sometimes I press a plant and the plant does not select".

1. **There was no hit tolerance anywhere.** A single exact ray against
   alpha-tested leaf ribbons means a small herb is a few tens of pixels of
   hittable geometry at orbit distance. This is the one that mattered: measured
   over a fixed 588-point grid in ``html/inspect_probe.html?sweep=1``, the hit
   rate went from **18/588 to 66/588** when the sample spiral was added.
2. **The flower heads were not pickable.** Pick data was attached in five
   places, all plant-BODY layers; the instanced flower quads carried none.
   Worth stating honestly: on that same grid this changed the hit rate **not at
   all**, because a bloom sits above a body that was already pickable and
   resolves to the same plant. It matters for blooms held clear of their own
   foliage — a nodding onion or blazingstar scape — not for the general case,
   and it was not "the biggest cause" as first assumed.
3. **Two raycasters had drifted apart.** The hover tip filtered on
   ``userData.pick`` and the inspect card on ``userData.pickId``, so a mesh could
   name itself on hover and refuse to open a card.

Plus: inspecting was disabled outright while flying as a bee, which is where a
user is closest to the plants and most likely to ask what one is.

These are source-level invariants rather than a render test on purpose — the
failure is "no data attached" and "the guard clause is still there", both of
which are exactly readable in the source and none of which a screenshot shows.
"""

import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import (  # noqa: E402
    run_node, skip_without_node, viewer_function)

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SCENE3D = os.path.join(_ROOT, "html", "scene3d")


def _read(name):
    with open(os.path.join(_SCENE3D, name), encoding="utf-8") as fh:
        return fh.read()


def _strip_comments(src):
    """Line comments removed. A block that documents a bug tends to contain the
    very identifier the assertion looks for."""
    return re.sub(r"//[^\n]*", "", src)


class FlowerPickabilityTest(unittest.TestCase):
    def test_flower_heads_carry_pick_data(self):
        # Since V5.44 one function puts every flower, back, stalk and fruit into the
        # picture, and says whose each is for the pointer and for the wind.
        src = _strip_comments(_read("15b-anchors.js"))
        src = src[src.index("function flowersStand("):]
        self.assertIn("flowersStand(mesh, who)", _strip_comments(_read("05-flowers.js")))
        self.assertRegex(
            src, r"mesh\.userData\.pick\s*=",
            "the instanced flower quads carry no `pick` names — a bloom is the "
            "biggest target a wildflower has and clicking it would do nothing")
        self.assertRegex(
            src, r"mesh\.userData\.pickId\s*=",
            "the flower quads carry no `pickId`, so a bloom can be named on "
            "hover but cannot open its card")

    def test_the_pick_arrays_are_filled_per_bloom(self):
        """Attaching empty arrays would satisfy the check above and still not
        work, so pin that the loop actually pushes one entry per bloom."""
        for chunk in ("05-flowers.js", "15-florets.js"):
            with self.subTest(chunk):
                src = _strip_comments(_read(chunk))
                self.assertRegex(src, r"\bwho\.push\(p\)", "whose each is, is never said")
                self.assertRegex(src, r"flowersStand\(mesh, who", "or nobody is told")


class ScenePickTest(unittest.TestCase):
    def test_there_is_one_shared_pick(self):
        core = _read("01-core.js")
        self.assertRegex(
            core, r"function scenePick\(",
            "01-core.js no longer defines the shared scenePick — the hover tip "
            "and the inspect card must not go back to separate raycasters")
        inspect = _strip_comments(_read("10-inspect.js"))
        self.assertNotIn(
            "new THREE.Raycaster()", inspect,
            "10-inspect.js has its own raycaster again; the two drifted apart "
            "once already, with different mesh filters")
        self.assertIn("scenePick(", inspect,
                      "the inspect card is not using the shared pick")

    def test_the_pick_accepts_both_body_and_flower_meshes(self):
        """The filter must admit anything carrying EITHER key. Filtering on
        pickId alone (what the card used to do) silently excludes meshes that
        only name themselves, and vice versa."""
        core = _strip_comments(_read("01-core.js"))
        m = re.search(r"function scenePick\(.*?\n\}", core, re.S)
        self.assertIsNotNone(m, "scenePick moved")
        self.assertRegex(
            m.group(0),
            r"o\.userData\.pick\s*\|\|\s*o\.userData\.pickId",
            "scenePick filters on only one of pick/pickId, so half the "
            "pickable meshes in the scene are invisible to it")

    def test_the_pick_samples_more_than_one_ray(self):
        core = _strip_comments(_read("01-core.js"))
        self.assertRegex(
            core, r"_PICK_OFFSETS",
            "the tolerance spiral is gone — a single exact ray makes small "
            "herbs and groundcover effectively unclickable at orbit distance")
        m = re.search(r"_PICK_RINGS\s*=\s*\[([^\]]*)\]", core)
        self.assertIsNotNone(m, "_PICK_RINGS moved")
        rings = [float(x) for x in m.group(1).split(",")]
        self.assertEqual(rings[0], 0,
                         "the centre ray must be sampled FIRST, so an exact "
                         "hit always beats a tolerated neighbour")
        self.assertLess(max(rings), 30,
                        "the tolerance radius is large enough to select a "
                        "plant the user is not pointing at")


class FirstPersonInspectTest(unittest.TestCase):
    """The card must work while flying and walking.

    It was gated off in bee mode on the belief that a click there was a flight
    control. It is not — flight is WASD and the mouse only turns the camera —
    so the existing "did the pointer travel?" test already separates a click
    from a look-around, in every mode.
    """

    def test_inspect_is_not_gated_on_a_mode(self):
        src = _strip_comments(_read("10-inspect.js"))
        m = re.search(r"addEventListener\('pointerup'.*?\n\}\);", src, re.S)
        self.assertIsNotNone(m, "the pointerup inspect handler moved")
        body = m.group(0)
        for mode in ("beeMode", "walkMode", "cinematic"):
            self.assertNotRegex(
                body, r"if\s*\(\s*" + mode + r"\s*\)\s*return",
                f"inspecting is disabled while {mode} is active — the "
                f"educational card is missing exactly where the user is "
                f"closest to the plants")

    def test_a_drag_still_does_not_inspect(self):
        """The travel gate is what makes mode-free inspecting safe; without it,
        every camera drag ending on a plant would open a card."""
        src = _strip_comments(_read("10-inspect.js"))
        m = re.search(r"addEventListener\('pointerup'.*?\n\}\);", src, re.S)
        self.assertRegex(
            m.group(0), r"Math\.abs\(e\.clientX - _downX\)\s*>",
            "the drag gate is gone")

    def test_a_miss_does_not_close_an_open_card(self):
        """A near miss used to call clearSelection(), shutting a card the user
        had deliberately opened. With tolerance added, an unresolvable hit is
        far more likely to be a mis-aim than an intent to dismiss."""
        src = _strip_comments(_read("10-inspect.js"))
        m = re.search(r"addEventListener\('pointerup'.*?\n\}\);", src, re.S)
        self.assertNotRegex(
            m.group(0), r"if\s*\(!entry\)\s*\{\s*clearSelection\(\);",
            "a hit with no dossier entry still closes the open card")

    def test_both_first_person_modes_advertise_it(self):
        walk = _read("08-modes.js")
        fly = _read("06-fly.js")
        self.assertIn("click a plant", walk,
                      "the walk hint never mentions click-to-learn, so it "
                      "stays undiscoverable even though it works")
        self.assertIn("click a plant", fly,
                      "the bee controls line never mentions click-to-learn")


#: Two onions, one behind the other, an aster beside the farther, a seedling
#: that came up by itself, a tree that was there and two fireweeds, which run:
#: how the scene lists them.
_BED = [{"plant_id": 7, "x": 0, "y": 0}, {"plant_id": 7, "x": 0, "y": 5},
        {"plant_id": 8, "x": 0.1, "y": 4.9},
        {"plant_id": 7, "x": 0, "y": 5.1, "gone": "short_lived"},
        {"plant_id": 7, "x": 3, "y": 0, "recruit": True},
        {"plant_id": None, "x": 6, "y": 0, "existing": True},
        {"plant_id": 9, "x": 20, "y": 0, "spread_rate": 1, "canopy_m": 0.6},
        {"plant_id": 9, "x": 21, "y": 0, "spread_rate": 1, "canopy_m": 0.6}]

#: The few lines of three.js they need: a matrix that is its translation.
_THREE = """
const THREE = {Matrix4: function () {}, Vector3: function () {}};
THREE.Vector3.prototype.setFromMatrixPosition = function (m) { this.x = m.at[0]; this.y = 0; this.z = m.at[1]; return this; };
THREE.Vector3.prototype.applyMatrix4 = function () { return this; };
const _footM = new THREE.Matrix4(), _foot = new THREE.Vector3();
// A body drawn at (x, y) of the scene, which is (x, -y) of the picture.
const body = (key, x, y) => ({type: 'plant', key, nth: 0, mesh: {getMatrixAt: (_i, m) => { m.at = [x, -y]; }}});
"""


@skip_without_node
class WhatAPressTakesOut(unittest.TestCase):
    """*Remove* on a walk through the yard, *Pull* in a wild landscape (V5.13,
    F514). Both went by the ground under the pointer, which is behind the plant
    that hides it: in the example yard 27 of 29 presses took another plant than
    the one pressed, or none, and nothing said so."""

    def _pressed(self, *bodies):
        return run_node("\n".join([
            _THREE, "const lastSceneObj = {year: 12, plants: %s};" % json.dumps(_BED),
            "const _NO_SPREAD = [{ dx: 0, dz: 0, mul: 1 }], SEEDBED = null,"
            " _GOLDEN = Math.PI * (3 - Math.sqrt(5));",
            viewer_function("hashPid", "01-core.js"),
            viewer_function("spreadPlacements", "04-quality.js"),
            # The k-th of the young ones round a planting of the bed.
            "const young = (i, k, off = 0) => { const p = lastSceneObj.plants[i],"
            " s = spreadPlacements(p, 12)[k];"
            " return body(p.plant_id, p.x + s.dx + off, p.y + s.dz); };",
            viewer_function("standing", "01-core.js"),
            viewer_function("nearestPlanting", "05b-grow.js"),
            viewer_function("plantPressed", "16-editing.js"),
            viewer_function("notPlanted", "16-editing.js"),
            "const say = (p) => p && [p.plant_id, p.x, p.y, notPlanted(p)];",
            "console.log(JSON.stringify([%s].map(plantPressed).map(say)));"
            % ", ".join(bodies)]))

    def test_it_is_the_plant_that_stands_there(self):
        near, far, head = self._pressed(
            "body(7, 0, 0)", "body(7, 0, 5)", "body(7, 0.3, 0.2)")
        self.assertEqual(near, [7, 0, 0, ""])
        self.assertEqual(far, [7, 0, 5, ""], "a neighbour of another kind, or "
                         "one that is gone, was taken for it")
        self.assertEqual(head, [7, 0, 0, ""], "a flower head out from its foot")

    def test_what_nobody_planted_is_told_apart(self):
        seedling, tree = self._pressed("body(7, 3, 0)", "body(null, 6, 0)")
        self.assertEqual(seedling[:3], [7, 3, 0])
        self.assertIn("came up by itself", seedling[3])
        self.assertEqual(tree[:3], [None, 6, 0])
        self.assertIn("Right-click it on the map", tree[3])

    def test_a_young_one_round_its_parent_is_told_apart(self):
        """V5.25, F560. The nearest that was planted went for it: up to 3 m
        off, and for one in four not the one it had come from."""
        said = self._pressed("body(9, 20, 0)", "young(6, 1)", "young(6, 4)",
                             "young(7, 3)", "young(6, 1, 0.05)")
        self.assertEqual(said[0], [9, 20, 0, ""], "the planted one goes")
        for pid, x, y, why in said[1:4]:
            self.assertEqual(pid, 9)
            self.assertNotIn([x, y], [[20, 0], [21, 0]])
            self.assertIn("came up by itself", why)
        self.assertEqual(said[4][3], "", "what stands at no foot is a flower "
                         "head, and the planted one's")

    def test_an_animal_and_the_sky_are_no_plant(self):
        self.assertEqual(self._pressed(
            "{type: 'fauna', key: 'Bombus'}", "null"), [None, None])

    def test_the_press_and_the_red_ring_ask_the_same(self):
        code = _strip_comments(_read("16-editing.js"))
        self.assertIn("_bridge.pullAt(p.x, p.y)", code)
        self.assertEqual(code.count("plantPressed("), 3)     # its own line, the ring, the press


@skip_without_node
class WhereAPressPlants(unittest.TestCase):

    def test_nobody_plants_where_nobody_can_walk(self):
        """7 in 100 presses on the ground of a walk fell off the stage, the
        half of them more than 98 m off, and one press put a plant there."""
        out = run_node("\n".join([
            "let at = null; const groundPointAt = () => at, _STAGE_PAD_M = 8;",
            "let lastBounds = {min_x: -25, max_x: 25, min_y: -30, max_y: 25};",
            viewer_function("plantSpotAt", "16-editing.js"),
            "const try_ = (x, y) => { at = {x, y}; return !!plantSpotAt(0, 0); };",
            "const all = [try_(0, 0), try_(32, -37), try_(34, 0), try_(0, 33.5), try_(-98, 0)];",
            "at = null; all.push(!!plantSpotAt(0, 0)); lastBounds = null; all.push(try_(98, 0));",
            "console.log(JSON.stringify(all));"]))
        self.assertEqual(out, [True, True, False, False, False, False, True])


if __name__ == "__main__":
    unittest.main()
