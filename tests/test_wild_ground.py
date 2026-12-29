"""
tests/test_wild_ground.py — the ground of the seven wild landscapes, and the
land past them (V5.14, F482; docs/plans/V5.14-the-ground-of-a-wild-landscape.md).

The owner, 28 December 2026: "Do the wild landscapes". ``src/wild_ground.py``
says what each is made of, ``html/scene3d/02v-wildsquares.js`` and
``02w-wildwalk.js`` how it is built and stands, ``02x-horizon.js`` what is past
it. No test can say that a prairie looks like one (the plan has the pictures).
What one can say:

* every community has a ground of its own, and the viewer a row for each kind of
  it in every table that needs one: a kind with no row is drawn as nothing;
* it goes by where things stand and how wide they grow, never by the year;
* leaves lie under what drops leaves and needles under conifers; water and bare
  soil keep off every plant, and the middle, where a walker starts, is dry;
* the grass beside a plant is no higher than it may be, so that nothing the
  walk is there to show is lost in it;
* the land past the walk is flat where a person may go, and nothing of it, land
  or tree, comes inside the fence, or is drawn round a yard or at Stylised.
"""

import copy
import json
import math
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

from tests._support import slow, temp_db  # noqa: E402

_TMP_DIR = temp_db()

from src import scene_site, wild_ground as W  # noqa: E402
from src.db.plants import init_db  # noqa: E402
from src.reference_ecosystem import build_reference_project, community_keys  # noqa: E402

STYLISED, BALANCED, LIFELIKE = 0, 1, 2
#: The scenes of a run, by (community, year, month), built once.
_built: dict = {}


def setUpModule():
    init_db()


def _scene(key: str, year: int = 12, month: int = 7) -> dict:
    from datetime import datetime
    from src.scene_contract import build_scene
    at = (key, year, month)
    if at not in _built:
        _built[at] = build_scene(build_reference_project(key), year=year,
                                 when=datetime(2025, month, 21, 13, 0))
    return _built[at]


def _inside(ring, x, y) -> bool:
    from src.geometry import in_ring
    return in_ring(x, y, ring)


def _across(ring) -> float:
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    return max(max(xs) - min(xs), max(ys) - min(ys))


class TheGroundOfEach(unittest.TestCase):

    def test_every_community_has_one_of_its_own(self):
        self.assertEqual(set(W.WILD), set(community_keys()))
        self.assertEqual(len(set(W.GROUNDS)), len(W.GROUNDS), "two walks on one ground")
        for key in community_keys():
            scene = _scene(key)
            self.assertEqual(scene["ground"], W.WILD[key].ground, key)
            self.assertEqual({s["kind"] for s in scene["surfaces"]} - set(W.SURFACES), set(), key)

    def test_a_community_nobody_knows_stands_on_the_parkland(self):
        self.assertEqual(W.wild_of({"properties": {"reference_ecoregion": "the moon"}}).ground, "parkland")
        self.assertEqual(W.wild_of({}).ground, "parkland")

    def test_it_never_moves_with_the_year(self):
        """P4 is about what grows. The ground it grows on is one ground."""
        for key in ("boreal_mixedwood", "riparian", "subalpine_montane"):
            young, old = (_scene(key, year) for year in (1, 12))
            self.assertEqual(young["surfaces"], old["surfaces"], key)
            self.assertEqual(young["ground"], old["ground"], key)

    def test_a_yard_has_none_of_it(self):
        yard = {"type": "FeatureCollection", "features": [], "properties": {}}
        self.assertFalse(scene_site.is_walk(yard))
        self.assertNotIn(scene_site.GROUND_QUIET, W.GROUNDS)


