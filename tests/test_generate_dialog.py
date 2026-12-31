"""
tests/test_generate_dialog.py

Headless-Qt tests for src/generate_design_dialog.py, the Plan My Yard dialog
(PY-1, PY-9, V3.28): what it says when something is missing, the four
questions, and what the Advanced tools add, including the V1.47 "design for
wildlife" fauna picker. The dialog takes its
fauna_options as a plain list of dicts (it never touches the DB), so these
tests need no temp DB.

Same skip-gracefully pattern as tests/test_plant_panel_smoke.py — skips cleanly
when PyQt6 is unavailable. Run locally with::

    QT_QPA_PLATFORM=offscreen python -m unittest tests.test_generate_dialog -v
"""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp  # noqa: E402

# Force offscreen platform BEFORE importing anything Qt-touching.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _qt_available():
    try:
        import PyQt6  # noqa: F401
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except Exception:
        return False


_FAUNA_OPTS = [
    {"id": 8, "common_name": "Monarch", "taxon": "lepidoptera", "icon": "🦋"},
    {"id": 12, "common_name": "Bumblebees", "taxon": "bee", "icon": "🐝"},
]


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestGenerateDialogFaunaPicker(unittest.TestCase):

    _app = None

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _make(self, **kw):
        from src.generate_design_dialog import GenerateDesignDialog
        kw.setdefault("has_boundary", True)
        kw.setdefault("has_pin", True)
        kw.setdefault("advanced", True)     # the picker is an advanced tool
        return GenerateDesignDialog(**kw)

    def test_no_picker_without_options(self):
        dlg = self._make()
        self.assertIsNone(dlg._fauna_list)
        self.assertEqual(dlg.selected_fauna(), [])
        dlg.deleteLater()

    def test_picker_lists_options(self):
        dlg = self._make(fauna_options=_FAUNA_OPTS)
        self.assertIsNotNone(dlg._fauna_list)
        self.assertEqual(dlg._fauna_list.count(), 2)
        self.assertEqual(dlg.selected_fauna(), [])      # nothing ticked yet
        dlg.deleteLater()

    def test_selection_returns_ids_not_rows(self):
        from PyQt6.QtCore import Qt
        dlg = self._make(fauna_options=_FAUNA_OPTS)
        dlg._fauna_list.item(0).setCheckState(Qt.CheckState.Checked)
        self.assertEqual(dlg.selected_fauna(), [8])     # the id, not the row
        dlg._fauna_list.item(1).setCheckState(Qt.CheckState.Checked)
        self.assertEqual(sorted(dlg.selected_fauna()), [8, 12])
        dlg.deleteLater()

    def test_option_without_id_is_skipped(self):
        dlg = self._make(fauna_options=[{"common_name": "Nameless"}] + _FAUNA_OPTS)
        self.assertEqual(dlg._fauna_list.count(), 2)    # the id-less one dropped
        dlg.deleteLater()


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestTheDialogFitsALaptop(unittest.TestCase):
    """V3.05: the dialog was 769 px tall, taller than a 1366 x 768 screen,
    so Generate and Cancel sat below its bottom edge (the surface audit)."""

    _app = None

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _many(self, n=720):
        return [{"id": i, "common_name": f"Animal {i}", "taxon": "bee",
                 "icon": "🐝"} for i in range(1, n)] + [
            {"id": 9999, "common_name": "Monarch", "taxon": "lepidoptera",
             "icon": "🦋"}]

    def _make(self):
        from src.generate_design_dialog import GenerateDesignDialog
        return GenerateDesignDialog(has_boundary=True, has_pin=True,
                                    advanced=True,
                                    areas={"beds": 2, "beds_m2": 31.0,
                                           "yard_m2": 150.0},
                                    last_plan=42,
                                    fauna_options=self._many())

    def test_it_is_never_taller_than_the_screen(self):
        dlg = self._make()
        avail = dlg.screen().availableGeometry().height()
        self.assertLessEqual(dlg.height(), avail - 72)
        dlg.deleteLater()

    def test_the_buttons_are_outside_the_scroll(self):
        from PyQt6.QtWidgets import QDialogButtonBox, QScrollArea
        dlg = self._make()
        scroll = dlg.findChild(QScrollArea)
        buttons = dlg.findChild(QDialogButtonBox)
        self.assertIsNotNone(scroll)
        self.assertFalse(scroll.isAncestorOf(buttons),
                         "Generate would scroll out of sight with the goals")
        dlg.deleteLater()

    def test_typing_finds_an_animal(self):
        dlg = self._make()
        dlg._fauna_find.setText("monarch")
        shown = [dlg._fauna_list.item(i).text()
                 for i in range(dlg._fauna_list.count())
                 if not dlg._fauna_list.item(i).isHidden()]
        self.assertEqual(len(shown), 1)
        self.assertIn("Monarch", shown[0])
        dlg._fauna_find.setText("")
        hidden = sum(dlg._fauna_list.item(i).isHidden()
                     for i in range(dlg._fauna_list.count()))
        self.assertEqual(hidden, 0)
        dlg.deleteLater()


