"""
tests/test_vine_habit.py — what a vine holds onto (V2.89, F179).

The owner's rule: *"Vines should climb adjacent plant but only if it is a tree
or shrub."* Everything here pins that rule and the numbers the viewer and the
wildlife both read from it, because the two reading one ``drawn`` block is the
whole point of deciding it in Python (see src/vine_habit.py).
"""

import json
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import slow, temp_db  # noqa: E402
_TMP_DIR = temp_db()


from src import vine_habit as V, vine_seating  # noqa: E402

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_LAT, _LNG = 53.5, -113.5


def _plant(pid, name, ptype, x, y, h, c, **kw):
    return dict(plant_id=pid, common_name=name, plant_type=ptype, x=x, y=y,
                height_m=h, canopy_m=c, **kw)


def _vine(x=1.5, y=0.0, h=3.0, c=1.5, pid=2):
    return _plant(pid, "Blue Clematis", "vine", x, y, h, c)


def _shrub(x=0.0, y=0.0, h=3.0, c=2.0, pid=1, **kw):
    return _plant(pid, "Saskatoon", "shrub", x, y, h, c, **kw)


def _habit(plants, i=None):
    V.apply_vine_habits(plants)
    vines = [p for p in plants if p["plant_type"] == "vine"]
    return (plants[i] if i is not None else vines[0])["drawn"]


class TheOwnersRule(unittest.TestCase):
    """A tree or a shrub beside it, or nothing."""

    def test_a_vine_beside_a_shrub_climbs_it(self):
        d = _habit([_shrub(), _vine()])
        self.assertEqual(d["habit"], "climbing")
        self.assertEqual(d["support"]["name"], "Saskatoon")
        self.assertEqual(d["support"]["index"], 0)

    def test_a_vine_beside_a_tree_climbs_it(self):
        tree = _plant(1, "Trembling Aspen", "tree", 0, 0, 15.0, 6.0)
        d = _habit([tree, _vine(x=3.5)])
        self.assertEqual(d["habit"], "climbing")
        self.assertEqual(d["support"]["plant_type"], "tree")

    def test_nothing_else_holds_a_vine_up(self):
        """A wildflower, a grass, a groundcover or another vine beside it is
        not something to climb, however close."""
        for ptype in ("wildflower", "herb", "grass", "sedge", "groundcover",
                      "aquatic", "fern", "vine"):
            with self.subTest(ptype):
                other = _plant(1, "Neighbour", ptype, 0, 0, 1.5, 1.0)
                d = _habit([other, _vine(x=0.6)], i=1)
                self.assertEqual(d["habit"], "sprawling")
                self.assertNotIn("support", d)

    def test_nothing_at_all_and_it_sprawls(self):
        self.assertEqual(_habit([_vine()])["habit"], "sprawling")

    def test_a_rosette_shrub_has_no_crown_to_climb(self):
        """Soapweed yucca is filed as a shrub, and its body is sword leaves from
        the ground (V2.93). "Only if it is a tree or shrub" is a limit: a vine
        beside it lies on the ground rather than climbing a 50 cm rosette."""
        yucca = _shrub(h=0.9, c=1.8, branching="rosette")
        d = _habit([yucca, _vine(x=1.2)], i=1)
        self.assertEqual(d["habit"], "sprawling")
        self.assertFalse(V.holds_vines(yucca))
        self.assertTrue(V.holds_vines(_shrub(branching="multi_stem")))
        self.assertTrue(V.holds_vines(_shrub()))


