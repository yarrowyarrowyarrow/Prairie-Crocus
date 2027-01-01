"""
tests/test_map3d_js.py

V1.56 — JS builders that drive the embedded map3d 3D view's sun (and the
shadows it casts) from src/solar.py. Pure string/JSON building + the existing
solar math; no Qt, no network.
"""

import json
import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.map3d_js as m3  # noqa: E402

# Edmonton — the project's reference location (src/solar.py).
_LAT, _LNG = 53.5461, -113.4938


class TestSetSun(unittest.TestCase):
    def test_emits_guarded_hook_call(self):
        js = m3.set_sun(180.0, 45.0)
        self.assertIn("window.permaSetSun && window.permaSetSun(", js)
        self.assertIn("180.0", js)
        self.assertIn("45.0", js)
        self.assertTrue(js.strip().endswith(");"))

    def test_values_are_json_encoded_numbers(self):
        # ints coerce to floats; no raw string interpolation that could inject.
        js = m3.set_sun(90, 30)
        self.assertIn("90.0", js)
        self.assertIn("30.0", js)


class TestSetInsects(unittest.TestCase):
    """V5.22 (F535): the insects in the picture, on or off."""

    def test_it_says_on_or_off(self):
        self.assertEqual(
            m3.set_insects(False),
            "window.permaSetInsects && window.permaSetInsects(false);")
        self.assertIn("(true);", m3.set_insects(1))


class TestSetBeeLights(unittest.TestCase):
    """V5.27 (F565): which of the flown insect's flowers are lit."""

    def test_it_says_which_and_all_for_anything_else(self):
        self.assertEqual(
            m3.set_bee_lights("one"),
            'window.permaSetBeeLights && window.permaSetBeeLights("one");')
        self.assertIn('("none");', m3.set_bee_lights("none"))
        for odd in ("all", "", None, '");alert(1);("'):
            self.assertIn('("all");', m3.set_bee_lights(odd))


class TestSetSunFor(unittest.TestCase):
    def test_daytime_returns_hook_js(self):
        # Summer-solstice noon at Edmonton → sun well above the horizon.
        js = m3.set_sun_for(_LAT, _LNG, datetime(2025, 6, 21, 12, 0))
        self.assertIsNotNone(js)
        self.assertIn("window.permaSetSun", js)

    def test_night_returns_none(self):
        # 1 AM local → sun below the horizon → nothing to draw.
        self.assertIsNone(
            m3.set_sun_for(_LAT, _LNG, datetime(2025, 6, 21, 1, 0)))

    def test_matches_solar_sun_position(self):
        # The emitted azimuth/altitude are exactly solar.sun_position's, so the
        # 3D sun and the 2D shade engine agree by construction.
        from datetime import timedelta
        from src.solar import sun_position
        when = datetime(2025, 6, 21, 15, 0)
        sun = sun_position(_LAT, _LNG, when + timedelta(hours=-_LNG / 15.0))
        js = m3.set_sun_for(_LAT, _LNG, when)
        self.assertIn(str(float(sun.azimuth)), js)
        self.assertIn(str(float(sun.altitude)), js)