def _dialog(**kw):
    from src.generate_design_dialog import GenerateDesignDialog
    kw.setdefault("has_boundary", True)
    kw.setdefault("has_pin", True)
    kw.setdefault("areas", {"beds": 0, "beds_m2": 0.0, "yard_m2": 150.0})
    return GenerateDesignDialog(**kw)


def _texts(dlg):
    from PyQt6.QtWidgets import QAbstractButton, QLabel
    return ([w.text() for w in dlg.findChildren(QLabel)]
            + [w.text() for w in dlg.findChildren(QAbstractButton)])


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestWhatIsMissing(unittest.TestCase):
    """§4.2: the first line says what is missing, a button does it."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _buttons(self, dlg):
        return [(b.text(), b) for b in dlg._step_buttons]

    def test_no_pin(self):
        from src.generate_design_dialog import NEEDS_PIN
        dlg = _dialog(has_pin=False)
        self.assertEqual(dlg.state, NEEDS_PIN)
        self.assertIn("Find your yard first, so the plan can use your soil "
                      "and sun.", _texts(dlg))
        self.assertEqual([t for t, _b in self._buttons(dlg)], ["Find my yard"])
        dlg.deleteLater()

    def test_a_pin_and_nothing_outlined(self):
        dlg = _dialog(has_boundary=False, areas={})
        self.assertIn("Outline where you want to plant: your whole yard, or "
                      "just the beds.", _texts(dlg))
        self.assertEqual([t for t, _b in self._buttons(dlg)],
                         ["Outline my yard", "Draw a bed"])
        dlg.deleteLater()

    def test_outside_says_the_regions_message_and_offers_nothing(self):
        dlg = _dialog(outside=True, coverage="Far from here.")
        self.assertIn("Far from here.", _texts(dlg))
        self.assertEqual(dlg._step_buttons, [])
        self.assertNotIn("Plan my yard", [t for t in _texts(dlg)
                                          if t != "<b>Plan my yard</b>"])
        dlg.deleteLater()

    def test_a_bed_alone_is_ready(self):
        from src.generate_design_dialog import READY
        dlg = _dialog(has_boundary=False,
                      areas={"beds": 1, "beds_m2": 18.0, "yard_m2": 0.0})
        self.assertEqual(dlg.state, READY)
        self.assertEqual(dlg.where(), "beds")
        dlg.deleteLater()

    def test_each_button_closes_with_its_step(self):
        from src.generate_design_dialog import NEXT_STEP
        for kw, want in (({"has_pin": False}, ["site"]),
                         ({"has_boundary": False, "areas": {}},
                          ["draw", "draw:bed"])):
            for i, target in enumerate(want):
                dlg = _dialog(**kw)
                dlg._step_buttons[i].click()
                self.assertEqual(dlg.result(), NEXT_STEP)
                self.assertEqual(dlg.next_step, target)
                dlg.deleteLater()

    def test_each_step_arms_the_right_tool(self):
        """PY-9: the targets are the overview's, which open the tools."""
        from unittest import mock
        from src import yard_overview_flow
        main = mock.MagicMock()
        yard_overview_flow.run_action(main, "site")
        main.site_panel.focus_address_search.assert_called_once()
        yard_overview_flow.run_action(main, "draw")
        main._enter_boundary_mode.assert_called_once()
        # Placement › Yard on a bed since V3.72 (it was Draw › Shape), and
        # drawing it since V5.09: the map waited for one press more (F417).
        with mock.patch("src.keyboard_help.show_panel") as show:
            yard_overview_flow.run_action(main, "draw:bed")
        show.assert_called_once_with(main.yard_palette)
        self.assertEqual(main.yard_palette.method_calls,
                         [mock.call.choose("bed"), mock.call.start()])
        main._enter_boundary_mode.assert_called_once()       # and not again


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestWhatIsNotDrawn(unittest.TestCase):
    """V5.13: a plan that goes anywhere in the outline says what the map does
    not hold, the house it would plant through and a bed, and leads to it."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _said(self, **areas):
        dlg = _dialog(areas=areas)
        self.addCleanup(dlg.deleteLater)
        return dlg, ("" if dlg._not_drawn.isHidden() else
                     [b.text() for b in dlg._draw_first])

    def test_only_what_is_missing(self):
        for areas, want in (
                ({"beds": 0, "yard_m2": 380.0, "house": False},
                 ["Draw my house", "Draw a bed"]),
                ({"beds": 0, "yard_m2": 260.0, "house": True},
                 ["Draw a bed"])):
            dlg, said = self._said(**areas)
            self.assertEqual(said, want)
            from PyQt6.QtWidgets import QLabel
            self.assertEqual(len(dlg._not_drawn.findChildren(QLabel)),
                             len(want), "a line for each button")
            self.assertEqual(
                dlg.state, "ready", "said, and the plan is still theirs")

    def test_beds_have_their_own_place(self):
        """Nothing is said of a plan for the beds; "anywhere" with beds drawn
        may still go through the house."""
        dlg, said = self._said(beds=2, beds_m2=70.0, yard_m2=260.0,
                               house=False)
        self.assertEqual((dlg.where(), said), ("beds", ""))
        dlg._where["yard"].setChecked(True)
        self.assertFalse(dlg._not_drawn.isHidden())
        self.assertEqual([b.text() for b in dlg._draw_first],
                         ["Draw my house"])
        dlg._where["beds"].setChecked(True)
        self.assertTrue(dlg._not_drawn.isHidden())
        _dlg, said = self._said(beds=2, beds_m2=70.0, yard_m2=260.0,
                                house=True)
        self.assertEqual(said, "")

    def test_a_rain_garden_is_not_the_bed_the_rest_would_stand_in(self):
        """F508: the Water page's advice taken first, and then the plan. It
        said nothing of the lawn, for one bed was drawn."""
        from PyQt6.QtWidgets import QLabel
        dlg, said = self._said(beds=1, rain_gardens=1, beds_m2=5.0,
                               yard_m2=460.0, house=True)
        self.assertIn("In my rain garden (about 5 m²)", _texts(dlg))
        self.assertEqual((dlg.where(), said), ("beds", ""))
        dlg._where["yard"].setChecked(True)
        self.assertFalse(dlg._not_drawn.isHidden())
        self.assertEqual([b.text() for b in dlg._draw_first], ["Draw a bed"])
        self.assertIn("beside the rain garden",
                      dlg._not_drawn.findChildren(QLabel)[0].text())
        # With a bed as well, there is where to put them.
        dlg, said = self._said(beds=2, rain_gardens=1, beds_m2=25.0,
                               yard_m2=460.0, house=True)
        self.assertIn("In my beds (2 beds, about 25 m²)", _texts(dlg))
        dlg._where["yard"].setChecked(True)
        self.assertTrue(dlg._not_drawn.isHidden())

    def test_each_button_closes_with_its_step(self):
        from src.generate_design_dialog import NEXT_STEP
        for i, target in enumerate(("draw:building=house", "draw:bed")):
            dlg, _said = self._said(beds=0, yard_m2=380.0, house=False)
            dlg._draw_first[i].click()
            self.assertEqual((dlg.result(), dlg.next_step),
                             (NEXT_STEP, target))

    def test_the_house_is_a_house_when_the_map_is_armed(self):
        from unittest import mock
        from src import yard_overview_flow
        from src.yard_palette import YardPalette
        main = mock.MagicMock()
        main.yard_palette = p = YardPalette()
        self.addCleanup(p.deleteLater)
        sent = []
        p.draw_area_requested.connect(sent.append)
        with mock.patch("src.keyboard_help.show_panel"):
            yard_overview_flow.run_action(main, "draw:building=house")
        self.assertEqual((sent[0]["kind"], sent[0]["building"],
                          sent[0]["height_m"]), ("building", "house", 6.0))


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestTheFourQuestions(unittest.TestCase):
    """§4.3, simple and advanced."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_where_is_asked_only_with_beds(self):
        dlg = _dialog()
        self.assertEqual(list(dlg._where), ["yard"])
        self.assertFalse(dlg._where["yard"].isEnabled())
        dlg.deleteLater()
        dlg = _dialog(areas={"beds": 2, "beds_m2": 31.0, "yard_m2": 150.0})
        self.assertEqual(list(dlg._where), ["beds", "yard"])
        self.assertEqual(dlg.where(), "beds")              # chosen first
        self.assertIn("In my beds (2 beds, about 30 m²)", _texts(dlg))
        dlg._where["yard"].setChecked(True)
        self.assertEqual(dlg.where(), "yard")
        dlg.deleteLater()

    def test_how_full_by_cover(self):
        dlg = _dialog()
        self.assertEqual(dlg.cover(), 0.70)
        self.assertTrue(dlg._full["now"].text().startswith(
            "Fill it now: about "))
        self.assertIn("$", dlg._full["now"].text())
        dlg._full["summers"].setChecked(True)
        self.assertEqual(dlg.cover(), 0.40)
        self.assertTrue(dlg._full["summers"].text().startswith(
            "Over two or three summers: about "))
        self.assertTrue(dlg._full["summers"].text().endswith(
            " now, mulch between"))
        dlg.deleteLater()

    def test_the_estimate_follows_where(self):
        dlg = _dialog(areas={"beds": 1, "beds_m2": 18.0, "yard_m2": 150.0})
        bed = dlg._full["now"].text()
        dlg._where["yard"].setChecked(True)
        self.assertNotEqual(dlg._full["now"].text(), bed)
        dlg.deleteLater()

    def test_the_estimate_is_for_the_ground_that_is_open(self):
        """F471 (V5.13): less of a bed is open under a spruce, and more plants
        go to the same ground in the shade; the area said is the bed's."""
        from src.plan_cover import Ground

        def plants(*bed):
            dlg = _dialog(areas={"beds": 1, "beds_m2": 40.0, "yard_m2": 0.0,
                                 "ground": {"beds": Ground(*bed)} if bed
                                 else {}}, has_boundary=False)
            said = dlg._full["now"].text()
            self.assertIn("about 40 m²", " ".join(_texts(dlg)))
            dlg.deleteLater()
            return int(said.split("about ")[1].split()[0])
        plain = plants(40.0, 40.0)
        self.assertLess(plants(40.0, 20.0), plain)
        self.assertGreater(plants(40.0, 40.0, 1.0), 1.4 * plain)
        # Not known, or none of it open: the ground as drawn, never "0 plants".
        self.assertEqual(plants(), plain)
        self.assertEqual(plants(40.0, 0.0), plain)

    def test_ground_one_plan_cannot_fill(self):
        """Said once, under the choice made, and only where it is so."""
        def said(dlg):
            return {key: note.text() for key, note in dlg._ceiling.items()
                    if not note.isHidden()}
        dlg = _dialog(areas={"beds": 0, "beds_m2": 0.0, "yard_m2": 106.0})
        self.assertEqual(said(dlg), {})
        dlg.deleteLater()
        dlg = _dialog(areas={"beds": 2, "beds_m2": 230.0, "yard_m2": 400.0})
        most = "The most one plan holds: about "
        self.assertEqual(said(dlg), {
            "now": most + "60% of this ground once grown."})
        dlg._where["yard"].setChecked(True)
        self.assertEqual(said(dlg), {
            "now": most + "50% of this ground once grown."})
        dlg._full["summers"].setChecked(True)       # 400 m² it can fill
        self.assertEqual(said(dlg), {})
        dlg.deleteLater()
        dlg = _dialog(areas={"beds": 2, "beds_m2": 230.0, "yard_m2": 800.0})
        dlg._where["yard"].setChecked(True)
        dlg._full["summers"].setChecked(True)
        self.assertEqual(said(dlg), {
            "summers": most + "30% of this ground once grown."})
        dlg._where["beds"].setChecked(True)
        self.assertEqual(said(dlg), {})
        # Each stands under its own choice.
        col = dlg._full["now"].parentWidget().layout()
        for key, note in dlg._ceiling.items():
            self.assertEqual(col.indexOf(note),
                             col.indexOf(dlg._full[key]) + 1, key)
        dlg.deleteLater()

    def test_a_plan_of_berries_has_a_price_of_its_own(self):
        """It said "up to" until V5.13: berries alone left ground open, and
        flowers fill it now (F447), which the box's own tip says. Its plants
        are as many as any other plan's and cost more (F551, V5.25), so the
        price follows the box, and what a budget buys follows the price."""
        dlg = _dialog(preselected=["food_producing"])

        def said():
            words = dlg._full["now"].text()
            self.assertTrue(words.startswith("Fill it now: about "), words)
            n, *price = [int(w.replace(",", "")) for w in
                         re.findall(r"\d[\d,]*", words)]
            return n, price, dlg._buys.text()
        dlg._budget.setValue(800)
        n, price, buys = said()
        dlg._musts["food_producing"].setChecked(False)
        n_plain, price_plain, buys_plain = said()
        self.assertEqual(n, n_plain)
        self.assertTrue(all(a > b for a, b in zip(price, price_plain)),
                        (price, price_plain))
        self.assertIn("Your $800 buys about ", buys)
        self.assertNotEqual(buys, buys_plain)
        dlg._musts["food_producing"].setChecked(True)
        self.assertEqual(said(), (n, price, buys))
        self.assertIn("The flowers between them are for the bees",
                      dlg._musts["food_producing"].toolTip())
        dlg.deleteLater()

    def test_must_haves_word_for_word(self):
        dlg = _dialog(place="Edmonton",
                      preselected=["well_behaved", "low_cost"])
        self.assertEqual([cb.text() for cb in dlg._musts.values()], [
            "spread", "Easy to buy around Edmonton", "poison pets",
            "poison people", "Food for people: berries and fruit"])
        # "Leave out" is said once over them (V5.28), and whole to a reader
        # that hears one box at a time.
        self.assertIn("Leave out plants known to:", _texts(dlg))
        self.assertEqual([cb.accessibleName() for cb in dlg._musts.values()], [
            "Leave out plants known to spread",
            "Easy to buy around Edmonton",
            "Leave out plants known to be poisonous to pets",
            "Leave out plants known to be poisonous to people",
            "Food for people: berries and fruit"])
        self.assertEqual([k for k, cb in dlg._musts.items() if cb.isChecked()],
                         ["well_behaved", "low_cost"])
        dlg.deleteLater()

    def test_simple_goals_are_native_here_and_pollinators_and_the_musts(self):
        from src.design_goals import LOCAL_KEY
        dlg = _dialog(preselected=["well_behaved"])
        self.assertEqual(dlg.selected_goals(),
                         [LOCAL_KEY, "pollinator", "well_behaved"])
        dlg.deleteLater()

    def test_simple_has_no_advanced_controls_or_ai(self):
        dlg = _dialog(fauna_options=_FAUNA_OPTS)
        self.assertIsNone(dlg._fauna_list)
        self.assertEqual(list(dlg._full), ["now", "summers"])
        self.assertIsNone(dlg._match_site_check)
        self.assertEqual(dlg._more, {})
        words = " ".join(_texts(dlg))
        for bad in ("AI", "brief", "Ollama", "Sparse", "density",
                    "Generate", "boundary", "species"):
            self.assertNotIn(bad, words)
        dlg.deleteLater()

    def test_advanced_adds_densities_goals_picker_and_terrain(self):
        dlg = _dialog(advanced=True, fauna_options=_FAUNA_OPTS,
                      preselected=["pollinator", "well_behaved"])
        self.assertEqual(list(dlg._full),
                         ["now", "summers", "sparse", "balanced"])
        dlg._full["sparse"].setChecked(True)
        self.assertEqual((dlg.cover(), dlg.density()), (0.25, "sparse"))
        self.assertIsNotNone(dlg._fauna_list)
        self.assertIsNotNone(dlg._match_site_check)
        self.assertIn("pollinator", dlg._more)
        self.assertEqual(dlg.selected_goals(), ["pollinator", "well_behaved"])
        dlg.deleteLater()

    def test_the_button_says_plan_my_yard(self):
        from PyQt6.QtWidgets import QDialogButtonBox
        dlg = _dialog()
        box = dlg.findChild(QDialogButtonBox)
        ok = box.button(QDialogButtonBox.StandardButton.Ok)
        self.assertEqual(ok.text(), "Plan my yard")
        self.assertEqual(dlg.windowTitle(), "Plan my yard")
        dlg.deleteLater()