class Adjacent(unittest.TestCase):
    """Beside means the footprints touch: the gap from the vine's root to the
    host's crown edge is at most the vine's spread radius plus 10 cm."""

    def _gap(self, gap):
        # Shrub radius 1.0, vine spread radius 0.75: root at 1.0 + gap.
        return _habit([_shrub(), _vine(x=1.0 + gap)])["habit"]

    def test_touching_footprints_climb(self):
        self.assertEqual(self._gap(0.75 + V.TOUCH_SLACK_M - 0.01), "climbing")

    def test_a_gap_wider_than_the_vine_reaches_does_not(self):
        self.assertEqual(self._gap(0.75 + V.TOUCH_SLACK_M + 0.01), "sprawling")

    def test_planted_under_the_crown_climbs(self):
        self.assertEqual(self._gap(-0.6), "climbing")

    def test_the_nearest_crown_edge_wins(self):
        near = _shrub(x=0.0, pid=1)
        far = _shrub(x=3.4, pid=3)            # crown edge 0.4 m further off
        near["common_name"], far["common_name"] = "Near", "Far"
        d = _habit([far, near, _vine(x=1.5)], i=2)
        self.assertEqual(d["support"]["name"], "Near")

    def test_a_tie_goes_to_the_earlier_plant(self):
        a, b = _shrub(x=0.0, pid=1), _shrub(x=3.0, pid=3)
        a["common_name"], b["common_name"] = "First", "Second"
        d = _habit([a, b, _vine(x=1.5)], i=2)
        self.assertEqual(d["support"]["name"], "First")


class ACrownOverhead(unittest.TestCase):
    """V5.33 (F575): the leaves of a tree that has stood there for years are metres over a
    climber's head, and a climber five metres from its trunk ran to it along the ground."""

    @staticmethod
    def _aspen(clear=0.3, there=True, h=12.0, c=6.0, **kw):
        more = {"existing": True} if there else {}
        return _plant(1, "Trembling Aspen", "tree", 0, 0, h, c, crown_clear=clear, **more, **kw)

    def _beside(self, tree, x, **kw):
        return _habit([tree, _vine(x=x, **kw)], i=1)

    def test_at_its_foot_a_climber_goes_up_the_trunk(self):
        d = self._beside(self._aspen(), 0.6)
        self.assertEqual((d["habit"], d["height_m"]), ("climbing", 3.0))

    def test_under_the_edge_of_its_crown_it_lies_on_the_ground(self):
        for x in (2.0, 2.9, 3.5):
            with self.subTest(x):
                self.assertEqual(self._beside(self._aspen(), x)["habit"], "sprawling")

    def test_a_trunk_is_as_far_as_the_climber_reaches(self):
        """The foot, and as much further as its own stems spread."""
        edge = V.FOOT_M + 0.75 + V.TOUCH_SLACK_M
        self.assertEqual(self._beside(self._aspen(), edge - 0.01)["habit"], "climbing")
        self.assertEqual(self._beside(self._aspen(), edge + 0.01)["habit"], "sprawling")

    def test_limbs_as_low_as_a_shoot_holds_itself_are_within_reach(self):
        """A spruce is leafy from the ground: it is climbed from the edge of its crown."""
        low = V.LIFT_M / 12.0
        self.assertEqual(self._beside(self._aspen(clear=low - 0.001), 3.5)["habit"], "climbing")
        self.assertEqual(self._beside(self._aspen(clear=low + 0.001), 3.5)["habit"], "sprawling")

    def test_nobody_has_read_how_far_up_it_is_bare(self):
        """Unknown is not a bare trunk (P9): as it was."""
        tree = self._aspen()
        del tree["crown_clear"]
        self.assertEqual(self._beside(tree, 3.5)["habit"], "climbing")
        tree["drawn"] = {"clear": 0.3}              # one of no said kind is drawn so (src/plain_trees.py)
        self.assertEqual(self._beside(tree, 3.5)["habit"], "sprawling")

    def test_one_planted_with_it_has_taken_it_up(self):
        """Its crown was low when it came to the climber, and has gone up with it since."""
        grown = self._aspen(there=False, mature_height_m=12.0, mature_canopy_m=6.0)
        self.assertEqual(self._beside(grown, 1.2)["habit"], "climbing")
        # The same two metres further out, where its crown was high before it came:
        self.assertEqual(self._beside(grown, 3.5)["habit"], "sprawling")

    def test_a_climber_keeps_its_own_shrub(self):
        """A plan's clematis stood at its Saskatoon, under an old aspen: the aspen's crown was
        over it, which made the aspen the nearer of the two."""
        shrub = _shrub(x=2.0, pid=3, h=2.0, c=1.5)
        d = _habit([self._aspen(), shrub, _vine(x=2.4)], i=2)
        self.assertEqual(d["support"]["name"], "Saskatoon")

    def test_a_shrub_holds_one_as_it_always_did(self):
        d = self._beside(_shrub(crown_clear=0.9), 1.5)
        self.assertEqual(d["habit"], "climbing")

    def test_a_seat_of_a_plan_is_always_held(self):
        """A plan seats its climbers at the foot of a tree: the two numbers are one."""
        self.assertEqual(V.FOOT_M, vine_seating.SEAT_MAX_M)
        for clear in (0.0, 0.3, 0.9):
            self.assertEqual(self._beside(self._aspen(clear=clear), vine_seating.SEAT_MAX_M)["habit"], "climbing")

    def test_the_viewer_lifts_a_stem_as_far(self):
        import re
        with open(os.path.join(_ROOT, "html", "scene3d", "22-vines.js"), encoding="utf-8") as f:
            said = re.search(r"^const VINE_LIFT_M = ([\d.]+);", f.read(), re.M)
        self.assertEqual(float(said.group(1)), V.LIFT_M)


