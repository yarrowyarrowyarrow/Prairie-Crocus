"""
tests/test_bird_body_plan.py — which build a bird is of, and where it stands (F174, V2.97).

The V2.87 audit found every bird drawn as one of three songbird-shaped builds,
perched inside the crown of its plant: a Sandhill Crane 0.74 m up an arrowhead
as a three-metre songbird, a Snow Goose among the stems of a saltgrass, a hawk
inside a poplar's leaves, a grouse in a 15 cm mat. And every bird, big or
small, was drawn about 2.4 times its length: the viewer sets a model's width to
the recorded wingspan, and the builds' wings were paddles.

Held here:

* the build a bird gets, by its genus (``src/bird_body_plan.py``);
* where each stance puts a bird, with plain synthetic plants, and once through
  ``wildlife_for_scene`` against the real catalogue.

What it looks like is ``tests/test_bird_forms.py``'s since V5.38: each bird there is
built by the viewer's own code, as wide as its span and as long as the field guides
give, its feet where this module puts them. ``tests/test_accuracy_render.py``
measures the same birds as the viewer draws them.
"""

import json
import math
import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()


from src import bird_body_plan as BP  # noqa: E402
from src.pond_habit import POND_WATER_RX, POND_WATER_RY, WATER_SURFACE_M  # noqa: E402

#: The twelve the audit found drawn as songbirds in the wrong place, and the one
#: songbird genus next to them that must stay a songbird.
_EXPECTED_PLAN = {
    "Red-tailed Hawk": "raptor", "Merlin": "raptor", "American Kestrel": "raptor",
    "Great Horned Owl": "owl",
    "Ruffed Grouse": "grouse", "Willow Ptarmigan": "grouse",
    "Rock Ptarmigan": "grouse", "White-tailed Ptarmigan": "grouse",
    "Northern Shoveler": "duck", "Snow Goose": "goose", "Sandhill Crane": "crane",
    "Downy Woodpecker": "woodpecker", "Northern Flicker": "woodpecker",
    "Ruby-throated Hummingbird": "hummer", "Rufous Hummingbird": "hummer",
    "Calliope Hummingbird": "hummer",
    "American Robin": "passerine", "Black-billed Magpie": "passerine",
    "Mourning Dove": "passerine",
}


def _catalogue_birds():
    with open(os.path.join(_ROOT, "data", "fauna_master.json"), encoding="utf-8") as fh:
        return [r for r in json.load(fh) if r.get("taxon") == "bird"]


# ── The body ─────────────────────────────────────────────────────────────────

class GenusRoutingTest(unittest.TestCase):

    def test_every_build_has_a_stance_and_what_its_stance_needs(self):
        """A build that is missing from one of the tables is placed as a songbird, and
        says nothing. Every build the genus table can name, not only today's birds'."""
        builds = set(BP.PLAN_BY_GENUS.values()) | {plan for _w, plan in BP._NAME_WORDS}
        builds |= {BP.plan_for(r["scientific_name"], r["common_name"]) for r in _catalogue_birds()}
        self.assertEqual(builds, set(BP.STANCE))
        self.assertEqual(sorted(BP.WATERLINE), sorted(b for b, s in BP.STANCE.items() if s == "water"))
        self.assertEqual(sorted(BP.PERCH_FOOT), sorted(b for b, s in BP.STANCE.items() if s == "tree"))
        self.assertEqual(sorted(BP.PERCH_PITCH), sorted(BP.PERCH_FOOT), "who sits on a tree's top sits upright")

    def test_the_big_birds_get_their_own_bodies(self):
        birds = {r["common_name"]: r for r in _catalogue_birds()}
        for name, plan in _EXPECTED_PLAN.items():
            with self.subTest(name):
                self.assertIn(name, birds, "the catalogue lost this bird")
                self.assertEqual(
                    BP.plan_for(birds[name]["scientific_name"], name), plan,
                    f"{name} ({birds[name]['scientific_name']}) is drawn as a "
                    f"{BP.plan_for(birds[name]['scientific_name'], name)}")

    def test_the_genus_finds_what_the_name_words_did_and_nothing_else(self):
        """The name words could find woodpeckers and hummingbirds; the genus
        must find the same birds, so the change of key moved nobody who was
        already drawn right."""
        def by_words(name):
            n = name.lower()
            if any(w in n for w in ("woodpecker", "sapsucker", "flicker")):
                return "woodpecker"
            return "hummer" if "hummingbird" in n else "passerine"
        for r in _catalogue_birds():
            old = by_words(r["common_name"])
            new = BP.plan_for(r["scientific_name"], r["common_name"])
            if old != "passerine" or new in ("woodpecker", "hummer"):
                with self.subTest(r["common_name"]):
                    self.assertEqual(new, old)

    def test_with_no_scientific_name_the_name_words_still_answer(self):
        self.assertEqual(BP.plan_for("", "Pileated Woodpecker"), "woodpecker")
        self.assertEqual(BP.plan_for("", "Anna's Hummingbird"), "hummer")
        # ...and nothing more: no genus means no claim to a big bird's body.
        self.assertEqual(BP.plan_for("", "Snow Goose"), "passerine")

    def test_the_appearance_carries_the_build_and_how_it_sits(self):
        hawk = BP.appearance("Red-tailed Hawk", "Buteo jamaicensis")
        self.assertEqual((hawk["build"], hawk["anim"]), ("raptor", "perch"))
        self.assertEqual(hawk["perch_pitch"], BP.PERCH_PITCH["raptor"])
        hum = BP.appearance("Rufous Hummingbird", "Selasphorus rufus")
        self.assertEqual((hum["build"], hum["anim"]), ("hummer", "hover"))
        for app in (hawk, hum):
            self.assertTrue(app["look"]["paint"], "what the viewer draws it from")
        robin = BP.appearance("American Robin", "Turdus migratorius")
        self.assertNotIn("perch_pitch", robin,
                         "a songbird sits at the viewer's own 0.45")


