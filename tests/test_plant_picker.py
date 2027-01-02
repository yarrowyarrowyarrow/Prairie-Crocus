"""
tests/test_plant_picker.py — one picker for three screens (F192, V3.00).

The picker drives the real query against a temp catalogue: a filter that is
drawn but not wired is the dead-control shape this app has shipped before, and
only pressing the control catches it. Also here: what each part of a row says
about itself (finding 5 of the V2.98 review), and the community builder, which
had a picker of its own until V3.00.
"""

import os
import shutil
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
_TMP = temp_db()
import src.db.plants as _plants  # noqa: E402

try:
    from PyQt6.QtCore import QRect, Qt
    from PyQt6.QtWidgets import QApplication, QWidget  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except Exception:                                          # noqa: BLE001
    _HAVE_QT = False


def tearDownModule():
    shutil.rmtree(_TMP, ignore_errors=True)


def _app():
    return qapp()


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestThePicker(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = _app()
        _plants.init_db()

    def setUp(self):
        from src.plant_picker import PlantPicker
        self.holder = QWidget()
        self.addCleanup(self.holder.deleteLater)
        self.picker = PlantPicker(self.holder)
        self.picker.refresh()

    def test_a_side_panel_starts_folded_and_says_nothing_is_on(self):
        self.assertFalse(self.picker.filters_open())
        self.assertEqual(self.picker.chip_texts(), [])
        self.assertEqual(self.picker.none_label.text(), "None on")
        self.assertFalse(self.picker.none_label.isHidden())
        self.assertTrue(self.picker.clear_button.isHidden())

    def test_the_folded_line_names_what_is_on_and_clear_clears_it(self):
        self.picker.chips["native_only"].setChecked(True)
        self.picker.set_facet("type", ["shrub"])
        self.assertEqual(self.picker.chip_texts(), ["Kind: Shrubs", "Native to Alberta"])
        self.assertTrue(self.picker.none_label.isHidden())
        self.assertFalse(self.picker.clear_button.isHidden())
        before = len(self.picker.rows())
        self.picker.clear_button.click()
        self.assertEqual(self.picker.chip_texts(), [])
        self.assertFalse(self.picker.chips["native_only"].isChecked())
        self.assertEqual(self.picker.combos["type"].checked_keys(), [])
        self.assertGreater(len(self.picker.rows()), before)

    def test_clear_keeps_what_was_typed(self):
        self.picker.search_box.setText("aster")
        self.picker.chips["fruit_to_pick"].setChecked(True)
        self.picker.clear_filters()
        self.assertEqual(self.picker.search_box.text(), "aster")
        self.assertTrue(all("aster" in (r["common_name"] + r["scientific_name"]
                                        + (r.get("permaculture_uses") or "")
                                        ).lower() for r in self.picker.rows()))

    def test_the_chips_show_only_while_folded(self):
        """V3.57: open, a chip beside its own toggle said one filter twice."""
        self.picker.chips["native_only"].setChecked(True)
        chip = self.picker.filter_line.chips()[0]
        self.assertFalse(chip.isHidden())
        self.picker.set_filters_open(True)
        self.assertTrue(chip.isHidden())
        self.assertTrue(self.picker.none_label.isHidden())
        self.assertFalse(self.picker.clear_button.isHidden())
        self.picker.set_filters_open(False)
        self.assertFalse(chip.isHidden())

    def test_the_filters_button_folds_and_unfolds(self):
        self.picker.filters_button.click()
        self.assertTrue(self.picker.filters_open())
        self.assertIn("▾", self.picker.filters_button.text())
        self.picker.filters_button.click()
        self.assertFalse(self.picker.filters_open())

    def test_every_control_has_a_name_a_screen_reader_can_read(self):
        """The review found one filter of nine with a name."""
        for key, combo in self.picker.combos.items():
            self.assertTrue(combo.accessibleName().endswith(" filter"), key)
            self.assertEqual(combo.lineEdit().accessibleName(),
                             combo.accessibleName())
        for key, chip in self.picker.chips.items():
            self.assertTrue(chip.text(), key)
            self.assertTrue(chip.accessibleDescription(), key)
        self.assertEqual(self.picker.search_box.accessibleName(),
                         "Search plants")
        self.assertEqual(self.picker.order_combo.accessibleName(),
                         "Order plants by")

    def test_every_quality_reaches_the_query(self):
        """Each one narrows the shipped catalogue (the least, Native, by
        nine), so a quality that comes back with every plant is not wired."""
        every = len(self.picker.rows())
        for key, chip in self.picker.chips.items():
            chip.setChecked(True)
            narrowed = len(self.picker.rows())
            chip.setChecked(False)
            self.assertLess(narrowed, every, key)
            self.assertGreater(narrowed, 0, key)

    def test_set_criteria_replaces_rather_than_merges(self):
        self.picker.chips["fruit_to_pick"].setChecked(True)
        self.picker.set_criteria({"type": ["tree"]})
        self.assertFalse(self.picker.chips["fruit_to_pick"].isChecked())
        self.assertEqual({r["plant_type"] for r in self.picker.rows()}, {"tree"})

    def test_best_picks_first_is_the_default_and_no_site_no_suits(self):
        """PR-2 (V3.26): the default order is the ranking, first in the
        list, and equals plant_priority.rank."""
        from src import plant_filters as pf, plant_priority
        self.assertEqual(self.picker.order(), "priority")
        self.assertEqual(pf.ORDERS[0][0], "priority")
        self.assertEqual(self.picker.order_combo.currentText(),
                         "Most wildlife first")
        rows = self.picker.rows()
        self.assertEqual([r["id"] for r in rows],
                         [r["id"] for r in plant_priority.rank(
                             rows, place=self.picker.place())])
        # Four orders since V3.57 (the owner); "suits" and "wildlife" left
        # the menu but order_plants still reads them.
        combo = self.picker.order_combo
        self.assertEqual([combo.itemText(i) for i in range(combo.count())],
                         ["Most wildlife first", "Name", "Kind",
                          "Tallest first"])
        self.assertEqual(combo.findData("suits"), -1)

    def test_recorded_near_this_site_still_works_with_a_site(self):
        """Offered once there is a pin, and no longer chosen for the reader."""
        self.picker.set_site((53.55, -113.49), zone=3)
        self.assertEqual(self.picker.order(), "priority")
        self.picker.set_order("suits")
        self.assertEqual(self.picker.order(), "suits")
        names = [r["common_name"] for r in self.picker.rows()]
        from src.zoning import needs_standing_water
        wet = [needs_standing_water(r) for r in self.picker.rows()]
        self.assertEqual(wet, sorted(wet), "pond plants are not last")
        self.assertEqual(len(names), len(set(names)))
        # The reader's own choice survives a new site.
        self.picker.set_order("type")
        self.picker.set_site((50.0, -110.0), zone=4)
        self.assertEqual(self.picker.order(), "type")

    def test_losing_the_site_leaves_suits(self):
        self.picker.set_site((53.55, -113.49))
        self.picker.set_order("suits")
        self.picker.set_site(None)
        self.assertEqual(self.picker.order(), "priority")

    def test_an_edmonton_pin_leads_with_the_edmonton_list(self):
        """PR-2's acceptance: the first 20 hold no plant off the list."""
        from src import native_here
        self.picker.set_site((53.55, -113.49), zone=3)
        names = native_here.native_names("edmonton")
        first = self.picker.rows()[:20]
        self.assertTrue(all(r["scientific_name"] in names for r in first))

    def test_the_selection_survives_a_reorder(self):
        self.picker.view.setCurrentIndex(self.picker.model.index(5, 0))
        chosen = self.picker.current_plant()["id"]
        self.picker.set_order("height")
        self.assertEqual(self.picker.current_plant()["id"], chosen)

    def test_an_app_set_soil_ph_orders_and_never_hides(self):
        """The site's soil pH: set by the app, not ticked by the reader. Since
        V3.79 it orders the list (F201, the owner: "Never hide by pH; rank
        only"): the plants that may not grow at it come last."""
        from src.site_fit import soil_fits
        every = [r["id"] for r in self.picker.rows()]
        self.picker.set_soil_ph(8.6)
        rows = self.picker.rows()
        self.assertEqual(sorted(r["id"] for r in rows), sorted(every))
        fits = [soil_fits(r, 8.6) for r in rows]
        self.assertIn(False, fits)
        self.assertEqual(fits, sorted(fits, reverse=True))
        self.picker.set_soil_ph(None)
        self.assertEqual([r["id"] for r in self.picker.rows()], every)

    def test_the_count_says_when_nothing_matches(self):
        self.picker.search_box.setText("zzzz no such plant")
        self.picker.refresh()
        self.assertEqual(self.picker.count_label.text(), "No plants match")

    def test_a_window_picker_shows_its_filters(self):
        from src.plant_picker import PlantPicker
        wide = PlantPicker(self.holder, wide=True)
        self.assertTrue(wide.filters_open())

    def test_list_apart_leaves_the_list_to_its_owner(self):
        from src.plant_picker import PlantPicker
        apart = PlantPicker(self.holder, list_apart=True)
        self.assertIsNot(apart.view.parentWidget(), apart)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestAYardOutsideTheRegion(unittest.TestCase):
    """A plan outside the region draws on everything native to the province,
    and the list holds the region's own. Eight kinds of a Calgary plan's
    thirty-two could not be found here, to place more of or to read about,
    and *Show in Plant Library* on the Planted page led to "No plants match"
    (F420, V5.48). A name finds what stands in the design; the list, its order
    and its count stay as they were."""

    EDMONTON, CALGARY = (53.5461, -113.4938), (51.0447, -114.0719)

    @classmethod
    def setUpClass(cls):
        cls._app = _app()
        _plants.init_db()
        from src.native_here import native_in
        from src.plant_filters import catalogue_scope, criteria_to_kwargs
        cls.listed = {p["id"] for p in _plants.search_plants(
            **criteria_to_kwargs(catalogue_scope(), "AB"))}
        # Native to the province, not on the region's list, and the one of
        # them whose name is part of another's that is.
        cls.others = [p for p in _plants.get_all_plants()
                      if native_in(p, "AB") and p["id"] not in cls.listed]
        by = {p["common_name"]: p for p in cls.others}
        cls.aster, cls.grass = by["Alpine Aster"], by["Porcupine Grass"]

    def setUp(self):
        from src.plant_filters import catalogue_scope
        from src.plant_picker import PlantPicker
        self.holder = QWidget()
        self.addCleanup(self.holder.deleteLater)
        self.picker = PlantPicker(self.holder, scope=catalogue_scope())
        self.picker.refresh()

    def yard(self, pin, *plants):
        self.picker.set_site(pin)
        self.picker.model.set_placed_counts({p["id"]: 3 for p in plants})

    def typed(self, text):
        self.picker.search_box.setText(text)
        self.picker.refresh()
        return [p["common_name"] for p in self.picker.rows()]

    def test_its_name_finds_it(self):
        self.yard(self.CALGARY, self.aster)
        self.assertEqual(self.typed("alpine aster"), ["Alpine Aster"])
        # Not "1 of 233 plants": it is not one of them.
        self.assertEqual(self.picker.count_label.text(), "1 plant")
        self.assertTrue(self.picker.why_empty.isHidden())

    def test_beside_what_the_list_finds_by_that_name(self):
        self.yard(self.CALGARY)
        without = self.typed("porcupine grass")
        self.assertEqual(without, ["Western Porcupine Grass"])
        self.assertIn(" of ", self.picker.count_label.text())
        self.yard(self.CALGARY, self.grass)
        self.assertEqual(sorted(self.typed("porcupine grass")),
                         ["Porcupine Grass", "Western Porcupine Grass"])
        self.assertEqual(self.picker.count_label.text(), "2 plants")
        # One that is on the list and in the design too is there once.
        on_the_list = next(p for p in _plants.get_all_plants()
                           if p["common_name"] == "Western Porcupine Grass")
        self.yard(self.CALGARY, self.grass, on_the_list)
        self.assertEqual(sorted(self.typed("porcupine grass")),
                         ["Porcupine Grass", "Western Porcupine Grass"])

    def test_one_that_is_not_in_the_design_is_still_left_out(self):
        self.yard(self.CALGARY, self.grass)
        self.assertEqual(self.typed("alpine aster"), [])
        self.assertEqual(self.picker.count_label.text(), "No plants match")
        self.assertTrue(self.picker.why_empty.label.text().startswith(
            "Alpine Aster is not on the list"))

    def test_the_list_itself_is_as_it_was(self):
        """Its plants, their order and the number of them."""
        self.picker.set_site(self.CALGARY)
        before = self.typed("")
        said = self.picker.count_label.text()
        self.yard(self.CALGARY, *self.others)
        self.assertEqual(self.typed(""), before)
        self.assertEqual(self.picker.count_label.text(), said)
        self.assertEqual(len(before), len(self.listed))

    def test_a_filter_that_is_on_still_counts(self):
        self.yard(self.CALGARY, self.aster)
        self.picker.set_facet("type", ["tree"])
        self.assertEqual(self.typed("alpine aster"), [])

    def test_nothing_changes_in_the_region_or_with_no_pin(self):
        for pin in (self.EDMONTON, None):
            with self.subTest(pin=pin):
                self.yard(pin, *self.others)
                self.assertEqual(self.typed("alpine aster"), [])
                self.assertEqual(self.picker.count_label.text(),
                                 "No plants match")
                self.assertEqual(self.typed("porcupine grass"),
                                 ["Western Porcupine Grass"])
                self.assertEqual(self.picker.count_label.text(),
                                 f"1 of {len(self.listed)} plants")

    def test_every_kind_of_a_plan_there(self):
        from src.llm_design import generate_design_offline
        from src.projection import Projector
        lot = Projector(*self.CALGARY)
        plan = generate_design_offline(
            site_config=dict(zip(("latitude", "longitude"), self.CALGARY)),
            boundary=[list(lot.to_latlng(e, n))
                      for e, n in ((0, 0), (15, 0), (15, 10), (0, 10))],
            goals=["local_native", "pollinator"], cover=0.70, setting="back")
        kinds = {f["properties"]["plant_id"]: f["properties"]["common_name"]
                 for f in plan.as_dict()["features"]
                 if f["properties"].get("element_type") == "plant"}
        self.assertTrue(set(kinds) - self.listed, "all of them on the list")
        self.yard(self.CALGARY, *({"id": i} for i in kinds))
        self.assertEqual([n for n in kinds.values() if n not in self.typed(n)],
                         [])

    def test_a_plan_made_while_the_name_is_typed(self):
        """The panel tells the list that the design has changed, and it looks
        again by itself."""
        from src.plant_panel import PlantPanel
        panel = PlantPanel()
        self.addCleanup(panel.deleteLater)
        panel.set_site_source(lambda: self.CALGARY)
        panel.picker.search_box.setText("alpine aster")
        panel.picker.refresh()
        self.assertEqual(panel.picker.rows(), [])
        panel.load_placed([{"plant_id": self.aster["id"]}])
        self.assertTrue(panel.picker._search_timer.isActive())
        panel.picker._search_timer.timeout.emit()
        self.assertEqual([p["common_name"] for p in panel.picker.rows()],
                         ["Alpine Aster"])
        panel.clear_placed()
        panel.picker._search_timer.timeout.emit()
        self.assertEqual(panel.picker.rows(), [])


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestFiltersPeopleCanRead(unittest.TestCase):
    """F194, V3.01: a chosen filter keeps its name and says how it combines,
    each one can be removed alone, and an empty list says what emptied it."""

    @classmethod
    def setUpClass(cls):
        cls._app = _app()
        _plants.init_db()

    def setUp(self):
        from src.plant_picker import PlantPicker
        self.holder = QWidget()
        self.holder.resize(437, 800)
        self.addCleanup(self.holder.deleteLater)
        self.picker = PlantPicker(self.holder)
        self.picker.resize(437, 800)
        self.picker.refresh()

    def _search(self, **kwargs):
        from src.db.plants import search_plants
        return search_plants(**kwargs)

    def test_every_dropdown_names_its_dimension_and_its_rule(self):
        from src import plant_filters as pf
        for f in pf.FACETS:
            combo = self.picker.combos[f.key]
            self.assertEqual(combo.rule_text(), pf.rule(f), f.key)
        self.picker.set_facet("use", ["bird_food", "host_plant"])
        self.assertEqual(self.picker.combos["use"].lineEdit().text(),
                         "What it does: Caterpillar food and Bird food")
        self.assertEqual(self.picker.chip_texts(),
                         ["What it does: Caterpillar food and Bird food"])

    def test_a_chip_removes_its_own_filter_and_nothing_else(self):
        self.picker.set_facet("type", ["shrub", "tree"])
        self.picker.chips["fruit_to_pick"].setChecked(True)
        chips = self.picker.filter_line.chips()
        self.assertEqual(chips[0].accessibleName(),
                         "Remove Kind: Shrubs or Trees")
        chips[0].click()
        self.assertEqual(self.picker.combos["type"].checked_keys(), [])
        self.assertTrue(self.picker.chips["fruit_to_pick"].isChecked())
        self.assertEqual(self.picker.chip_texts(), ["Fruit or nuts to pick"])
        self.picker.filter_line.chips()[0].click()
        self.assertFalse(self.picker.chips["fruit_to_pick"].isChecked())
        self.assertEqual(self.picker.chip_texts(), [])

    def test_a_removed_chip_hands_the_keyboard_on(self):
        # Shown and settled first: a window activating later hands focus to
        # the first control in its chain, whatever was asked for before.
        self.holder.show()
        self._app.processEvents()
        self.picker.set_facet("type", ["shrub"])
        self.picker.chips["fruit_to_pick"].setChecked(True)
        self._app.processEvents()
        first = self.picker.filter_line.chips()[0]
        first.setFocus()
        self._app.processEvents()
        first.click()
        self._app.processEvents()
        now = self.picker.filter_line.chips()
        self.assertEqual(len(now), 1)
        self.assertIs(self.holder.focusWidget(), now[0], "focus was dropped")
        now[0].click()
        self._app.processEvents()
        self.assertIs(self.holder.focusWidget(), self.picker.filters_button)

    def test_taking_an_offer_hands_the_keyboard_to_the_plants(self):
        """The offer goes with the empty state; Qt would have handed the
        keyboard to the map's toolbar (measured live: "# Grid")."""
        self.holder.show()
        self._app.processEvents()
        self.picker.set_facet("type", ["fern"])
        self.picker.set_facet("bloom_months", ["1"])
        self._app.processEvents()
        offer = self.picker.why_empty.buttons()[0]
        offer.setFocus()
        self._app.processEvents()
        offer.click()
        self._app.processEvents()
        self.assertTrue(self.picker.rows())
        self.assertIs(self.holder.focusWidget(), self.picker.view)

    def test_clear_all_hands_the_keyboard_to_filters(self):
        """Clear all hides itself once nothing is on."""
        self.holder.show()
        self._app.processEvents()
        self.picker.chips["fruit_to_pick"].setChecked(True)
        self._app.processEvents()
        self.picker.clear_button.setFocus()
        self._app.processEvents()
        self.picker.clear_button.click()
        self._app.processEvents()
        self.assertIs(self.holder.focusWidget(), self.picker.filters_button)

    def _chain(self, start, wanted, steps=400):
        """The widgets of ``wanted`` in the order Tab reaches them from
        ``start``."""
        out, w = [], start
        for _ in range(steps):
            w = w.nextInFocusChain()
            if w is start:
                break
            if any(w is x for x in wanted) and not any(w is o for o in out):
                out.append(w)
        return out

    def test_tab_follows_the_line_and_the_offers(self):
        """Chips and offers are made after the window, which put them at the
        end of the tab chain, after the plant list (measured live)."""
        self.picker.set_facet("type", ["fern"])
        self.picker.set_facet("bloom_months", ["1"])
        line = self.picker.filter_line
        wanted = (line.chips() + [self.picker.clear_button,
                                  self.picker.order_combo]
                  + self.picker.why_empty.buttons() + [self.picker.view])
        self.assertEqual(self._chain(self.picker.filters_button, wanted),
                         wanted)

    def test_typing_does_not_rebuild_the_chips(self):
        """Rebuilding on every keystroke would pull a focused chip out from
        under the keyboard."""
        self.picker.set_facet("type", ["shrub"])
        before = self.picker.filter_line.chips()
        self.picker.search_box.setText("rose")
        self.picker.refresh()
        self.assertEqual(self.picker.filter_line.chips(), before)

    def test_the_count_says_how_much_the_filters_took(self):
        every = len(self._search())
        self.assertEqual(self.picker.count_label.text(), f"{every} plants")
        self.picker.set_facet("type", ["tree"])
        trees = len(self._search(plant_type=["tree"]))
        self.assertEqual(self.picker.count_label.text(),
                         f"{trees} of {every} plants")

    def test_an_empty_list_names_the_filter_that_emptied_it(self):
        """Ferns have no bloom window, so Flowers in empties a list of ferns."""
        self.picker.set_facet("type", ["fern"])
        self.picker.set_facet("bloom_months", ["1"])
        self.assertEqual(self.picker.rows(), [])
        ferns = len(self._search(plant_type=["fern"]))
        self.assertGreater(ferns, 0)
        offers = self.picker.why_empty.offers()
        self.assertIn(f"Remove \u201cFlowers in: January\u201d "
                      f"({ferns} plant{'s' if ferns != 1 else ''})", offers)
        self.assertFalse(self.picker.why_empty.isHidden())
        # Taking it off is the offer's own button.
        button = next(b for b in self.picker.why_empty._offers
                      if "Flowers in" in b.text())
        button.click()
        self.assertEqual(len(self.picker.rows()), ferns)
        self.assertTrue(self.picker.why_empty.isHidden())

    def test_only_offers_that_bring_plants_back_are_made(self):
        self.picker.set_facet("type", ["fern"])
        self.picker.search_box.setText("zzzz no such plant")
        self.picker.refresh()
        offers = self.picker.why_empty.offers()
        self.assertEqual(len(offers), 1, offers)
        self.assertTrue(offers[0].startswith(
            "Clear the search \u201czzzz no such plant\u201d"))

    def test_a_search_alone_says_what_was_searched_for(self):
        self.picker.search_box.setText("zzzz")
        self.picker.refresh()
        self.assertEqual(self.picker.why_empty.label.text(),
                         "No plant\u2019s name or role contains \u201czzzz\u201d.")

    def test_a_plant_the_list_leaves_out_is_named(self):
        """V5.13, F499: a plant three local suppliers sell, that the owner
        ruled not native around the region, was "no plant's name"."""
        from src import region
        from src.native_here import left_out_words
        from src.plant_filters import catalogue_scope
        from src.plant_picker import PlantPicker
        picker = PlantPicker(self.holder, scope=catalogue_scope())
        def said(text):
            picker.search_box.setText(text)
            picker.refresh()
            return picker.why_empty.label.text()
        out = said("meadowsweet")
        self.assertEqual(picker.rows(), [])
        self.assertTrue(out.startswith("Meadowsweet is not on the list"), out)
        self.assertIn(f"native around {region.default().short}", out)
        self.assertIn("contains \u201czzzz\u201d", said("zzzz"))
        said("yarrow")
        self.assertTrue(picker.rows(), "one that is on it")
        # By the name, not by a role or a word of its notes.
        self.assertEqual(left_out_words("host plant", [{"common_name": "A"}]), "")
        many = [{"common_name": f"Rose {c}"} for c in "ABCD"]
        self.assertTrue(left_out_words("rose", many[:2]).startswith("Rose A and Rose B are"))
        self.assertTrue(left_out_words("rose", many).startswith(
            "Rose A, Rose B and 2 more like them are"))

    def test_when_no_single_filter_is_to_blame_it_says_so(self):
        self.picker.set_facet("type", ["fern"])
        self.picker.set_facet("bloom_months", ["1"])
        self.picker.search_box.setText("zzzz")
        self.picker.refresh()
        self.assertIn("it is the combination",
                      self.picker.why_empty.label.text())
        self.assertEqual(self.picker.why_empty.offers(), ["Clear all filters"])

    def test_the_soil_ph_is_a_chip_and_a_toggle(self):
        from src.site_fit import soil_fits
        self.assertTrue(self.picker.soil_toggle.isHidden(),
                        "a toggle for a pH nobody has")
        every = len(self.picker.rows())
        self.picker.set_soil_ph(8.0)
        later = sum(not soil_fits(r, 8.0) for r in self.picker.rows())
        self.assertEqual(len(self.picker.rows()), every)        # none hidden
        self.assertGreater(later, 0)
        self.assertEqual(self.picker.chip_texts(), ["Your soil: pH 8.0"])
        self.assertFalse(self.picker.soil_toggle.isHidden())
        self.assertTrue(self.picker.soil_toggle.isChecked())
        self.assertEqual(self.picker.count_label.text(), f"{every} plants")
        chip = self.picker.filter_line.chips()[0]
        self.assertIn("None is hidden", chip.toolTip())
        # Rich text, so Qt wraps it (plain, it ran 1,340 px across a 1,366 px
        # screen); a screen reader is handed the words, not the markup.
        self.assertTrue(chip.toolTip().startswith("<p>"))
        self.assertIn("pH 8.0 come first", chip.accessibleDescription())
        self.assertNotIn("<", chip.accessibleDescription())

    def test_removing_the_soil_ph_holds_through_a_refetch(self):
        every = [r["id"] for r in self.picker.rows()]
        self.picker.set_soil_ph(8.0)
        ordered = [r["id"] for r in self.picker.rows()]
        self.assertNotEqual(ordered, every)
        self.picker.filter_line.chips()[0].click()
        self.assertEqual([r["id"] for r in self.picker.rows()], every)
        self.assertFalse(self.picker.soil_toggle.isChecked())
        self.picker.set_soil_ph(7.9)            # a re-fetch, a new pin
        self.assertEqual([r["id"] for r in self.picker.rows()], every)
        self.assertEqual(self.picker.chip_texts(), [])
        self.picker.soil_toggle.setChecked(True)
        self.assertNotEqual([r["id"] for r in self.picker.rows()], every)
        self.assertEqual(self.picker.chip_texts(), ["Your soil: pH 7.9"])

    def test_clear_all_clears_the_soil_ph_too(self):
        every = len(self.picker.rows())
        self.picker.set_soil_ph(8.0)
        self.picker.chips["native_only"].setChecked(True)
        self.picker.clear_button.click()
        self.assertEqual(len(self.picker.rows()), every)
        self.assertFalse(self.picker.soil_applies())
        self.assertEqual(self.picker.chip_texts(), [])

    def test_the_soil_ph_can_be_what_empties_the_list(self):
        self.picker.set_soil_ph(8.0)
        self.picker.set_facet("type", ["fern"])
        if self.picker.rows():
            self.skipTest("a fern now tolerates pH 8.0 in the catalogue")
        offers = self.picker.why_empty.offers()
        self.assertTrue(any("Your soil: pH 8.0" in o for o in offers), offers)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestWhatARowSays(unittest.TestCase):
    """Until V3.00 every part of a row showed one tooltip, the plant's name,
    and a screen reader was given the common name alone (finding 5)."""

    _PLANT = {"id": 7, "common_name": "Saskatoon Berry",
              "scientific_name": "Amelanchier alnifolia", "plant_type": "shrub",
              "native_to_alberta": 1, "hardiness_zone_min": 2,
              "hardiness_zone_max": 7}

    @classmethod
    def setUpClass(cls):
        cls._app = _app()

    def setUp(self):
        from src.plant_list_view import PlantRowDelegate
        self.delegate = PlantRowDelegate()
        self.rect = QRect(0, 0, 387, 52)

    def _at(self, part, placed=0, plant=None):
        plant = plant or self._PLANT
        lay = self.delegate._layout(plant, self.rect, placed)
        box = lay[part][0] if part == "name" else lay[part]
        return self.delegate.tooltip_at(plant, self.rect, placed,
                                        box.center())

    def test_each_part_says_what_it_is(self):
        """The photograph's frame is its kind's colour; its tip has the word,
        and whose the photograph is."""
        self.assertEqual(self._at("photo"), "Shrub")
        self.assertEqual(
            self._at("photo", plant=dict(
                self._PLANT, image_url="https://x/1.jpg",
                image_attribution="(c) A. Person, some rights reserved "
                                  "(CC BY)", image_license="cc-by")),
            "Shrub\nPhotograph © A. Person, CC BY")
        self.assertEqual(self._at("name"),
                         "Saskatoon Berry (Amelanchier alnifolia)")
        self.assertEqual(self._at("latin"),
                         "Saskatoon Berry (Amelanchier alnifolia)")

    def test_the_kind_is_said_in_a_word(self):
        """It was a dot's colour, and its tip "Aquatic / Wetland"."""
        for kind, word in (("shrub", "Shrub"), ("aquatic", "Water plant"),
                           ("herb", "Herb"), ("sedge", "Sedge")):
            lay = self.delegate._layout(dict(self._PLANT, plant_type=kind),
                                        self.rect, 0)
            self.assertEqual(lay["kind_text"], word)

    def test_the_count_says_it_is_this_design(self):
        self.assertIn("2 in this design", self._at("name", placed=2))
        self.assertIn("2 in this design", self._at("count", placed=2))
        self.assertIsNone(self.delegate._layout(self._PLANT, self.rect, 0)
                          ["count"], "a plant not in the design says nothing")

    def test_a_non_native_says_so(self):
        from src.plant_list_view import native_words
        self.assertEqual(native_words({"native_to_alberta": 0}),
                         "Not native to Alberta")

    def test_the_row_is_read_with_its_facts(self):
        from src.plant_list_view import row_description
        self.assertEqual(
            row_description(self._PLANT, 2),
            "Saskatoon Berry, Amelanchier alnifolia. Shrub. Native to Alberta. "
            "Hardy in zones 2 to 7. 2 in this design.")

    def test_the_model_hands_the_reader_that_text(self):
        from src.plant_list_view import PlantListModel
        model = PlantListModel()
        model.set_plants([self._PLANT])
        model.set_placed_counts({7: 1})
        text = model.data(model.index(0), Qt.ItemDataRole.AccessibleTextRole)
        self.assertIn("Native to Alberta", text)
        self.assertIn("1 in this design", text)

    def test_a_row_is_never_graded(self):
        """PR-3 (V3.26) put the band's chip where the badges were; V3.58 (the
        owner: a grade implies the rest are not good) leaves the reasons in
        the tooltip and the screen reader's text, and a chip only for a pond
        plant or one not native here."""
        from unittest import mock
        import src.plant_list_view as plv
        with mock.patch.dict(plv._BANDS, {(7, "edmonton"): (
                "Top pick", ["Berries or seed for 5 kinds of bird"])}):
            self.delegate.place = "edmonton"
            self.assertIsNone(self.delegate._layout(self._PLANT, self.rect, 0)
                              ["chip"])
            text = plv.row_description(self._PLANT, 0, "AB", "edmonton")
            self.assertTrue(text.startswith(
                "Saskatoon Berry, Amelanchier alnifolia. Berries "
                "or seed for 5 kinds of bird. Shrub."), text)
            self.assertNotIn("Top pick", text)
        with mock.patch.dict(plv._BANDS, {(7, "edmonton"): (
                "For a pond", ["Visited by 5 kinds of native bee"])}):
            self.assertEqual(self._at("chip"), "Needs a pond. Visited by 5 "
                             "kinds of native bee.")

    def test_the_card_is_gone(self):
        """No ▶, no expansion, no painted detail block: the page is beside
        the list now (src/species_page.py)."""
        import src.plant_list_view as plv
        from src.plant_list_view import PlantListModel, PlantRowDelegate
        self.assertFalse(hasattr(plv, "_PLANT_EXPANDED_ROLE"))
        self.assertFalse(hasattr(PlantListModel, "toggle_expanded"))
        self.assertFalse(hasattr(PlantRowDelegate, "_paint_calendar"))
        self.assertFalse(hasattr(PlantRowDelegate, "took_click"))

    def test_a_long_name_takes_two_lines_in_the_same_row(self):
        """The longest in the list. A name was cut where its row had no room
        ("White-grained Mountain Rice Gra…"), and a row grew for one."""
        from PyQt6.QtWidgets import QStyleOptionViewItem
        from PyQt6.QtCore import QModelIndex, QRect
        from PyQt6.QtGui import QFontMetrics
        first, other = "Three Flowered Avens", "(Prairie Smoke, Old Man's Whiskers)"
        long = dict(self._PLANT, common_name=f"{first} {other}")
        # Room for the longer half, in whatever lettering this machine has.
        row = QRect(0, 0, 160 + QFontMetrics(
            self.delegate._name_font).horizontalAdvance(other), 52)
        lay = self.delegate._layout(long, row, 3)
        self.assertEqual(lay["lines"], [first, other])
        parts = lay["name"] + [lay["kind"], lay["count"]]
        for i, one in enumerate(parts):
            self.assertTrue(row.contains(one), one)
            for other in parts[i + 1:]:
                self.assertFalse(one.intersects(other), (one, other))
        self.assertEqual(self.delegate.sizeHint(
            QStyleOptionViewItem(), QModelIndex()).height(), 52)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestTheBuilderUsesThePicker(unittest.TestCase):
    """The community builder had a checkbox, four single-choice dropdowns and
    a list of plain strings filtered in Python. It is the shared picker now."""

    @classmethod
    def setUpClass(cls):
        cls._app = _app()
        _plants.init_db()

    def setUp(self):
        from src.polyculture_panel import PolycultureBuilderDialog
        self.dialog = PolycultureBuilderDialog(None)
        self.addCleanup(self.dialog.deleteLater)

    def test_it_lists_the_regions_catalogue(self):
        """V3.58: the builder lists the region's natives, as the Plants tab
        does; until then it started on Alberta's, by the flora."""
        from src.db.plants import search_plants
        picker = self.dialog.picker
        self.assertNotIn("native_only", picker.chips)
        self.assertEqual(len(picker.rows()),
                         len(search_plants(native_near="edmonton")))

    def test_a_layer_lifts_its_plants_and_hides_none(self):
        picker = self.dialog.picker
        every = len(picker.rows())
        self.dialog.layer_combo.setCurrentIndex(
            self.dialog.layer_combo.findData("shrub_layer"))
        rows = picker.rows()
        self.assertEqual(len(rows), every)
        types = [r["plant_type"] for r in rows]
        first_other = next(i for i, t in enumerate(types) if t != "shrub")
        self.assertTrue(all(t != "shrub" for t in types[first_other:]))
        self.assertGreater(first_other, 0)

    def test_a_function_lifts_its_plants(self):
        self.dialog.function_checks["nitrogen_fixer"].setChecked(True)
        first = self.dialog.picker.rows()[0]
        self.assertIn("nitrogen", (first.get("permaculture_uses") or "").lower())

    def test_the_grid_places_what_the_picker_has_selected(self):
        picker = self.dialog.picker
        picker.view.setCurrentIndex(picker.model.index(0, 0))
        self.assertEqual(self.dialog._selected_plant()["id"],
                         picker.rows()[0]["id"])
        self.dialog._on_canvas_add(0.5, -0.5)
        members = self.dialog.canvas.get_members()
        self.assertEqual(members[-1]["plant_id"], picker.rows()[0]["id"])

    def test_the_dead_one_at_a_time_dialog_is_gone(self):
        import src.polyculture_panel as pp
        self.assertFalse(hasattr(pp, "AddMemberDialog"))
        self.assertFalse(hasattr(pp, "OffsetCanvas"))



@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestNativeFollowsThePin(unittest.TestCase):
    """F200 (V3.05): Native read Alberta's natives wherever the pin was, and
    the row badge was the Alberta flag, so a Saskatoon yard's list filtered to
    Alberta's plants while the generator beside it used Saskatchewan's."""

    SASKATOON = (52.13, -106.67)
    EDMONTON = (53.55, -113.49)

    @classmethod
    def setUpClass(cls):
        cls._app = _app()
        _plants.init_db()

    def _picker(self, site):
        from src.plant_picker import PlantPicker
        holder = QWidget()
        self.addCleanup(holder.deleteLater)
        picker = PlantPicker(holder)
        picker.set_site(site)
        picker.chips["native_only"].setChecked(True)
        picker.refresh()
        return picker

    def test_a_saskatchewan_pin_lists_saskatchewan_natives(self):
        from src.plant_filters import native_in
        picker = self._picker(self.SASKATOON)
        self.assertEqual(picker.province(), "SK")
        rows = picker.rows()
        self.assertTrue(rows)
        self.assertTrue(all(native_in(r, "SK") for r in rows))
        alberta_only = [r for r in _plants.search_plants()
                        if native_in(r, "AB") and not native_in(r, "SK")]
        self.assertTrue(alberta_only, "the catalogue has no Alberta-only row")
        shown = {r["id"] for r in rows}
        self.assertFalse(shown & {r["id"] for r in alberta_only})

    def test_an_alberta_pin_is_as_before(self):
        picker = self._picker(self.EDMONTON)
        self.assertEqual(picker.province(), "AB")
        flagged = {r["id"] for r in _plants.search_plants(native_province="AB")}
        self.assertEqual({r["id"] for r in picker.rows()}, flagged)

    def test_the_badge_and_the_tip_name_the_province(self):
        picker = self._picker(self.SASKATOON)
        self.assertEqual(picker.delegate.province, "SK")
        self.assertIn("Saskatchewan", picker.chips["native_only"].toolTip())

    def test_the_words_follow_the_province(self):
        from src.plant_list_view import native_words
        row = {"native_provinces": "AB", "native_to_alberta": 1}
        self.assertEqual(native_words(row, "AB"), "Native to Alberta")
        self.assertEqual(native_words(row, "SK"), "Not native to Saskatchewan")
        self.assertEqual(native_words({"native_provinces": "AB,SK"}, "SK"),
                         "Native to Saskatchewan")

if __name__ == "__main__":
    unittest.main()