class OnceHeldAlwaysHeld(unittest.TestCase):
    """Every tree and shrub of the catalogue, each of its climbers, a hand to six metres apart,
    summer by summer: a climber never lets go of what it has hold of, and none is held that was
    not before V5.33."""

    def test_over_the_years(self):
        from src.db.plants import get_all_plants, init_db
        from src.scene3d import plant_3d_state
        init_db()
        plants = get_all_plants()
        hosts = [p for p in plants if p["plant_type"] in ("tree", "shrub") and p.get("branching") != "rosette"]
        vines = [p for p in plants if p["plant_type"] == "vine"]
        self.assertGreater(len(hosts), 40)
        self.assertGreater(len(vines), 3)
        size = {}
        for p in hosts + vines:
            for year in range(0, 26):
                s = plant_3d_state(p, _LAT, _LNG, year)
                size[p["id"], year] = s["height_m"], s["canopy_m"]
        odd, held = [], {"tree": 0, "shrub": 0}
        for h in hosts:
            grown = size[h["id"], 0]
            for v in vines:
                for away in (0.3, 0.6, 0.9, 1.2, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0):
                    had = False
                    for year in range(1, 26):
                        tall, wide = size[h["id"], year]
                        reach = size[v["id"], year][1] / 2 + V.TOUCH_SLACK_M
                        host = {"plant_type": h["plant_type"], "height_m": tall, "canopy_m": wide, "crown_clear": h.get("crown_clear"),
                                "mature_height_m": grown[0], "mature_canopy_m": grown[1]}
                        has = V.gap_to(host, away, reach) is not None
                        if (had and not has) or (has and away - wide / 2 > reach):
                            odd.append((h["common_name"], v["common_name"], away, year))
                        if h["plant_type"] == "shrub" and has != (away - wide / 2 <= reach):
                            odd.append((h["common_name"], v["common_name"], away, year, "a shrub"))
                        had = has
                        held[h["plant_type"]] += has
        self.assertEqual(odd, [])
        self.assertGreater(min(held.values()), 1000, held)


class TheHostHasToBeThere(unittest.TestCase):

    def test_a_dead_host_holds_nothing(self):
        d = _habit([_shrub(health_state="dead"), _vine()], i=1)
        self.assertEqual(d["habit"], "sprawling")

    def test_a_host_not_yet_present_holds_nothing(self):
        d = _habit([_shrub(opacity=V.PRESENT_OPACITY - 0.01), _vine()], i=1)
        self.assertEqual(d["habit"], "sprawling")
        d = _habit([_shrub(opacity=V.PRESENT_OPACITY), _vine()], i=1)
        self.assertEqual(d["habit"], "climbing")