# ── Where it stands ──────────────────────────────────────────────────────────

def _plant(pid, x, y, h, canopy, ptype="shrub", **kw):
    return dict({"plant_id": pid, "common_name": f"plant {pid}", "x": x, "y": y,
                 "height_m": h, "canopy_m": canopy, "plant_type": ptype}, **kw)


def _bird(name, sci, span_m, seed=4242):
    app = BP.appearance(name, sci)
    return {"kind": "bird", "name": name, "x": 0.0, "y": 0.0, "h": 1.0,
            "seed": seed, "on": "anchor", "on_id": 1, "app": app,
            "size": {"m": span_m, "true_m": span_m, "axis": "x"},
            "route": [[0.0, 0.0, 1.0]]}


def _height(p):
    return p["height_m"]


def _pond(x, y, size=6.0):
    return {"struct_id": "pond", "x": x, "y": y, "size_m": size}


class StanceTest(unittest.TestCase):

    def test_a_songbird_is_left_where_it_was(self):
        robin = _bird("American Robin", "Turdus migratorius", 0.34)
        before = json.dumps(robin, sort_keys=True)
        shrub = _plant(1, 0, 0, 3.0, 2.0)
        self.assertTrue(BP.place(robin, shrub, [shrub], {}, [shrub], _height))
        self.assertEqual(json.dumps(robin, sort_keys=True), before)

    # tree ────────────────────────────────────────────────────────────────────

    def test_a_hawk_sits_on_the_top_of_its_tree(self):
        hawk = _bird("Red-tailed Hawk", "Buteo jamaicensis", 1.22)
        poplar = _plant(1, 3.0, 4.0, 20.0, 9.0, "tree")
        self.assertTrue(BP.place(hawk, poplar, [poplar], {}, [poplar], _height))
        self.assertEqual((hawk["x"], hawk["y"]), (3.0, 4.0))
        self.assertAlmostEqual(hawk["h"], 20.0 + BP.PERCH_FOOT["raptor"] * 1.22,
                               places=2)
        self.assertEqual(hawk["app"]["anim"], "perch")

    def test_it_hunts_from_tall_trees_only_and_never_a_shrub(self):
        hawk = _bird("Red-tailed Hawk", "Buteo jamaicensis", 1.22)
        poplar = _plant(1, 0, 0, 20.0, 9.0, "tree")
        spruce = _plant(2, 12, 0, 15.0, 5.0, "tree")
        sapling = _plant(3, 5, 0, 2.0, 1.0, "tree")
        dead = _plant(4, 7, 0, 18.0, 6.0, "tree", health_state="dead")
        shrub = _plant(5, 3, 3, 4.0, 3.0, "shrub")
        plants = [poplar, spruce, sapling, dead, shrub]
        BP.place(hawk, poplar, plants, {}, [poplar], _height)
        tops = {(p["x"], p["y"]): p for p in plants}
        for x, y, h in hawk["route"]:
            p = tops.get((x, y))
            self.assertIsNotNone(p, f"a waypoint at ({x}, {y}) is on no plant's top")
            self.assertIn(p["plant_id"], (1, 2), "a sapling, a dead tree or a shrub")
            self.assertGreater(h, p["height_m"])

    def test_with_its_own_tree_too_young_it_sits_on_another_of_its_trees(self):
        hawk = _bird("Red-tailed Hawk", "Buteo jamaicensis", 1.22)
        young = _plant(1, 0, 0, 2.4, 1.2, "tree", common_name="young poplar")
        old = _plant(2, 8, 0, 18.0, 8.0, "tree", common_name="old poplar")
        BP.place(hawk, young, [young, old], {}, [young, old], _height)
        self.assertEqual((hawk["x"], hawk["y"]), (8, 0))
        self.assertEqual((hawk["on"], hawk["on_id"]), ("old poplar", 2),
                         "the label names the tree it is sitting on")

    def test_the_label_takes_the_relationship_to_the_tree_it_is_on(self):
        owl = _bird("Great Horned Owl", "Bubo virginianus", 1.15)
        owl["rel"] = "cover"
        spruce = _plant(1, 0, 0, 2.5, 1.0, "tree", common_name="White Spruce")
        aspen = _plant(2, 8, 2, 9.0, 4.0, "tree", common_name="Trembling Aspen")
        self.assertTrue(BP.place(owl, spruce, [spruce, aspen], {}, [spruce, aspen],
                                 _height, None, {1: "cover", 2: "nesting"}))
        self.assertEqual((owl["on"], owl["rel"]), ("Trembling Aspen", "nesting"))

    def test_with_no_tall_tree_of_its_own_a_hawk_circles_overhead(self):
        hawk = _bird("Red-tailed Hawk", "Buteo jamaicensis", 1.22)
        young = _plant(1, 0, 0, 2.4, 1.2, "tree")
        other = _plant(2, 10, 0, 18.0, 8.0, "tree")    # tall, but not its tree
        self.assertTrue(BP.place(hawk, young, [young, other], {}, [young], _height))
        self.assertEqual(hawk["app"]["anim"], "soar")
        self.assertEqual(len(hawk["route"]), 8)
        cx, cy = 5.0, 0.0                               # over the design
        for x, y, h in hawk["route"]:
            self.assertEqual(h, BP.SOAR_M)
            self.assertTrue(BP._SOAR_R[0] - 0.01 <= math.hypot(x - cx, y - cy)
                            <= BP._SOAR_R[1] + 0.01)

    def test_an_owl_with_no_tree_is_not_drawn(self):
        owl = _bird("Great Horned Owl", "Bubo virginianus", 1.15)
        young = _plant(1, 0, 0, 2.4, 1.2, "tree")
        self.assertFalse(BP.place(owl, young, [young], {}, [young], _height),
                         "an owl circling a yard is an owl invented (P9)")

    def test_two_raptors_never_share_a_top(self):
        taken = set()
        poplar = _plant(1, 0, 0, 20.0, 9.0, "tree")
        hawk = _bird("Red-tailed Hawk", "Buteo jamaicensis", 1.22)
        merlin = _bird("Merlin", "Falco columbarius", 0.61, seed=77)
        BP.place(hawk, poplar, [poplar], {}, [poplar], _height, taken)
        BP.place(merlin, poplar, [poplar], {}, [poplar], _height, taken)
        self.assertEqual(hawk["app"]["anim"], "perch")
        self.assertEqual(merlin["app"]["anim"], "soar",
                         "the second raptor on a one-tree design flies")

    # ground ──────────────────────────────────────────────────────────────────

    def test_a_grouse_stands_in_a_mat_and_beside_a_shrub(self):
        grouse = _bird("Ruffed Grouse", "Bonasa umbellus", 0.56)
        mat = _plant(1, 0, 0, 0.15, 1.2, "groundcover")
        shrub = _plant(2, 6, 0, 4.0, 3.0, "shrub")
        BP.place(grouse, mat, [mat, shrub], {}, [mat, shrub], _height)
        self.assertEqual(grouse["app"]["anim"], "walk")
        self.assertEqual(grouse["h"], 0.0)
        (x0, y0, _), (x1, y1, _) = grouse["route"][:2]
        self.assertLessEqual(math.hypot(x0, y0), 1.2 * 0.3 + 0.01,   # 1 cm rounding
                             "in the bearberry it eats")
        self.assertGreaterEqual(math.hypot(x1 - 6, y1), 3.0 / 2,
                                "at the saskatoon's edge, not inside it")

    def test_every_ground_waypoint_is_on_the_ground(self):
        crane = _bird("Sandhill Crane", "Grus canadensis", 1.98)
        plants = [_plant(i, i * 3.0, 0, 1.0, 0.6, "aquatic") for i in range(1, 6)]
        BP.place(crane, plants[0], plants, {}, plants[:3], _height)
        self.assertGreater(len(crane["route"]), 1, "it walks between its plants")
        self.assertTrue(all(h == 0.0 for _x, _y, h in crane["route"]))

    # water ───────────────────────────────────────────────────────────────────

    def test_with_a_pond_a_goose_floats_on_its_water(self):
        goose = _bird("Snow Goose", "Anser caerulescens", 1.45)
        grass = _plant(1, 0, 0, 0.4, 0.5, "grass")
        pond = _pond(9.0, 2.0)
        BP.place(goose, grass, [grass], {"structures": [pond]}, [grass], _height)
        self.assertEqual(goose["app"]["anim"], "walk")
        rx, ry = POND_WATER_RX * 6.0, POND_WATER_RY * 6.0
        for x, y, h in goose["route"]:
            self.assertLess(((x - 9.0) / rx) ** 2 + ((y - 2.0) / ry) ** 2, 1.0,
                            "off the water")
            self.assertAlmostEqual(
                h, WATER_SURFACE_M - BP.WATERLINE["goose"] * 1.45, places=3)

    def test_with_no_pond_a_duck_walks_like_a_ground_bird(self):
        duck = _bird("Northern Shoveler", "Anas clypeata", 0.76)
        grass = _plant(1, 0, 0, 0.4, 0.5, "grass")
        BP.place(duck, grass, [grass], {"structures": []}, [grass], _height)
        self.assertEqual(duck["app"]["anim"], "walk")
        self.assertEqual(duck["h"], 0.0)


