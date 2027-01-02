"""
tests/test_near_size.py — an insect is as large as it is from close by (V5.31, F571;
docs/plans/V5.31-life-size-up-close.md).

An animal as small as a bee is drawn larger than it is, or nobody on a path would see it
(V2.46, ``tests/test_creature_scale.py``). It was that large from everywhere, and since V5.30
it sits on a flower. So Python sends two sizes, and the viewer goes from the one to the other
by how far the eye is. What could go wrong, and is held here:

* **From the path nothing is another.** From three metres off all is as it was, to the bit.
* **Nobody who comes nearer sees one grow smaller**: it is always more of the picture.
* **The smallest stop at about a centimetre**, and the smaller of two stays the smaller.
* **The eye comes as near as that asks**: nearer and lower than it could, and from a little
  way off as before. How it comes to one by its name is ``tests/test_come_to_it.py``, and that
  its feet stay on the flower ``tests/test_insect_seats.py``.
* **A picture, the net, Walk and Fly** (with ``--all``, in the real viewer).
"""

import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from src import scene_wildlife as W                     # noqa: E402
from tests._support import (run_node, skip_without_node, slow,  # noqa: E402
                            viewer_function)


def _chunk(name: str) -> str:
    with open(os.path.join(ROOT, "html", "scene3d", name), encoding="utf-8") as f:
        return f.read()


def _bee(mm: float) -> dict:
    return W._size_for({"taxon": "bee"}, {"kind": "bee"}, bee_m={"body_length_mm": mm})


class TestHowLargeFromNearBy(unittest.TestCase):

    def test_its_own_size_from_a_centimetre_up(self):
        for mm in (10, 11, 15, 27, 45, 90):
            with self.subTest(mm):
                self.assertAlmostEqual(_bee(mm)["near_m"], mm / 1000, places=6)
        wings = W._size_for({"taxon": "lepidoptera"}, {"kind": "butterfly"}, lep_m={"wingspan_min_mm": 89, "wingspan_max_mm": 102})
        self.assertAlmostEqual(wings["near_m"], wings["true_m"], places=4)

    def test_the_smallest_stop_at_about_a_centimetre(self):
        """And none of two different ones is the same: a gall wasp is smaller than a mason bee."""
        drawn = [W._near_size(mm / 1000) * 1000 for mm in (2, 3, 5, 6, 8, 9, 10)]
        self.assertEqual([round(v, 1) for v in drawn], [8.2, 8.6, 9.2, 9.4, 9.7, 9.9, 10.0])
        self.assertEqual(W._near_size(0), 0)

    def test_never_larger_than_from_afar_and_never_smaller_than_it_is(self):
        was = 0
        for tenths in range(10, 1200):
            size = _bee(tenths / 10)
            self.assertLessEqual(size["near_m"], size["m"], size)
            self.assertGreaterEqual(size["near_m"], size["true_m"] - 1e-4, size)
            self.assertGreaterEqual(size["near_m"], was, size)
            was = size["near_m"]

    def test_every_insect_and_nobody_else(self):
        """A bird, a bat and a mouse are as large as they are from anywhere."""
        for kind in W._SIZE_FALLBACK_M:
            with self.subTest(kind):
                size = W._size_for({"taxon": ""}, {"kind": kind})
                self.assertEqual("near_m" in size, kind in W.INSECTS)
        self.assertLessEqual(W.INSECTS, set(W._SIZE_FALLBACK_M))

    def test_a_crowd_comes_down_to_its_own_size(self):
        """Six aphids are over a centimetre across together."""
        from src import fauna_body_plan
        app = fauna_body_plan.insect_appearance("bug", "Macrosiphum albifrons")
        size = W._size_for({"taxon": "insect", "scientific_name": "Macrosiphum albifrons"}, app)
        self.assertEqual(size["near_m"], size["true_m"])
        self.assertLess(size["near_m"], 0.005)

    def test_the_viewer_means_the_same_animals(self):
        said = re.search(r"^const INSECT_KINDS = new Set\(\[(.*?)\]\)", _chunk("16-editing.js") + _chunk("07-wildlife.js"), re.S | re.M)
        self.assertEqual(set(re.findall(r"'(\w+)'", said.group(1))), W.INSECTS)

    def test_what_is_said_of_it(self):
        size = _bee(10)
        self.assertEqual(W.size_sentence(size), "10 mm, shown 3× life size so you can see it")
        self.assertEqual(W.size_sentence(size, size["near_m"]), "10 mm, shown life size")
        self.assertEqual(W.size_sentence(_bee(6), _bee(6)["near_m"]), "6 mm, shown 1.6× life size so you can see it")