class WhatLiesOnIt(unittest.TestCase):

    def test_leaves_lie_under_leaves_and_needles_under_needles(self):
        for key in community_keys():
            scene = _scene(key)
            floors = [s for s in scene["surfaces"] if s["kind"] in (W.LEAF_FLOOR, W.NEEDLE_FLOOR)]
            trees = [p for p in scene["plants"] if p.get("plant_type") == "tree" and not p.get("recruit")]
            for tree in trees:
                under = {f["kind"] for f in floors if _inside(f["ring"], tree["x"], tree["y"])}
                own = W.NEEDLE_FLOOR if tree.get("leaf_shape") in ("needle", "scale") else W.LEAF_FLOOR
                self.assertIn(own, under, f"{key}: {tree['common_name']} at {tree['x']}, {tree['y']}")
        kinds = {key: {s["kind"] for s in _scene(key)["surfaces"]} for key in community_keys()}
        self.assertIn(W.NEEDLE_FLOOR, kinds["subalpine_montane"])
        self.assertNotIn(W.NEEDLE_FLOOR, kinds["aspen_parkland"])

    def test_what_there_is_besides_is_as_much_as_it_says(self):
        """The places are looked for by chance: too few tries, and there were three pools."""
        for key, wild in W.WILD.items():
            for row in wild.patches:
                got = [s for s in _scene(key)["surfaces"] if s["kind"] == row.kind]
                self.assertEqual(len(got), row.count, f"{key}: {row.kind}")
                for s in got:
                    self.assertLess(_across(s["ring"]), row.most * 2.0, f"{key}: {row.kind}")

    def test_water_and_bare_soil_keep_off_every_plant(self):
        for key in community_keys():
            scene = _scene(key)
            clear = [s["ring"] for s in scene["surfaces"] if s["kind"] in (W.WATER, W.BARE_SOIL)]
            for p in scene["plants"]:
                if p.get("recruit"):
                    continue
                for ring in clear:
                    self.assertFalse(_inside(ring, p["x"], p["y"]), f"{key}: {p['common_name']} stands in it")

    def test_a_walker_starts_on_dry_ground(self):
        for key in community_keys():
            for s in _scene(key)["surfaces"]:
                if s["kind"] == W.WATER:
                    self.assertGreater(min(math.hypot(x, y) for x, y in s["ring"]), 2.0, key)

    def test_the_stream_runs_past_the_stand_and_out_of_sight(self):
        scene = _scene("riparian")
        streams = [s for s in scene["surfaces"] if s["kind"] == W.WATER and _across(s["ring"]) > 100]
        self.assertEqual(len(streams), 1)
        ring = streams[0]["ring"]
        self.assertLessEqual(min(p[0] for p in ring), -W.STREAM_RUN_M + 4)
        self.assertGreaterEqual(max(p[0] for p in ring), W.STREAM_RUN_M - 4)
        north = max(p["y"] for p in scene["plants"] if not p.get("recruit"))
        self.assertGreater(min(y for x, y in ring if abs(x) < 13), north - 0.5)


def _few(scene: dict) -> dict:
    """The scene with a dozen of its plants: what is asked here is not how they are drawn."""
    out, kinds = copy.deepcopy(scene), {}
    keep = []
    for p in out["plants"]:
        if p.get("recruit"):
            continue
        kinds[p["plant_type"]] = kinds.get(p["plant_type"], 0) + 1
        if kinds[p["plant_type"]] <= 3:
            keep.append(p)
    out["plants"] = keep
    return out


