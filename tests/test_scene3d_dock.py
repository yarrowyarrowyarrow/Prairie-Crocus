"""
tests/test_scene3d_dock.py — the 3D view beside the map, and back (V4.04, the
owner's YD13; docs/plans/V4.04-beside-the-map.md).

Three parts:

* **the move** (``src/scene3d_dock.py``) on a stand-in window: the map goes
  into a splitter with the 3D at its right and comes back to its place in its
  column, three times over, and every place that says where the 3D is says the
  same. Split view's reparenting tests (V2.44 to V4.03) were the model: the
  surgery is the kind of code that works once and loses the map on the third
  round;
* **the strip, narrow** (``src/scene3d_doors.py``) on the real 3D window, at
  the width the pane has beside the map on a laptop: every door fits, the
  order is the priority, and » and the folded moment do what the buttons they
  stand for do;
* **the channel script** the page needs to call back
  (``map3d_widget.inject_channel_script``): newer Qt WebEngine refuses the
  ``qrc:`` tag the page had, on a page served over http.
"""

from __future__ import annotations

import os
import pathlib
import unittest
from unittest import mock

from tests._support import qapp

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

_ROOT = pathlib.Path(__file__).resolve().parent.parent

try:
    # Before any QApplication exists (AA_ShareOpenGLContexts), so this module
    # runs on its own as well as in the suite.
    from PyQt6.QtCore import Qt as _Qt
    from PyQt6.QtWebEngineWidgets import QWebEngineView    # noqa: F401
    from PyQt6.QtWidgets import QApplication as _QApplication
    if _QApplication.instance() is None:
        _QApplication.setAttribute(
            _Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    _HAVE_WEBENGINE = True
except ImportError:                                        # pragma: no cover
    _HAVE_WEBENGINE = False


def _read(*parts) -> str:
    return _ROOT.joinpath(*parts).read_text(encoding="utf-8")


def _scene_payloads(captured):
    """The scenes offered, read out of each captured ``permaOfferScene``
    call (the sliders' way since V4.86)."""
    from tests._support import sent_scene
    return [sent_scene(js) for js in captured if "permaOfferScene(" in js]


# ── Read as text ─────────────────────────────────────────────────────────────

class TestWhereItIsWired(unittest.TestCase):

    def test_it_costs_mainwindow_no_methods(self):
        """A lambda to the module, as split view was: the architecture guard's
        method ceiling has little headroom."""
        app = _read("src", "app.py")
        self.assertIn("_scene3d_dock.toggle(self, checked)", app)
        self.assertNotIn("def _on_toggle_beside", app)
        self.assertIn('"3D &Beside the Map"', app)
        self.assertIn('setObjectName("view_beside_map")', app)

    def test_split_view_is_gone_and_its_place_taken(self):
        """One view: the second viewer under the map went with V4.04, and the
        View menu's entry, still behind Advanced (the owner's G3), is this."""
        self.assertFalse((_ROOT / "src" / "controllers" / "split_view.py"
                          ).exists())
        for path in sorted((_ROOT / "src").rglob("*.py")):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("import split_view", text, path.name)
            self.assertNotIn("_split_view.", text, path.name)
        tools = _read("src", "advanced_tools.py")
        self.assertIn('"view_beside_map"', tools)
        self.assertNotIn('"view_split"', tools)

    def test_learn_mode_does_not_get_it(self):
        """As split view did not: a second way of showing the same place is
        the complexity the Learn door exists to remove."""
        learn = _read("src", "learn_flow.py") + _read("src", "learn_window.py")
        self.assertNotIn("scene3d_dock", learn)

    def test_the_maps_column_is_found_at_install(self):
        """While the 3D is beside the map, the map's parent is the splitter,
        and a widget made a child of a QSplitter becomes a pane in it: an
        overlay made then from ``map_widget.parentWidget()`` would push the 3D
        aside. The overlays find the column when the app is built, before
        anything can be docked; a new caller is checked here, deliberately."""
        callers = set()
        for path in sorted((_ROOT / "src").rglob("*.py")):
            if "map_widget.parentWidget()" in path.read_text(encoding="utf-8"):
                callers.add(path.relative_to(_ROOT).as_posix())
        self.assertEqual(callers, {"src/placement_bar_flow.py",
                                   "src/species_flyout.py",
                                   "src/scene3d_dock.py"})

    def test_the_map_goes_back_before_the_splitter_goes(self):
        """Or Qt deletes the map with its parent: a working app with no map
        in it, the failure split view's tests were written against."""
        src = _read("src", "scene3d_dock.py")
        body = src[src.index("def undock"):src.index("def close")]
        self.assertLess(body.index("main.map_widget.setParent(holder)"),
                        body.index("pane.deleteLater()"))

    def test_close_closes_the_window_so_its_workers_stop(self):
        """``close()``, never only a delete: closeEvent stops the terrain and
        photo threads (the V2.40 'QThread destroyed while still running'
        abort, which surfaces in an unrelated later test)."""
        src = _read("src", "scene3d_dock.py")
        body = src[src.index("def close"):src.index("def toggle")]
        self.assertIn("win.close()", body)
        self.assertNotIn("deleteLater", body)


# ── The move, on a stand-in window ───────────────────────────────────────────

class _Doors:
    """Records what the strip was told."""

    def __init__(self):
        self.said = []

    def set_docked(self, on):
        self.said.append(on)


@unittest.skipUnless(_HAVE_WEBENGINE, "PyQt6-WebEngine not installed")
class TestTheMove(unittest.TestCase):
    """A real Scene3DWindow is a QWebEngineView, slow and wanting a GPU; the
    move is layout surgery and does not care what the window holds, so a
    plain widget with the window's few names stands in for it."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _stub(self):
        from PyQt6.QtWidgets import QPushButton, QWidget

        class _Window(QWidget):
            def __init__(self):
                super().__init__(None)
                self.doors = _Doors()
                self._beside_btn = QPushButton("◫ Beside the map", self)
                self.refreshed = 0
                self.closed = 0

            def refresh(self):
                self.refreshed += 1

            def closeEvent(self, event):
                self.closed += 1
                super().closeEvent(event)

        return _Window()

    def _main(self):
        """The map in its column under something else, as app.py has the
        getting-started strip above it: a test that only worked with the map
        first in its column would miss an index assumption."""
        from PyQt6.QtGui import QAction
        from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget
        main = QWidget()
        main.resize(1000, 600)
        col = QWidget(main)
        QVBoxLayout(main).addWidget(col)
        lay = QVBoxLayout(col)
        lay.addWidget(QLabel("strip"))
        main.map_widget = QWidget(col)
        lay.addWidget(main.map_widget, 1)
        main._act_beside = QAction("3D Beside the Map", main)
        main._act_beside.setCheckable(True)
        win = self._stub()
        main._scene3d_window = win
        main.show()
        self._app.processEvents()
        self.addCleanup(win.deleteLater)
        self.addCleanup(win.close)
        self.addCleanup(main.deleteLater)
        return main, col, win

    def _flush(self):
        from PyQt6.QtCore import QEvent
        from PyQt6.QtWidgets import QApplication
        QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)
        self._app.processEvents()

    def _splitters(self, col):
        from PyQt6.QtWidgets import QSplitter
        return col.findChildren(QSplitter)

    def test_beside_the_map_is_one_splitter_with_the_3d_on_the_right(self):
        from PyQt6.QtWidgets import QSplitter
        from src import scene3d_dock
        main, col, win = self._main()
        scene3d_dock.dock(main)
        pane = main.map_widget.parentWidget()
        self.assertIsInstance(pane, QSplitter)
        self.assertEqual(pane.objectName(), scene3d_dock.PANE)
        self.assertEqual([pane.widget(i) for i in range(pane.count())],
                         [main.map_widget, win])
        self.assertFalse(win.isWindow())
        self.assertTrue(win.isVisible())
        # Where the map was, under the strip, and nothing else added.
        self.assertEqual(col.layout().count(), 2)
        self.assertEqual(col.layout().indexOf(pane), 1)
        self.assertTrue(scene3d_dock.is_docked(main))
        self.assertEqual(win.refreshed, 1)

    def test_the_halves_share_the_maps_width(self):
        from src import scene3d_dock
        main, col, win = self._main()
        before = main.map_widget.width()
        scene3d_dock.dock(main)
        self._app.processEvents()
        pane = main.map_widget.parentWidget()
        left, right = pane.sizes()
        self.assertLessEqual(abs(left - right), pane.handleWidth() + 2)
        self.assertLessEqual(left + right, before)

    def test_its_own_window_again_gives_the_map_its_place_back(self):
        from src import scene3d_dock
        main, col, win = self._main()
        scene3d_dock.dock(main)
        scene3d_dock.undock(main)
        self._flush()
        self.assertIs(main.map_widget.parentWidget(), col)
        self.assertEqual(col.layout().indexOf(main.map_widget), 1)
        self.assertTrue(main.map_widget.isVisible())
        self.assertTrue(win.isWindow())
        self.assertIsNone(win.parentWidget())
        self.assertTrue(win.isVisible())
        self.assertFalse(scene3d_dock.is_docked(main))
        self.assertEqual(self._splitters(col), [])

    def test_three_rounds_leave_the_column_as_it_was(self):
        from src import scene3d_dock
        main, col, win = self._main()
        for _ in range(3):
            scene3d_dock.dock(main)
            scene3d_dock.undock(main)
        self._flush()
        self.assertIs(main.map_widget.parentWidget(), col)
        self.assertEqual(col.layout().count(), 2)
        self.assertEqual(col.layout().indexOf(main.map_widget), 1)
        self.assertEqual(self._splitters(col), [])
        self.assertEqual(win.doors.said, [True, False] * 3)

    def test_asking_twice_builds_one_splitter(self):
        from src import scene3d_dock
        main, col, win = self._main()
        scene3d_dock.dock(main)
        scene3d_dock.dock(main)
        self.assertEqual(len(self._splitters(col)), 1)
        self.assertEqual(win.doors.said, [True])
        scene3d_dock.toggle(main, False)
        scene3d_dock.toggle(main, False)
        scene3d_dock.undock(main)               # not beside the map: nothing
        self.assertIs(main.map_widget.parentWidget(), col)
        self.assertEqual(win.closed, 1)

    def test_close_gives_the_map_back_and_closes_the_window(self):
        from src import scene3d_dock
        main, col, win = self._main()
        scene3d_dock.dock(main)
        scene3d_dock.close(main)
        self.assertEqual(win.closed, 1)
        self.assertFalse(win.isVisible())
        self.assertIs(main.map_widget.parentWidget(), col)
        self.assertFalse(scene3d_dock.is_docked(main))

    def test_where_it_is_is_said_everywhere(self):
        """⧉ and ✕ on the strip's first row, ◫ hidden while it is beside the
        map, and the View menu's tick, set without its signal (which would
        dock again)."""
        from src import scene3d_dock
        main, col, win = self._main()
        toggled = []
        main._act_beside.toggled.connect(toggled.append)
        main._act_beside.triggered.connect(toggled.append)
        scene3d_dock.dock(main)
        self.assertTrue(main._act_beside.isChecked())
        self.assertTrue(win._beside_btn.isHidden())
        self.assertEqual(win.doors.said, [True])
        scene3d_dock.undock(main)
        self.assertFalse(main._act_beside.isChecked())
        self.assertFalse(win._beside_btn.isHidden())
        self.assertEqual(win.doors.said, [True, False])
        self.assertEqual(toggled, [])

    def test_the_view_menu_puts_it_there_and_takes_it_away(self):
        from src import scene3d_dock
        main, col, win = self._main()
        scene3d_dock.toggle(main, True)
        self.assertTrue(scene3d_dock.is_docked(main))
        scene3d_dock.toggle(main, False)
        self.assertFalse(scene3d_dock.is_docked(main))
        self.assertEqual(win.closed, 1)
        self.assertIs(main.map_widget.parentWidget(), col)

    def test_with_no_column_to_share_it_opens_as_a_window(self):
        from src import scene3d_dock

        class _Bare:
            pass
        main = _Bare()
        win = self._stub()
        main._scene3d_window = win
        self.addCleanup(win.deleteLater)
        self.addCleanup(win.close)
        self.assertIs(scene3d_dock.dock(main), win)
        self.assertTrue(win.isWindow())
        self.assertTrue(win.isVisible())
        self.assertFalse(scene3d_dock.is_docked(main))

    def test_the_window_comes_back_as_big_as_it_was(self):
        from src import scene3d_dock
        main, col, win = self._main()
        win.resize(640, 480)
        win.show()
        self._app.processEvents()
        scene3d_dock.dock(main)
        self._app.processEvents()
        scene3d_dock.undock(main)
        self._app.processEvents()
        self.assertEqual((win.width(), win.height()), (640, 480))


# ── The strip, narrow, on the real window ────────────────────────────────────

@unittest.skipUnless(_HAVE_WEBENGINE, "PyQt6-WebEngine not installed")
class TestTheNarrowStrip(unittest.TestCase):
    """At 458 px, the 3D's half of the main window on a 1366-px laptop with
    the side panel open (measured in V4.04), where the strip needed 868."""

    WIDTH = 458

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _fake_main(self):
        class _Fake:
            pass
        m = _Fake()
        # No boundary and no site pin: the terrain worker is never started.
        m._project = {"type": "FeatureCollection",
                      "properties": {"site_config": {}},
                      "features": [{"type": "Feature",
                                    "geometry": {"type": "Point",
                                                 "coordinates": [-113.5, 53.5]},
                                    "properties": {
                                        "element_type": "existing_tree",
                                        "height_m": 9.0,
                                        "canopy_radius_m": 3.0}}]}
        return m

    def _window(self, width=None):
        from src.scene3d_window import Scene3DWindow
        win = Scene3DWindow(self._fake_main())
        captured = []
        win.viewer.run_js = lambda js: captured.append(js)
        self.addCleanup(win.deleteLater)
        self.addCleanup(win.close)
        win.resize(width or self.WIDTH, 580)
        win.show()
        self._settle()
        return win, captured

    def _settle(self):
        for _ in range(6):
            self._app.processEvents()

    def _as_it_opens(self, win):
        """On a screen with room: the tests' own is 800 px wide."""
        from src.scene3d_doors_flow import open_width
        win.resize(open_width(win), 700)
        self._settle()

    def _door(self, win, door):
        win.doors.door_buttons[door].click()
        self._settle()

    def _visible_controls(self, win):
        from PyQt6.QtWidgets import QAbstractButton, QComboBox
        return [w for w in win.doors.findChildren((QAbstractButton, QComboBox))
                if w.isVisible()]

    def test_every_door_fits_the_pane_beside_the_map(self):
        from PyQt6.QtCore import QPoint
        win, _c = self._window()
        strip = win.doors
        self.assertTrue(strip.is_narrow())
        self.assertLessEqual(win.minimumSizeHint().width(), self.WIDTH)
        for door in ("look", "walk", "fly"):
            self._door(win, door)
            for w in self._visible_controls(win):
                name = w.accessibleName() or w.text()
                right = w.mapTo(strip, QPoint(w.width(), 0)).x()
                self.assertLessEqual(right, strip.width(), (door, name))
                self.assertGreaterEqual(w.height(), 24, (door, name))
                self.assertTrue(name, (door, "a control with no name"))

    def test_nothing_is_squeezed_at_any_width(self):
        """F518 (V5.20). The strip's own margins were left out of the sum, so
        a row was thought to have 16 px more than it has, and at as many widths
        its words were cut: which widths depends on the letters."""
        win, _c = self._window()
        tight = set()
        for door in ("look", "walk", "fly"):
            self._door(win, door)
            for width in range(self.WIDTH, 1300, 4):
                win.resize(width, 580)
                self._settle()
                tight |= {(door, w.accessibleName() or w.text())
                          for w in self._visible_controls(win)
                          if w.width() < w.sizeHint().width()}
        self.assertEqual(tight, set())

    def test_the_doors_keep_their_signs_and_their_names(self):
        win, _c = self._window()
        for key, sign, name in (("look", "👁", "Look"), ("walk", "🚶", "Walk"),
                                ("fly", None, "Fly")):
            btn = win.doors.door_buttons[key]
            if sign:
                self.assertEqual(btn.text(), sign)
            self.assertTrue(btn.text())
            self.assertNotIn(name, btn.text(), "narrow, a door is its sign")
            self.assertEqual(btn.accessibleName(), name)
            self.assertIn(name, btn.toolTip().split(":")[0])

    def test_the_order_is_the_priority(self):
        """A door keeps its first tools and puts the rest under », in order:
        once one is under », none after it shows, and » shows only then."""
        from src.scene3d_doors import MENU
        win, _c = self._window(400)
        strip = win.doors
        for door in ("look", "walk", "fly"):
            self._door(win, door)
            menu_tools = [w for w, fold in strip.tools(door) if fold == MENU
                          and (w.isVisible() or w in strip.folded(door))]
            folded = strip.folded(door)
            if folded:
                first = menu_tools.index(folded[0])
                self.assertEqual(folded, menu_tools[first:], door)
            self.assertEqual(strip.more_button(door).isVisible(),
                             bool(folded), door)
        # Look's seven do not fit in 400 px (Walk's four, since V4.06 took
        # *Who's here* out of it, may).
        self._door(win, "look")
        self.assertTrue(strip.folded("look"), "at 400 px Look's seven fit")

    def test_more_does_what_the_folded_buttons_do(self):
        from PyQt6.QtWidgets import QToolButton
        win, _c = self._window(400)
        strip = win.doors
        self._door(win, "look")
        folded = strip.folded("look")
        menu = strip.more_button("look").menu()
        menu.aboutToShow.emit()
        self.assertEqual([a.text() for a in menu.actions()],
                         [w.text() for w in folded])
        plain = [i for i, w in enumerate(folded)
                 if not (isinstance(w, QToolButton) and w.menu() is not None)]
        self.assertTrue(plain, "something under » is a plain button")
        target = folded[plain[-1]]
        clicks = []
        target.clicked.connect(lambda *_a: clicks.append(1))
        menu.actions()[plain[-1]].trigger()
        self._settle()
        self.assertEqual(clicks, [1])
        # A tool with a menu of its own comes as that menu.
        self._door(win, "look")
        if win._save_btn in strip.folded("look"):
            look = strip.more_button("look").menu()
            look.aboutToShow.emit()
            self.assertIn(win._save_btn.menu().menuAction(), look.actions())
            self.assertIsInstance(win._save_btn, QToolButton)

    def test_which_flowers_are_lit_is_chosen_from_under_more(self):
        """V5.27 (F565). In the slimmest pane the list has no room of its own:
        it is a list under », under the words of the one chosen."""
        from PyQt6.QtCore import QSettings
        from src import scene3d_lights_flow as lights
        self.addCleanup(QSettings().remove, lights.KEY)
        win, captured = self._window()
        self._door(win, "fly")
        self.assertFalse(win._lights_btn.isVisible())
        more = win.doors.more_button("fly").menu()

        def under():
            more.aboutToShow.emit()
            return next(a for a in more.actions() if a.menu() is not None)
        self.assertIn("All flowers lit", under().text())
        captured.clear()
        under().menu().actions()[2].trigger()
        self._settle()
        self.assertIn('permaSetBeeLights("none")', "".join(captured))
        self.assertIn("No flowers lit", under().text())
        self._as_it_opens(win)
        self.assertTrue(win._lights_btn.isVisible())
        self.assertIn("No flowers lit", win._lights_btn.text())

    def test_a_tools_words_squeeze_no_tool(self):
        """F518 (V5.20): *Remove* pressed beside the map cut *Look closer* and
        *Field journal* short, and its own words in the middle: the row had
        been measured while the line was empty."""
        said = lambda captured: [j for j in captured if "permaSay" in j]
        for width, fits in ((self.WIDTH, False), (960, True)):
            win, captured = self._window(width)
            strip = win.doors
            self._door(win, "walk")
            tools = [w for w, _f in strip.tools("walk") if w is not win._edit_hint]
            before = [w.isVisible() for w in tools]
            del captured[:]
            win._pull_btn.click()
            self._settle()
            with self.subTest(width=width):
                for w in tools:
                    if w.isVisible():
                        self.assertGreaterEqual(w.width(), w.sizeHint().width(), w.text())
                self.assertEqual([w.isVisible() for w in tools], before,
                                 "words sent a tool under »")
                hint = win._edit_hint
                self.assertEqual(hint.text(), "Click a plant to remove it.")
                self.assertEqual(hint.isVisible(), fits)
                if fits:
                    self.assertGreaterEqual(hint.width(), hint.sizeHint().width())
                    self.assertEqual(said(captured), [])
                else:
                    self.assertIn("Click a plant to remove it.", said(captured)[-1])
                    self.assertGreater(captured.index(said(captured)[-1]),
                                       max(i for i, j in enumerate(captured)
                                           if "permaSetEditMode" in j),
                                       "the walk's own words came after them")
            win._look_btn.click()
            self._settle()
            self.assertEqual([w.isVisible() for w in tools], before)

    def test_a_long_moment_takes_no_room_from_the_other_buttons(self):
        """Beside the map in the twentieth summer 🌼 was three dots: the row
        gave the moment's words the room 🌼 stands in (V5.13)."""
        win, _c = self._window()
        strip = win.doors
        strip.set_docked(True)
        for words in ("Twentieth summer · Summer · Afternoon",
                      "Fully grown · Winter · Late evening, after dark"):
            with mock.patch.object(win.when_bar, "moment_words",
                                   lambda w=words: w):
                strip._say_moment()
            self._settle()
            for btn in (*strip.door_buttons.values(), strip.garden_btn,
                        strip.window_btn, strip.close_btn, strip.fine_btn):
                self.assertTrue(btn.isVisible(), btn.accessibleName())
                self.assertGreaterEqual(btn.width(), btn.sizeHint().width(),
                                        (words, btn.accessibleName()))

    def test_the_folded_moment_says_it_and_sets_it(self):
        win, captured = self._window()
        strip = win.doors
        self.assertTrue(win.when_bar.isHidden())
        self.assertTrue(strip.moment_btn.isVisible())
        words = win.when_bar.moment_words()
        self.assertEqual(strip.moment_btn.toolTip(), words)
        self.assertTrue(strip.moment_btn.text())
        menu = strip.moment_btn.menu()
        menu.aboutToShow.emit()
        subs = [a.menu() for a in menu.actions() if a.menu() is not None]
        self.assertEqual([m.title() for m in subs],
                         ["When", "Season", "Time of day"])
        season = subs[1].actions()
        self.assertEqual(sum(a.isChecked() for a in season), 1)
        other = next(a for a in season if not a.isChecked())
        win._push_timer.stop()
        month = win._month.value()
        other.trigger()
        if win._push_timer.isActive():         # the push interval ends
            win._push_timer.stop()
            win._on_push_interval()
        self._settle()
        self.assertIn(other.text(), win.when_bar.moment_words())
        self.assertNotEqual(win.when_bar.moment_words(), words)
        self.assertNotEqual(win._month.value(), month)
        scenes = _scene_payloads(captured)
        self.assertTrue(scenes, "the picture did not follow")
        self.assertEqual(scenes[-1]["month"], win._month.value())

    def test_the_fine_row_stacks(self):
        win, _c = self._window()
        strip = win.doors
        strip.fine_btn.click()
        self._settle()
        grid = strip.fine_row.layout()
        values = (win._year_lbl, win._month_lbl, win._sun_lbl, win._detail,
                  win._insects)
        rows = [grid.getItemPosition(grid.indexOf(w))[0] for w in values]
        self.assertEqual(rows, [0, 1, 2, 3, 4])    # (the insects', V5.22)
        self.assertLessEqual(strip.fine_row.minimumSizeHint().width(),
                             self.WIDTH)
        self._as_it_opens(win)
        rows = [grid.getItemPosition(grid.indexOf(w))[0] for w in values]
        self.assertEqual(rows, [0, 0, 0, 0, 0], "wide, one line")

    def test_wide_again_it_opens_out(self):
        win, _c = self._window()
        self._as_it_opens(win)
        strip = win.doors
        self.assertFalse(strip.is_narrow())
        self.assertEqual(strip.door_buttons["look"].text(), "👁 Look")
        self.assertFalse(win.when_bar.isHidden())
        self.assertFalse(strip.moment_btn.isVisible())
        for door in ("look", "walk", "fly"):
            self._door(win, door)
            self.assertEqual(strip.folded(door), [], door)
            self.assertFalse(strip.more_button(door).isVisible(), door)

    def test_a_picture_its_owner_shows_never_pushes_a_tool_out(self):
        """The creature's photograph comes and goes with the creature. Shown
        by its owner, it takes room the tools left, never a tool's place; wide
        again, it shows; taken away by its owner, the strip leaves it away."""
        from src.scene3d_doors import DROP
        win, _c = self._window(400)
        strip = win.doors
        self._door(win, "fly")
        tools = [w for w, fold in strip.tools("fly") if fold != DROP]
        before = [w for w in tools if w.isVisible()]
        photo = win._creature_photo
        photo.setVisible(True)                  # as its owner does
        self._settle()
        self.assertEqual([w for w in tools if w.isVisible()], before)
        win.resize(1200, 700)
        self._settle()
        self.assertTrue(photo.isVisible(), "wide, the photograph shows")
        photo.setVisible(False)                 # its owner takes it away
        self._settle()
        win.resize(1300, 700)
        self._settle()
        self.assertTrue(photo.isHidden(), "the strip showed what was taken away")

    def test_a_tool_its_owner_hides_while_folded_stays_hidden(self):
        """Seen in V4.04's screenshots: beside the map, *Beside the map* was
        under », the dock hid it, and with the side panel folded (room for
        it) it came back. Qt sends nothing for hiding a widget already
        hidden, so the strip, which hid the tool itself, never heard. Now it
        hides a slot round the tool and asks the tool what its owner wants."""
        win, _c = self._window(400)
        strip = win.doors
        self._door(win, "look")
        beside = win._beside_btn
        self.assertIn(beside, strip.folded("look"))
        beside.setVisible(False)                # the dock, as its owner
        self._settle()
        self.assertNotIn(beside, strip.folded("look"))
        win.resize(1300, 700)
        self._settle()
        self.assertFalse(strip.is_narrow())
        self.assertFalse(beside.isVisible(), "the dock's hide was lost")
        self.assertTrue(win._fly_btn.isVisible())
        beside.setVisible(True)                 # its own window again
        self._settle()
        self.assertTrue(beside.isVisible())

    def test_docked_it_offers_its_window_and_close(self):
        win, _c = self._window()
        strip = win.doors
        self.assertFalse(strip.window_btn.isVisible())
        self.assertFalse(strip.close_btn.isVisible())
        strip.set_docked(True)
        self._settle()
        self.assertTrue(strip.window_btn.isVisible())
        self.assertTrue(strip.close_btn.isVisible())
        asked = []
        strip.window_asked.connect(lambda: asked.append("window"))
        strip.close_asked.connect(lambda: asked.append("close"))
        strip.window_btn.click()
        strip.close_btn.click()
        self.assertEqual(asked, ["window", "close"])


