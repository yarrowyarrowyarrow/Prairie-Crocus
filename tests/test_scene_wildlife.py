"""
tests/test_scene_wildlife.py

Covers ``src.scene_wildlife`` (V2.12) — placing the animals a design's plants
support into the 3D scene, each on/near a plant it uses and with a per-species
appearance spec:

  * creatures are placed only from DOCUMENTED plant↔fauna edges to present plants
  * per-taxon caps + the global cap are respected; the mix is diverse
  * placement is deterministic (stable across re-pushes)
  * every appearance colour is a valid 6-digit hex (the viewer parses these)
  * appearance_for_fauna styles a bee by genus (metallic green sweat bee) and a
    lepidopteran by kind; non-bee/lep taxa still get a look
  * nocturnal bats are skipped from the daytime scene (P9 honesty)
  * an empty / edge-less scene yields no wildlife
"""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()


from src.db.plants import init_db, get_connection  # noqa: E402
import src.scene_wildlife as W  # noqa: E402

_HEX = re.compile(r"#[0-9a-fA-F]{6}")


def _scene_with_edged_plants(limit=60):
    """A synthetic scene whose plants are real DB plants that carry fauna edges."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT DISTINCT p.id, p.common_name, p.plant_type,
                      p.mature_height_meters, p.mature_canopy_m
               FROM plants p JOIN plant_fauna pf ON pf.plant_id = p.id
               ORDER BY p.plant_type, p.common_name LIMIT ?""", (limit,)).fetchall()
    finally:
        conn.close()
    plants = []
    for i, (pid, name, ptype, h, c) in enumerate(rows):
        plants.append({
            "plant_id": pid, "common_name": name, "plant_type": ptype or "herb",
            "x": (i % 10) * 2.0 - 10.0, "y": (i // 10) * 2.0 - 6.0,
            "height_m": float(h or 1.0), "canopy_m": float(c or 1.0),
        })
    return {"plants": plants}


class TestSceneWildlife(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        init_db()
        cls.scene = _scene_with_edged_plants()
        cls.crit = W.wildlife_for_scene(cls.scene)

    def test_places_creatures(self):
        self.assertTrue(self.crit, "a plant-rich scene should draw wildlife")
        self.assertLessEqual(len(self.crit), W._TOTAL_CAP)

    def test_on_present_plants_only(self):
        present = {p["plant_id"] for p in self.scene["plants"]}
        names = {p["common_name"] for p in self.scene["plants"]}
        for c in self.crit:
            self.assertIn(c["on"], names)         # anchored on a scene plant
            self.assertIn(c["kind"], ("bee", "butterfly", "moth", "bird", "mammal",
                                      "fly", "wasp", "beetle", "bug", "ant", "grasshopper"))

    def test_per_taxon_caps(self):
        from collections import Counter
        # kind → taxon is many-to-one; count by the taxon caps via kinds.
        kinds = Counter(c["kind"] for c in self.crit)
        self.assertLessEqual(kinds.get("bee", 0), W._TAXON_CAP["bee"])
        self.assertLessEqual(kinds.get("bird", 0), W._TAXON_CAP["bird"])
        # A diverse yard shows more than one taxon.
        group = {"bee": "bee", "butterfly": "lep", "moth": "lep", "bird": "bird", "mammal": "mam",
                 **dict.fromkeys(("fly", "wasp", "beetle", "bug", "ant", "grasshopper"), "ins")}
        self.assertGreaterEqual(len({group[k] for k in kinds}), 2)

    def test_no_clumping(self):
        # The de-clump fix (V2.12): no two creatures share a spot; the relaxation
        # pass keeps them at least ~min_sep apart in the ground plane so a rich
        # scene reads as individuals, not a blob.
        import math
        pts = [(c["x"], c["y"]) for c in self.crit]
        worst = min((math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                     for i in range(len(pts)) for j in range(i + 1, len(pts))),
                    default=99)
        self.assertGreaterEqual(worst, 0.8, "creatures are clumping together")

    def test_spread_across_plants(self):
        # A species that uses several present plants shouldn't pile every animal
        # onto one keystone — creatures anchor to more than one plant.
        anchors = {c["on"] for c in self.crit}
        self.assertGreaterEqual(len(anchors), 3)

    def test_routes_emitted(self):
        # Every creature carries a route (≥1 waypoint); a species that uses
        # several present plants gets a multi-waypoint route so the viewer can
        # move it between them (V2.13).
        for c in self.crit:
            self.assertIn("route", c)
            self.assertGreaterEqual(len(c["route"]), 1)
            for wp in c["route"]:
                self.assertEqual(len(wp), 3)     # [x, y, h]
        self.assertTrue(any(len(c["route"]) > 1 for c in self.crit),
                        "expected some multi-plant routes")

    def test_every_stop_is_one_of_its_own_plants(self):
        # V4.10 (F323): the round is the plantings the animal uses, each stop
        # naming its plant and what it does there. The V2.24 patrol sent two
        # of every three legs to plants it had no record with.
        from src.db.fauna import fauna_for_plants
        ids = [p["plant_id"] for p in self.scene["plants"]]
        uses = {}
        for r in fauna_for_plants(ids):
            uses.setdefault(r["common_name"], {})[r["plant_id"]] = True
        at = {(round(p["x"], 2), round(p["y"], 2)): p["plant_id"]
              for p in self.scene["plants"]}
        checked = 0
        for c in self.crit:
            self.assertEqual(len(c["stops"]), len(c["route"]), c["name"])
            if c["kind"] == "bird":
                continue          # a hawk's lookout is a perch, said with rel ""
            for wp, st in zip(c["route"], c["stops"]):
                self.assertIn(st["id"], uses[c["name"]], c["name"])
                self.assertTrue(st["rel"], c["name"])
                self.assertEqual(at[(round(wp[0], 2), round(wp[1], 2))],
                                 st["id"], c["name"])
                checked += 1
        self.assertGreater(checked, len(self.crit))

    def test_no_patrol_left(self):
        self.assertFalse(hasattr(W, "_PATROL_MIN_M"))
        self.assertFalse(hasattr(W, "_PATROL_WAYPOINTS"))


    def test_no_creature_floats_above_its_plant(self):
        """A creature's height must stay inside the plant it is on.

        The archetypes are normalised to height 1 and scaled by ``height_m``, so
        the plant's rendered top is exactly ``ground + height_m`` — any height
        at or above that puts the animal in open air. Two of the old formulas
        did exactly that for short plants (bird ``h*1.05``, bee ``h*0.9+0.15``),
        which is what a user saw as insects and birds hovering clear of the
        flowers they are supposed to be using. Bats are exempt: they are
        authored to fly above the canopy on purpose.
        """
        by_name = {p["common_name"]: p for p in self.scene["plants"]}
        for c in self.crit:
            if c["app"].get("form") == "bat":
                continue
            host = by_name.get(c["on"])
            if not host:
                continue
            self.assertLessEqual(
                c["h"], float(host["height_m"]),
                f"{c['name']} sits {c['h']} m up a {host['height_m']} m "
                f"{c['on']} — it is floating above the plant, not on it")

    def test_patrol_waypoints_take_their_own_plants_height(self):
        """Every waypoint's height must suit the plant AT that waypoint.

        Patrol legs used to carry ``base_h`` — the height computed for the
        creature's ANCHOR plant — to a waypoint over a completely different one,
        so a bird anchored on a 5 m saskatoon rested 3.6 m above a 0.4 m
        coneflower. The host legs beside them always recomputed it; only the
        patrol loop didn't, because it kept just (x, y).
        """
        import math
        plants = self.scene["plants"]
        checked = 0
        for c in self.crit:
            if c["app"].get("form") == "bat":
                continue
            for wp in c["route"]:
                near = min(plants, key=lambda p: (p["x"] - wp[0]) ** 2
                           + (p["y"] - wp[1]) ** 2)
                d = math.hypot(near["x"] - wp[0], near["y"] - wp[1])
                if d > 0.5:            # not actually over a plant — skip
                    continue
                self.assertLessEqual(
                    wp[2], float(near["height_m"]) + 0.01,
                    f"{c['name']} has a waypoint {wp[2]} m up over a "
                    f"{near['height_m']} m {near['common_name']}")
                checked += 1
        self.assertGreater(checked, 0, "no waypoint landed on a plant to check")

    def test_ground_critters_do_not_patrol(self):
        # Mammals / beetles keep to their patch: since V4.10 (F323) every stop
        # is within PATCH_M of the anchor.
        import math
        for c in self.crit:
            if c["kind"] not in ("mammal", "beetle"):
                continue
            ax, ay = c["route"][0][0], c["route"][0][1]
            for wp in c["route"][1:]:
                self.assertLessEqual(math.hypot(wp[0] - ax, wp[1] - ay),
                                     W.PATCH_M + 0.01)

    def test_deterministic(self):
        again = W.wildlife_for_scene(self.scene)
        self.assertEqual([(c["name"], c["x"], c["y"]) for c in self.crit],
                         [(c["name"], c["x"], c["y"]) for c in again])
        # Routes (incl. patrol legs) are deterministic too.
        self.assertEqual([c["route"] for c in self.crit],
                         [c["route"] for c in again])

    def test_all_hex_valid(self):
        for c in self.crit:
            for k, v in c["app"].items():
                if isinstance(v, str) and v.startswith("#"):
                    self.assertRegex(v, _HEX, f"{c['name']} {k}={v}")

    def test_no_bats(self):
        """Bats are nocturnal, so none should appear in a daytime scene.

        Matched on the creature's FORM, not on the substring "bat" in its
        name. The substring version passed for years and then failed on
        *Ancistrocerus adia**bat**us*, a potter wasp — which is the whole
        argument against testing a taxonomic claim with `in`.
        """
        for c in self.crit:
            self.assertNotEqual(c.get("app", {}).get("build"), "bat", c["name"])
            self.assertNotEqual(c.get("kind"), "bat", c["name"])

    def test_empty_scene(self):
        self.assertEqual(W.wildlife_for_scene({"plants": []}), [])
        self.assertEqual(W.wildlife_for_scene({}), [])

    def test_edgeless_plants(self):
        # Plants with ids that carry no edges → no creatures.
        scene = {"plants": [{"plant_id": -999, "common_name": "x", "x": 0, "y": 0,
                             "height_m": 1, "canopy_m": 1}]}
        self.assertEqual(W.wildlife_for_scene(scene), [])



class TestForagingRound(unittest.TestCase):
    """``foraging_round`` alone: which plantings, and in what order."""

    @staticmethod
    def _pl(pid, x, y):
        return {"plant_id": pid, "common_name": f"p{pid}", "x": x, "y": y}

    def test_its_kinds_first_then_nearest_neighbour(self):
        a = self._pl(1, 0, 0)
        near_same = [self._pl(1, 1, 0), self._pl(1, 1.5, 0), self._pl(1, 2, 0)]
        far_kind = self._pl(2, 8, 0)
        other = self._pl(3, 0.5, 0)          # nothing to do with it
        plants = [a, *near_same, far_kind, other]
        got = W.foraging_round(a, plants, {1: "nectar", 2: "pollen"}, True,
                               limit=3)
        # The far aster's kind is on the round although three of its own kind
        # are nearer, and the unrelated plant never is.
        self.assertIn(far_kind, got)
        self.assertNotIn(other, got)
        self.assertEqual(got, [a, near_same[0], far_kind])

    def test_flower_head_to_flower_head(self):
        a = self._pl(1, 0, 0)
        pts = [self._pl(1, 3, 0), self._pl(1, 1, 0), self._pl(1, 2, 0)]
        got = W.foraging_round(a, [a, *pts], {1: "nectar"}, True)
        self.assertEqual([q["x"] for q in got], [0, 1, 2, 3])

    def test_a_walker_keeps_to_its_patch(self):
        a = self._pl(1, 0, 0)
        near, far = self._pl(1, 3, 0), self._pl(1, W.PATCH_M + 1, 0)
        got = W.foraging_round(a, [a, near, far], {1: "host"}, False)
        self.assertEqual(got, [a, near])
        got = W.foraging_round(a, [a, near, far], {1: "host"}, True)
        self.assertEqual(got, [a, near, far])

    def test_alone_it_stays(self):
        a = self._pl(1, 0, 0)
        self.assertEqual(W.foraging_round(a, [a], {1: "nectar"}, True), [a])


class TestSeasonalDiel(unittest.TestCase):
    """V2.12: only show creatures that are actually out — by month and day/night."""

    @classmethod
    def setUpClass(cls):
        init_db()
        cls.base = _scene_with_edged_plants()

    def _scene(self, month, night):
        return dict(self.base, month=month, is_night=night)

    def test_night_swaps_day_for_nocturnal(self):
        day = W.wildlife_for_scene(self._scene(7, False))
        night = W.wildlife_for_scene(self._scene(7, True))
        day_kinds = {c["kind"] for c in day}
        night_kinds = {c["kind"] for c in night}
        # Day has bees/butterflies; night is moths + mammals (bats/mice), no bees.
        self.assertIn("bee", day_kinds)
        self.assertNotIn("bee", night_kinds)
        self.assertTrue({"moth", "mammal"} & night_kinds,
                        "night should bring out moths and/or bats")

    def test_bats_only_at_night(self):
        day = W.wildlife_for_scene(self._scene(7, False))
        night = W.wildlife_for_scene(self._scene(7, True))
        # Form, not name substring — see test_no_bats.
        self.assertFalse(any(c.get("app", {}).get("build") == "bat"
                             or c.get("kind") == "bat" for c in day))
        # Bats appear at night if any host plant supports one.
        # (Not asserting presence — depends on the sampled plant set — only that
        #  they never appear by day.)

    def test_winter_thins_to_year_round_taxa(self):
        summer = W.wildlife_for_scene(self._scene(7, False))
        winter = W.wildlife_for_scene(self._scene(1, False))
        # January (day): bees/butterflies/insects are gone; birds persist.
        self.assertLess(len(winter), len(summer))
        winter_kinds = {c["kind"] for c in winter}
        self.assertNotIn("bee", winter_kinds)
        self.assertNotIn("butterfly", winter_kinds)
        # V2.63: a bee with NO recorded flight season used to read as "no
        # seasonal gate" and fly in January. Most of the catalogue has no
        # attributes row, so this is the common case, not the rare one.


class TestSupportSummary(unittest.TestCase):
    """V2.13: the design's total wildlife reach (roster headline)."""

    @classmethod
    def setUpClass(cls):
        init_db()

    def test_support_by_taxon(self):
        scene = _scene_with_edged_plants()
        pids = [p["plant_id"] for p in scene["plants"]]
        summ = W.support_by_taxon(pids)
        self.assertTrue(summ, "a plant-rich design should support wildlife")
        self.assertTrue(set(summ) <= {"bee", "lepidoptera", "bird",
                                      "other_insect", "mammal"})
        # Counts are distinct-species tallies — at least as many as are ever
        # simultaneously placed for that taxon.
        self.assertTrue(all(v > 0 for v in summ.values()))

    def test_empty(self):
        self.assertEqual(W.support_by_taxon([]), {})


class TestAppearanceForFauna(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        init_db()

    def _fid(self, like):
        conn = get_connection()
        try:
            row = conn.execute(
                "SELECT id FROM fauna WHERE scientific_name LIKE ? LIMIT 1",
                (like,)).fetchone()
            return row[0] if row else None
        finally:
            conn.close()

    def test_green_sweat_bee_is_metallic_green(self):
        fid = self._fid("Agapostemon%")
        if fid is None:
            self.skipTest("no Agapostemon seeded")
        app = W.appearance_for_fauna(fid)
        self.assertEqual(app["kind"], "bee")
        self.assertTrue(app["metallic"])

    def test_bumble_bee_is_round_yellow(self):
        fid = self._fid("Bombus%")
        app = W.appearance_for_fauna(fid)
        self.assertEqual(app["shape"], "round")
        self.assertFalse(app["metallic"])

    def test_lep_appearance_by_kind(self):
        fid = self._fid("Danaus plexippus")
        app = W.appearance_for_fauna(fid)
        self.assertEqual(app["kind"], "butterfly")
        self.assertRegex(app["fore"], _HEX)

    def test_unknown_fauna_none(self):
        self.assertIsNone(W.appearance_for_fauna(-12345))


if __name__ == "__main__":
    unittest.main()