class TestSetScene(unittest.TestCase):
    def test_emits_guarded_hook_with_scene_json(self):
        scene = {"version": 1, "bounds": {"min_x": -25, "min_y": -25,
                                          "max_x": 25, "max_y": 25},
                 "plants": [], "buildings": [], "structures": [],
                 "boundary": None, "terrain": None, "sun": None}
        js = m3.set_scene(scene)
        self.assertIn("window.permaSetScene && window.permaSetScene(JSON.parse('", js,
                      "read as JSON, an eighth of the time a literal takes (V4.86)")
        self.assertIn('"version": 1', js)
        self.assertTrue(js.strip().endswith(");"))

    def test_round_trips_build_scene_output(self):
        # The builder must serialise a real contract dict untouched.
        from src.scene_contract import build_scene
        from tests._support import sent_scene
        scene = build_scene({"type": "FeatureCollection",
                             "properties": {}, "features": []},
                            get_plant=lambda pid: None)
        # A person's own words, with everything a string can hold that a
        # script would end on.
        scene["structures"] = [{"label": "Jo's \\ \"bed\"\n</script>\u2028'"}]
        for js, hook in ((m3.set_scene(scene), "permaSetScene("),
                         (m3.offer_scene(scene), "permaOfferScene("),
                         (m3.foresee_scene(scene), "permaForesee(")):
            self.assertTrue(js.startswith(f"window.{hook[:-1]} && "))
            self.assertEqual(sent_scene(js), scene)

    def test_the_page_reads_what_was_sent(self):
        """By JavaScript's own rules; and where it is fetched, that, its light, and
        which month it is, which the page may have kept as it stood."""
        from tests._support import node, run_node
        if node() is None:
            self.skipTest("Node is not here")
        import json
        scene = {"plants": [{"common_name": "Jo's \\ \"bed\"\n\u00e9\u2028'"}],
                 "sun": {"azimuth_deg": 180.0}, "is_night": False}
        later = dict(scene, year=5, month=8, origin={"lat": 53.5}, sun=None, is_night=True, ease_growth=True)
        note = {"fetch": "/__text/a", "of": 3, "year": 5, "month": 8, "origin": {"lat": 53.5},
                "sun": None, "is_night": True}
        self.assertEqual(run_node(
            "const got = [], take = (s) => got.push(s); const window = { permaSetScene: take, "
            "permaOfferScene: take, permaForesee: take, permaSetDossier: take };\n"
            + "\n".join((m3.set_scene(scene), m3.offer_scene(later), m3.offer_scene(later, "/__text/a", 3),
                         m3.foresee_scene({k: v for k, v in later.items() if k != "ease_growth"}, "/__text/a", 3),
                         m3.set_dossier(scene), m3.set_dossier(scene, "/__text/b")))
            + "\nconsole.log(JSON.stringify(got));"),
            [scene, later, dict(note, ease_growth=True), note, scene, {"fetch": "/__text/b"}])

    def test_a_number_json_has_no_word_for_still_goes(self):
        js = m3.set_scene({"version": 1, "x": float("nan")})
        self.assertNotIn("JSON.parse", js)
        self.assertIn("NaN", js)


class TestSetPlants(unittest.TestCase):
    def test_emits_guarded_hook_with_json(self):
        recs = [{"plant_id": 1, "lat": 53.5, "lng": -113.5,
                 "height_m": 5.0, "canopy_m": 3.0}]
        js = m3.set_plants(recs)
        self.assertIn("window.permaSetPlants && window.permaSetPlants(", js)
        self.assertIn('"plant_id": 1', js)
        self.assertIn('"height_m": 5.0', js)
        self.assertTrue(js.strip().endswith(");"))

    def test_empty_list(self):
        js = m3.set_plants([])
        self.assertIn("window.permaSetPlants && window.permaSetPlants([]", js)


