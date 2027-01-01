"""
tests/test_patches.py — a plant that spreads fills its own circle in 3D (V5.32, F572;
docs/plans/V5.32-beds-that-look-full.md).

The plan counts all of the circle that a strawberry spreads over as covered, and the 3D
had one strawberry in the middle of it. ``html/scene3d/15ie-patch.js`` stands the rest of
them, and its rules are run here under Node word for word: how many they are, held to what
the models hide of the ground (``tools/hand_models/patches.py``), where they may stand, how
one goes on to the next year, what shade they give, and that whatever is done to a plant is
done to all of it. What a yard of them looks like is the plan's.
"""

import json
import math
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
for _p in (ROOT, ROOT / "tools" / "hand_models"):
    sys.path.insert(0, str(_p))

import patches  # noqa: E402
from src.geometry import in_ring  # noqa: E402
from tests._support import run_node, skip_without_node, viewer_function  # noqa: E402

_S3D = ROOT / "html" / "scene3d"


def _js(name):
    return (_S3D / name).read_text(encoding="utf-8")


#: The chunk and the little of the viewer that it asks.
_VIEWER = "\n".join([
    "var SEEDBED = null, lastTerrain = null, plantsGroup = { children: [] }; const terrainHeightAt = () => 0;",
    "const _NO_SPREAD = [{ dx: 0, dz: 0, mul: 1 }], _GOLDEN = Math.PI * (3 - Math.sqrt(5));",
    viewer_function("standing", "01-core.js"),
    re.search(r"^function takesRoom.*$", _js("01-core.js"), re.M).group(0),
    viewer_function("hashPid", "01-core.js"), viewer_function("indHash", "04-quality.js"),
    viewer_function("spreadPlacements", "04-quality.js"),
    _js("15ie-patch.js").replace("if (typeof module !== 'undefined')", "if (false)")])


def _run(code):
    return run_node(_VIEWER + "\n" + code)


def _plant(species, x=0.0, y=0.0, **more):
    """One as the scene lists it: fully spread unless told."""
    return dict({"plant_id": 7, "species": species, "x": x, "y": y, "height_m": 0.3, "canopy_m": 0.45 * 1.3,
                 "mature_canopy_m": 0.45, "spread_rate": 0.3, "spread_factor": 1.3, "patch": 1.0,
                 "plant_type": "wildflower"}, **more)


MAT, SEEDS = "fragaria virginiana", "gaillardia aristata"


