"""
tests/test_far_light.py — how a plant seen from a distance takes the sun (V5.35, F577).

Past about five metres a made plant is a picture of itself on a card
(``html/scene3d/15ia-handcards.js``). Until V5.35 that card asked the sun's
shadow once a plant, at its top, so with the sun low every far plant was one
bright tone from foot to tip, beside whole ones lit at their tops and dark at
their feet. What holds the mend together:

* each corner of each of a card's rows asks the shadow at eight places about
  it, spread over that much of the plant, and the card's own shade is not asked
  again for each pixel (that drew its plant's shadow on it as dark streaks);
* the leaves' gleam is that of a spread of leaves, worked out and not guessed,
  and only of those that have the sun and the eye on one side of them;
* and a bed drawn whole and as far pictures in the evening is as dark at its
  feet, by the real viewer, and as bright against the sun as from elsewhere.
"""

import json
import math
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tests._support import run_node, skip_without_node, slow  # noqa: E402
from tests.test_hand_models import _CORE, _STUBS, _THREE, _cards_code, _js  # noqa: E402


class TheSunOnACard(unittest.TestCase):

    @staticmethod
    def _shaders():
        """The card's two shaders, of a vertex shader and a fragment shader that are their hooks and nothing else."""
        return run_node(_STUBS + _cards_code() + """
Object.assign(THREE, { MeshLambertMaterial: class {}, Vector4: class {}, Vector2: class { constructor(x, y) { this.x = x; this.y = y; } } });
const flat = Array(HAND_CARD.bends).fill(0);
const mat = _hdCardMaterial({}, true, { R: 1, top: 1, over: 1, low: 0.2, spans: [[0, 1], [0, 1]], bends: [flat, flat] }, 256, '', false);
const hooks = (...names) => names.map((n) => '#include <' + n + '>').join('\\n');
const shader = { uniforms: {}, vertexShader: hooks('shadowmap_pars_vertex', 'begin_vertex', 'worldpos_vertex', 'shadowmap_vertex'),
  fragmentShader: hooks('map_pars_fragment', 'lights_lambert_pars_fragment', 'map_fragment', 'normal_fragment_maps', 'lights_fragment_begin') };
mat.onBeforeCompile(shader);
console.log(JSON.stringify({ vertex: shader.vertexShader, fragment: shader.fragmentShader, sunlit: HAND_CARD.sunlit, key: mat.customProgramCacheKey() }));""")

    def test_what_it_stands_on_is_in_the_vendored_three_js(self):
        three = _THREE.read_text(encoding="utf-8") + _CORE.read_text(encoding="utf-8")
        code = _js("15ia-handcards.js")
        hooks = set(re.findall(r"#include <(\w+)>", code))
        self.assertIn("shadowmap_pars_vertex", hooks)
        for hook in hooks:
            with self.subTest(hook):
                self.assertIn(f"#include <{hook}>", three)
        for word in ("directionalShadowMap", "directionalShadowMatrix", "directionalLightShadows", "unpackRGBAToDepth",
                     "shadowBias", "shadowIntensity", "NUM_DIR_LIGHT_SHADOWS", "USE_SHADOWMAP"):
            with self.subTest(word):
                self.assertIn(word, code)
                self.assertIn(word, three)

    @skip_without_node
    def test_the_sun_is_asked_for_at_each_corner_and_not_once_a_plant(self):
        said = self._shaders()
        vertex = said["vertex"]
        self.assertIn("vHdSun += hdSunlit( at, hdSun );", vertex)
        self.assertIn("#include <worldpos_vertex>", vertex, "the place its shadow is read at was changed here, to the plant's top")
        self.assertIn("vHdSun = 1.0;", vertex[:vertex.index("hdSunlit( at, hdSun )")], "with no shadows drawn the sun is on all of it")
        # (What keeps the sun off it reaches the light it is drawn with.)
        self.assertRegex(said["fragment"], r"hdReach = [^;]*vHdSun \*")
        # Its own shader asks, so three.js need not ask nine times for each pixel besides.
        self.assertIn("card.castShadow = card.receiveShadow = false;", _js("15ia-handcards.js"))
        self.assertIn(f'"reads":{said["sunlit"]["reads"]}', said["key"], "another setting is another program")

    @skip_without_node
    def test_the_places_it_asks_at_are_spread_over_the_corners_share_of_the_plant(self):
        """Eight places in three directions (out from the plant's middle, up and
        down, and toward the eye and away), and each third of each direction is
        asked twice at the least. Bunched together they would give a row all of
        the sun or none of it, and a line across the plant where that changes."""
        said = self._shaders()
        steps = [float(v) for v in re.search(r"fract\( 0\.5 \+ float\( k \) \* vec3\( ([^)]*) \) \)", said["vertex"]).group(1).split(",")]
        reads = said["sunlit"]["reads"]
        self.assertEqual(len(steps), 3)
        for way, step in zip(("out", "up", "toward the eye"), steps):
            at = [(0.5 + k * step) % 1 for k in range(reads)]
            with self.subTest(way):
                self.assertGreaterEqual(min(sum(1 for a in at if int(3 * a) == q) for q in range(3)), 2, at)
                self.assertAlmostEqual(sum(at) / reads, 0.5, delta=0.1)

    @staticmethod
    def _gleams(cases):
        """What the shader's own line says of each (n, m, h, k, l, v): its text, run by Node with the few words of GLSL it uses."""
        code = re.search(r"float hdGleam\([^)]*\) \{\n(.*?)\n\}", _js("15ia-handcards.js"), re.S).group(1)
        code = re.sub(r"//.*", "", code).replace("n * w + h * k", "sum( n, w, h, k )")
        code = re.sub(r"\b(?:float|vec3) ", "const ", code)
        return run_node("const { max, exp, sqrt, tanh } = Math, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], "
                        "length = (a) => sqrt(dot(a, a)), sum = (a, p, b, q) => a.map((v, i) => v * p + b[i] * q);\n"
                        "const hdGleam = (n, m, h, k, l, v) => {" + code + "};\nconsole.log(JSON.stringify("
                        + json.dumps(cases) + ".map((c) => hdGleam(...c))));")

    @skip_without_node
    def test_the_gleam_of_a_spread_of_leaves_is_what_they_show_together(self):
        """A pixel of a far plant holds leaves that face many ways. What they
        mirror together is the mean of what each would, and the shader has it in
        one line: here the line is held to the mean, leaf by leaf. It had gone by
        the way they face on the mean alone, and a far bed in low sun was without
        the pale flecks that a whole one is full of. And a leaf shows the eye the
        sun only with the two of them on one side of it: counted without that,
        as V5.35 was first pushed, a bed looked at against the evening sun was
        twice as bright as its plants."""
        def at(up, round_):
            up, round_ = math.radians(up), math.radians(round_)
            return [math.cos(up) * math.cos(round_), math.cos(up) * math.sin(round_), math.sin(up)]
        half = math.sqrt(0.5)
        lies = {"flat": [0.0, 0.0, 1.0], "half up, toward the eye": [half, 0.0, half], "upright": [1.0, 0.0, 0.0]}
        eye, cases, names = at(9, 0), [], []
        for name, n in lies.items():
            for sun in ((8, 180), (8, 150), (8, 0), (50, 180), (50, 60)):                     # (180: behind the plant)
                for m, k in ((0.4, 4.0), (0.4, 18.0), (0.8, 4.0), (0.8, 18.0)):
                    sunward = at(*sun)
                    h = [a + b for a, b in zip(sunward, eye)]
                    long = math.sqrt(sum(v * v for v in h))
                    cases.append([n, m, [v / long for v in h], k, sunward, eye])
                    names.append(f"{name}, the sun {sun[0]} up and {sun[1]} round, mean {m}, tight {k}")
        leaves = [(at(math.degrees(math.asin(-1 + (i + 0.5) / 30)), 360 * (j + 0.5) / 72)) for i in range(60) for j in range(72)]

        def by_leaves(n, m, h, k, l, v):
            """The same by adding leaves up: as many of each slope as a spread about one way holds (von Mises and Fisher's)."""
            w = m * (3 - m * m) / (1 - m * m)
            self.assertAlmostEqual(1 / math.tanh(w) - 1 / w, m, delta=0.02, msg="how tight the spread is for its mean's length")
            total = light = 0.0
            for leaf in leaves:
                dot = [sum(a * b for a, b in zip(leaf, way)) for way in (n, h, l, v)]
                many = math.exp(w * (dot[0] - 1))
                total += many
                if dot[2] > 0 and dot[3] > 0:
                    light += many * math.exp(k * (dot[1] - 1))
            return light / total

        got, out = self._gleams(cases), {}
        for name, case, line in zip(names, cases, got):
            with self.subTest(name):
                self.assertAlmostEqual(line, by_leaves(*case), delta=0.05)
                out[name] = line
        # Against the sun only what lies within a few degrees of level gleams, and it is a small part of what would by its slope.
        without = self._gleams([case[:4] + [case[2], case[2]] for case in cases])
        against = [line / full for name, line, full in zip(names, got, without) if "8 up and 180 round" in name]
        self.assertLess(max(against), 0.62)
        self.assertGreater(min(line / full for name, line, full in zip(names, got, without) if "50 up and 60" in name), 0.85)