class HowItIsDrawn(unittest.TestCase):

    def test_it_climbs_as_far_as_it_reaches(self):
        tree = _plant(1, "White Spruce", "tree", 0, 0, 15.0, 6.0)
        d = _habit([tree, _vine(x=3.5, h=3.0)])
        self.assertEqual(d["height_m"], 3.0)

    def test_and_no_higher_than_the_host(self):
        d = _habit([_shrub(h=2.0), _vine(h=6.0)])
        self.assertEqual(d["height_m"], 2.0)

    def test_the_foliage_is_on_the_vines_side_of_the_crown(self):
        d = _habit([_shrub(x=0, y=0, c=2.0), _vine(x=0.0, y=1.5)])
        self.assertEqual(d["support"]["toward"], [0.0, 1.0])
        self.assertAlmostEqual(d["x"], 0.0)
        self.assertAlmostEqual(d["y"], 1.0 * 0.75)

    def test_planted_at_the_trunk_still_picks_a_side(self):
        d = _habit([_shrub(), _vine(x=0.0, y=0.0)])
        self.assertEqual(d["support"]["toward"], [1.0, 0.0])

    def test_a_sprawling_vine_lies_low(self):
        d = _habit([_vine(h=6.0, c=1.5)])
        self.assertEqual(d["height_m"], V.SPRAWL_HEIGHT_M)
        self.assertEqual(d["canopy_m"], 1.5)
        self.assertEqual((d["x"], d["y"]), (1.5, 0.0))

    def test_a_vine_shorter_than_the_sprawl_keeps_its_length(self):
        self.assertEqual(_habit([_vine(h=0.2)])["height_m"], 0.2)

    def test_drawn_frame_moves_only_vines(self):
        shrub, vine = _shrub(), _vine()
        V.apply_vine_habits([shrub, vine])
        self.assertIs(V.drawn_frame(shrub), shrub)
        framed = V.drawn_frame(vine)
        self.assertIsNot(framed, vine)
        self.assertEqual((framed["x"], framed["y"], framed["height_m"]),
                         (0.75, 0.0, 3.0))
        self.assertEqual(vine["x"], 1.5, "the record itself is not moved")


class ThroughBuildScene(unittest.TestCase):
    """The decision is made inside build_scene, after existing trees join."""

    RECS = {
        1: {"plant_type": "shrub", "years_to_maturity": 3,
            "mature_height_meters": 3.0, "mature_canopy_m": 2.0,
            "common_name": "Saskatoon"},
        2: {"plant_type": "vine", "years_to_maturity": 2,
            "mature_height_meters": 3.0, "mature_canopy_m": 1.5,
            "common_name": "Blue Clematis"},
    }

    def _scene(self, features):
        from src.scene_contract import build_scene
        return build_scene({"type": "FeatureCollection",
                            "properties": {"site_config": {}},
                            "features": features},
                           get_plant=self.RECS.get, wind=False)

    @staticmethod
    def _at(pid, dx_m, name):
        from src.project_store import plant_feature
        return plant_feature({"plant_id": pid, "common_name": name,
                              "lat": _LAT,
                              "lng": _LNG + dx_m / (111320 * math.cos(
                                  math.radians(_LAT)))})

    def test_a_placed_vine_climbs_a_placed_shrub(self):
        sc = self._scene([self._at(1, 0.0, "Saskatoon"),
                          self._at(2, 1.2, "Blue Clematis")])
        vine = next(p for p in sc["plants"] if p["plant_type"] == "vine")
        self.assertEqual(vine["drawn"]["habit"], "climbing")
        self.assertEqual(sc["plants"][vine["drawn"]["support"]["index"]]
                         ["common_name"], "Saskatoon")
        shrub = next(p for p in sc["plants"] if p["plant_type"] == "shrub")
        self.assertNotIn("drawn", shrub)
        json.dumps(sc)

    def _by_an_old_tree(self, away, **said):
        tree = {"type": "Feature",
                "geometry": {"type": "Point", "coordinates": [_LNG, _LAT]},
                "properties": dict({"element_type": "existing_tree",
                                    "height_m": 12.0, "canopy_radius_m": 3.0,
                                    "label": "Old tree"}, **said)}
        sc = self._scene([tree, self._at(2, away, "Blue Clematis")])
        return next(p for p in sc["plants"] if p["plant_type"] == "vine")["drawn"]

    def test_an_existing_tree_is_a_tree(self):
        drawn = self._by_an_old_tree(0.6)
        self.assertEqual(drawn["habit"], "climbing")
        self.assertEqual(drawn["support"]["name"], "Old tree")

    def test_whose_crown_is_overhead_unless_it_is_a_conifer(self):
        """Of no said kind it is drawn as a leafy tree, bare to three metres and a half; said to
        be a conifer, as a spruce, which has boughs to the ground (V5.33)."""
        self.assertEqual(self._by_an_old_tree(3.5)["habit"], "sprawling")
        self.assertEqual(self._by_an_old_tree(3.5, tree_foliage="evergreen")["habit"], "climbing")

    def test_alone_it_sprawls(self):
        sc = self._scene([self._at(2, 0.0, "Blue Clematis")])
        self.assertEqual(sc["plants"][0]["drawn"]["habit"], "sprawling")


