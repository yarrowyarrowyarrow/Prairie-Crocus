"""
tests/test_existing_trees.py — what a tree already in the yard is, as the
person says it (V3.81, F276).

The V3.69 tester found scanned trees missed, their heights off and conifers
mixed with broadleaf trees, and every one drawn as the generic tree, every
unknown one as a spruce. These hold the person's word: one list (not sure, a
conifer, a broadleaf tree, a catalogue tree by name) and a height, saved as one
undo step from the map's *Tree details…*, and what each answer draws.
"""

import os
import random
import sys
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
from src import existing_trees as et  # noqa: E402
from src import fruit_trees, town_trees  # noqa: E402
from src import tree_habit  # noqa: E402

_ROOT = Path(__file__).resolve().parent.parent
_TREES = [("Betula papyrifera", "Paper Birch", "deciduous"),
          ("Picea glauca", "White Spruce", "evergreen"),
          ("Populus tremuloides", "Trembling Aspen", "deciduous")]

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


class TestTheAnswers(unittest.TestCase):
    def test_the_list_starts_with_the_general_answers(self):
        values = [v for v, _w in et.choices(_TREES)]
        self.assertEqual(values[:3], ["", "conifer", "broadleaf"])
        # Then every tree by name, the catalogue's among the fruit trees
        # (V5.21, F527) and the trees people plant in town (V5.39, F585).
        self.assertEqual(sorted(values[3:]), sorted(
            [t[0] for t in _TREES] + [t["scientific_name"] for t in
                                      fruit_trees.trees() + town_trees.trees()]))
        names = [w.lower() for _v, w in et.choices(_TREES)][3:]
        self.assertEqual(names, sorted(names))

    def test_only_a_fruit_tree_stays_one_to_plant(self):
        """V5.21, F527: *Tree details…* on a planted apple. Another fruit is
        still to be planted; a birch or a conifer is a tree that stands."""
        apple = fruit_trees.props_for("apple", 4.5, 4.5)
        pear = dict(apple)
        et.apply_choice(pear, "Pyrus communis", trees=_TREES)
        self.assertTrue(fruit_trees.to_plant(pear))
        self.assertEqual(pear["label"], "Pear tree")
        for other in ("Betula papyrifera", et.CONIFER, et.NOT_SURE):
            props = dict(apple)
            et.apply_choice(props, other, trees=_TREES)
            self.assertNotIn(fruit_trees.MARK, props, other)

    def test_a_named_tree_sets_its_foliage_and_label(self):
        props = {"label": "Tree (detected)", "height_m": 9.0}
        self.assertTrue(et.apply_choice(props, "Picea glauca", trees=_TREES))
        self.assertEqual(props["tree_species"], "Picea glauca")
        self.assertEqual(props["tree_foliage"], "evergreen")
        self.assertEqual(props["label"], "White Spruce")
        self.assertEqual(et.choice_of(props), "Picea glauca")

    def test_a_general_answer_forgets_the_name(self):
        props = {"label": "Paper Birch", "tree_species": "Betula papyrifera",
                 "tree_foliage": "deciduous"}
        et.apply_choice(props, et.CONIFER, trees=_TREES)
        self.assertNotIn("tree_species", props)
        self.assertEqual(props["tree_foliage"], "evergreen")
        self.assertEqual(props["label"], et.PLAIN_LABEL)
        et.apply_choice(props, et.NOT_SURE, trees=_TREES)
        self.assertNotIn("tree_foliage", props)
        self.assertEqual(et.choice_of(props), et.NOT_SURE)

    def test_the_height_and_no_change(self):
        props = {"tree_foliage": "deciduous", "height_m": 9.0}
        self.assertFalse(et.apply_choice(props, et.BROADLEAF, height_m=9.0,
                                         trees=_TREES))
        self.assertTrue(et.apply_choice(props, et.BROADLEAF, height_m=12.34,
                                        trees=_TREES))
        self.assertEqual(props["height_m"], 12.3)

    def test_what_the_scan_knew_is_said(self):
        """V3.95: the City's record, measured or estimated, and whose class
        it is reach the form; they were stored and shown nowhere at first."""
        named = {"source": "city+lidar", "tree_species": "Betula papyrifera",
                 "tree_record": "A City tree (boulevard), trunk 17 cm, "
                                "planted 1990"}
        self.assertEqual(et.scan_words(named),
                         "A City tree (boulevard), trunk 17 cm, planted 1990. "
                         "The scan measured its height and crown from the "
                         "air, by laser (LiDAR).")
        guessed = et.scan_words({"source": "city", "tree_record": "A City tree"})
        self.assertIn("estimated from its trunk, not measured", guessed)
        classed = et.scan_words({"source": "lidar",
                                 "tree_foliage": "evergreen",
                                 "foliage_from": "the city's canopy map"})
        self.assertTrue(classed.endswith(
            "Conifer or broadleaf is from the city's canopy map."), classed)
        self.assertEqual(et.scan_words({"source": "osm"}), "")
        self.assertEqual(et.scan_words({}), "")

    def test_the_persons_class_is_theirs(self):
        """Choosing the class (or a name) drops the map's credit; a height
        alone keeps it."""
        props = {"source": "lidar", "tree_foliage": "evergreen",
                 "foliage_from": "the map", "height_m": 9.0}
        et.apply_choice(props, et.CONIFER, height_m=11.0, trees=_TREES)
        self.assertEqual(props["foliage_from"], "the map")
        et.apply_choice(props, et.BROADLEAF, trees=_TREES)
        self.assertNotIn("foliage_from", props)
        props = {"tree_foliage": "deciduous", "foliage_from": "the map"}
        et.apply_choice(props, "Betula papyrifera", trees=_TREES)
        self.assertNotIn("foliage_from", props)

    def test_an_unknown_name_is_refused(self):
        props = {}
        self.assertFalse(et.apply_choice(props, "Quercus robur", trees=_TREES))
        self.assertEqual(props, {})

    def test_what_draws_it(self):
        self.assertEqual(et.drawn_as({"tree_species": "Betula papyrifera"}),
                         ("Betula papyrifera", "named"))
        self.assertEqual(et.drawn_as({"tree_foliage": "evergreen"}),
                         ("Picea glauca", "stand_in"))
        self.assertEqual(et.drawn_as({"tree_foliage": "deciduous"}),
                         ("Populus tremuloides", "stand_in"))
        self.assertEqual(et.drawn_as({}), (None, "unknown"))
        self.assertIn("all year", et.drawn_words({}))
        self.assertIn("White Spruce", et.drawn_words(
            {"tree_foliage": "evergreen"}))

    def test_the_stand_ins_are_read_trees_in_the_catalogue(self):
        """A stand-in must be drawn with a read crown (V3.50), or it is the
        generic tree the tester called a placeholder."""
        import json
        from src.tree_habit import form_for
        rows = {r["scientific_name"]: r for r in json.loads(
            (_ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
        for fol, sci in et.STAND_INS.items():
            self.assertIn(sci, rows)
            self.assertEqual(rows[sci]["deciduous_evergreen"], fol)
            self.assertIsNotNone(form_for(rows[sci]), sci)

    def test_the_example_pack_may_carry_a_species(self):
        from src import region
        self.assertIn("tree_species", region.EXAMPLE_POINTS["existing_tree"])


class TestHowMuchIsBareTrunk(unittest.TestCase):
    """V4.76: a tree wide for its height has stood in the open and kept its
    low limbs. A boulevard tree 14 m high and 11 wide, drawn with a grove
    aspen's trunk, was an umbrella on a pole."""

    def test_the_wider_the_crown_the_lower_it_starts(self):
        # An aspen: 0.55 of its height bare, recorded 5 m wide at 20.
        got = [et.bare_trunk(0.55, 0.25, w / 14.0, 14.0)
               for w in (3.0, 3.5, 5.0, 7.0, 9.0)]
        self.assertEqual(got[:2], [0.55, 0.55], "no wider than recorded: as recorded")
        self.assertEqual(got, sorted(got, reverse=True))
        self.assertLess(got[-1], 0.25)

    def test_there_is_room_to_walk_under_it(self):
        self.assertAlmostEqual(14.0 * et.bare_trunk(0.55, 0.25, 2.0, 14.0),
                               et.HEADROOM_M, places=1)
        # And a tree that never had a bare trunk is given none.
        self.assertEqual(et.bare_trunk(0.02, 0.2, 0.9, 14.0), 0.02)

    def test_nothing_known_is_left_alone(self):
        for args in ((None, 0.25, 0.8, 14.0), (0.55, 0.0, 0.8, 14.0),
                     (0.55, 0.25, 0.0, 14.0), (0.55, 0.25, 0.8, 0.0)):
            self.assertEqual(et.bare_trunk(*args), args[0])

    def test_the_scene_is_built_by_it(self):
        from src.db.plants import init_db
        from src.scene_contract import build_scene
        temp_db()
        init_db()

        def tree(i, h, across, **props):
            return {"type": "Feature",
                    "properties": dict({"element_type": "existing_tree",
                                        "height_m": h,
                                        "canopy_radius_m": across / 2}, **props),
                    "geometry": {"type": "Point",
                                 "coordinates": [-113.5 + 3e-4 * i, 53.5]}}

        scene = build_scene({"type": "FeatureCollection", "properties": {},
                             "features": [
            tree(0, 14.0, 11.0, tree_foliage="deciduous"),
            tree(1, 20.0, 5.0, tree_foliage="deciduous"),
            tree(2, 12.0, 4.0, tree_foliage="evergreen")]}, year=5)
        clear = [p["drawn"]["clear"] for p in scene["plants"]]
        # (0.55, 7.7 m of pole, before.)
        self.assertLess(clear[0] * 14.0, 4.0, "a boulevard tree's lowest limbs")
        self.assertEqual(clear[1], 0.55, "one as narrow as a grove's is as recorded")
        self.assertEqual(clear[2], 0.02)


class TestTheCrownItIsGrownAs(unittest.TestCase):
    """V4.93 (F401): a measured tree shares its crown with those of about its
    size. The example park's ravine forest had one grown for each of its 155
    trees, a third of all the work of opening the 3D view there."""

    @classmethod
    def setUpClass(cls):
        rng = random.Random(493)
        cls.wood = [(round(rng.uniform(2.4, 26.0), 1), round(rng.uniform(1.6, 17.0), 1))
                    for _ in range(400)]

    def test_no_crown_is_stretched_by_more_than_an_eighth(self):
        most = et.GROWN_STEP ** 0.5 + 1e-3
        for h, across in self.wood:
            high, wide = et.grown_as(h, across)
            for a, b in ((h, high), (across / h, wide / high)):
                self.assertLess(max(a / b, b / a), most, (h, across))

    def test_a_size_of_the_row_is_itself(self):
        # Or a tree would be given another crown each time it was asked for.
        for h, across in self.wood:
            size = et.grown_as(h, across)
            for x, y in zip(et.grown_as(*size), size):
                self.assertAlmostEqual(x, y, places=2)

    def test_there_are_few_of_them(self):
        forest = [(h, w) for h, w in self.wood if 0.15 < w / h < 1.15][:150]
        self.assertEqual(len(forest), 150)
        self.assertLess(len({et.grown_as(*t) for t in forest}), 75)

    def test_the_tree_is_as_large_as_it_was_measured(self):
        plants = [{"plant_type": "tree", "existing": True, "height_m": 13.7, "canopy_m": 7.8,
                   "mature_height_m": 13.7, "mature_canopy_m": 7.8, "scientific_name": "Populus tremuloides",
                   "leaf_data_source": "photo", "leaf_shape": "orbicular", "leaf_size_cm": 5.0,
                   "crown_shape": "oval", "crown_clear": 0.3, "limb_habit": "ascending", "woody_stems": 1}]
        plants.append({**plants[0], "existing": False})
        tree_habit.apply_tree_habits(plants)
        here, other = (p["drawn"] for p in plants)
        self.assertEqual((here["height_m"], here["canopy_m"]), (13.7, 7.8))
        self.assertEqual((here["mature_h"], here["mature_w"]), et.grown_as(13.7, 7.8))
        self.assertEqual((other["mature_h"], other["mature_w"]), (13.7, 7.8),
                         "a catalogue tree's numbers are its species' own")
        self.assertEqual(plants[0]["mature_height_m"], 13.7)


class TestATreeNobodyHasSaid(unittest.TestCase):
    """F479 (V5.13): on a scanned lot up to half the trees have no kind, and in
    3D each was a black pole with a dozen black clumps, between crowns drawn
    limb by limb. The use test took them for palms."""

    def test_it_is_grown_as_the_others_are_at_its_own_size(self):
        look = et.plain_look("", 3.0, -4.0, 9.4, 3.6)
        d = look["drawn"]
        self.assertEqual(d["body"], tree_habit.BODY)
        self.assertIn(d["form"], tree_habit.SHAPES)
        self.assertIn(d["limbs"], tree_habit.LIMBS)
        self.assertEqual(d["spray"], "leaf", "leaves, as nobody said needles")
        self.assertFalse(d["catkins_hang"])
        self.assertEqual((d["height_m"], d["canopy_m"], d["x"], d["y"]),
                         (9.4, 3.6, 3.0, -4.0))
        self.assertEqual((d["mature_h"], d["mature_w"]), et.grown_as(9.4, 3.6))

    def test_the_wider_it_is_the_lower_its_crown_begins(self):
        clear = [et.plain_look("", 0, 0, 12.0, w)["drawn"]["clear"]
                 for w in (3.0, 6.0, 9.0, 12.0)]
        self.assertEqual(clear, sorted(clear, reverse=True))
        self.assertEqual(clear[0], et.PLAIN_CROWN["crown_clear"])
        self.assertGreaterEqual(12.5 * clear[-1], et.HEADROOM_M - 0.05)

    def test_it_is_as_light_as_a_tree_and_no_kinds_green(self):
        def rgb(hexed):
            return [int(hexed[i:i + 2], 16) for i in (1, 3, 5)]

        def light(c):
            return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        crown, bark = rgb(et.UNKNOWN_COLOUR), rgb(et.UNKNOWN_BARK)
        self.assertGreater(light(crown), 145)
        self.assertGreater(light(bark), 115)
        self.assertLess(max(crown) - min(crown), 30, "neutral")

    def test_a_conifer_with_no_row_to_draw_it_keeps_the_viewers_own(self):
        self.assertEqual(et.plain_look("evergreen", 0, 0, 9.0, 4.0),
                         {"color": et.KNOWN_COLOUR})


class _Main:
    def __init__(self, props):
        self._project = {"features": [{
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [-113.5, 53.5]},
            "properties": dict(props)}]}
        self.checkpoints, self.reloaded, self.modified = [], 0, 0
        main = self

        class _P:
            @contextmanager
            def checkpoint(self, label):
                main.checkpoints.append(label)
                yield

        class _E:
            def _reload_existing_features(self):
                main.reloaded += 1
        self._persistence = _P()
        self._map_events = _E()

    def _mark_modified(self):
        self.modified += 1


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestTreeDetailsFromTheMap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def setUp(self):
        patcher = mock.patch("src.existing_trees.catalogue_trees",
                             return_value=_TREES)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _open(self, main, choice, height, crown=None):
        from src import tree_details

        def answer(dialog):
            form = dialog.form
            form.what.setCurrentIndex(form.what.findData(choice))
            form.height.setValue(height)
            if crown is not None:
                form.crown.setValue(crown)
            return 1
        with mock.patch("src.tree_details._exec", side_effect=answer):
            return tree_details.open_for(main, "m1", "existing_tree", 53.5,
                                         -113.5)

    def test_an_answer_is_one_undo_step_and_redraws(self):
        main = _Main({"element_type": "existing_tree", "height_m": 8.0,
                      "struct_id": "existing_tree", "label": "Tree"})
        self.assertTrue(self._open(main, "Populus tremuloides", 15.0))
        props = main._project["features"][0]["properties"]
        self.assertEqual(props["tree_species"], "Populus tremuloides")
        self.assertEqual(props["height_m"], 15.0)
        self.assertEqual(main.checkpoints, ["tree details"])
        self.assertEqual(main.reloaded, 1)

    def test_the_crown_across_is_said_too(self):
        """V3.96: the owner asked to set a tree's size, crown and all."""
        main = _Main({"element_type": "existing_tree", "height_m": 8.0,
                      "canopy_radius_m": 2.0, "struct_id": "existing_tree",
                      "label": "Tree"})
        self.assertTrue(self._open(main, et.NOT_SURE, 8.0, crown=9.0))
        props = main._project["features"][0]["properties"]
        self.assertEqual(props["canopy_radius_m"], 4.5)
        self.assertEqual(main.checkpoints, ["tree details"])

    def test_nothing_changed_saves_nothing(self):
        main = _Main({"element_type": "existing_tree", "height_m": 8.0,
                      "struct_id": "existing_tree", "label": "Tree"})
        self.assertFalse(self._open(main, et.NOT_SURE, 8.0))
        self.assertEqual(main.checkpoints, [])

    def test_the_form_says_how_it_will_be_drawn_as_it_is_chosen(self):
        from src.tree_details import TreeDetailsForm
        form = TreeDetailsForm(trees=_TREES)
        form.show_tree({"element_type": "existing_tree", "height_m": 8.0,
                        "source": "canopy-height"})
        self.assertIn("all year", form.note.text())
        self.assertIn("2018 to 2020", form.note.text())
        form.what.setCurrentIndex(form.what.findData(et.CONIFER))
        self.assertIn("White Spruce", form.note.text())

    def test_the_form_says_what_the_scan_knew(self):
        from src.tree_details import TreeDetailsForm
        form = TreeDetailsForm(trees=_TREES)
        form.show_tree({"element_type": "existing_tree", "height_m": 6.0,
                        "source": "city", "label": "Green Ash",
                        "tree_foliage": "deciduous",
                        "tree_record": "A City tree (boulevard), trunk 12 cm"})
        text = form.note.text()
        self.assertTrue(text.startswith("A City tree (boulevard), trunk "
                                        "12 cm. Its height and crown are "
                                        "estimated"), text)
        self.assertIn("drawn as its kind", text)   # and how it is drawn
        self.assertEqual(form.what.currentText(), "Green Ash")

    def test_switching_a_named_tree_s_foliage_forgets_its_name(self):
        from src import tree_edit_flow
        main = _Main({"element_type": "existing_tree", "height_m": 8.0,
                      "struct_id": "existing_tree", "label": "Paper Birch",
                      "tree_species": "Betula papyrifera",
                      "tree_foliage": "deciduous"})
        tree_edit_flow.on_existing_feature_foliage(
            main, "m1", "existing_tree", 53.5, -113.5, "evergreen")
        props = main._project["features"][0]["properties"]
        self.assertEqual(props["tree_foliage"], "evergreen")
        self.assertNotIn("tree_species", props)


class TestTheMapOffersIt(unittest.TestCase):
    def test_the_right_click_menu_asks_the_bridge(self):
        js = (_ROOT / "html" / "map" / "05-features.js").read_text(encoding="utf-8")
        self.assertIn("Tree details…", js)
        self.assertIn("bridge.onExistingTreeDetails(", js)
        py = (_ROOT / "src" / "map_widget.py").read_text(encoding="utf-8")
        self.assertIn("def onExistingTreeDetails(", py)


if __name__ == "__main__":
    unittest.main()