#: A tall grass and a tall flower, each leafy to the ground: what stands in its neighbours' shade from the foot up.
BED = ("Elymus canadensis", "Monarda fistulosa")


@slow("draws a bed of each of two plants whole and as far pictures in headless Chromium, in the evening")
class ABedInTheEvening(unittest.TestCase):
    """Five by five of a plant at seven on a July evening, the sun eight degrees
    up, as a walker sees them from eight metres: whole, and as their far pictures
    (tools/hand_models/far.py). V5.34's were half as bright again as the whole
    plants at the foot of the bergamot and a quarter at the rye's."""

    @classmethod
    def setUpClass(cls):
        sys.path[:0] = [os.path.join(ROOT, "tools", "hand_models"), os.path.join(ROOT, "scripts")]
        import far
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        cls.got = far.measure(list(BED), up=(9,), around=(10, 135, "sun"), hour=19, bed=5)
        cls.rows = {sci: cls.got[sci]["rows"][0] for sci in BED if sci in cls.got}
        cls.said = {sci: far.verdict(row) for sci, row in cls.rows.items()}

    def test_the_viewer_complained_of_nothing(self):
        self.assertEqual(self.got["faults"], [])
        self.assertEqual(sorted(self.said), sorted(BED))

    def test_the_bed_is_one_that_is_lit_at_its_tops(self):
        """Or what follows says nothing."""
        for sci, row in self.rows.items():
            with self.subTest(sci):
                foot, _, top = row["light_whole"]
                self.assertGreater(top, 2 * foot)

    def test_a_far_bed_is_as_dark_at_its_feet(self):
        foot = {sci: v["foot"] for sci, v in self.said.items()}
        self.assertLess(foot["Monarda fistulosa"], 1.33, "its foot stands in the evening sun that only its top has")
        self.assertLess(sum(foot.values()) / len(foot), 1.18)
        self.assertGreater(min(foot.values()), 0.8)

    def test_and_its_tops_are_still_in_the_sun(self):
        for sci, v in self.said.items():
            with self.subTest(sci):
                self.assertGreater(v["top"], 0.8)
                self.assertLess(v["light"], 1.15)

    def test_against_the_sun_it_is_as_bright_as_from_elsewhere(self):
        """With the sun behind the bed and low, V5.35 as it was first pushed
        drew the bergamot 1.7 times as bright as it is, and a mat of strawberries
        2.3 times: pale straw where the plants are green."""
        for sci, row in self.rows.items():
            self.assertEqual(len(row["by_side"]), 3)
            for side, light in row["by_side"]:
                with self.subTest(f"{sci}, from {side:.0f}"):
                    self.assertGreater(light, 0.8)
                    self.assertLess(light, 1.2)


if __name__ == "__main__":
    unittest.main()
