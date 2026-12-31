"""
tests/test_advanced_tools.py — simple by default, advanced tools one switch
away (V3.21, MD-1 and RM-4; docs/homeowner/02-two-ways-to-use-it.md).

With the switch off every registered page, action, toolbar item and control
is hidden; on, all are shown; switching changes nothing in the design or the
undo stack; the switch is remembered. The settings are a dict here, so no
test leaves the switch on for the tests after it.
"""

import copy
import json
import os
import re
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

_TMP = tempfile.mkdtemp(prefix="sp_advanced_")
try:
    import src.db.plants as _plants_mod
    _plants_mod._DATA_DIR = _TMP
    _plants_mod._DB_PATH = os.path.join(_TMP, "advanced.db")
    import src.settings as _settings_mod
    _settings_mod._CONFIG_PATH = os.path.join(_TMP, "config.json")
except Exception:                                    # pragma: no cover
    pass

from tests._support import qapp  # noqa: E402
from src import advanced_tools  # noqa: E402


class _Settings:
    """A dict-backed QSettings, shared by every instance like the real one."""
    store: dict = {}

    def value(self, key, default=None, type=None):   # noqa: A002
        v = self.store.get(key, default)
        return type(v) if type is not None and v is not None else v

    def setValue(self, key, value):                  # noqa: N802
        self.store[key] = value


class TheSwitch(unittest.TestCase):

    def setUp(self):
        _Settings.store = {}
        patcher = mock.patch.object(advanced_tools, "QSettings", _Settings)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_off_until_turned_on_and_remembered(self):
        self.assertFalse(advanced_tools.is_on())
        advanced_tools.set_on(True)
        self.assertTrue(advanced_tools.is_on())     # a new QSettings reads it
        advanced_tools.set_on(False)
        self.assertFalse(advanced_tools.is_on())

    def test_a_design_says_what_advanced_work_it_holds(self):
        def feature(**props):
            return {"properties": props}
        made = {"features": [
            feature(element_type="plant"),
            feature(element_type="custom_shape", shape_type="Garden Bed"),
            feature(element_type="custom_shape", shape_type="Patio / Deck"),
        ]}
        self.assertEqual(advanced_tools.uses_advanced(made), [])
        made["features"] += [
            feature(element_type="measurement"),
            feature(element_type="auto_contour"),
            feature(element_type="measurement"),
            # A fence is in the simple app since V3.72, and a rain garden is
            # stored as Custom for older copies: neither is advanced work.
            feature(element_type="hedgerow", style="fence"),
            feature(element_type="custom_shape", shape_type="Custom",
                    kind="rain_garden"),
            feature(element_type="annotation"),
            feature(element_type="custom_shape", shape_type="Custom"),
        ]
        self.assertEqual(advanced_tools.uses_advanced(made), [
            "contours or a slope map", "measurements", "notes on the map",
            "custom shapes"])
        self.assertEqual(advanced_tools.uses_advanced(None), [])

    def test_the_registry_names_each_surface_once(self):
        names = advanced_tools.every_entry()
        self.assertEqual(len(names), len(set(names)))


