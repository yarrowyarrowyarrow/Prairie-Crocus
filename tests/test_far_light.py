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
* the leaves' gleam is that of a spread of leaves, worked out and not guessed;
* and a bed drawn whole and as far pictures in the evening is as dark at its
  feet, by the real viewer.
"""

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

    @skip_without_node
    def test_the_gleam_of_a_spread_of_leaves_is_what_they_show_together(self):
        """A pixel of a far plant holds leaves that face many ways. What they
        mirror together is the mean of what each would, and the shader has it in
        one line: here the line is held to the mean, leaf by leaf. It had gone by
        the way they face on the mean alone, and a far bed in low sun was without
        the pale flecks that a whole one is full of."""
        code = re.search(r"float hdGleam\([^)]*\) \{\n(.*?)\n\}", _js("15ia-handcards.js"), re.S).group(1)
        code = code.replace("length( n * w + h * k )", "Math.sqrt( w * w + k * k + 2.0 * w * k * c )").replace("float ", "const ")
        code = re.sub(r"\b(max|exp)\(", r"Math.\1(", code)
        cases = [(m, c, k) for m in (0.2, 0.5, 0.8) for c in (-0.5, 0.3, 0.8, 1.0) for k in (5.0, 11.0, 32.0)]
        got = run_node("const hdGleam = (c, m, k) => {" + code + "};\nconsole.log(JSON.stringify("
                       + repr([list(x) for x in cases]) + ".map(([m, c, k]) => hdGleam(c, m, k))));")

        def by_leaves(m, c, k):
            """The same by adding leaves up: as many of each slope as a spread about one way holds (von Mises and Fisher's)."""
            w = m * (3 - m * m) / (1 - m * m)
            self.assertAlmostEqual(1 / math.tanh(w) - 1 / w, m, delta=0.02, msg="how tight the spread is for its mean's length")
            s, total, light = math.sqrt(max(0.0, 1 - c * c)), 0.0, 0.0
            for i in range(120):
                z = -1 + (i + 0.5) / 60
                r, many = math.sqrt(1 - z * z), math.exp(w * (z - 1))
                for j in range(72):
                    total += many
                    light += many * math.exp(k * (z * c + r * s * math.cos(math.pi * (j + 0.5) / 36) - 1))
            return light / total

        for (m, c, k), line in zip(cases, got):
            with self.subTest(mean=m, off=c, tight=k):
                self.assertAlmostEqual(line, by_leaves(m, c, k), delta=0.02)


#: A tall grass and a tall flower, each leafy to the ground: what stands in its neighbours' shade from the foot up.
BED = ("Elymus canadensis", "Monarda fistulosa")


@slow("draws a bed of each of two plants whole and as far pictures in headless Chromium, in the evening")
class ABedInTheEvening(unittest.TestCase):
    """Five by five of a plant at seven on a July evening, the sun eight degrees
    up, as a walker sees them from eight metres: whole, and as their far pictures
    (tools/hand_models/far.py). V5.34's were half as bright again as the whole
    plants at the foot of the bergamot and a fifth at the rye's."""

    @classmethod
    def setUpClass(cls):
        sys.path[:0] = [os.path.join(ROOT, "tools", "hand_models"), os.path.join(ROOT, "scripts")]
        import far
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        cls.got = far.measure(list(BED), up=(9,), around=(10, 135), hour=19, bed=5)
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


if __name__ == "__main__":
    unittest.main()
