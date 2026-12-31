"""
tests/test_seedlings.py: where a spreading plant's seedlings come up in 3D
(V5.25, F556; docs/plans/V5.25-the-five-changes.md).

What spreads fills in round itself as the years go by. For thirty releases it did
so on the front walk too, which nobody saw while sixteen plants were known to
spread. With ninety-three, the fifth picture taken had sweetgrass standing in the
public sidewalk. A place is asked for first now (``SEEDBED``,
``html/scene3d/02d-kinds.js``): the sums are run here under Node from the chunks
themselves, on a small yard.
"""

import json
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.geometry import in_ring  # noqa: E402
from tests._support import run_node, skip_without_node  # noqa: E402

_JS = pathlib.Path(__file__).resolve().parent.parent / "html" / "scene3d"


def _text(name: str) -> str:
    return (_JS / name).read_text(encoding="utf-8")


def _cut(name: str, chunk: str) -> str:
    """One function out of a chunk, as it stands there."""
    return re.search(r"^function " + name + r"\(.*?^\}", _text(chunk),
                     re.S | re.M).group(0)


def _box(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


#: A yard ten metres by eight with everything a seedling could land on: a walk
#: down one side of the bed, a pond, a shed, a chip path, and the lawn round it.
OUTLINE = _box(0, 0, 10, 8)
BED = _box(3, 1, 6, 7)
WALK, CHIPS = _box(6, 0, 7, 8), _box(3, 3.8, 6, 4.2)
POND, SHED = _box(3, 1, 4, 2), _box(5, 6, 6, 7)
NEVER = {"walk": WALK, "chips": CHIPS, "pond": POND, "shed": SHED}
YARD = {
    "ground": "quiet_lawn", "boundary": OUTLINE,
    "surfaces": [{"kind": "lawn", "ring": OUTLINE}, {"kind": "bed", "ring": BED},
                 {"kind": "gravel", "ring": WALK}, {"kind": "water", "ring": POND},
                 {"kind": "wood_chips", "ring": CHIPS}],
    "buildings": [{"kind": "building", "ring": SHED}],
}
BARE = {"ground": "quiet_lawn", "boundary": None, "surfaces": [], "buildings": []}


def _plant(pid, x, y, rate=1.0):
    return {"plant_id": pid, "x": x, "y": y, "spread_rate": rate,
            "canopy_m": 0.6, "plant_type": "groundcover"}


@skip_without_node
class TestWhereASeedlingStands(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        looks = re.search(r"const SURFACE_LOOK = \{.*?\n\};", _text("02c-site.js"), re.S).group(0)
        more = re.search(r"Object\.assign\(SURFACE_LOOK, \{.*?\n\}\);", _text("02d-kinds.js"), re.S).group(0)
        seedbed = re.search(r"^let SEEDBED = null;.*?^\}", _text("02d-kinds.js"), re.S | re.M).group(0)
        cls.viewer = "\n".join([
            "const QUALITY = 2, SITE_SHAPES = [], streetLies = (sc) => sc.walks || [];",
            looks, more,
            _cut("_inRing", "02d-kinds.js"), _cut("byMetre", "02d-kinds.js"),
            _cut("inRingOf", "02d-kinds.js"), _cut("openGround", "02c-site.js"),
            _cut("_gdLies", "02h-groundlook.js"), seedbed,
            re.search(r"^function hashPid\(.*?^\}", _text("04-quality.js") + _text("01-core.js")
                      + _text("02-plants.js"), re.S | re.M).group(0),
            "const _NO_SPREAD = [{ dx: 0, dz: 0, mul: 1 }], _GOLDEN = Math.PI * (3 - Math.sqrt(5));",
            _cut("spreadPlacements", "04-quality.js")])

    def _stand(self, scene, plants, year=25):
        """Where each plant and its seedlings stand: ``[[(x, y), …], …]``."""
        return run_node(
            self.viewer + "\nsetSeedbed(%s);\nconsole.log(JSON.stringify(%s.map((p) => "
            "spreadPlacements(p, %d).map((s) => [p.x + s.dx, p.y + s.dz]))));"
            % (json.dumps(scene), json.dumps(plants), year))

    def test_in_the_bed_and_nowhere_it_could_not(self):
        plants = [_plant(i, 3.2 + 0.3 * (i % 9), 2.1 + 0.5 * (i // 9))
                  for i in range(72)]
        plants = [p for p in plants if not any(
            in_ring(p["x"], p["y"], r) for r in NEVER.values())]
        some = 0
        for (own, *seedlings) in self._stand(YARD, plants):
            for x, y in seedlings:
                some += 1
                self.assertTrue(in_ring(x, y, BED), f"in the lawn at {x}, {y}")
                for name, ring in NEVER.items():
                    self.assertFalse(in_ring(x, y, ring), f"on the {name}")
        self.assertGreater(some, 200)          # and there are some

    def test_not_past_the_outline(self):
        """The public sidewalk is there, or a neighbour's: nobody recorded what grows."""
        yard = dict(YARD, surfaces=[{"kind": "bed", "ring": OUTLINE}], buildings=[])
        for (own, *seedlings) in self._stand(yard, [_plant(i, 0.4 + 0.5 * i, 0.3) for i in range(18)]):
            for x, y in seedlings:
                self.assertTrue(in_ring(x, y, OUTLINE), f"{x}, {y}")

    def test_beside_a_parent_in_the_lawn(self):
        """A plant set in the lawn itself has nowhere else to spread to."""
        alone = [_plant(7, 1.4, 5.0)]
        self.assertGreater(len(self._stand(YARD, alone)[0]), 6)

    def test_nothing_drawn_is_as_it_was(self):
        """No outline and no bed: all of them, the first where it was put."""
        both = [_plant(3, 0.0, 0.0), _plant(4, 2.0, 0.0, rate=0.0)]
        at = self._stand(BARE, both)
        self.assertEqual(len(at[0]), 1 + 8)     # one every three years
        self.assertEqual(at[0][0], [0.0, 0.0])
        self.assertEqual(at[1], [[2.0, 0.0]])

    def test_one_that_has_come_up_stays_where_it_is(self):
        p = [_plant(11, 4.5, 3.0)]
        young, old = (self._stand(YARD, p, year)[0] for year in (9, 25))
        self.assertEqual(young, old[:len(young)])
        self.assertGreater(len(old), len(young))

    def test_every_floor_is_kept_clear(self):
        """A kind somebody adds is asked about: nothing comes up on a hard one
        but a rock garden, which is planted."""
        kinds = run_node(
            self.viewer + "\nconsole.log(JSON.stringify(Object.keys(SURFACE_LOOK)"
            ".map((k) => [k, !!SURFACE_LOOK[k].hard, _seedNever(k), _seedMown(k)])));")
        never = {k for k, _hard, no, _mown in kinds if no}
        self.assertEqual(never, {k for k, hard, _no, _mown in kinds if hard}
                         - {"rock"} | {"water", "wood_chips"})
        self.assertEqual({k for k, _h, _n, mown in kinds if mown},
                         {"lawn", "quiet_lawn"})


if __name__ == "__main__":
    unittest.main()