# ── The channel script ───────────────────────────────────────────────────────

@unittest.skipUnless(_HAVE_WEBENGINE, "PyQt6-WebEngine not installed")
class TestTheChannelScript(unittest.TestCase):
    """The page is served over http://127.0.0.1 (``web_assets``), and Qt
    WebEngine 6.14 (Chromium 140) refuses ``qrc:///qtwebchannel/
    qwebchannel.js`` there: "Not allowed to load local resource", and the
    bridge never comes up. The installers' pins (6.11.2, 6.7.3) allowed it,
    so a source run on a new Qt was where it broke (V4.04's spike)."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_the_page_asks_for_no_qrc_script(self):
        html = _read("html", "scene3d.html")
        self.assertNotIn('src="qrc:', html)

    def test_every_viewer_is_given_it_before_the_page_runs(self):
        from PyQt6.QtWebEngineCore import QWebEngineScript
        from src.map3d_widget import Map3DWidget
        view = Map3DWidget()
        self.addCleanup(view.deleteLater)
        self.addCleanup(view.close)
        found = view.page().scripts().find("qwebchannel")
        self.assertEqual(len(found), 1)
        script = found[0]
        self.assertEqual(script.injectionPoint(),
                         QWebEngineScript.InjectionPoint.DocumentCreation)
        self.assertEqual(script.worldId(),
                         QWebEngineScript.ScriptWorldId.MainWorld.value)
        self.assertIn("QWebChannel", script.sourceCode())

    def test_it_says_so_when_qt_has_no_script(self):
        """``False``, not an exception, if Qt's resource is missing."""
        from src import map3d_widget

        class _Page:
            def scripts(self):
                raise AssertionError("nothing to put in")

        class _NoFile:
            def __init__(self, *_a):
                pass

            def open(self, *_a):
                return False

        with mock.patch("PyQt6.QtCore.QFile", _NoFile):
            self.assertFalse(map3d_widget.inject_channel_script(_Page()))


if __name__ == "__main__":
    unittest.main()