class TestBeeMode(unittest.TestCase):
    def test_set_bee_mode_guarded_bool(self):
        on = m3.set_bee_mode(True)
        self.assertIn("window.permaSetBeeMode && window.permaSetBeeMode(", on)
        self.assertIn("true", on)
        self.assertTrue(on.strip().endswith(");"))
        self.assertIn("false", m3.set_bee_mode(False))

    def test_set_bee_targets_json_int_list(self):
        js = m3.set_bee_targets([3, 7, 12])
        self.assertIn("window.permaSetBeeTargets && window.permaSetBeeTargets(", js)
        self.assertIn("[3, 7, 12]", js)
        self.assertTrue(js.strip().endswith(");"))

    def test_set_bee_targets_coerces_and_handles_empty(self):
        # ids arrive as ints even if passed as strings; empty → []
        self.assertIn("[1, 2]", m3.set_bee_targets(["1", "2"]))
        self.assertIn("permaSetBeeTargets([]", m3.set_bee_targets([]))

    def test_set_bee_targets_passes_label(self):
        # The bee's display name feeds the nectar-run HUD (V2.12); it is JSON-
        # quoted (never raw-interpolated) and defaults to "".
        js = m3.set_bee_targets([3], "Mining Bees (any Andrena)")
        self.assertIn('[3], "Mining Bees (any Andrena)"', js)
        self.assertIn('[], ""', m3.set_bee_targets([], ""))
        self.assertIn('""', m3.set_bee_targets([1]))

    def test_set_bee_targets_kind_and_hosts(self):
        # Lepidoptera (V2.12): kind picks the avatar, host_ids are larval-host
        # "nursery" markers. Both are JSON-encoded; defaults are 'bee' + [].
        js = m3.set_bee_targets([3, 4], "Monarch", "butterfly", [7, 9])
        self.assertIn('[3, 4], "Monarch", "butterfly", [7, 9]', js)
        self.assertTrue(js.strip().endswith(");"))
        # Host ids are coerced to ints like the nectar ids.
        self.assertIn("[1, 2]", m3.set_bee_targets([], "", "moth", ["1", "2"]))
        # Default kind/hosts when omitted.
        self.assertIn('"bee", []', m3.set_bee_targets([1]))

    def test_set_bee_tour_guarded_bool(self):
        on = m3.set_bee_tour(True)
        self.assertIn("window.permaSetBeeTour && window.permaSetBeeTour(", on)
        self.assertIn("true", on)
        self.assertTrue(on.strip().endswith(");"))
        self.assertIn("false", m3.set_bee_tour(False))

    def test_set_tour_plan_sends_clean_months_and_names(self):
        """V4.01 (F319): the tour's months and what would flower in each.
        Month keys become strings (a JSON object's keys are) and months ints."""
        js = m3.set_tour_plan({"months": ["4", 5],
                               "would": {4: ["Prairie Crocus"], "5": []}})
        self.assertTrue(js.startswith(
            "window.permaSetTourPlan && window.permaSetTourPlan("))
        self.assertIn('"months": [4, 5]', js)
        self.assertIn('"4": ["Prairie Crocus"]', js)
        self.assertIn('"5": []', js)
        self.assertIn('"recorded": true', js, "recorded unless it says not")
        self.assertIn('{"months": [], "would": {}, "would_ids": {}, '
                      '"recorded": true}', m3.set_tour_plan(None))
        self.assertIn('"recorded": false',
                      m3.set_tour_plan({"months": [], "recorded": False}))
        # V4.09 (F335): each name's plant id, for Plant one, as ints.
        self.assertIn('"would_ids": {"4": [12, 7]}',
                      m3.set_tour_plan({"would_ids": {4: ["12", 7]}}))

    def test_say_is_guarded_and_json_encoded(self):
        """V4.01 (F318): a line in the 3D window. The text is a JSON string,
        so a quote or a tag in a creature's name cannot break out of it."""
        js = m3.say('Caught the "Mourning Cloak" <b>')
        self.assertTrue(js.startswith("window.permaSay && window.permaSay("))
        self.assertIn('"Caught the \\"Mourning Cloak\\" <b>"', js)
        self.assertTrue(js.endswith(");"))
        self.assertIn('window.permaSay("")', m3.say(None))

    def test_set_bee_targets_appearance(self):
        # The flown avatar's look spec is JSON-encoded as the 5th arg; None by
        # default so an un-styled bee still flies (V2.12).
        app = {"kind": "bee", "fuzz": "#3fae5a", "metallic": True}
        js = m3.set_bee_targets([1], "Green Sweat Bee", "bee", [], app)
        self.assertIn('"metallic": true', js)
        self.assertIn('"#3fae5a"', js)
        self.assertIn("null", m3.set_bee_targets([1]))   # default appearance

    def test_set_bee_targets_says_who_does_not_feed(self):
        """Nobody, unless it is said (V5.30)."""
        self.assertTrue(m3.set_bee_targets([1]).endswith("null, true);"))
        js = m3.set_bee_targets([], "Cecropia Moth", "moth", [3], {"kind": "moth"}, False)
        self.assertTrue(js.endswith('{"kind": "moth"}, false);'), js)


class TestShowView(unittest.TestCase):
    """V3.44: the window's named viewpoints (html/scene3d/27-views.js)."""

    def test_emits_guarded_hook_with_the_view_as_json(self):
        for name in ("street", "house", "above", "whole"):
            js = m3.show_view(name)
            self.assertEqual(
                js, f'window.permaShowView && window.permaShowView("{name}");')

    def test_a_name_cannot_break_out_of_the_call(self):
        js = m3.show_view('street"); alert("x')
        self.assertIn('\\"', js)
        self.assertEqual(js.count("window.permaShowView("), 1)
        self.assertTrue(js.endswith(");"))