@skip_without_node
class TestFromAfarAndFromNear(unittest.TestCase):
    """The viewer's two rules, run under Node word for word."""

    @classmethod
    def setUpClass(cls):
        sizes = [_bee(mm) for mm in (2, 5, 10, 15, 27, 75)] + [W._size_for({"taxon": "bird"}, {"kind": "bird"}, bird_m={"wingspan_mm": 203})]
        comes = re.search(r"^const CRITTER_COMES = .*?;", _chunk("07-wildlife.js"), re.M).group(0)
        cls.sizes, cls.out = sizes, run_node("""
let CRITTER_LIFE_SIZE = false; const controls = {};
%s
%s
%s
const sizes = %s, FAR = [1e9, 50, 3, 2.999, 2, 1.4, 1, 0.7, 0.5, 0.3, 0.1, 0.01], out = { comes: CRITTER_COMES, far: FAR, at: sizes.map((s) => FAR.map((f) => critterSizeAt(s, f))) };
// In the picture: how many dots, from every centimetre of the way.
out.grows = sizes.map((s) => { let worst = Infinity; for (let f = 400; f > 2; f--) worst = Math.min(worst, critterSizeAt(s, f / 100 - 0.01) / (f / 100 - 0.01) - critterSizeAt(s, f / 100) / (f / 100)); return worst; });
out.steps = sizes.map((s) => { let most = 0; for (let f = 400; f > 2; f--) most = Math.max(most, critterSizeAt(s, f / 100) / critterSizeAt(s, f / 100 - 0.01)); return most; });
out.old = critterSizeAt({ m: 0.034, true_m: 0.011, boost: 3.1 }, 0.2);
CRITTER_LIFE_SIZE = true; out.fly = sizes.map((s) => critterSizeAt(s, 50));
out.eye = [0.02, 0.1, 0.25, 0.5, 0.75, 3, 90].map((f) => [eyeSees(f), eyeStands(f)]);
console.log(JSON.stringify(out));
""" % (comes, viewer_function("critterSizeAt", "07-wildlife.js"), viewer_function("eyeSees", "01-core.js"), json.dumps(sizes)))

    def test_from_the_path_nothing_changed(self):
        for size, at in zip(self.sizes, self.out["at"]):
            self.assertEqual(at[:3], [size["m"]] * 3)
            self.assertAlmostEqual(at[3], size["m"], places=4)

    def test_from_half_a_metre_it_is_as_large_as_it_is(self):
        for size, at in zip(self.sizes, self.out["at"]):
            for v in at[8:]:
                self.assertAlmostEqual(v, size.get("near_m", size["m"]), places=9)
        self.assertEqual(self.out["comes"], {"from": 3, "to": 0.5})

    def test_it_is_more_of_the_picture_the_nearer_one_comes(self):
        for size, grows, step in zip(self.sizes, self.out["grows"], self.out["steps"]):
            with self.subTest(size["true_m"]):
                self.assertGreater(grows, 0, "it grew smaller while somebody came nearer")
                self.assertLess(step, 1.02, "it changed by a jerk")

    def test_who_says_nothing_of_it_stays(self):
        self.assertEqual(self.out["old"], 0.034)
        self.assertEqual(self.out["at"][-1], [self.sizes[-1]["m"]] * len(self.out["far"]))

    def test_an_insects_own_eyes_see_life_size(self):
        """In Fly everything has been at its own size since V2.46."""
        self.assertEqual(self.out["fly"], [s["true_m"] for s in self.sizes])

    def test_how_near_and_how_low_the_eye_comes(self):
        """Half a metre over the ground and nothing nearer than ten centimetres, as it was, but for who looks at a thing close by."""
        eye = self.out["eye"]
        for got, want in zip(eye, ((0.01, 0.062), (0.02, 0.11), (0.05, 0.2), (0.1, 0.35), (0.1, 0.5), (0.1, 0.5), (0.1, 0.5))):
            for g, w in zip(got, want):
                self.assertAlmostEqual(g, w, places=9)