def _pool(r, x=0.0, y=0.0, shore=0.5):
    """A round pond as the scene has one that was drawn: its ring, and how wide its shore is."""
    return {"kind": "water", "shore_m": shore,
            "ring": [[x + r * math.cos(a), y + r * math.sin(a)] for a in (k * math.tau / 40 for k in range(40))]}


class DrawnPondTest(unittest.TestCase):
    """A pond a person drew is water to who swims, and not a place to stand on (F582, V5.41)."""

    GOOSE = ("Snow Goose", "Anser caerulescens", 1.45)
    DUCK = ("Northern Shoveler", "Anas clypeata", 0.76)

    def _place(self, surfaces, bird=GOOSE, seed=4242, structures=(), more=(), came_for=3):
        """One that came for three rushes by the east shore of a pond at (0, 0)."""
        one = _bird(*bird, seed=seed)
        rushes = [_plant(k, 7.0, 1.2 * k - 2.4, 0.9, 0.5, "aquatic") for k in range(1, came_for + 1)]
        self.assertTrue(BP.place(one, rushes[0], rushes + list(more), {"surfaces": surfaces, "structures": list(structures)},
                                 rushes, _height, rels={k: "forage" for k in (1, 2, 3)}))
        return one

    def _clear(self, one, x, y, r):
        """How near it comes to (x, y), on its way too, less ``r`` and half of its length."""
        from shapely.geometry import LineString, Point
        way = LineString([w[:2] for w in one["route"] + one["route"][:1]])
        long = BP.SWIMS_LONG[one["app"]["build"]] * one["size"]["m"]
        return way.distance(Point(x, y)) - r - long / 2

    def _spread(self, one):
        return max(math.dist(p[:2], q[:2]) for p in one["route"] for q in one["route"])

    def test_it_swims_in_the_open_water(self):
        for bird in (self.GOOSE, self.DUCK):
            for r in (2.0, 5.0, 18.0):
                for seed in range(0, 4000, 97):
                    one = self._place([_pool(r)], bird, seed)
                    self.assertTrue(one.get("afloat"), (bird[0], r))
                    self.assertEqual(one["app"]["anim"], "walk")
                    self.assertGreaterEqual(len({tuple(w) for w in one["route"]}), 3, "it lies in one place")
                    self.assertGreater(self._spread(one), 0.95 * BP.SWIMS_LONG[one["app"]["build"]] * bird[2], "it hardly stirs")
                    far = max(math.hypot(*w[:2]) for w in one["route"])
                    self.assertLess(far + BP.SWIMS_LONG[one["app"]["build"]] * bird[2] / 2, r - 0.25, "on its shore")

    def test_at_the_waters_height(self):
        for bird, build in ((self.GOOSE, "goose"), (self.DUCK, "duck")):
            one = self._place([_pool(5.0)], bird)
            want = BP.DRAWN_WATER_M - BP.WATERLINE[build] * bird[2]
            self.assertEqual({w[2] for w in one["route"]}, {round(want, 3)})
            self.assertEqual(one["h"], round(want, 3))

    def test_who_has_one_plant_by_it_swims_as_well(self):
        for seed in range(0, 4000, 97):
            one = self._place([_pool(5.0)], seed=seed, came_for=1)
            at = [w[:2] for w in one["route"]]
            self.assertEqual(len(at), 3)
            self.assertGreater(min(math.dist(p, q) for p, q in ((at[0], at[1]), (at[1], at[2]), (at[2], at[0]))), 0.5, at)
            self.assertEqual([bool(q) for q in one["stops"]], [True, False, False])

    def test_round_an_island_a_stone_and_a_reed(self):
        """Each of them where it would swim if there were none."""
        plain = self._place([_pool(6.0)])
        x, y = plain["route"][1][:2]
        for what, r, more in (("an island", 1.2, {"surfaces": [_pool(6.0), dict(_pool(1.2, x, y), kind="planting_bed")]}),
                              ("a stone", 0.6, {"surfaces": [_pool(6.0)], "structures": [{"x": x, "y": y, "size_m": 1.2}]}),
                              ("a reed", 0.4, {"surfaces": [_pool(6.0)], "more": [_plant(9, x, y, 1.8, 0.8, "aquatic")]})):
            with self.subTest(what):
                one = self._place(**more)
                self.assertTrue(one.get("afloat"))
                self.assertLess(self._clear(plain, x, y, r), 0.0)
                self.assertGreater(self._clear(one, x, y, r), 0.0, one["route"])
        # What the pond was drawn over is under its water; and a lily leaf is nothing to go round.
        under, lily = dict(_pool(1.5), kind="lawn"), _plant(9, 0.0, 0.0, 0.1, 1.0, "aquatic")
        self.assertEqual(self._place([under, _pool(6.0)], more=[lily])["route"], plain["route"])

    def test_from_what_size(self):
        """Three of its own lengths of open water, or it stands at its plant as it does with no pond."""
        for bird, build in ((self.GOOSE, "goose"), (self.DUCK, "duck")):
            least = BP.OPEN_WATER_LONG * BP.SWIMS_LONG[build] * bird[2] / 2 + 0.25
            self.assertTrue(self._place([_pool(1.05 * least)], bird).get("afloat"))
            small, none = self._place([_pool(0.97 * least)], bird), self._place([], bird)
            self.assertEqual(small, none)
            self.assertEqual((none.get("afloat"), none["h"]), (None, 0.0))

    def test_two_on_one_pond(self):
        """A goose went through a shoveler. Each has water of its own, on a pond that is just
        wide enough for a goose too, whoever came first and whatever they came for."""
        from shapely.geometry import MultiPoint
        goose = BP.OPEN_WATER_LONG * BP.SWIMS_LONG["goose"] * 1.45 / 2 + 0.25
        clear = (BP.SWIMS_LONG["goose"] * 1.45 + BP.SWIMS_LONG["duck"] * 0.76) / 2
        met = 0
        for r in (1.02 * goose, 2.5, 5.0):
            for seed in range(0, 4000, 197):
                for came_for in (1, 3):
                    two = [self._place([_pool(r)], bird, seed + k, came_for=came_for) for k, bird in enumerate((self.GOOSE, self.DUCK))]
                    alone = [json.loads(json.dumps(c["route"])) for c in two]
                    met += MultiPoint([w[:2] for w in alone[0]]).convex_hull.distance(MultiPoint([w[:2] for w in alone[1]]).convex_hull) < clear
                    BP.share_the_water(two[:: 1 if seed % 2 else -1])
                    ways = [MultiPoint([w[:2] for w in c["route"]]).convex_hull for c in two]
                    self.assertGreater(ways[0].distance(ways[1]), clear + 0.07, (r, seed, came_for))
                    for c, was in zip(two, alone):
                        self.assertEqual((c["x"], c["y"], c["h"]), tuple(c["route"][0]))
                        self.assertEqual([w[2] for w in c["route"]], [w[2] for w in was])
                        self.assertLess(max(math.hypot(*w[:2]) for w in c["route"]) + c["_water"][3] / 2, r - 0.25, "on its shore")
                        self.assertGreater(self._spread(c), 0.3, "it lies in one place")
        self.assertGreater(met, 60, "they never met: this proves nothing")
        one = self._place([_pool(5.0)])
        was = json.dumps(one["route"])
        BP.share_the_water([one, self._place([_pool(3.0, 30.0)], self.DUCK)])
        self.assertEqual(json.dumps(one["route"]), was, "nobody else is on its pond")

    def test_two_on_a_pond_that_was_placed(self):
        """There too, where there is room for both; on a basin they are as they were."""
        clear, apart = (BP.SWIMS_LONG["goose"] * 1.45 + BP.SWIMS_LONG["duck"] * 0.76) / 2, {}
        for size in (1.5, 3.0, 4.0, 6.0, 9.0):
            for seed in range(0, 2000, 97):
                two = [self._place([], bird, seed + k, structures=[_pond(0.0, 0.0, size)]) for k, bird in enumerate((self.GOOSE, self.DUCK))]
                was = [json.dumps(c["route"]) for c in two]
                BP.share_the_water(two)
                if size < 2:
                    self.assertEqual([json.dumps(c["route"]) for c in two], was)
                    continue
                apart.setdefault(size, []).append(min(math.dist(p[:2], q[:2]) for p in two[0]["route"] for q in two[1]["route"]))
                for c in two:
                    self.assertGreater(self._spread(c), 0.3, "it lies in one place")
                    self.assertLess(max(math.hypot(*w[:2]) for w in c["route"]) + c["_water"][3] / 2, POND_WATER_RY * size, "on its shore")
        self.assertGreater(min(min(v) for v in apart.values()), clear + 0.05, apart.keys())

    def test_its_plants_are_named_as_on_the_ground(self):
        """The card says which plants it is here for: the same, and in the same order."""
        swims, stands = self._place([_pool(5.0)]), self._place([])
        self.assertEqual([q for q in swims["stops"] if q], stands["stops"])
        self.assertEqual(len(swims["stops"]), len(swims["route"]))
        for key in ("on", "on_id", "name", "size"):
            self.assertEqual(swims.get(key), stands.get(key))
        # And it swims to where they are: the east.
        self.assertGreater(min(w[0] for w, q in zip(swims["route"], swims["stops"]) if q), 2.0)

    def test_which_of_several(self):
        near, far, puddle = _pool(3.0, 0.0, 0.0), _pool(8.0, -30.0, 0.0), _pool(0.6, 5.0, 0.0)
        one = self._place([far, near, puddle])
        self.assertLess(max(math.hypot(w[0], w[1]) for w in one["route"]), 3.0)
        # One that was placed, and is drawn with a basin and a margin of its own, comes first as ever.
        one = self._place([near], structures=[_pond(20.0, 2.0)])
        self.assertLess(max(math.hypot(w[0] - 20.0, w[1] - 2.0) for w in one["route"]), 3.0)

    def test_rings_that_are_no_ponds(self):
        crossed = {"kind": "water", "shore_m": 0.5, "ring": [[0, 0], [6, 6], [6, 0], [0, 6]]}
        for odd in (crossed, {"kind": "water", "ring": [[0, 0], [1, 1]]}, {"kind": "water"}, _pool(0.1)):
            self._place([odd])
            self.assertTrue(self._place([_pool(6.0), dict(odd, kind="planting_bed")]).get("afloat"))
        self.assertEqual(BP.open_waters({}), [])
        self.assertEqual(BP.open_waters({"surfaces": [dict(_pool(5.0), kind="lawn")]}), [])