class AnimalsPerchWhereTheVineIs(unittest.TestCase):
    """A bee visiting a climbing clematis sits on the host's crown, on the
    vine's side, below the top of the vine, not in the air above its root."""

    @classmethod
    def setUpClass(cls):
        from src.db.plants import get_connection, init_db
        init_db()
        conn = get_connection()
        try:
            row = conn.execute(
                "SELECT id, common_name, scientific_name, taxon FROM fauna "
                "WHERE common_name = 'American Bumble Bee'").fetchone()
        finally:
            conn.close()
        cls.bee = dict(row)

    def _creatures(self, plants):
        import src.scene_wildlife as W
        V.apply_vine_habits(plants)
        bee = self.bee

        def edges(pids):
            return [{"id": bee["id"], "plant_id": 2, "taxon": bee["taxon"],
                     "common_name": bee["common_name"],
                     "scientific_name": bee["scientific_name"],
                     "relationship": "nectar"}] if 2 in pids else []
        return W.wildlife_for_scene({"plants": plants, "month": 7,
                                     "is_night": False}, fauna_edges=edges)

    def test_on_a_climbing_vine(self):
        crit = self._creatures([_shrub(x=0, y=0, h=3.0, c=2.0),
                                _vine(x=1.5, y=0, h=3.0, c=1.5)])
        self.assertTrue(crit, "the bumble bee should visit the clematis in July")
        c = crit[0]
        self.assertLess(math.hypot(c["x"] - 0.75, c["y"]),
                        math.hypot(c["x"] - 1.5, c["y"]) + 1e-9,
                        "anchored on the vine's root, not on the host's crown")
        self.assertLessEqual(c["h"], 3.0 + 0.2)
        self.assertGreater(c["h"], V.SPRAWL_HEIGHT_M,
                           "perched as if the vine were lying on the ground")

    def test_on_a_sprawling_vine(self):
        crit = self._creatures([_vine(x=1.5, y=0, h=3.0, c=1.5)])
        self.assertTrue(crit)
        self.assertLessEqual(crit[0]["h"], V.SPRAWL_HEIGHT_M + 0.25,
                             "a bee 3 m up over a vine lying on the ground")


# ── its stems, in the real viewer ────────────────────────────────────────────

_STEMS = """
const out = { lift: VINE_LIFT_M };
for (const name of ['third', 'tenth']) {
  permaSetScene(await get(name)); await until(() => permaModelsReady(), 'its plants');
  const T = lastTerrain;
  out[name] = lastSceneObj.plants.filter((p) => p.plant_type === 'vine' && p.drawn && p.drawn.habit === 'climbing' && standing(p)).map((p) => {
    const d = p.drawn, s = d.support, H = _hostFrame(s, lastSceneObj.plants, T), gy = terrainHeightAt(p.x, p.y, T);
    const seed = (hashPid(p.plant_id || 1) ^ Math.round(p.x * 100) * 73856093 ^ Math.round(p.y * 100) * 19349663) >>> 0;      // (as buildVines sows it)
    const tw = window.twinerFor && twinerFor(p), row = { host: s.name, root: Math.hypot(p.x - s.x, p.y - s.y), drawn: H.geos.length, stems: 0, tall: 0, free: 0 };
    for (const path of _climbPaths(p, d, H, gy, mulberry32(seed), tw && tw.lay)) {
      if (path.side) continue;
      row.stems++;
      path.pts.forEach((q, j) => {
        row.tall = Math.max(row.tall, q.y - gy);
        // A hand or more outside the host's leaves and wood, and off the ground: it holds itself.
        if (!path.gnd[j] && Math.hypot(q.x - H.x, q.z - H.z) - _hostRadius(H, Math.atan2(q.z - H.z, q.x - H.x), q.y) * 1.14 - 0.08 > 0.12) row.free = Math.max(row.free, q.y - gy);
      });
    }
    return row;
  });
}
return out;
"""