_LIVE = """
permaSetQuality(1); permaAdaptHold(); renderer.setAnimationLoop(null);
const sc = await get('near'); permaSetScene(sc); await until(() => permaModelsReady(), 'its plants');
permaSetWildlife(sc.animals, null); const out = {}, V = (...a) => new THREE.Vector3(...a); let t = performance.now() + 1e6;
const frame = () => { t += 33; windUniforms.uTime.value = t / 1000; if (!walkMode && !beeMode) { controls.update(); keepAboveGround(); eyeRange(); } animateWildlife(t); stepTweens(t); };
const begin = addTween; addTween = (ms, step, done) => { begin(ms, step, done); _tweens[_tweens.length - 1].t0 = t; };
const says = () => wildlifeCritters.map((c) => ({ drawn: drawnSizeOf(c.obj), has: _extentAlong(c.obj, c.obj.userData.lifeSize.axis), size: c.obj.userData.lifeSize, says: c.obj.userData.critterInfo.size }));
const from = (c, far) => { const p = c.obj.position; camera.position.copy(p).add(V(0.3, 0.8, 0.5).normalize().multiplyScalar(far)); controls.target.copy(p); camera.updateMatrixWorld(); };
const street = () => { permaShowView('street'); frame(); frame(); };
street(); out.street = { all: says(), near: camera.near };
// Two bees of one make: one from near by, the other is as far off as it was.
const [a, b] = wildlifeCritters, still = (o) => { o.goes.left = 1e9; }; still(a); still(b); from(a, 0.3); frame(); out.near = { all: says(), near: camera.near, far: camera.position.distanceTo(a.obj.position), b: camera.position.distanceTo(b.obj.position), shared: a.obj.userData.metre === b.obj.userData.metre };
street(); out.again = { all: says(), near: camera.near };
// In the air it has a shadow under it, which is as much smaller as it is.
{ const c = b, sh = () => c.shadow.scale.x / drawnSizeOf(c.obj), up = () => { _goesUp(c, c.goes); c.goes.hang = 9; }; up(); frame(); const afar = [sh(), drawnSizeOf(c.obj)]; from(c, 0.3); up(); frame(); out.shadow = [afar, [sh(), drawnSizeOf(c.obj)]]; }
// A picture: nobody drew a frame from there, and it is as large in it as from there, and as near to be seen.
street(); still(a); from(a, 0.3); permaSnapshot({ width: 120, height: 80, pixelRatio: 1 }); out.picture = { all: says(), near: camera.near };
// The net: it grows small on its way into it, also while somebody comes nearer, and after that it is as large as from where they are.
street(); still(a); { let done = false; animateCatch(a.obj, () => { done = true; }); const way = []; for (let i = 0; i < 90 && !done; i++) { if (i === 8) from(a, 0.3); frame(); way.push(a.obj.scale.length()); } frame(); out.net = { done, least: Math.min(...way), first: way[0], grew: way.slice(1, -1).some((v, i) => v > way[i] + 1e-9), after: says()[0], caught: a.obj.userData.caught }; }
// Walk has the range that it had, and so has Look when he is done.
from(b, 0.2); frame(); const low = camera.near; permaSetWalkMode(true); frame(); out.walk = [low, camera.near]; permaSetWalkMode(false); street(); out.look = camera.near;
return out;
"""