def _qt_available():
    try:
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except Exception:                                # noqa: BLE001
        return False


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class InTheWindow(unittest.TestCase):

    _win = None
    _error = None

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        cls._patch = mock.patch.object(advanced_tools, "QSettings", _Settings)
        cls._patch.start()
        _Settings.store = {}
        try:
            from src.app import MainWindow
            cls._win = MainWindow()
        except Exception as exc:                     # noqa: BLE001
            cls._error = exc

    @classmethod
    def tearDownClass(cls):
        cls._patch.stop()
        if cls._win is not None:
            cls._win._modified = False
            cls._win.close()
            cls._win.deleteLater()
            cls._win = None

    def setUp(self):
        if self._error is not None:
            self.skipTest(f"MainWindow construction failed in this env: "
                          f"{type(self._error).__name__}: {self._error}")
        from src import advanced_tools_flow
        self.flow = advanced_tools_flow
        self.addCleanup(lambda: self.flow.set_and_apply(self._win, False))

    def _surfaces(self):
        """``[(name, is_shown())]`` for every entry the registry names."""
        from PyQt6.QtGui import QAction
        from src.side_panel_layout import tab_owner
        win, out = self._win, []
        for path in advanced_tools.ADVANCED_PAGES:
            page = self.flow.resolve(win, path)
            tabs = tab_owner(page)
            out.append((path, tabs.isTabVisible(tabs.indexOf(page))))
        for name in advanced_tools.ADVANCED_ACTIONS:
            out.append((name, win.findChild(QAction, name).isVisible()))
        for path in advanced_tools.ADVANCED_TOOLBAR_ITEMS:
            act = self.flow._toolbar_action(self.flow.resolve(win, path))
            out.append((path, act.isVisible()))
        for path in advanced_tools.ADVANCED_CONTROLS:
            out.append((path, not self.flow.resolve(win, path).isHidden()))
        return out

    def test_every_entry_is_in_the_window(self):
        from PyQt6.QtGui import QAction
        from src.side_panel_layout import tab_owner
        win = self._win
        for path in advanced_tools.ADVANCED_PAGES:
            page = self.flow.resolve(win, path)
            self.assertIsNotNone(page, path)
            self.assertIsNotNone(tab_owner(page), path)
        for name in advanced_tools.ADVANCED_ACTIONS:
            self.assertIsNotNone(win.findChild(QAction, name), name)
        for path in advanced_tools.ADVANCED_TOOLBAR_ITEMS:
            self.assertIsNotNone(
                self.flow._toolbar_action(self.flow.resolve(win, path)), path)
        for path in (advanced_tools.ADVANCED_CONTROLS
                     + advanced_tools.ADVANCED_HOOKS):
            self.assertIsNotNone(self.flow.resolve(win, path), path)

    def test_every_hook_can_be_told(self):
        for path in advanced_tools.ADVANCED_HOOKS:
            target = self.flow.resolve(self._win, path)
            self.assertTrue(callable(getattr(target, "set_advanced_tools",
                                             None)), path)

    def test_the_3d_preview_does_not_follow_the_switch(self):
        """V3.44 (F261) hid the 3D window's other rows behind the switch;
        since V4.03 (F327, the owner's YD12) its three doors are the same
        window for everyone, and an open one is told nothing."""
        self.assertNotIn("scene3d_tools", advanced_tools.ADVANCED_HOOKS)
        self.assertFalse(hasattr(self._win, "scene3d_tools"))

        class Open3D:
            def __init__(self):
                self.told = []

            def set_advanced_tools(self, on):
                self.told.append(on)

            def close(self):
                pass

        view = Open3D()
        self._win._scene3d_window = view
        try:
            self.flow.set_and_apply(self._win, True)
            self.flow.set_and_apply(self._win, False)
        finally:
            self._win._scene3d_window = None
        self.assertEqual(view.told, [])

    def test_a_cold_start_is_simple(self):
        self.assertFalse(self._win._act_advanced.isChecked())
        self.assertEqual([n for n, shown in self._surfaces() if shown], [])

    def test_on_shows_everything_and_off_hides_it_again(self):
        self.flow.set_and_apply(self._win, True)
        self.assertTrue(self._win._act_advanced.isChecked())
        self.assertEqual([n for n, shown in self._surfaces() if not shown], [])
        self.flow.set_and_apply(self._win, False)
        self.assertEqual([n for n, shown in self._surfaces() if shown], [])

    def test_switching_leaves_the_design_and_the_undo_stack_alone(self):
        win = self._win
        win._push_undo({"action": "noop", "data": {}})
        before = (json.dumps(win._project, sort_keys=True, default=str),
                  copy.deepcopy(win._undo_stack), copy.deepcopy(win._redo_stack))
        self.flow.set_and_apply(win, True)
        self.flow.set_and_apply(win, False)
        after = (json.dumps(win._project, sort_keys=True, default=str),
                 win._undo_stack, win._redo_stack)
        self.assertEqual(before, after)
        win._clear_undo()

    def test_the_learn_tab_and_the_design_pages_follow(self):
        tabs = self._win._side_tabs
        learn = tabs.indexOf(self._win.learn_panel)
        self.assertFalse(tabs.isTabVisible(learn))
        design = self._win.analysis_panel._tabs
        shown = [design.tabText(i) for i in range(design.count())
                 if design.isTabVisible(i)]
        # Through the year joined the simple app in V3.55 (F270).
        self.assertEqual(shown, ["Overview", "Through the year", "Planted"])
        self.flow.set_and_apply(self._win, True)
        self.assertTrue(tabs.isTabVisible(learn))

    def test_the_bar_shows_in_simple_mode_for_advanced_work(self):
        win = self._win
        bar = win.advanced_bar
        saved = win._project
        self.addCleanup(lambda: (setattr(win, "_project", saved),
                                 self.flow.refresh_bar(win)))
        win._project = {"features": [], "properties": {}}
        self.flow.refresh_bar(win)
        self.assertTrue(bar.isHidden())
        win._project = {"features": [{"properties": {
            "element_type": "contour_line"}}], "properties": {}}
        self.flow.refresh_bar(win)
        self.assertFalse(bar.isHidden())
        self.assertEqual(bar.label.text(), "This design uses advanced tools.")
        bar.show_btn.click()
        self.assertTrue(win._act_advanced.isChecked())
        self.assertTrue(bar.isHidden())
        slope = win.site_panel.slope_page
        self.assertIs(win.site_panel._tabs.currentWidget(), slope)
        self.assertIs(win._side_tabs.currentWidget(), win.site_panel)

    # ── what the app's sentences point at (V5.09, F418) ──────────────────────

    #: The website's own pages (its *Method* page is not the app's), and the
    #: privacy words, whose arrows go to a service.
    NOT_THE_APP = {"site_facets.py", "services.py"}

    #: Modules whose sentence is met only with the tools on.
    WITH_THE_TOOLS = {
        "snow_microsite_flow.py": "Site → Slope's snow catch",
        "planning_panel.py": "the Notes page's hint comes with its button",
    }

    @staticmethod
    def _plain(words: str) -> str:
        return re.sub(r"[^\w']+", " ", words.lower()).strip()

    def _names(self) -> set:
        """What the window's controls are called, as it stands."""
        from PyQt6 import QtWidgets as W
        from PyQt6.QtGui import QAction
        from src import plant_filters, yard_kinds
        win = self._win
        said = [a.text() for a in win.findChildren(QAction) if a.isVisible()]
        said += [w.text() for w in win.findChildren((W.QAbstractButton, W.QLabel))]
        said += [w.title() for w in win.findChildren(W.QGroupBox)]
        for tabs in win.findChildren(W.QTabWidget):
            said += [tabs.tabText(i) for i in range(tabs.count())
                     if tabs.isTabVisible(i)]
        said += [heading for heading, _kinds in yard_kinds.PALETTE]
        said += [kind.words for kind in yard_kinds.KINDS]
        said += [facet.label for facet in plant_filters.FACETS]
        return {self._plain(s) for s in said if len(s) < 60} - {""}

    def _steps(self):
        """``(module, sentence, before the arrow, after it)`` for every step
        a sentence takes a person: "Site → Notes", and "the Notes page" twice
        over. What an arrow is otherwise for (snow → melt, 5 → 7, *Next →*)
        has no name after it."""
        from tests.test_vocabulary import (
            _SRC, EXEMPT, EXEMPT_PREFIXES, prose)
        a_page = re.compile(r"\b[Tt]he ((?:[A-Z][\w'’]*(?: & | )?)+) (?:tab|page)\b")
        for path in sorted(_SRC.rglob("*.py")):
            name = path.relative_to(_SRC).as_posix()
            if (name in EXEMPT or name.startswith(EXEMPT_PREFIXES)
                    or name in self.NOT_THE_APP):
                continue
            for text in prose(path):
                parts = re.split(r"\s*[→›]\s*", text)
                for before, after in zip(parts, parts[1:]):
                    if after.strip() and not (after[0].islower()
                                              or after[0].isdigit()):
                        yield name, text, before, after
                for page in a_page.findall(text):
                    yield name, text, page, page

    def _named(self, names: set, before: str, after: str) -> bool:
        """Whether ``before`` ends with a control's name and ``after`` begins
        with one, or with the beginning of one ("Print the Plan")."""
        ends, words = " " + self._plain(before), self._plain(after) + " "
        first = self._plain(re.split(r"[.,;:()”\n]", after)[0]) + " "
        return (any(ends.endswith(" " + n) for n in names)
                and any(words.startswith(n + " ") or (n + " ").startswith(first)
                        for n in names))

    def test_a_sentence_that_points_somewhere_points_at_something_there(self):
        """A failed address search named a button gone since V3.30, the
        Habitat page's tips a filter renamed in V3.57, and the Notes page a
        button the simple app hides."""
        simple = self._names()
        self.flow.set_and_apply(self._win, True)
        both = self._names() | simple
        steps = list(self._steps())
        self.assertGreater(len(steps), 60, "the sentences were not read")
        self.assertEqual([(m, t) for m, t, b, a in steps
                          if not self._named(both, b, a)], [],
                         "nothing in the window has this name")
        self.assertEqual([(m, t) for m, t, b, a in steps
                          if not self._named(simple, b, a)
                          and "Advanced tools" not in t
                          and m not in self.WITH_THE_TOOLS], [],
                         "the simple app hides this: say so (\"with Advanced "
                         "tools on\") or do not send anybody there")

    def test_the_notes_page_names_its_button_only_where_there_is_one(self):
        notes = self._win.planning_panel
        header, hint = notes._map_notes_header, notes._map_notes_hint
        self.addCleanup(notes.set_map_notes, [])
        notes.set_map_notes([])
        self.assertTrue(header.isHidden() and hint.isHidden())
        # One pinned with the tools on is listed without them.
        notes.set_map_notes([{"id": "a", "text": "A wet spot",
                              "lat": 53.5, "lng": -113.5}])
        self.assertFalse(header.isHidden())
        self.assertTrue(hint.isHidden())
        self.flow.set_and_apply(self._win, True)
        self.assertTrue(hint.isHidden())
        notes.set_map_notes([])
        self.assertFalse(header.isHidden() or hint.isHidden())

    def test_every_pattern_is_in_the_simple_app(self):
        """The owner's D5 (V3.77; built V3.82, F290): Row, Grid and Circle
        are in the simple app, for plants as for yard things. Until V3.82
        the switch hid them and set a hidden one back to Single."""
        self.flow.set_and_apply(self._win, True)
        controls = self._win.plant_panel._placement
        controls.set_kind("grid")
        self.flow.set_and_apply(self._win, False)
        self.assertEqual(controls.kind, "grid")
        shown = {b.property("pattern_kind") for b in
                 controls._btn_group.buttons() if not b.isHidden()}
        self.assertEqual(shown, {"single", "row", "grid", "circle", "fill"})
        controls.set_kind("single")

    def test_a_tool_the_switch_hides_is_not_left_armed(self):
        self.flow.set_and_apply(self._win, True)
        measure = self._win.toolbar._act_measure
        measure.trigger()
        self.assertTrue(measure.isChecked())
        self.flow.set_and_apply(self._win, False)
        self.assertFalse(measure.isChecked())

    def _look_round(self):
        """Everything the advanced pages and the View row can put on the map,
        and the layers they can take off it."""
        win = self._win
        for path, as_it_opens in advanced_tools.ADVANCED_LAYERS:
            self.flow.resolve(win, path).setChecked(not as_it_opens)
        win._pending_sun_config = {"date": "2026-06-21"}
        win._map_events._on_sun_anchor_placed(53.5, -113.5)
        page = win.analysis_panel
        for box in (page._wind_shadow_chk, page._snow_catch_chk,
                    page._wind_arrows):
            box.setChecked(True)
        win.planning_panel._timeline_page.slider.setValue(3)

    def _left(self) -> list:
        """What of it is still there."""
        win, page = self._win, self._win.analysis_panel
        out = [path for path, was in advanced_tools.ADVANCED_LAYERS
               if self.flow.resolve(win, path).isChecked() != was]
        for name, on in (
                ("the sun's arc", win._active_sun_state is not None
                 or "Sun path" in win._sb_mode.text()),
                ("shelter", win._wind_shadow_on
                 or page._wind_shadow_chk.isChecked()),
                ("snow", win._snow_catch_on or page._snow_catch_chk.isChecked()),
                ("the wind's arrows", page.wind_arrows_on()),
                ("the third summer",
                 win.planning_panel._timeline_page.slider.value() != 0)):
            if on:
                out.append(name)
        return out

    def test_nothing_is_left_that_only_a_hidden_tool_could_undo(self):
        """V5.13 (F513). Ticked, looked round and unticked, the simple app was
        left with a grid, the relationship web and its legend over the yard, or
        a map with no house on it, and nothing in sight to change it."""
        self.flow.set_and_apply(self._win, True)
        self._look_round()
        self.assertEqual(len(self._left()),
                         len(advanced_tools.ADVANCED_LAYERS) + 5)
        steps = len(self._win._undo_stack)
        self.flow.set_and_apply(self._win, False)
        self.assertEqual(self._left(), [])
        self.assertEqual(len(self._win._undo_stack), steps)
        while self._win._undo_stack:            # nor by an undo, or its redo
            self._win._do_undo()
            self.assertEqual(self._left(), [])
        while self._win._redo_stack:
            self._win._do_redo()
            self.assertEqual(self._left(), [])
        self._win._clear_undo()

    def test_ticked_they_stay_as_they_are_left(self):
        self.flow.set_and_apply(self._win, True)
        self._look_round()
        self.flow.apply(self._win)
        self.assertEqual(len(self._left()),
                         len(advanced_tools.ADVANCED_LAYERS) + 5)
        self._win._clear_undo()

    def test_every_layer_switch_the_tools_take_along_is_in_the_table(self):
        """A new one that is not would leave its layer behind."""
        layers = {path for path, _was in advanced_tools.ADVANCED_LAYERS}
        for path in advanced_tools.ADVANCED_TOOLBAR_ITEMS:
            if path in ("toolbar._act_measure", "toolbar._act_annotate"):
                continue                        # tools: _disarm puts them down
            self.assertIn(path, layers)
        for path, was in advanced_tools.ADVANCED_LAYERS:
            self.assertEqual(self.flow.resolve(self._win, path).isChecked(),
                             was, f"{path} does not open so")


if __name__ == "__main__":
    unittest.main()