class ThroughTheSceneTest(unittest.TestCase):
    """The same stances from the real catalogue, through build_scene and
    wildlife_for_scene, each bird alone with a plant it is tied to."""

    @classmethod
    def setUpClass(cls):
        from src.db.plants import get_connection, init_db
        init_db()
        conn = get_connection()
        try:
            cls.plant_id = {r["common_name"]: r["id"] for r in conn.execute(
                "SELECT id, common_name FROM plants")}
            cls.fauna_id = {r["common_name"]: r["id"] for r in conn.execute(
                "SELECT id, common_name FROM fauna WHERE taxon = 'bird'")}
        finally:
            conn.close()

    def _one(self, bird, plant, pond=False, night=False, month=7, drawn=None):
        """The one ``bird`` the scene draws at ``plant`` in ``month``. Since
        V4.06 a bird is drawn only in a month the one rule lets it out
        (``what_it_feeds.out_in``, F332): its season, and for fruit or seed,
        the months the plant has them. So a bird that eats the plant's fruit
        is asked about in September, when the fruit is on."""
        from src.db.fauna import fauna_for_plants
        from src.db.structures import get_structure
        from src.project_store import plant_feature
        from src.scene_contract import build_scene
        from src.scene_wildlife import wildlife_for_scene
        feats = [plant_feature({"plant_id": self.plant_id[plant], "common_name": plant,
                                "lat": 51.05, "lng": -114.07})]
        if drawn:
            feats.append(drawn)
        if pond:
            feats.append({"type": "Feature",
                          "geometry": {"type": "Point",
                                       "coordinates": [-114.07 + 0.0001, 51.05]},
                          "properties": {"element_type": "structure",
                                         "struct_def": dict(get_structure("pond"))}})
        sc = build_scene({"type": "FeatureCollection", "properties": {"site_config": {}},
                          "features": feats}, year=0, wind=False)
        sc["month"], sc["is_night"] = month, night
        fid = self.fauna_id[bird]
        found = wildlife_for_scene(
            sc, fauna_edges=lambda ids: [r for r in fauna_for_plants(ids)
                                         if r.get("id") == fid])
        self.assertEqual(len(found), 1, f"{bird} was not placed on {plant}")
        return found[0], sc

    def test_the_hawk_is_on_the_poplar_top(self):
        hawk, sc = self._one("Red-tailed Hawk", "Balsam Poplar")
        tree = sc["plants"][0]
        self.assertEqual((hawk["x"], hawk["y"]), (tree["x"], tree["y"]))
        self.assertGreater(hawk["h"], tree["height_m"])
        self.assertLess(hawk["h"], tree["height_m"] + 0.3)
        self.assertEqual(hawk["app"]["build"], "raptor")

    def test_a_young_spruce_sends_the_owl_to_the_aspen_it_nests_in(self):
        """The owl's best-ranked tie is cover in White Spruce; it also nests in
        Trembling Aspen. In year 5 the spruce is under 3 m and the aspen is not,
        so the owl belongs on the aspen, not out of the scene."""
        from src.db.fauna import fauna_for_plants
        from src.project_store import plant_feature
        from src.scene_contract import build_scene
        from src.scene_wildlife import wildlife_for_scene
        feats = [plant_feature({"plant_id": self.plant_id[n], "common_name": n,
                                "lat": 51.05, "lng": -114.07 + dx / 70000.0})
                 for n, dx in (("White Spruce", 0), ("Trembling Aspen", 8))]
        sc = build_scene({"type": "FeatureCollection", "properties": {"site_config": {}},
                          "features": feats}, year=5, wind=False)
        sc["month"], sc["is_night"] = 7, True
        heights = {p["common_name"]: p["height_m"] for p in sc["plants"]}
        self.assertLess(heights["White Spruce"], BP.TREE_MIN_M)
        self.assertGreaterEqual(heights["Trembling Aspen"], BP.TREE_MIN_M)
        fid = self.fauna_id["Great Horned Owl"]
        owl = [c for c in wildlife_for_scene(
            sc, fauna_edges=lambda ids: [r for r in fauna_for_plants(ids)
                                         if r.get("id") == fid])]
        self.assertEqual(len(owl), 1, "the owl was dropped with a tall aspen present")
        self.assertEqual((owl[0]["on"], owl[0]["rel"], owl[0]["app"]["anim"]),
                         ("Trembling Aspen", "nesting", "perch"))
        self.assertGreater(owl[0]["h"], heights["Trembling Aspen"])

    def test_the_grouse_is_on_the_ground_by_its_bearberry(self):
        grouse, _sc = self._one("Ruffed Grouse", "Bearberry", month=9)
        self.assertEqual((grouse["h"], grouse["app"]["anim"]), (0.0, "walk"))

    def test_the_robin_stands_at_its_strawberry(self):
        """Until V5.41 it sat on a twig of its own, 4 cm over the soil."""
        robin, sc = self._one("American Robin", "Woodland Strawberry")
        self.assertLessEqual(sc["plants"][0]["height_m"], BP.LOW_PLANT_M)
        self.assertEqual((robin["h"], {w[2] for w in robin["route"]}), (0.0, {0.0}))
        self.assertEqual((robin["app"]["anim"], robin["app"].get("stands")), ("perch", True))
        self.assertEqual((robin["on"], robin["rel"]), ("Woodland Strawberry", "fruit_food"))

    def test_in_a_shrub_it_sits(self):
        robin, _sc = self._one("American Robin", "Saskatoon Berry")
        self.assertGreater(robin["h"], 0.3)
        self.assertNotIn("stands", robin["app"])

    def test_the_duck_is_on_the_pond_that_was_drawn(self):
        """All the way from a design's file: F582."""
        with open(os.path.join(_ROOT, "docs", "walks", "the-pond-and-the-year.perma.geojson"), encoding="utf-8") as fh:
            pond = next(f for f in json.load(fh)["features"] if f["geometry"]["type"] == "Polygon" and "pond" in json.dumps(f["properties"]).lower())
        lat, lng = 51.05, -114.07
        kx, ky = 111320 * math.cos(math.radians(lat)), 111320.0
        ring = [[lng + (5 + 4 * math.cos(a)) / kx, lat + 3 * math.sin(a) / ky] for a in (k * math.tau / 9 for k in range(10))]
        duck, sc = self._one("Northern Shoveler", "Saltgrass", month=9, drawn=dict(pond, geometry={"type": "Polygon", "coordinates": [ring]}))
        water = [r for r in sc["surfaces"] if r["kind"] == "water"]
        self.assertEqual(len(water), 1)
        self.assertTrue(duck.get("afloat"))
        self.assertAlmostEqual(duck["h"], BP.DRAWN_WATER_M - BP.WATERLINE["duck"] * duck["size"]["m"], places=3)
        from src.geometry import in_ring
        for x, y, _h in duck["route"]:
            self.assertTrue(in_ring(x, y, water[0]["ring"]), (x, y))
        self.assertEqual(duck["on"], "Saltgrass")

    def test_the_goose_is_on_the_pond(self):
        goose, sc = self._one("Snow Goose", "Saltgrass", pond=True, month=9)
        pond = sc["structures"][0]
        self.assertGreater(math.hypot(goose["x"] - sc["plants"][0]["x"],
                                      goose["y"] - sc["plants"][0]["y"]), 3.0,
                           "still in the saltgrass, not on the pond 7 m away")
        self.assertLess(goose["h"], WATER_SURFACE_M, "floating, sunk to its waterline")
        self.assertLess(math.hypot(goose["x"] - pond["x"], goose["y"] - pond["y"]),
                        POND_WATER_RX * pond["size_m"])

    def test_the_label_says_what_the_size_is(self):
        crane, _sc = self._one("Sandhill Crane", "Broad-leaved Arrowhead",
                               month=9)
        self.assertEqual(crane["size"].get("what"), "wingspan")
        from src.scene_wildlife import size_sentence
        self.assertTrue(size_sentence(crane["size"]).startswith("wingspan 198 cm"),
                        size_sentence(crane["size"]))


if __name__ == "__main__":
    unittest.main()