def _shapely():
    try:
        import shapely  # noqa: F401
        return True
    except Exception:  # noqa: BLE001
        return False


@unittest.skipUnless(_qt_available() and _shapely(), "needs PyQt6 and shapely")
class TestNewBeds(unittest.TestCase):
    """F567 (V5.29): a yard with no bed is offered new ones, and it is what
    the window opens on. The yard is made up (``tests/test_bed_layout.py``),
    24 m by 36 with the street to the south."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _dialog(self, project, last="", **kw):
        from src.bed_preview import Offer
        from src.project_store import last_plan
        from src.yard_overview import where_areas
        kw.setdefault("setting", "back")
        dlg = _dialog(areas=where_areas(project), street_side="south",
                      last_plan=last_plan(project["features"])[1]
                      if last else 0,
                      new_beds=Offer(project, last), **kw)
        self.addCleanup(dlg.deleteLater)
        return dlg

    def _lot(self):
        from tests.test_bed_preview import _yard
        return _yard()

    def test_a_yard_with_no_bed_opens_on_new_ones(self):
        from src.yard_overview import about_m2
        dlg = self._dialog(self._lot().project)
        beds = dlg.new_beds()
        self.assertEqual(list(dlg._where), ["new", "yard"])
        self.assertEqual(dlg.where(), "new")
        self.assertEqual(dlg._ok.text(), "Show me the beds")
        self.assertEqual(
            dlg._where["new"].text(),
            f"In new beds, laid out for me ({len(beds.beds)} beds, "
            f"{about_m2(beds.m2)})")
        # Its price is the beds', and nothing is said of plants in a lawn.
        self.assertEqual(dlg.ground(), beds.ground())
        self.assertTrue(dlg._not_drawn.isHidden())
        dlg._where["yard"].setChecked(True)
        self.assertEqual(dlg._ok.text(), "Plan my yard")
        self.assertFalse(dlg._not_drawn.isHidden())
        self.assertNotEqual(dlg.ground(), beds.ground())

    def test_the_words_of_one_bed(self):
        from types import SimpleNamespace
        from src.generate_design_dialog import new_beds_words
        self.assertEqual(
            new_beds_words(SimpleNamespace(beds=[1], m2=21.0)),
            "In a new bed, laid out for me (about 20 m²)")

    def test_no_house_drawn_is_said_of_new_beds_too(self):
        """They would be laid through where it stands."""
        from tests.test_bed_layout import Lot
        dlg = self._dialog(Lot(size=(24, 36)).project, setting="")
        self.assertEqual(dlg.where(), "new")
        shown = [b.text() for b in dlg._draw_first if not b.isHidden()]
        self.assertEqual(shown, ["Draw my house"])

    def test_front_and_back_have_beds_of_their_own(self):
        from src.yard_overview import about_m2
        dlg = self._dialog(self._lot().project)
        back = dlg.new_beds()
        dlg._yard["front"].setChecked(True)
        front = dlg.new_beds()
        self.assertIsNot(front, back)
        self.assertEqual(front.setting, "front")
        self.assertIn(about_m2(front.m2), dlg._where["new"].text())
        dlg._yard["back"].setChecked(True)
        self.assertIs(dlg.new_beds(), back, "laid once")

    def test_a_yard_with_a_bed_opens_on_it_and_the_other_on_new_ones(self):
        """The front planted last year, and now the back."""
        project = self._lot().area("bed", 1, 1, 5, 3).project
        dlg = self._dialog(project, setting="front")
        self.assertEqual(list(dlg._where), ["beds", "new", "yard"])
        self.assertEqual(dlg.where(), "beds")
        dlg._yard["back"].setChecked(True)
        self.assertEqual(dlg.where(), "new")
        # Answered, it stays answered.
        dlg._where["beds"].setChecked(True)
        dlg._yard["front"].setChecked(True)
        dlg._yard["back"].setChecked(True)
        self.assertEqual(dlg.where(), "beds")

    def test_no_room_for_one(self):
        from tests.test_bed_layout import Lot
        project = Lot(size=(12, 9)).area("patio", 0, 0, 12, 9).project
        dlg = self._dialog(project)
        self.assertIsNone(dlg.new_beds())
        self.assertTrue(dlg._where["new"].isHidden())
        self.assertEqual(dlg.where(), "yard")
        self.assertFalse(dlg._where["yard"].isEnabled(), "said, not asked")
        self.assertEqual(dlg._ok.text(), "Plan my yard")

    def test_chosen_and_then_no_room(self):
        """The front's whole, the back's all patio: the answer moves on with
        the yard and does not stay on a choice that is not there."""
        project = self._lot().area("patio", 0, 13, 24, 23).project
        dlg = self._dialog(project, setting="front")
        dlg._where["yard"].setChecked(True)
        dlg._where["new"].setChecked(True)
        dlg._yard["back"].setChecked(True)
        self.assertIsNone(dlg.new_beds())
        self.assertEqual(dlg.where(), "yard")

    def test_the_last_plan_and_its_beds(self):
        from tests.test_bed_preview import _planned
        project = _planned(self._lot(), run="r1")
        n = sum(f["properties"].get("laid_by") == "r1"
                for f in project["features"])
        dlg = self._dialog(project, last="r1")
        # The back has its beds: the likeliest is another plan for them.
        self.assertEqual((dlg.where(), dlg.replace_last()), ("beds", True))
        self.assertEqual(dlg._replaces.text(),
                         f"Your last plan ({n} plants) will be replaced. "
                         "Plants you placed yourself stay.")
        self.assertEqual(dlg._ok.text(), "Replace my plan")
        dlg._where["new"].setChecked(True)
        self.assertEqual(dlg._replaces.text(),
                         f"Your last plan ({n} plants and {n} beds) will be "
                         "replaced. Plants you placed yourself stay.")
        self.assertEqual(dlg._ok.text(), "Show me the beds")
        self.assertEqual(dlg.new_beds().replacing, "r1")
        dlg._add_check.setChecked(True)
        self.assertFalse(dlg.replace_last())
        self.assertTrue(dlg._replaces.isHidden())

    def test_a_plan_in_the_other_yard_is_added_to(self):
        """Planning the front was not asking for the back's to go."""
        from tests.test_bed_preview import _planned
        dlg = self._dialog(_planned(self._lot(), run="r1"), last="r1",
                           setting="front")
        self.assertEqual((dlg.where(), dlg.replace_last()), ("new", False))
        self.assertTrue(dlg._add_check.isChecked())
        self.assertEqual(dlg.new_beds().replacing, "")
        dlg._yard["back"].setChecked(True)
        self.assertTrue(dlg.replace_last(), "nobody had answered it")
        dlg._yard["front"].setChecked(True)
        dlg._add_check.setChecked(False)            # a person did, now
        dlg._yard["back"].setChecked(True)
        dlg._yard["front"].setChecked(True)
        self.assertTrue(dlg.replace_last())
        self.assertEqual(dlg.new_beds().replacing, "r1")

    def test_a_budget_makes_smaller_beds_and_says_so(self):
        from src.yard_overview import about_m2
        dlg = self._dialog(self._lot().project)
        whole, plants = dlg.new_beds().m2, dlg._full["now"].text()
        self.assertTrue(dlg._buys.isHidden())
        dlg._budget.setValue(900)
        cut = dlg.new_beds().m2
        self.assertLess(cut, 0.6 * whole)
        self.assertIn(about_m2(cut), dlg._where["new"].text())
        self.assertEqual(dlg._buys.text(),
                         f"Your $900 fills {about_m2(cut)} of bed.")
        self.assertNotEqual(dlg._full["now"].text(), plants)
        # Of any other ground it buys fewer plants, as it did.
        dlg._where["yard"].setChecked(True)
        self.assertIn("buys about", dlg._buys.text())
        dlg._where["new"].setChecked(True)
        dlg._budget.setValue(0)
        self.assertAlmostEqual(dlg.new_beds().m2, whole, delta=0.5)
        self.assertEqual(dlg._full["now"].text(), plants)

    def test_none_is_offered_with_no_outline(self):
        """Beds alone, and nothing round them to lay more in."""
        dlg = _dialog(has_boundary=False, new_beds=None,
                      areas={"beds": 1, "beds_m2": 18.0, "yard_m2": 0.0})
        self.assertEqual(list(dlg._where), ["beds"])
        self.assertIsNone(dlg.new_beds())
        dlg.deleteLater()


class TestTheEstimate(unittest.TestCase):
    """The counts in the labels say about (§4.3)."""

    def test_more_cover_takes_more_plants(self):
        from src.plan_cover import estimate
        now, later = estimate(150, 0.70), estimate(150, 0.40)
        self.assertGreater(now["plants"], later["plants"])
        self.assertLess(now["low"], now["high"])
        self.assertEqual(estimate(0, 0.7)["plants"], 0)

    def test_it_never_promises_more_than_a_plan_holds(self):
        """400 m² was quoted 690 plants at $6,200 to $13,100 (F411); what the
        plans hold is ``tests/test_first_price.py``'s."""
        from src.plan_cover import COVER_TARGETS, estimate
        from src.planting_rules import MAX_GENERATED_PLANTS
        for target in COVER_TARGETS.values():
            said = [estimate(m2, target) for m2 in range(5, 3000, 35)]
            plants = [e["plants"] for e in said]
            self.assertEqual(plants, sorted(plants))
            self.assertEqual(max(plants), MAX_GENERATED_PLANTS)
            self.assertEqual(said[0]["cover"], target)
            self.assertLess(said[-1]["cover"], target)


if __name__ == "__main__":
    unittest.main()