class TestWildlifeAndWalk(unittest.TestCase):
    def test_set_wildlife_json(self):
        crit = [{"kind": "bee", "x": 1.0, "y": 2.0, "h": 0.5,
                 "app": {"kind": "bee", "fuzz": "#f2c12e"}}]
        js = m3.set_wildlife(crit)
        self.assertIn("window.permaSetWildlife && window.permaSetWildlife(", js)
        self.assertIn('"kind": "bee"', js)
        self.assertIn('"#f2c12e"', js)
        self.assertTrue(js.strip().endswith(");"))
        self.assertIn("permaSetWildlife([]", m3.set_wildlife([]))

    def test_set_walk_mode_guarded_bool(self):
        on = m3.set_walk_mode(True)
        self.assertIn("window.permaSetWalkMode && window.permaSetWalkMode(", on)
        self.assertIn("true", on)
        self.assertTrue(on.strip().endswith(");"))
        self.assertIn("false", m3.set_walk_mode(False))

    def test_set_cinematic_guarded_bool(self):
        on = m3.set_cinematic(True)
        self.assertIn("window.permaSetCinematic && window.permaSetCinematic(", on)
        self.assertIn("true", on)
        self.assertTrue(on.strip().endswith(");"))
        self.assertIn("false", m3.set_cinematic(False))

    def test_the_next_caption_names_its_moment(self):
        js = m3.next_caption(5, 7, 'Year "5"', "filling in")
        self.assertEqual(js, 'window.permaCineNext && window.permaCineNext('
                             '5, 7, "Year \\"5\\"", "filling in");')

    def test_set_cinematic_caption_json(self):
        js = m3.set_cinematic_caption("Year 5", "the canopy fills in")
        self.assertIn("window.permaSetCinematicCaption && "
                      "window.permaSetCinematicCaption(", js)
        self.assertIn('"Year 5", "the canopy fills in"', js)
        self.assertIn('"", ""', m3.set_cinematic_caption("", ""))

    def test_set_wildlife_labels_guarded_bool(self):
        on = m3.set_wildlife_labels(True)
        self.assertIn("window.permaSetWildlifeLabels && window.permaSetWildlifeLabels(", on)
        self.assertIn("true", on)
        self.assertTrue(on.strip().endswith(");"))
        self.assertIn("false", m3.set_wildlife_labels(False))

    def test_the_spotlight_is_gone(self):
        """V4.06 (YD17): *In this garden* lights plants on the ground with no
        labels, so the old spotlight, which hung a name over each, went."""
        self.assertFalse(hasattr(m3, "set_plant_spotlight"))


class TestInThisGarden(unittest.TestCase):
    """V4.06 (F321): the drawer's month, its door, and ✨ Show its plants."""

    def test_set_garden_sends_the_block_as_json(self):
        block = {"month": 7, "name": "July",
                 "flowering": [{"plant_id": 5, "name": "Wild Bergamot"}]}
        js = m3.set_garden(block)
        head = "window.permaSetGarden && window.permaSetGarden("
        self.assertTrue(js.startswith(head))
        self.assertTrue(js.endswith(");"))
        self.assertEqual(json.loads(js[len(head):-2]), block)

    def test_set_garden_with_nothing_sends_an_empty_month(self):
        self.assertIn("permaSetGarden({})", m3.set_garden({}))
        self.assertIn("permaSetGarden({})", m3.set_garden(None))

    def test_show_garden_guarded_bool(self):
        on = m3.show_garden(True)
        self.assertEqual(
            on, "window.permaShowGarden && window.permaShowGarden(true);")
        self.assertIn("(false)", m3.show_garden(False))
        self.assertIn("(false)", m3.show_garden(0))

    def test_show_creature_sends_its_name_and_plant_ids(self):
        js = m3.show_creature("Hunt's Bumble Bee", [3, "12", 7])
        head = "window.permaShowCreature && window.permaShowCreature("
        self.assertTrue(js.startswith(head))
        payload = json.loads(js[len(head):-2])
        self.assertEqual(payload, {"name": "Hunt's Bumble Bee",
                                   "plant_ids": [3, 12, 7]})

    def test_a_name_cannot_break_out_of_the_call(self):
        js = m3.show_creature('x"}); alert("y', [])
        self.assertEqual(js.count("window.permaShowCreature("), 1)
        self.assertTrue(js.endswith(");"))
        self.assertIn('\\"', js)


if __name__ == "__main__":
    unittest.main()
