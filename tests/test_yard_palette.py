"""
tests/test_yard_palette.py — Placement › Yard (V3.72, F280; replaces
tests/test_shape_tool.py and tests/test_structures_grouped.py, whose tools it
replaces).

One list under six headings; each kind's options as the owner answered them
(Q6); one verb a kind; what each verb hands the map, which the map's tools and
``map_events`` already take; and fences and hedges in the simple app (Q2).
"""

import os
import shutil
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# A hedge's plant lists read the catalogue (V3.74): never the person's own.
from tests._support import qapp, temp_db  # noqa: E402
_TMP = temp_db()
import src.db.plants as _plants                                # noqa: E402

from src import yard_kinds as Y                                # noqa: E402


def setUpModule():
    _plants._DATA_DIR = _TMP
    _plants._DB_PATH = os.path.join(_TMP, "permadesign_test.db")
    _plants.init_db()


def tearDownModule():
    shutil.rmtree(_TMP, ignore_errors=True)

try:
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QColor
    from PyQt6.QtWidgets import QApplication
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


class ThePaletteTable(unittest.TestCase):
    """Qt-free: the table the tab reads."""

    def test_every_kind_is_under_one_heading(self):
        listed = [k for _h, keys in Y.PALETTE for k in keys]
        self.assertEqual(len(listed), len(set(listed)))
        kinds = [k for k in listed if k not in Y.ACTIONS]
        self.assertEqual(sorted(kinds), sorted(k.key for k in Y.KINDS))
        self.assertFalse(set(Y.ACTIONS) & set(Y.BY_KEY))
        # V3.75: the lawn's conversion stages are their own group. V3.81
        # (F278, the owner's D4): what is already here comes first.
        # V3.82 (F292): the Lawn conversion group retired into a bed's answer.
        self.assertEqual([h for h, _k in Y.PALETTE],
                         ["Already here", "Beds and ground", "Water",
                          "For wildlife", "Around the yard"])

    def test_already_here_holds_what_site_features_did(self):
        """V3.81, F278: Scan this area, a building, a tree, a hedge, a fence
        and a wall, the owner's list in V3.77, and a door, on a wall. And the
        driveway that leads up to one (V5.37, F581)."""
        self.assertEqual(dict(Y.PALETTE)[Y.ALREADY_HERE],
                         ("scan", "building", "driveway", "existing_tree",
                          "hedge", "fence", "wall", "door"))
        for key in Y.ACTIONS:
            self.assertTrue(Y.icon_of(key), key)

    def test_a_hedge_is_one_already_growing(self):
        """V3.75, the owner: the living fence and the windbreak planted rows,
        which the Plants tab's Row does; a hedge is one already there."""
        for key in ("fence", "wall", "hedge"):
            self.assertIn(key, dict(Y.PALETTE)[Y.ALREADY_HERE])
        self.assertNotIn("living_fence", Y.BY_KEY)
        self.assertNotIn("windbreak", Y.BY_KEY)
        self.assertEqual([v for v, _w in Y.HEDGE_KINDS],
                         ["cotoneaster", "caragana", "lilac", "cedar",
                          "other"])

    def test_the_owners_surfaces(self):
        """Q6, answered "those surfaces are fine"; gravel for a patio since V5.22
        (F537): "should not include hardscaping. replace with gravel", of a park
        whose fire circle is one; and after them concrete for a path since V5.40
        (F586), which is what the walk to a front door is made of."""
        path = Y.option(Y.BY_KEY["path"], "surface")
        patio = Y.option(Y.BY_KEY["patio"], "surface")
        self.assertEqual([w for _v, w in path.choices],
                         ["Flagstone", "Pavers", "Gravel", "Wood chips",
                          "Stepping stones", "Concrete"])
        self.assertEqual([w for _v, w in patio.choices],
                         ["Pavers", "Flagstone", "Concrete", "Gravel"])
        # A deck is wood, and since V5.42 as high as one says (F344).
        self.assertEqual([o.key for o in Y.BY_KEY["deck"].options], ["deck_cm"])

    def test_the_height_box_is_only_on_a_building_and_a_hedge(self):
        """The V3.69 trap: a Garden Bed given a height drew as a building. A
        hedge's height is what it shades from (V3.75)."""
        with_height = [k.key for k in Y.KINDS
                       if Y.option(k, "height_m") is not None]
        self.assertEqual(with_height, ["building", "hedge"])
        raised = Y.option(Y.BY_KEY["bed"], "raised_cm")
        self.assertEqual([v for v, _w in raised.choices], [0, 30, 45, 60, 90])

    def test_only_custom_is_advanced(self):
        self.assertEqual([k.key for k in Y.KINDS if k.advanced], ["custom"])

    def test_every_drawn_kind_has_its_map_colours(self):
        for k in Y.KINDS:
            if k.verb == Y.AREA:
                self.assertEqual(len(k.colours), 4, k.key)
                self.assertTrue(k.legacy_shape, k.key)
            elif k.verb == Y.LINE:
                self.assertEqual(len(k.colours), 1, k.key)

    def test_a_drawn_kind_is_stored_once_one_way(self):
        props = Y.drawn_props("deck")
        self.assertEqual((props["kind"], props["shape_type"],
                          props["element_type"]),
                         ("deck", "Patio / Deck", "custom_shape"))
        house = Y.drawn_props("building", building="house")
        self.assertEqual((house["element_type"], house["height_m"],
                          house["shape_type"]),
                         ("canopy_footprint", 6.0, "Building"))
        self.assertTrue(Y.is_building_footprint(house))
        wall = Y.drawn_props("wall")
        self.assertEqual((wall["element_type"], wall["style"]),
                         ("hedgerow", "wall"))
        # The stored kind wins over the older copy's shape type.
        feature = {"properties": Y.drawn_props("native_lawn")}
        self.assertEqual(Y.kind_of(feature).key, "native_lawn")
        self.assertEqual(Y.look_of(feature), "young_meadow")


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheYardTab(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def setUp(self):
        from src.yard_palette import YardPalette
        self.p = YardPalette()
        self.addCleanup(self.p.deleteLater)
        self.sent = []
        self.p.draw_area_requested.connect(lambda d: self.sent.append(
            ("area", d)))
        self.p.draw_line_requested.connect(lambda d: self.sent.append(
            ("line", d)))
        self.p.place_object_requested.connect(lambda d: self.sent.append(
            ("object", d)))

    def _kinds(self):
        return [head.child(i).data(0, Qt.ItemDataRole.UserRole)
                for head in self.p.groups() for i in range(head.childCount())]

    def test_scan_this_area_runs_the_scan_and_shows_its_settings(self):
        """V3.81, F278: Site › Features' scan, under Already here."""
        from PyQt6.QtWidgets import QLabel
        extras = QLabel("status")
        self.p.set_scan_extras(extras)
        self.assertTrue(extras.isHidden())
        scans = []
        self.p.scan_requested.connect(lambda: scans.append(1))
        self.assertTrue(self.p.choose("scan"))
        self.assertIsNone(self.p.kind())
        self.assertFalse(extras.isHidden())
        self.assertEqual(self.p._verb.text(), "Scan this area")
        self.p._on_verb()
        self.assertEqual(scans, [1])
        self.assertFalse(self.p.is_placing())
        self.p.choose("pond")
        self.assertTrue(extras.isHidden())

    def test_a_tree_already_here_is_placed_with_its_kind(self):
        """V3.81: Mark tree, with what it is (src/existing_trees.py)."""
        from unittest import mock
        trees = [("Picea glauca", "White Spruce", "evergreen")]
        with mock.patch("src.existing_trees.catalogue_trees",
                        return_value=trees):
            self.assertTrue(self.p.choose("existing_tree"))
            form = self.p._tree_form
            form.what.setCurrentIndex(form.what.findData("Picea glauca"))
            form.height.setValue(15.0)
            self.p._inputs["crown_m"].setValue(5.0)
            self.p._on_verb()
        kind, sd = self.sent[-1]
        self.assertEqual(kind, "object")
        self.assertEqual(sd["id"], "existing_tree")
        self.assertEqual((sd["height_m"], sd["size_m"]), (15.0, 5.0))
        self.assertEqual(sd["tree_species"], "Picea glauca")
        self.assertEqual(sd["tree_foliage"], "evergreen")
        self.assertEqual(sd["name"], "White Spruce")
        self.assertTrue(self.p.is_placing())

    def test_a_tree_s_outline_only_with_advanced_tools(self):
        self.p.choose("existing_tree")
        self.assertNotIn("tree_place", self.p._inputs)
        self.p.set_advanced_tools(True)
        self.p.choose("existing_tree")
        place = self.p._inputs["tree_place"]
        place.setCurrentIndex(place.findData("outline"))
        self.p._tree_form.what.setCurrentIndex(
            self.p._tree_form.what.findData("broadleaf"))
        self.p._on_verb()
        kind, cfg = self.sent[-1]
        self.assertEqual(kind, "area")
        self.assertEqual(cfg["shape_type"], "Tree canopy")
        self.assertEqual(cfg["tree_foliage"], "deciduous")

    def test_seven_groups_closed_that_cannot_be_chosen(self):
        """V3.75, the owner: "a bit messy ... some collapsing groupings"."""
        heads = self.p.groups()
        self.assertEqual([h.data(0, Qt.ItemDataRole.AccessibleTextRole)
                          for h in heads], [h for h, _k in Y.PALETTE])
        for h, (_words, keys) in zip(heads, Y.PALETTE):
            self.assertFalse(h.isExpanded())
            self.assertFalse(h.flags() & Qt.ItemFlag.ItemIsSelectable)
            shown = [k for k in keys
                     if k in Y.ACTIONS or not Y.BY_KEY[k].advanced]
            self.assertTrue(h.text(0).endswith(f"({len(shown)})"), h.text(0))

    def test_a_click_opens_a_group_and_choosing_a_kind_opens_its_own(self):
        head = self.p.groups()[2]                       # Water
        self.p._on_clicked(head)
        self.assertTrue(head.isExpanded())
        self.p._on_clicked(head)
        self.assertFalse(head.isExpanded())
        self.assertTrue(self.p.choose("rain_garden"))
        self.assertTrue(head.isExpanded())
        self.assertEqual(self.p.kind().key, "rain_garden")

    def test_fences_and_hedges_are_in_the_simple_app(self):
        keys = set(self._kinds())
        for key in ("fence", "wall", "hedge"):
            self.assertIn(key, keys)
        self.assertNotIn("custom", keys)
        self.p.set_advanced_tools(True)
        self.assertIn("custom", set(self._kinds()))

    def test_every_row_highlights_alike(self):
        """The owner: "only every 2nd item on the yard list highlights". The
        alternate rows' colour had been declared after the chosen one's. The
        colour is the plant and community lists' own since V5.12."""
        from src.list_photos import CHOSEN
        from src.yard_palette import LIST_STYLE
        self.assertNotIn("alternate", LIST_STYLE)
        self.assertFalse(self.p._list.alternatingRowColors())
        self.p.resize(320, 700)
        self.p.show()
        self.addCleanup(self.p.hide)
        colours = []
        for key in ("bed", "mulch", "lawn", "path"):     # rows 1 to 4
            self.p.choose(key)
            QApplication.processEvents()
            rect = self.p._list.visualItemRect(self.p._list.currentItem())
            image = self.p._list.viewport().grab().toImage()
            colours.append(image.pixelColor(rect.right() - 6,
                                            rect.center().y()).name())
        self.assertEqual(len(set(colours)), 1, colours)
        got, want = QColor(colours[0]), QColor(CHOSEN)
        for a, b in ((got.red(), want.red()), (got.green(), want.green()),
                     (got.blue(), want.blue())):
            self.assertLessEqual(abs(a - b), 3, colours[0])

    # ── An emoji for every kind (V3.78, F292; the owner's D7) ───────────────

    def test_every_row_has_its_emoji_and_reads_its_name(self):
        self.p.set_advanced_tools(True)
        rows = [head.child(i) for head in self.p.groups()
                for i in range(head.childCount())]
        self.assertEqual(len(rows), len(Y.KINDS) + len(Y.ACTIONS))
        for item in rows:
            key = item.data(0, Qt.ItemDataRole.UserRole)
            words = (Y.ACTIONS[key][0] if key in Y.ACTIONS
                     else Y.BY_KEY[key].words)
            self.assertTrue(Y.icon_of(key), key)
            self.assertEqual(item.text(0), f"{Y.icon_of(key)}  {words}")
            self.assertEqual(item.data(0, Qt.ItemDataRole.AccessibleTextRole),
                             words)

    def test_an_objects_emoji_is_its_map_markers(self):
        from src.db.structures import get_structure
        for kind in Y.KINDS:
            if kind.verb == Y.OBJECT:
                self.assertEqual(Y.icon_of(kind.key),
                                 get_structure(kind.struct_ids[0])["icon"],
                                 kind.key)

    def test_no_two_kinds_share_one(self):
        icons = [Y.icon_of(k.key) for k in Y.KINDS]
        self.assertEqual(len(icons), len(set(icons)))

    # ── Choosing while placing switches (V3.78, F294) ────────────────────────

    def test_the_kind_chosen_is_in_sight(self):
        """A press on a small picture opened its group, chose the kind, and
        left its row under the bottom of the list, which the kind's own form
        had just made shorter (V5.13)."""
        self.p.resize(400, 560)
        self.p.show()
        self.addCleanup(self.p.hide)
        for key in ("downspout", "bench", "bee_hotel", "existing_tree"):
            with self.subTest(key=key):
                self.assertTrue(self.p.choose(key))
                for _ in range(4):
                    self._app.processEvents()
                tree = self.p._list
                row = tree.visualItemRect(tree.currentItem())
                seen = tree.viewport().rect()
                self.assertGreater(row.height(), 0)
                self.assertGreaterEqual(row.top(), seen.top())
                self.assertLessEqual(row.bottom(), seen.bottom() + 1)

    def test_choosing_another_kind_while_placing_switches_to_it(self):
        """The owner's fire pit came down as the object chosen before it: the
        map stayed armed with the last one. The plant list has switched since
        V2.99; the Yard list does now."""
        self.p.choose("bee_hotel")
        self.p._on_verb()
        self.p.map_mode("structure")                 # the map is placing it
        self.p.choose("fire_pit")
        self.assertEqual([k for k, _d in self.sent], ["object", "object"])
        self.assertEqual(self.sent[-1][1]["id"], "fire_pit")
        self.assertTrue(self.p.is_placing())

    def test_from_an_object_to_an_area_or_a_line(self):
        self.p.choose("brush_pile")
        self.p._on_verb()
        self.p.choose("path")
        self.assertEqual(self.sent[-1][0], "area")
        self.p.map_mode("shape")
        self.p.choose("fence")
        self.assertEqual(self.sent[-1][0], "line")

    def test_once_the_map_stops_placing_choosing_only_looks(self):
        self.p.choose("bee_hotel")
        self.p._on_verb()
        for stopped in ("none", "plant"):            # Esc or Done; a plant armed
            self.p.map_mode(stopped)
            self.assertFalse(self.p.is_placing())
            before = len(self.sent)
            self.p.choose("compost_bin")
            self.assertEqual(len(self.sent), before)
            self.p.choose("bee_hotel")
            self.p._on_verb()

    def test_choosing_before_any_placing_only_looks(self):
        self.p.choose("pond")
        self.p.choose("bee_log")
        self.assertEqual(self.sent, [])

    def test_each_kind_says_its_verb(self):
        for key, verb in (("path", "Draw on the map"),
                          ("fence", "Draw on the map"),
                          ("bee_hotel", "Place on the map")):
            self.assertTrue(self.p.choose(key))
            self.assertEqual(self.p._verb.text(), verb, key)
            self.assertTrue(self.p._verb.isEnabled())

    def test_a_path_draws_with_its_surface(self):
        self.p.choose("path")
        self.p._inputs["surface"].setCurrentIndex(2)          # gravel
        self.p._verb.click()
        what, d = self.sent[-1]
        self.assertEqual(what, "area")
        self.assertEqual((d["kind"], d["surface"], d["shape_type"]),
                         ("path", "gravel", "Pathway"))
        self.assertEqual(d["height_m"], 0.0)

    def _choose(self, key, box, value):
        self.p.choose(key)
        self._answer(box, value)

    def _answer(self, box, value):
        w = {**self.p._inputs, **self.p._shape, **self.p._pattern}[box]
        if hasattr(w, "findData"):
            w.setCurrentIndex(w.findData(value))
        else:
            w.setValue(value)

    def _price(self):
        return "" if self.p._price.isHidden() else self.p._price.text()

    def test_how_deep_is_asked_of_a_loose_path(self):
        """V5.22, F534: in the words of what it is made of, and of no path
        that is laid stone by stone."""
        form = self.p._form
        self.p.choose("path")
        deep = self.p._inputs["depth_cm"]
        self.assertFalse(form.isRowVisible(deep))
        self.assertNotIn("depth_cm", self.p.payload())
        for surface, words in (("gravel", "Gravel to add"),
                               ("wood_chips", "Wood chips to add")):
            self._answer("surface", surface)
            self.assertTrue(form.isRowVisible(deep))
            self.assertEqual(form.labelForField(deep).text(), words + ":")
            self.assertEqual(deep.accessibleName(), words)
            self.assertEqual(self.p.payload()["depth_cm"], 10.0)
        self._answer("surface", "pavers")
        self.assertFalse(form.isRowVisible(deep))
        self.assertNotIn("depth_cm", self.p.payload())

    def test_what_a_path_costs_before_it_is_drawn(self):
        """V5.22, F534, the owner: "so I can use this app to estimate the cost
        of gravel paths"."""
        self.p.choose("path")
        self.assertEqual(self._price(), "")                 # flagstone
        self._answer("surface", "gravel")
        self.assertRegex(self._price(), r"^Gravel: about \$\d+–\$\d+ a m², "
                                        "plus delivery$")
        self._answer("place", "line")
        self._answer("line_width", 1.0)
        thin = self._price()
        self.assertRegex(thin, r"^Gravel: about \$\d+–\$\d+ a metre, ")
        self._answer("line_width", 2.0)
        self.assertNotEqual(self._price(), thin)
        self._answer("depth_cm", 0)
        self.assertEqual(self._price(), "Nothing to buy")
        self.assertEqual(self.p._inputs["depth_cm"].text(),
                         "None, it is there already")
        self._answer("surface", "flagstone")
        self.assertEqual(self._price(), "")

    def test_a_patio_of_gravel_is_asked_and_priced_as_a_path_is(self):
        """V5.22, F537: paving has neither question nor price."""
        deep_is_asked = lambda: self.p._form.isRowVisible(    # noqa: E731
            self.p._inputs["depth_cm"])
        self.p.choose("patio")
        self.assertEqual((self.p.payload()["surface"], deep_is_asked(),
                          self._price()), ("pavers", False, ""))
        self._answer("surface", "gravel")
        self.assertTrue(deep_is_asked())
        self.assertRegex(self._price(), r"^Gravel: about \$\d+–\$\d+ a m², "
                                        "plus delivery$")
        sent = self.p.payload()
        self.assertEqual((sent["surface"], sent["depth_cm"],
                          sent["fill_color"]),
                         ("gravel", 10.0, Y.GRAVEL_COLOURS[0]))
        self._answer("surface", "concrete")
        self.assertEqual((deep_is_asked(), self._price()), (False, ""))
        self.assertNotIn("depth_cm", self.p.payload())

    def test_a_rectangles_price_is_the_whole_of_it(self):
        self._choose("bed", "place", "rectangle")
        self.assertEqual(self._price(), "")                 # wood chips
        self._answer("covered", "gravel")
        self.assertRegex(self._price(), r"^Gravel: about \$\d+–\$\d+, "
                                        "plus delivery$")
        self._answer("how", "row")
        self.assertRegex(self._price(), r"^Gravel: about \$\d+–\$\d+ each, ")

    def test_an_answer_while_drawing_is_the_answer_drawn(self):
        """V5.22: a path started as flagstone and then made gravel came down as
        flagstone. The map is told again, and that it is the same thing in the
        hand, so that its corners and the box being typed in are left alone."""
        self.p.choose("path")
        self.p._on_verb()
        self.p.map_mode("shape")
        self.assertNotIn("again", self.sent[-1][1])
        self._answer("surface", "gravel")
        self.assertEqual((self.sent[-1][1]["surface"],
                          self.sent[-1][1]["again"]), ("gravel", True))
        many = len(self.sent)
        self._answer("depth_cm", 14)
        self.assertEqual(len(self.sent), many + 1)
        self.assertEqual(self.sent[-1][1]["depth_cm"], 14.0)
        self.p.map_mode("none")                             # drawn, or Esc
        self._answer("depth_cm", 9)
        self.assertEqual(len(self.sent), many + 1)

    def test_a_building_follows_what_it_is_until_changed(self):
        self.p.choose("building")
        what = self.p._inputs["building"]
        height = self.p._inputs["height_m"]
        what.setCurrentIndex(what.findData("house"))
        self.assertEqual(height.value(), 6.0)
        height.setValue(7.5)
        self.p._verb.click()
        _what, d = self.sent[-1]
        self.assertEqual((d["kind"], d["building"], d["height_m"]),
                         ("building", "house", 7.5))

    def test_the_first_building_is_the_house(self):
        """V5.13: the form had opened on a shed 2.4 m tall every time, and a
        house placed as a rectangle had started at a shed's 3 x 2.4 m."""
        here = set()
        self.p.buildings_here = lambda: here
        opens_on = []
        for drawn in ("house", "garage", "shed", None):
            self.p.choose("pond")
            self.p.choose("building")
            opens_on.append((self.p._inputs["building"].currentData(),
                             self.p._inputs["height_m"].value(),
                             self.p._shape["length"].value(),
                             self.p._shape["width"].value()))
            here.add(drawn)
        self.assertEqual(opens_on, [("house", 6.0, 12.0, 8.0),
                                    ("garage", 4.0, 6.0, 6.0),
                                    ("shed", 2.4, 3.0, 2.4),
                                    ("shed", 2.4, 3.0, 2.4)])

    def test_a_buildings_sides_follow_what_it_is(self):
        self.p.choose("building")
        self.p.set_building("garage")
        self.assertEqual([self.p._shape[k].value()
                          for k in ("length", "width")], [6.0, 6.0])
        self.p.set_building("palace")               # not one of ours
        self.assertEqual(self.p._inputs["building"].currentData(), "garage")
        self.p.choose("pond")
        self.p.set_building("house")                # and a pond is not one
        self.assertEqual(self.p.kind().key, "pond")

    def test_a_fence_draws_a_line_of_its_kind(self):
        self.p.choose("fence")
        box = self.p._inputs["fence_kind"]
        box.setCurrentIndex(box.findData("board"))
        self.p._verb.click()
        what, d = self.sent[-1]
        self.assertEqual(what, "line")
        self.assertEqual((d["kind"], d["style"], d["fence_kind"]),
                         ("fence", "fence", "board"))

    def test_a_hedge_is_what_it_is_at_its_size(self):
        """V3.75: what an existing hedge is, its height and width, which
        follow what it is until changed; no plants are chosen."""
        from PyQt6.QtWidgets import QComboBox
        self.p.choose("hedge")
        self.assertEqual(list(self.p._inputs),
                         ["hedge_kind", "height_m", "width_m"])
        what = self.p._inputs["hedge_kind"]
        self.assertIsInstance(what, QComboBox)
        what.setCurrentIndex(what.findData("caragana"))
        self.assertEqual((self.p._inputs["height_m"].value(),
                          self.p._inputs["width_m"].value()),
                         Y.HEDGE_SIZE_M["caragana"])
        self.p._inputs["height_m"].setValue(3.2)
        self.p._verb.click()
        what_, d = self.sent[-1]
        self.assertEqual(what_, "line")
        self.assertEqual((d["kind"], d["hedge_kind"], d["height_m"],
                          d["color"]),
                         ("hedge", "caragana", 3.2,
                          Y.HEDGE_COLOURS["caragana"]))
        self.assertNotIn("plant_ids", d)

    def test_an_area_is_placed_as_its_outline_a_rectangle_or_a_circle(self):
        """V3.75, the owner: "a few options, like circle, rectangle (where you
        put the dimensions), in addition to the fill area manner"."""
        self.p.choose("bed")
        place = self.p._shape["place"]
        self.assertEqual([place.itemData(i) for i in range(place.count())],
                         ["outline", "rectangle", "circle"])
        self.p._verb.click()
        self.assertEqual(self.sent[-1][1]["place"], "outline")
        form = self.p._form
        place.setCurrentIndex(place.findData("rectangle"))
        self.assertTrue(form.isRowVisible(self.p._shape["length"]))
        self.assertFalse(form.isRowVisible(self.p._shape["across"]))
        self.p._shape["length"].setValue(4.0)
        self.p._verb.click()
        d = self.sent[-1][1]
        self.assertEqual((d["place"], d["place_length_m"], d["place_width_m"]),
                         ("rectangle", 4.0, Y.SHAPE_SIZE_M["bed"][1]))
        # The choice carries to the next area; a circle needs only its width
        # across.
        self.p.choose("pond")
        place = self.p._shape["place"]
        self.assertEqual(place.currentData(), "rectangle")
        place.setCurrentIndex(place.findData("circle"))
        self.assertFalse(form.isRowVisible(self.p._shape["length"]))
        self.p._verb.click()
        d = self.sent[-1][1]
        self.assertEqual((d["place"], d["place_across_m"]),
                         ("circle", Y.SHAPE_ACROSS_M["pond"]))
        # A line and an object have no such choice.
        for key in ("fence", "bee_hotel"):
            self.p.choose(key)
            self.assertEqual(self.p._shape, {})

    def test_an_object_is_placed_at_its_size(self):
        self.p.choose("bee_hotel")
        size = self.p._inputs["size_m"]
        size.setValue(0.9)
        self.p._verb.click()
        what, d = self.sent[-1]
        self.assertEqual((what, d["id"], d["size_m"]),
                         ("object", "bee_hotel", 0.9))

    def test_a_downspout_and_a_tap_are_asked_for_no_length(self):
        """A downspout's "Length: 0.3 m" was its splash block's, and read as
        how far its pipe runs."""
        from src.db.structures import get_structure
        for key in ("downspout", "spigot"):
            with self.subTest(key=key):
                self.p.choose(key)
                self.assertNotIn("size_m", self.p._inputs)
                self.p._verb.click()
                what, d = self.sent[-1]
                self.assertEqual((what, d["id"], d["size_m"]), (
                    "object", key, get_structure(key)["size_m"]))
        self.p.choose("door")
        self.assertIn("size_m", self.p._inputs, "a door's width is known")

    def test_a_raised_bed(self):
        self.p.choose("bed")
        raised = self.p._inputs["raised_cm"]
        raised.setCurrentIndex(raised.findData(60))
        self.p._verb.click()
        _what, d = self.sent[-1]
        self.assertEqual((d["kind"], d["raised_cm"], d["shape_type"]),
                         ("bed", 60, "Garden Bed"))

    def test_every_control_has_a_name(self):
        for key in [k.key for k in Y.KINDS if not k.advanced]:
            self.p.choose(key)
            for w in list(self.p._inputs.values()) + list(
                    self.p._shape.values()):
                self.assertTrue(w.accessibleName(), key)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class WhatTheMapHandlersStore(unittest.TestCase):
    """The palette's payload, through the mode stash and the map's finished
    callbacks, to the stored feature (no window: the controllers alone)."""

    def _main(self):
        from unittest import mock
        main = mock.MagicMock()
        main._project = {"features": []}
        return main

    def test_an_area_is_stored_with_its_kind(self):
        from src.controllers.map_events import MapEventRouter
        from src.controllers.mode import ModeController
        main = self._main()
        payload = {**Y.drawn_props("deck"), "label": "", "height_m": 0.0}
        payload.pop("element_type")
        ModeController(main)._enter_shape_mode(payload)
        MapEventRouter(main)._on_shape_complete(
            "s1", "[[53.5,-113.5],[53.5,-113.4999],[53.5001,-113.4999]]", "",
            "Patio / Deck", "#a1887f", "#6d4c41", 0.4, "", 6.0, 0.0)
        props = main._project["features"][-1]["properties"]
        self.assertEqual((props["element_type"], props["kind"]),
                         ("custom_shape", "deck"))

    def test_a_building_is_stored_as_a_shade_caster(self):
        from src.controllers.map_events import MapEventRouter
        from src.controllers.mode import ModeController
        main = self._main()
        payload = Y.drawn_props("building", building="garage")
        payload.pop("element_type")
        ModeController(main)._enter_shape_mode(payload)
        MapEventRouter(main)._on_shape_complete(
            "s1", "[[53.5,-113.5],[53.5,-113.4999],[53.5001,-113.4999]]", "",
            "Building", "#8d6e63", "#5d4037", 0.3, "", 6.0, 4.0)
        props = main._project["features"][-1]["properties"]
        self.assertEqual((props["element_type"], props["kind"],
                          props["building"], props["height_m"]),
                         ("canopy_footprint", "building", "garage", 4.0))
        self.assertTrue(props["cast_shade"])
        self.assertGreater(props["canopy_radius_m"], 0)

    def test_a_size_typed_while_placing_keeps_the_keys(self):
        """The map takes the keys for R when it is given a rectangle to put
        down, and not while the form is being typed in (V5.22)."""
        from src.controllers.mode import ModeController
        payload = {**Y.drawn_props("bed"), "place": "rectangle",
                   "place_length_m": 3, "place_width_m": 1}
        for again, focus in ((False, 1), (True, 0)):
            main = self._main()
            ModeController(main)._enter_shape_mode(
                dict(payload, **({"again": True} if again else {})))
            self.assertEqual(main.map_widget.setFocus.call_count, focus)

    def test_an_area_from_site_features_is_not_given_a_kind(self):
        """An outline armed with no kind (as Site › Features' Draw building
        did until V3.81) is stored as before."""
        from src.controllers.map_events import MapEventRouter
        from src.controllers.mode import ModeController
        main = self._main()
        ModeController(main)._enter_shape_mode(
            {"shape_type": "Building footprint", "height_m": 5.0})
        MapEventRouter(main)._on_shape_complete(
            "s1", "[[53.5,-113.5],[53.5,-113.4999],[53.5001,-113.4999]]", "",
            "Building footprint", "#8d6e63", "#5d4037", 0.3, "", 6.0, 5.0)
        props = main._project["features"][-1]["properties"]
        self.assertNotIn("kind", props)
        self.assertEqual(props["element_type"], "canopy_footprint")

    def test_a_line_is_stored_with_its_kind(self):
        from src.controllers.map_events import MapEventRouter
        from src.controllers.mode import ModeController
        main = self._main()
        ModeController(main)._enter_hedgerow_mode(
            {**Y.drawn_props("fence", fence_kind="chain_link"),
             "width_m": 0.3})
        MapEventRouter(main)._on_hedgerow_complete(
            "h1", "[[53.5,-113.5],[53.5,-113.4999]]", "", "fence", 7.0, 0)
        props = main._project["features"][-1]["properties"]
        self.assertEqual((props["kind"], props["fence_kind"]),
                         ("fence", "chain_link"))

    def test_a_hedge_is_stored_as_what_it_is(self):
        from src.controllers.map_events import MapEventRouter
        from src.controllers.mode import ModeController
        main = self._main()
        ModeController(main)._enter_hedgerow_mode(
            Y.drawn_props("hedge", hedge_kind="cedar", height_m=2.2))
        MapEventRouter(main)._on_hedgerow_complete(
            "h1", "[[53.5,-113.5],[53.5,-113.4999]]", "", "hedge", 7.0, 0)
        props = main._project["features"][-1]["properties"]
        self.assertEqual((props["kind"], props["hedge_kind"], props["height_m"],
                          props["width_m"]), ("hedge", "cedar", 2.2,
                                              Y.HEDGE_SIZE_M["cedar"][1]))


if __name__ == "__main__":
    unittest.main()
