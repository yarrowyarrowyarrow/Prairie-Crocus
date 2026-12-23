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
import sys
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
from src import existing_trees as et  # noqa: E402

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
        self.assertEqual(values[3:], [t[0] for t in _TREES])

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
        self.assertIn("Trembling Aspen", text)     # and how it is drawn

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