@slow("a yard in the real viewer, drawn in software")
class TestInTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import render_yard as ry
        from src.bird_body_plan import appearance
        from tests.test_figures import _as_told
        from tests.test_quick_scene import _BUILT, _PAGE
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        ry.use_throwaway_database()
        from src.db.plants import get_all_plants
        from src.permadesign_api import Project
        kinds = {p["common_name"]: p for p in get_all_plants()}
        lat, lng, north, east = ry.LAT0, ry.LNG0, 1 / ry.KY, 1 / ry.KX
        corner = lambda e, n: (lat + n * north, lng + e * east)                                     # noqa: E731
        design = Project.create("near", boundary=[corner(-6, -8), corner(6, -8), corner(6, 8), corner(-6, 8)])
        for e in (-4, 4):
            design.place_plant(kinds["Wild Bergamot"]["id"], *corner(e, 0))
        scene = ry.scene(design.as_dict(), 5, 7, 13)
        plants, animals = scene["plants"], []
        bee, bird = _as_told("bee", "Agapostemon virescens", 0)[:2], ("bird", appearance("Black-capped Chickadee", "Poecile atricapillus"))
        for n, ((kind, app), plant) in enumerate(zip((bee, bee, bird), (plants[0], plants[1], plants[1]))):
            size = _bee(10) if kind == "bee" else W._size_for({"taxon": "bird"}, {"kind": "bird"}, bird_m={"wingspan_mm": 203})
            route = [[plant["x"], plant["y"], round(plant["height_m"] * 0.9, 2)]]
            animals.append({"kind": kind, "app": app, "size": size, "name": f"{n} {kind}", "on": plant["common_name"], "on_id": plant["plant_id"], "rel": "nectar", "seed": 1000 + 77 * n,
                            "x": route[0][0], "y": route[0][1], "h": route[0][2], "route": route, "stops": [{"id": plant["plant_id"], "name": plant["common_name"], "rel": "nectar"}]})
        scene["animals"] = animals
        srv = ry.Server({"/__yard/near.json": scene, "/__yard/near.js": (_BUILT + _LIVE).encode(), "/__near.html": (_PAGE % ("", "near")).encode()})
        try:
            cls.said = ry.run_live(srv, "__near.html")
        finally:
            srv.stop()
        cls.got, cls.reports = cls.said.get("out") or {}, srv.csp_reports

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors"), self.reports), (None, [], []))

    def is_drawn(self, row: dict, m: float):
        """By what it says of itself, by its own points, and in words."""
        self.assertAlmostEqual(row["drawn"], m, places=6)
        if "near_m" in row["size"]:                                                                 # (a bird beats its wings: its points are another box in each frame)
            self.assertAlmostEqual(row["has"], m, delta=0.02 * m)
        self.assertEqual(row["says"], W.size_sentence(row["size"], m))

    def test_from_the_street_as_it_was(self):
        for when in ("street", "again"):
            with self.subTest(when):
                self.assertAlmostEqual(self.got[when]["near"], 0.1, places=6)
                for row in self.got[when]["all"]:
                    self.is_drawn(row, row["size"]["m"])

    def test_the_near_one_and_not_the_other_of_its_make(self):
        got = self.got["near"]
        a, b, bird = got["all"]
        self.assertTrue(got["shared"], "they are no copies of one figure: this proves nothing")
        self.assertLess(got["far"], 0.5)
        self.assertGreater(got["b"], 3)
        self.is_drawn(a, a["size"]["near_m"])
        self.is_drawn(b, b["size"]["m"])
        self.is_drawn(bird, bird["size"]["m"])
        self.assertAlmostEqual(got["near"], 0.2 * got["far"], delta=0.005)

    def test_its_shadow_goes_with_it(self):
        afar, near = self.got["shadow"]
        self.assertLess(near[1], 0.5 * afar[1], "it is as large as from afar: this proves nothing")
        self.assertGreater(afar[0], 0)
        self.assertAlmostEqual(near[0], afar[0], places=6)

    def test_in_a_picture(self):
        got = self.got["picture"]
        self.is_drawn(got["all"][0], got["all"][0]["size"]["near_m"])
        self.assertLess(got["near"], 0.07)

    def test_into_the_net_and_back(self):
        net = self.got["net"]
        self.assertTrue(net["done"])
        self.assertFalse(net["caught"])
        self.assertLess(net["least"], 0.15 * net["first"], "it was not seen to go into the net")      # (from near by it is 0.3 of what it is from afar)
        self.assertFalse(net["grew"])
        self.is_drawn(net["after"], net["after"]["size"]["near_m"])

    def test_walk_sees_as_it_did(self):
        low, walks = self.got["walk"]
        self.assertLess(low, 0.06)
        self.assertAlmostEqual(walks, 0.1, places=6)
        self.assertAlmostEqual(self.got["look"], 0.1, places=6)


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()