@slow("climbers on eleven hosts in the real viewer")
class TestNoStemInTheAir(unittest.TestCase):
    """V5.33 (F575): two stems in three rose from the root straight to the leaves, wherever
    those began: up to a metre and three quarters of leafy stem that nothing held."""

    @classmethod
    def setUpClass(cls):
        import datetime
        sys.path.insert(0, os.path.join(_ROOT, "scripts"))
        import render_yard as ry
        from tests.test_quick_scene import _BUILT, _PAGE
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        from src.db.plants import get_all_plants, init_db
        from src.project_store import plant_feature
        from src.projection import Projector
        from src.scene_contract import build_scene
        init_db()
        plants = {p["common_name"]: p for p in get_all_plants()}
        at, features = Projector(_LAT, _LNG), []

        def put(name, x, y):
            lat, lng = at.to_latlng(x, y)
            features.append(plant_feature({"plant_id": plants[name]["id"], "common_name": name, "lat": lat, "lng": lng}))

        climber = next(n for n in plants if n.startswith("Twining Honeysuckle"))
        hosts = [next(n for n in plants if n.startswith(said)) for said in ("Saskatoon", "Chokecherry", "Red Osier Dogwood", "Trembling Aspen", "White Spruce", "Paper Birch")]
        for i, name in enumerate(hosts):
            wide = float(plants[name].get("spacing_meters") or plants[name].get("mature_canopy_m") or 2.0)
            for row, away in enumerate((vine_seating.seat_distance_m(wide), wide / 2)):        # where a plan seats one, and at the edge of its room
                put(name, 16 * i, 16 * row)
                put(climber, 16 * i, 16 * row - away)
        for i, (tall, wide) in enumerate(((9.0, 3.0), (6.0, 1.5), (4.0, 1.5))):                  # trees already there
            for row, away in enumerate((0.6, wide - 0.3)):
                lat, lng = at.to_latlng(16 * (6 + i), 16 * row)
                features.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [lng, lat]},
                                 "properties": {"element_type": "existing_tree", "height_m": tall, "canopy_radius_m": wide, "label": f"Tree {tall:g}"}})
                put(climber, 16 * (6 + i), 16 * row - away)
        project = {"type": "FeatureCollection", "properties": {"site_config": {}}, "features": features}
        files = {f"/__yard/{name}.json": build_scene(project, year=year, when=datetime.datetime(2026, 7, 21, 13, 0), wind=False)
                 for name, year in (("third", 3), ("tenth", 10))}
        srv = ry.Server(dict(files, **{"/__yard/stems.js": (_BUILT + _STEMS).encode(), "/__stems.html": (_PAGE % ("", "stems")).encode()}))
        try:
            cls.said = ry.run_live(srv, "__stems.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_a_stem_holds_itself_no_higher_than_a_young_shoot_does(self):
        for year in ("third", "tenth"):
            self.assertGreaterEqual(len(self.got[year]), 8, year)
            for c in self.got[year]:
                with self.subTest(c["host"], year=year, root=round(c["root"], 1)):
                    self.assertGreater(c["drawn"], 0, "its host is not drawn")
                    self.assertLess(c["free"], self.got["lift"] + 0.1)

    def test_and_climbs_all_the_same(self):
        for year in ("third", "tenth"):
            for c in self.got[year]:
                with self.subTest(c["host"], year=year, root=round(c["root"], 1)):
                    self.assertGreaterEqual(c["stems"], 2)
                    self.assertGreater(c["tall"], 0.5)


if __name__ == "__main__":
    unittest.main()