@slow("draws two walks and a yard in the real viewer")
class InTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium (set CHROME= to run this)")
        scenes = {"wood": _few(_scene("boreal_mixedwood")), "wood_winter": _few(_scene("boreal_mixedwood", month=1)),
                  "river": _few(_scene("riparian")), "prairie": _few(_scene("mixedgrass_prairie", month=10))}
        yard = scenes["yard"] = copy.deepcopy(scenes["prairie"])
        yard["ground"], yard["surfaces"] = scene_site.GROUND_QUIET, []
        cls.scenes = scenes
        job = {"scenes": scenes, "grounds": list(W.GROUNDS), "surfaces": [k for k in W.SURFACES if k != W.WATER],
               "runs": [["wood", LIFELIKE], ["wood", STYLISED], ["wood_winter", BALANCED], ["river", BALANCED], ["prairie", BALANCED], ["yard", BALANCED]]}
        srv = ry.Server({"/__yard/job.json": job})
        try:
            dom = ry.run_probe(srv.url("wild_probe.html?job=/__yard/job.json"), budget_ms=240000)
        finally:
            srv.stop()
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        errors = re.search(r'<pre id="probe-errors">(.*?)</pre>', dom, re.S)
        if match is None:
            raise AssertionError("the probe did not finish: " + (errors.group(1) if errors else dom[-400:]))
        cls.got = json.loads(match.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        cls.errors, cls.runs = errors.group(1) if errors else "", cls.got.get("runs") or {}

    def _parts(self, run: str, start: str) -> dict:
        return {k: v for k, v in self.runs[run]["parts"].items() if k.startswith(start)}

    def test_nothing_failed(self):
        self.assertFalse(self.got.get("error"), self.got.get("error"))
        self.assertFalse(self.errors.strip(), self.errors)

    def test_the_viewer_has_a_row_for_every_kind(self):
        has = self.got["tables"]["has"]
        for kind in W.GROUNDS:
            self.assertEqual(set(has[kind]), {"SURFACE_LOOK", "GROUND_LOOK", "TUFTS", "BLADES.kinds", "UPRIGHT_LOOK", "HORIZON"}, kind)
        for kind in W.SURFACES:
            if kind != W.WATER:
                self.assertEqual(set(has[kind]), {"SURFACE_LOOK", "GROUND_LOOK"}, kind)
        self.assertEqual(self.got["tables"]["missing"], [], "a row names a square that nothing builds")

    def test_grass_stands_on_all_of_it_and_out_to_the_haze(self):
        for run, ground in (("wood 2", "forest"), ("river 1", "streamside"), ("prairie 1", "mixedgrass")):
            self.assertEqual(self.runs[run]["open"], ground)
            sward = self._parts(run, "tufts:")["tufts:" + ground]
            self.assertGreater(sward["count"], 2000, run)
            self.assertLess(sward["near"], 1.5, run)
            self.assertGreater(sward["far"], 34, run)

    def test_no_grass_hides_a_plant_it_stands_beside(self):
        for run in ("wood 2", "river 1", "prairie 1"):
            self.assertLess(self.runs[run]["over"], 0.05, run)

    def test_the_land_past_it_is_flat_where_a_person_walks(self):
        for run in ("wood 2", "river 1", "prairie 1"):
            fence, most = self.runs[run]["rises"]
            self.assertEqual(fence, 0, run)
            self.assertGreater(most, 1.0, run)

    def test_nothing_of_the_horizon_comes_inside_the_fence(self):
        for run in ("wood 2", "wood_winter 1", "river 1", "prairie 1"):
            parts = self._parts(run, "horizon:")
            self.assertIn("horizon:land", parts, run)
            for name, m in parts.items():
                self.assertGreater(m["past"], 0.0, f"{run}: {name}")

    def test_a_wood_stands_in_a_wood_and_poplars_go_with_the_stream(self):
        wood, river = self._parts("wood 2", "horizon:far"), self._parts("river 1", "horizon:far")
        self.assertEqual(set(wood), {"horizon:far_mixed", "horizon:far_spruce"})
        self.assertGreater(sum(m["count"] for m in wood.values()), 300)
        self.assertIn("horizon:far_poplar", river)
        self.assertGreater(river["horizon:far_poplar"]["high"], 12)

    def test_in_winter_the_broadleaved_ones_are_bare(self):
        self.assertEqual(set(self._parts("wood_winter 1", "horizon:far")), {"horizon:far_mixed_bare", "horizon:far_spruce"})

    def test_stylised_and_a_yard_have_none(self):
        for run in ("wood 0", "yard 1"):
            self.assertEqual(self._parts(run, "horizon:"), {}, run)
        self.assertEqual(self.runs["yard 1"]["open"], scene_site.GROUND_QUIET)
        self.assertEqual(self.runs["yard 1"]["rises"], [0, 0])
        self.assertEqual({k for k in self._parts("yard 1", "tufts:") if k[6:] in W.GROUNDS}, set())


if __name__ == "__main__":
    unittest.main()