@skip_without_node
class HowManyTheyAre(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.got = patches.found()
        cls.said = patches.table()

    def test_the_table_is_what_the_models_hide(self):
        """Each kind that spreads, built again and looked at from above. Where
        a number is on the edge between two, either is right."""
        for key, row in self.got.items():
            with self.subTest(key):
                kind, n = self.said.get(key, [row["kind"], 1])
                self.assertEqual(kind, row["kind"])
                fits = {max(1, min(patches.MOST, math.ceil(row["many"] + d))) for d in (-0.1, 0, 0.1)}
                self.assertIn(n, fits, "run python tools/hand_models/patches.py --write")
        self.assertEqual(set(self.said) - set(self.got), set(), "no such plant spreads, or none is made by hand")

    def test_the_tool_writes_what_is_there(self):
        """Word for word, so that running it is no change of its own."""
        now = {k: {"kind": kind, "n": n} for k, (kind, n) in self.said.items()}
        self.assertEqual(patches.written(now), patches.CHUNK.read_text(encoding="utf-8"))

    def test_a_patch_hides_what_was_wanted(self):
        """The sum behind it, looked at: the plant and its shoots set down on a
        sheet as round spots as dense as the model, and counted."""
        import random
        far = []
        for key in (MAT, SEEDS, "galium boreale", "monarda fistulosa", "matteuccia struthiopteris"):
            row = self.got[key]
            full = row["width"] * {"fragaria virginiana": 1.3, "gaillardia aristata": 1.6, "galium boreale": 2.0,
                                   "monarda fistulosa": 1.3, "matteuccia struthiopteris": 2.0}[key]
            least, more = patches.sizes_of(row["height"], row["kind"])
            any_ = random.Random(key)
            bare = 1.0
            for k in range(row["n"]):
                m = least + more * any_.random() if k else 1.0
                bare *= 1 - row["hides"] * (m * row["width"] / full) ** 2
            far.append((1 - bare) - patches.wanted(row["height"], row["kind"]))
        self.assertTrue(all(-0.12 < d < 0.2 for d in far), far)

    def test_no_more_than_a_yard_can_carry(self):
        self.assertLessEqual(max(n for _, n in self.said.values()), patches.MOST)
        self.assertGreater(min(n for _, n in self.said.values()), 1, "one is no patch, and needs no row")

    def test_who_is_in_it_is_who_spreads(self):
        """No crocus, no shrub, nothing of the water."""
        from src.scene3d import patch_share
        rows = {" ".join(r["scientific_name"].split()[:2]).lower(): r for r in json.loads(
            (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
        for key in self.said:
            self.assertEqual(patch_share(rows[key], 0), 1.0, key)
        self.assertNotIn("anemone patens", self.said)


@skip_without_node
class WhereTheyStand(unittest.TestCase):

    def _of(self, plants, code="null"):
        """The shoots of each, in metres of the yard, after ``code``."""
        return _run("const all = %s; %s; const feet = patchFeet(all);\n"
                    "console.log(JSON.stringify(all.map((p) => patchPlacements(p, feet).map((s) => "
                    "Object.assign({ at: [p.x + s.dx, p.y + s.dz] }, s)))));" % (json.dumps(plants), code))

    def test_all_round_it_and_inside_its_own_circle(self):
        for species, rate in ((MAT, 0.3), (SEEDS, 0.6), ("galium boreale", 1.0)):
            with self.subTest(species):
                got = self._of([_plant(species, 3, -2, spread_rate=rate)])[0]
                self.assertEqual(len(got), patches.table()[species][1] - 1)
                off = [math.hypot(s["dx"], s["dz"]) for s in got]
                full = 0.45 * (1 + rate) / 2
                # A foot where its leaves reach the circle's edge, and not past it.
                self.assertLess(max(off), full - 0.2 * 0.45)
                self.assertGreater(max(off), 0.5 * full)
                turns = sorted(math.atan2(s["dz"], s["dx"]) for s in got)
                gaps = [b - a for a, b in zip(turns, turns[1:] + [turns[0] + 2 * math.pi])]
                self.assertLess(max(gaps), 1.5, "nothing on one side of it")

    def test_as_large_as_what_fills_it(self):
        got = self._of([_plant(MAT), _plant(SEEDS, 9, 9)])
        for shoots, (least, most) in zip(got, ((0.8, 1.0), (0.6, 0.95))):
            sizes = [s["mul"] for s in shoots]
            self.assertTrue(all(least <= m <= most for m in sizes), sizes)
            self.assertGreater(max(sizes) - min(sizes), 0.4 * (most - least), "all of a size")

    def test_a_tall_one_is_a_dome(self):
        """The shoots farthest out are the last to have come up, and the shorter for it: with
        all of one height a clump of goldenrod stood in the prairie like a piece of hedge."""
        key, half = "solidago altissima", patches.tall()
        self.assertIn(key, patches.table())
        plants = [_plant(key, 9 * i, 0, mature_height_m=h, mature_canopy_m=0.9, spread_rate=1.0)
                  for i, h in enumerate((1.5, half, half - 0.05))]
        for i, shoots in enumerate(self._of(plants)):
            shoots.sort(key=lambda s: math.hypot(s["dx"], s["dz"]))
            third = len(shoots) // 3
            within, rim = (sum(s["mul"] for s in some) / third for some in (shoots[:third], shoots[-third:]))
            if i < 2:
                self.assertGreater(within - rim, 0.15)
                self.assertTrue(0.6 <= rim < 0.75 and within < 1, (within, rim))
            else:
                self.assertLess(abs(within - rim), 0.1)
        # Seedlings are of every size wherever they stand, however tall the kind.
        self.assertEqual(patches.sizes_of(1.5, "seeds"), patches.shoot_sizes()["seeds"])
        self.assertEqual(patches.sizes_of(half, "creeps"), patches.shoot_sizes()["domes"])
        self.assertEqual(patches.sizes_of(half - 0.01, "creeps"), patches.shoot_sizes()["creeps"])

    def test_as_many_as_have_come_up_and_each_stays_where_it_is(self):
        def at(share):
            return [s["at"] for s in self._of([_plant(MAT, 1, 1, patch=share)])[0]]
        first, some, all_ = at(0), at(0.5), at(1)
        self.assertEqual((len(first), len(some), len(all_)), (0, 5, 10))
        self.assertEqual(all_[:5], some)

    def test_its_width_this_year_does_not_move_them(self):
        """They stand by the width that the kind grows to: one that came up in
        its third summer is at the same place in its tenth."""
        small = self._of([_plant(MAT, 1, 1, canopy_m=0.2)])[0]
        self.assertEqual([s["at"] for s in small], [s["at"] for s in self._of([_plant(MAT, 1, 1)])[0]])

    def test_two_patches_meet_and_do_not_stand_in_one_another(self):
        """A shoot is nearer to its own plant than to any other that was put in,
        so a press on it finds the plant it belongs to."""
        for apart, least, most in ((0.45, 1.0, 1.0), (0.22, 0.2, 0.7)):
            plants = [_plant(MAT, apart * (i % 6), apart * (i // 6), plant_id=7 + i % 2) for i in range(36)]
            some = 0
            for shoots in self._of(plants):
                for s in shoots:
                    some += 1
                    nearest = min(math.hypot(q["x"] - s["at"][0], q["y"] - s["at"][1]) for q in plants)
                    self.assertAlmostEqual(math.hypot(s["dx"], s["dz"]), nearest, places=9)
            # As far apart as they are planted each has all of its own; closer, no more than there is room for.
            self.assertTrue(least <= some / 360 <= most, (apart, some))

    def test_one_that_is_gone_or_dead_leaves_its_ground(self):
        pair = [_plant(MAT, 0, 0), _plant(MAT, 0.25, 0)]
        beside = len(self._of(pair)[0])
        alone = len(self._of([pair[0], dict(pair[1], gone="shade")])[0])
        self.assertGreater(alone, beside)
        # One that is on its way takes its room before it is there (V4.93).
        self.assertEqual(len(self._of([pair[0], dict(pair[1], gone="coming")])[0]), beside)

    def test_only_where_a_seedling_may(self):
        """SEEDBED's rule (tests/test_seedlings.py): not on the walk, and not in the
        lawn from a bed. One that has no room is left out, not put elsewhere."""
        bed = [[0, 0], [2, 0], [2, 1], [0, 1]]
        edge = [_plant(MAT, 0.05, 0.5), _plant(MAT, 1, 0.5)]
        got = self._of(edge, "SEEDBED = () => (x, y) => x > 0 && x < 2 && y > 0 && y < 1")
        self.assertEqual(len(got[1]), 10)
        self.assertTrue(0 < len(got[0]) < 8, len(got[0]))
        for s in got[0] + got[1]:
            self.assertTrue(in_ring(*s["at"], bed))
        free = {tuple(s["at"]) for s in self._of(edge[:1])[0]}
        self.assertTrue({tuple(s["at"]) for s in got[0]} <= free)

    def test_who_does_not_spread_and_who_is_not_known_stays_one(self):
        got = self._of([_plant("anemone patens"), _plant("", 5, 5), _plant(MAT, 9, 9, patch=0),
                        {k: v for k, v in _plant(MAT, 20, 20).items() if k != "patch"}])
        self.assertEqual(got, [[], [], [], []])


@skip_without_node
class AllThatStands(unittest.TestCase):

    def test_the_planted_and_the_young_ones_first_and_then_the_shoots_from_within(self):
        """What throws a shadow is the first so many of them."""
        plants = [_plant(MAT, 3 * i, 0, patch=s) for i, s in enumerate((1, 0.3, 1))]
        got = _run("const all = %s; console.log(JSON.stringify([patchBodies(all, 12, patchFeet(all)), "
                   "all.map((p) => spreadPlacements(p, 12).length)]));" % json.dumps(plants))
        bodies, young = got
        ks = [b["k"] for b in bodies]
        self.assertEqual(ks.count(0), 3)
        self.assertEqual(ks.count(-1), sum(young) - 3)
        self.assertGreater(ks.count(-1), 0)
        self.assertTrue(all(k <= 0 for k in ks[:sum(young)]))
        self.assertEqual(ks[sum(young):], sorted(ks[sum(young):]))
        self.assertEqual(ks.count(1), 3)
        self.assertEqual(ks.count(10), 2)
        for b in bodies:
            if b["k"] == 0:
                self.assertEqual((b["dx"], b["dz"], b["mul"], b["turn"]), (0, 0, 1, 0))

    def test_which_throw_a_shadow_goes_by_all_of_the_yard(self):
        """A yard of a home: all. A garden of thousands: the innermost of each,
        as many as the sum allows, and the same whoever is on its way yet."""
        def casts(n, **more):
            plants = [_plant(MAT, 2 * i, 0, **more) for i in range(n)]
            return _run("console.log(JSON.stringify([patchCasts(%s), PATCH.casts]));" % json.dumps(plants))
        self.assertEqual(casts(200)[0], 10)
        few, most = casts(1000)
        self.assertEqual(few, most // 1000)
        self.assertEqual(casts(1000, gone="coming")[0], few)
        self.assertEqual(casts(1000, gone="shade")[0], 0)
        self.assertEqual(casts(most + 1)[0], 0)

    def test_only_those_are_in_the_shadows_and_all_in_the_picture(self):
        """three.js asks a mesh before it draws it into the shadows and after."""
        got = _run("""
          const mesh = { count: 90 }, seen = [];
          castsFirst(mesh, 40);
          for (let i = 0; i < 2; i++) { mesh.onBeforeShadow(); seen.push(mesh.count); mesh.onAfterShadow(); seen.push(mesh.count); }
          const small = { count: 12 }; castsFirst(small, 40); small.onBeforeShadow(); seen.push(small.count);
          console.log(JSON.stringify(seen));""")
        self.assertEqual(got, [40, 90, 40, 90, 12])

    def test_the_viewer_calls_them_there(self):
        """The two names are three.js's own."""
        three = (ROOT / "html" / "vendor" / "three" / "three.module.js").read_text(encoding="utf-8")
        at = three.index("object.onBeforeShadow( renderer")
        drawn = three.index("renderer.renderBufferDirect( shadowCamera", at)
        self.assertLess(drawn, three.index("object.onAfterShadow( renderer", drawn))
        self.assertIn("renderer.renderInstances( drawStart, drawCount, object.count )", three)


@skip_without_node
class ItIsOnePlant(unittest.TestCase):

    _THREE = """
const M = function () { this.elements = new Float64Array(16); };
M.prototype.fromArray = function (a, o) { for (let i = 0; i < 16; i++) this.elements[i] = a[o + i]; return this; };
const mesh = (own, shoot, a) => ({ isInstancedMesh: true, count: own.length, userData: { pickId: [...own].map(() => 7), own, shoot },
  instanceMatrix: { array: a }, getMatrixAt(i, m) { m.at = i; }, setMatrixAt(i, m) { this.set = (this.set || []).concat(i); } });
"""

    def test_a_press_on_any_of_it_takes_out_all_of_it(self):
        """Its leaves, its flowers and its far picture, and nobody else's."""
        got = _run(self._THREE + """
          const own = Int32Array.from([4, 9, 4, 4, 9]), shoot = Int8Array.from([0, 0, -1, 1, 1]);
          const leaf = mesh(own, shoot), pig = mesh(own, shoot), other = mesh(Int32Array.from([4]), Int8Array.from([0]));
          plantsGroup.children = [leaf, other, pig, { userData: {} }];
          const say = (got) => got && got.map((b) => [plantsGroup.children.indexOf(b.mesh), b.i]);
          console.log(JSON.stringify([say(patchOf(pig, 3)), say(patchOf(leaf, 1)), patchOf(leaf, 2), patchOf({ userData: {} }, 0)]));""")
        self.assertEqual(got[0], [[0, 0], [2, 0], [0, 3], [2, 3]])
        self.assertEqual(got[1], [[0, 1], [2, 1], [0, 4], [2, 4]])
        self.assertEqual(got[2:], [None, None], "a young one that nobody put in, and a plant that is not made by hand")

    def test_whichever_shoot_is_pressed_it_is_its_own_plant_that_is_named(self):
        """``plantPressed`` goes by the nearest that was planted, and no shoot
        stands nearer to another: here in three mats that have met."""
        three = [_plant(MAT, 0, 0), _plant(MAT, 0.35, 0.1), _plant(MAT, 0.1, 0.4)]
        foot = ("const _footM = {}, _foot = { setFromMatrixPosition(m) { this.x = m.at[0]; this.z = m.at[1]; return this; }, applyMatrix4() { return this; } };\n")
        got = _run(foot + viewer_function("nearestPlanting", "05b-grow.js") + "\n" + viewer_function("plantPressed", "16-editing.js") + """
          const lastSceneObj = { year: 12, plants: %s }, all = lastSceneObj.plants;
          const press = (x, y) => { const p = plantPressed({ type: 'plant', key: 7, nth: 0, mesh: { getMatrixAt: (_, m) => { m.at = [x, -y]; } } }); return [p.x, p.y, !!p.recruit]; };
          console.log(JSON.stringify(patchBodies(all, 12, patchFeet(all)).map((b) => { const p = all[b.nth]; return [b.k, [p.x, p.y], press(p.x + b.dx, p.y + b.dz)]; })));""" % json.dumps(three))
        shoots = [r for r in got if r[0] >= 0]
        self.assertGreater(len(shoots), 20)
        self.assertEqual([r for r in shoots if r[2] != r[1] + [False]], [])
        young = [r for r in got if r[0] < 0]
        self.assertTrue(young and all(r[2][2] for r in young), "one that nobody put in is told apart as it was")

    def test_the_pull_lifts_what_patchOf_says(self):
        anim = _js("17-anim.js")
        self.assertIn("patchOf(mesh, instanceId)", anim)
        self.assertIn("for (const b of all) {", anim)

    def test_whose_each_is_is_asked_of_the_mesh(self):
        """Not looked for: a shoot of one may stand nearer to the foot of another
        of its kind than its leaves are to its own."""
        grow = _js("05b-grow.js")
        got = run_node("const window = {}; const THREE = { Matrix4: function () {}, Vector3: function () {} };\n" + grow
                       + "const own = Int32Array.from([2, 0]); let asked = 0;\n"
                         "const got = _plantingsOf({ count: 2, userData: { own } }, () => { asked++; });\n"
                         "console.log(JSON.stringify([got === own, asked]));")
        self.assertEqual(got, [True, 0])

    def test_each_shoot_leans_about_its_own_foot(self):
        """He walks past the edge of a mat: what he brushes leans, and the far
        side of the same plant stands."""
        brush = _js("20c-brush.js")
        part = brush[brush.index("const BRUSH = {"):brush.index("// `mesh` is drawn from now on")]
        vec = ("const THREE = { Matrix4: M, Vector3: function () {} };\n"
               "M.prototype.identity = function () { return this; };\n")
        got = _run(self._THREE + vec + part + """
          const a = new Float32Array(48); for (let i = 0; i < 3; i++) { a[16 * i + 12] = [5, 5.5, 4.5][i]; a[16 * i + 13] = 0.1 * i; a[16 * i + 14] = -2; }
          const own = Int32Array.from([1, 1, 1]), shoot = Int8Array.from([0, 1, 2]), leaf = mesh(own, shoot, a), pig = mesh(own, shoot, a);
          var lastSceneObj = { plants: [{ plant_id: 3, x: 0, y: 0, height_m: 9 }, { plant_id: 7, common_name: 'Mat', x: 5, y: 2, height_m: 0.2, canopy_m: 1.3, spread_factor: 1.3, patch: 1 }] };
          plantsGroup = { updateMatrixWorld() {}, traverse(f) { f(leaf); f(pig); } };
          const B = _brushIndex(), lean = B.plants.map((e) => leanWanted(e.p, 6, 2));
          console.log(JSON.stringify([B.plants.map((e) => [e.p.common_name, e.p.x, e.p.y, e.p.canopy_m, e.gy, e.inst.length]), lean.map((l) => Math.hypot(l.x, l.y) > 0), B.meshes.size]));""")
        self.assertEqual([r[0] for r in got[0]], ["Mat"] * 3)
        self.assertEqual([r[1:4] for r in got[0]], [[5, 2, 1], [5.5, 2, 1], [4.5, 2, 1]])
        self.assertEqual([round(r[4], 3) for r in got[0]], [0, 0.1, 0.2])
        self.assertEqual([r[5] for r in got[0]], [2, 2, 2])
        self.assertEqual(got[1], [False, True, False])
        self.assertEqual(got[2], 2)


@skip_without_node
class ItsShade(unittest.TestCase):

    def test_how_much_more_of_it_there_is(self):
        got = _run("console.log(JSON.stringify(%s.map(patchThick)));" % json.dumps([
            _plant("anemone patens", spread_rate=0, spread_factor=1, patch=0), _plant(MAT), _plant(MAT, patch=0, spread_factor=1),
            _plant(MAT, spread_factor=1, canopy_m=0.45)]))
        self.assertEqual(got[0], {"beside": 1, "within": 0})
        self.assertAlmostEqual(got[1]["beside"], 11 / 1.69, places=6)
        self.assertAlmostEqual(got[1]["within"], 11 / 1.69 - 1, places=6)
        self.assertEqual(got[2], {"beside": 1, "within": 0}, "its first summer: it is one plant")
        self.assertEqual(got[3], got[1], "year 0, when it is grown and the plan's circle is not widened")

    def test_its_own_shoots_shade_its_feet_and_not_its_tops(self):
        from tests.test_leaf_face import _DEPTH
        got = run_node(_DEPTH + _js("15ib-handdepth.js") + """
const herb = (x) => ({ x, y: 0, height_m: 0.3, canopy_m: 0.6, plant_type: 'wildflower' });
const me = herb(0), other = herb(0.5), patch = (p) => (p === me ? { beside: 6, within: 5 } : { beside: 1, within: 0 });
const one = handCrowds([me], 7), all = handCrowds([me], 7, patch), by = handCrowds([me, other], 7), beside = handCrowds([me, other], 7, patch);
console.log(JSON.stringify({ one: one(me, 0, 0, 0.3), middle: all(me, 0, 0, 0.3), edge: all(me, 0.3, 0, 0.3),
  by: by(other, 0.5, 0, 0.3), beside: beside(other, 0.5, 0, 0.3), none: handCrowds([me], 7, () => ({ beside: 1, within: 0 }))(me, 0, 0, 0.3) }));""")
        self.assertEqual(got["one"], [0, 0])
        self.assertEqual(got["none"], [0, 0])
        self.assertGreater(got["middle"][0], 0.15)
        self.assertTrue(0 < got["edge"][0] < got["middle"][0], got)
        self.assertEqual((got["middle"][1], got["edge"][1]), (0, 0), "they are all about as tall")
        self.assertGreater(got["beside"][0], 1.5 * got["by"][0], "a patch is denser to what stands beside it")


if __name__ == "__main__":
    unittest.main()
