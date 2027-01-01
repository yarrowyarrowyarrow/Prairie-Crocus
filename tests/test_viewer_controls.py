"""
The shared 3D toolbar, the edit animations and the net (V2.44).

Split view's tests were here until V4.04, when the 3D window itself moved beside
the map and split view went; the dock's are in ``tests/test_scene3d_dock.py``.

Author's report, in four parts:

* *"The walk a wild landscape should be as close in terms of controls to the 3D
  preview walk the landscape mode."*
* *"I'd like the animations for planting a tree/plant, removing one, catching a
  critter."*
* *"the split screen 3D and map mode so you can edit the design in more ways
  than one."*

Walk mode itself was never the problem — ``html/scene3d/08-modes.js`` is one
file driving both windows. The problem was two hand-rolled Qt toolbars over it,
which could only diverge. The parity test below is what stops that happening
again, and it is the test in this file worth keeping if the others go.
"""

from __future__ import annotations

import ast
import pathlib
import unittest
from tests._support import (  # noqa: E402
    qapp, run_node, skip_without_node, viewer_function)

try:
    # QtWebEngineWidgets MUST be imported before any QApplication exists, or
    # Qt raises "AA_ShareOpenGLContexts must be set before a QCoreApplication
    # instance is created". Importing it up here — not inside a test — is what
    # lets this module run on its own as well as inside the whole suite.
    from PyQt6.QtWebEngineWidgets import QWebEngineView    # noqa: F401
    from PyQt6.QtWidgets import QApplication, QPushButton
    _HAVE_QT = True
    _HAVE_WEBENGINE = True
except ImportError:                                        # pragma: no cover
    try:
        from PyQt6.QtWidgets import QApplication, QPushButton  # noqa: F401 (is Qt here?)
        _HAVE_QT = True
    except ImportError:
        _HAVE_QT = False
    _HAVE_WEBENGINE = False

_ROOT = pathlib.Path(__file__).resolve().parent.parent


def _read(*parts) -> str:
    return (_ROOT.joinpath(*parts)).read_text(encoding="utf-8")


# ── What the app's own window sends the pages ────────────────────────────────

class TestThePointerThatLeaves(unittest.TestCase):
    """F521 (V5.20). A pointer that goes off a page in the app's window is told
    to it as ``mouseout`` and ``mouseleave``, and never as ``pointerout`` or
    ``pointerleave``, which an ordinary browser sends as well (read in Qt 6.7,
    off three sides of the 3D beside the map). So the plant's name and
    *Remove*'s mark stayed at the picture's edge while a person worked on the
    map, and no test drawn in a browser could see it."""

    def test_nothing_waits_for_what_is_never_sent(self):
        waiting = [
            f"{p.name}: {line.strip()}"
            for folder in ("scene3d", "map")
            for p in sorted((_ROOT / "html" / folder).glob("*.js"))
            for line in p.read_text(encoding="utf-8").splitlines()
            if "pointerleave'" in line and "addEventListener" in line
            or "pointerout'" in line and "addEventListener" in line]
        self.assertEqual(waiting, [])

    def test_the_name_and_the_mark_go_with_it(self):
        self.assertIn("addEventListener('mouseleave', () => showTip(''))",
                      _read("html", "scene3d", "01-core.js"))
        self.assertIn("addEventListener('mouseleave', hideGhost)",
                      _read("html", "scene3d", "16-editing.js"))


# ── The toolbar ──────────────────────────────────────────────────────────────

class TestTheTwoWindowsCannotDrift(unittest.TestCase):
    """Qt-free: the constants and the wiring, read as text."""

    def test_the_numbers_have_exactly_one_home(self):
        """MAX_YEAR / DETAIL_LABELS / DETAIL_KEY were duplicated between the
        two windows. A second copy of "the timeline runs to 25" is a second
        answer to it within a release or two."""
        window = _read("src", "scene3d_window.py")
        self.assertIn("from src.scene3d_toolbar import", window)
        for name in ("_MAX_YEAR = 25", '_DETAIL_KEY = "viewer3d/detail"'):
            self.assertNotIn(name, window,
                             "scene3d_window re-declares a shared constant")

    def test_both_windows_agree_on_the_stored_detail_key(self):
        from src import scene3d_toolbar, scene3d_window
        self.assertEqual(scene3d_window._DETAIL_KEY, scene3d_toolbar.DETAIL_KEY)
        # V4.11 (F324): one year track, time_track.YEAR_TRACK, in both.
        for name in ("scene3d_window.py", "scene3d_toolbar.py"):
            self.assertIn("StepSlider(time_track.YEAR_TRACK", _read("src", name))
        self.assertEqual(scene3d_window._DETAIL_LABELS,
                         scene3d_toolbar.DETAIL_LABELS)

    def test_the_sandbox_offers_the_same_viewer_controls(self):
        """The parity the author asked for, checked as *capability* rather
        than pixel layout: every viewer control the 3D preview has, the
        reference window can also reach."""
        ref = _read("src", "reference_ecosystem_window.py")
        for wiring in ("time_changed", "detail_changed", "reset_view",
                       "walk_toggled", "identify_toggled"):
            self.assertIn(wiring, ref,
                          f"the sandbox does not wire {wiring}")

    def test_walk_mode_is_no_longer_forced_on(self):
        """It used to re-enter walk mode on every scene rebuild — so the user
        was put back on their feet after every single plant, with no control
        that could say otherwise."""
        ref = _read("src", "reference_ecosystem_window.py")
        # Code, not prose: the comment above the fixed line quotes the old call
        # to explain it, and a raw substring search matches that too.
        code = "\n".join(ln for ln in ref.splitlines()
                         if not ln.lstrip().startswith("#"))
        self.assertNotIn("set_walk_mode(True)", code,
                         "walk mode is being forced on again")
        self.assertIn("set_walk_mode(self.toolbar.is_walking())", code)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestEscInAWildLandscape(unittest.TestCase):
    """The hint over a walk says "Esc back to Look". In the 3D preview it did;
    in the wild landscapes nothing listened (V5.13)."""

    @classmethod
    def setUpClass(cls):
        from tests._support import temp_db
        temp_db()
        from src.db.plants import init_db
        init_db()
        cls._app = qapp()

    def test_the_walk_ends(self):
        from unittest import mock
        from src.map3d_widget import Map3DWidget
        from src.reference_ecosystem_window import ReferenceEcosystemWindow
        sent = []
        with mock.patch.object(Map3DWidget, "run_js",
                               lambda _self, js, *a: sent.append(js)):
            win = ReferenceEcosystemWindow("mixedgrass_prairie")
            self.addCleanup(win.deleteLater)
            doors = lambda: [js.split('"')[1] for js in sent if "SetDoor(" in js]
            self.assertTrue(win.toolbar.is_walking())
            self.assertEqual(doors()[-1], "walk", "the page is not told that he walks")
            del sent[:]
            win.viewer.bridge.backToLook()
            self.assertFalse(win.toolbar.is_walking())
            self.assertEqual(doors(), ["look"])
            self.assertTrue([js for js in sent if "SetWalkMode(false" in js], sent)
            self.assertTrue(win._net_btn.isHidden())
            del sent[:]
            win.viewer.bridge.backToLook()           # there already
            self.assertEqual(sent, [])


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestAPlantStandsWhereItWasPressed(unittest.TestCase):
    """The page says a press in the metres of its scene, so the window has to
    turn it into a place by that scene's own zero point (V5.13, F515). It went
    by the place the window was opened with: beside the spot after a few
    plants, and on another day kilometres off."""

    @classmethod
    def setUpClass(cls):
        from tests._support import temp_db
        temp_db()
        from src.db.plants import init_db
        init_db()
        cls._app = qapp()

    def test_in_a_landscape_opened_from_another_place(self):
        from unittest import mock
        from src.map3d_widget import Map3DWidget
        from src.reference_ecosystem_window import ReferenceEcosystemWindow
        shown = []

        def at(scene):
            return {(p["plant_id"], round(p["x"], 1), round(p["y"], 1))
                    for p in scene["plants"]}
        with mock.patch.object(Map3DWidget, "run_js"), mock.patch.object(
                Map3DWidget, "apply_scene",
                lambda _self, scene, *a, **k: shown.append(scene)):
            # The second opens what the first saved, from another design.
            for centre, east in (((51.05, -114.07), 0), ((53.52, -113.51), 1)):
                win = ReferenceEcosystemWindow("aspen_parkland", center=centre)
                self.addCleanup(win.deleteLater)
                pid = win._current_pick()["plant_id"]
                for x, y in ((4.5 + east, 1.5), (-3.0 + east, 6.5), (9.0, -7.0)):
                    before = at(shown[-1])
                    win.viewer.bridge.plantAt(x, y, 0, "")
                    self.assertEqual(at(shown[-1]) - before, {(pid, x, y)})
                    self.assertEqual(before - at(shown[-1]), set(),
                                     "the others were moved by it")
                before = at(shown[-1])
                win.viewer.bridge.pullAt(9.0, -7.0)
                self.assertEqual(before - at(shown[-1]), {(pid, 9.0, -7.0)})


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestTheToolbarWidget(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_it_reports_what_the_user_set(self):
        from src.scene3d_toolbar import Scene3DToolBar
        tb = Scene3DToolBar(year=15)
        self.assertEqual(tb.year(), 15)
        tb.set_year(20)
        self.assertEqual(tb.year(), 20)

    def test_a_year_between_two_stops_is_the_stop_it_shows(self):
        """V5.13 (F517): a wild landscape opened in its twelfth summer, with
        the slider at "yr 10", and the first touch of Season set it back."""
        from src.reference_ecosystem_window import _DEFAULT_YEAR
        from src.scene3d_toolbar import Scene3DToolBar
        from src.time_track import YEAR_TRACK
        self.assertIn(_DEFAULT_YEAR, YEAR_TRACK)
        tb = Scene3DToolBar(year=12)
        self.assertEqual((tb.year(), tb._year_lbl.text()), (10, "yr 10"))
        tb.set_month(9)
        self.assertEqual((tb.year(), tb.month()), (10, 9))

    def test_moving_a_time_slider_asks_for_one_rebuild(self):
        """Three sliders, one `time_changed` — three separate connections to
        one handler is three chances to forget one."""
        from src.scene3d_toolbar import Scene3DToolBar
        tb = Scene3DToolBar()
        seen = []
        tb.time_changed.connect(lambda: seen.append(1))
        tb.set_year(7)
        tb.set_month(9)
        self.assertEqual(len(seen), 2)

    def test_walk_can_be_turned_off(self):
        """The actual gap: the sandbox had no way out of walk mode."""
        from src.scene3d_toolbar import Scene3DToolBar
        tb = Scene3DToolBar()
        states = []
        tb.walk_toggled.connect(states.append)
        btn = next(b for b in tb.findChildren(QPushButton) if "Walk" in b.text())
        btn.click()
        btn.click()
        self.assertEqual(states, [True, False])

    def test_set_walking_does_not_re_emit(self):
        """A window that enters walk mode itself needs the button to agree
        without firing the handler that put it there."""
        from src.scene3d_toolbar import Scene3DToolBar
        tb = Scene3DToolBar()
        fired = []
        tb.walk_toggled.connect(fired.append)
        tb.set_walking(True)
        self.assertTrue(tb.is_walking())
        self.assertEqual(fired, [])

    def test_a_window_can_ask_for_less_without_a_second_implementation(self):
        """`groups=` is what lets the Learn side be simpler than the Design
        side while staying one widget."""
        from src.scene3d_toolbar import Scene3DToolBar
        tb = Scene3DToolBar(groups=("view",))
        self.assertEqual(tb.year(), 0)          # no slider, honest default
        self.assertEqual(tb.detail(), tb.stored_detail())
        self.assertFalse(any("Detail" in b.text()
                             for b in tb.findChildren(QPushButton)))


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestTheNamedGroups(unittest.TestCase):
    """V3.44 (F261): the moment as three lists of named stops (``WHEN``) and
    named places to look from (``VIEWS``), in the one toolbar both windows
    build from, so the walk can take them without a second implementation."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _simple(self, **kw):
        from src.scene3d_toolbar import SIMPLE, Scene3DToolBar
        return Scene3DToolBar(groups=SIMPLE, **kw)

    def test_they_are_asked_for_by_name_and_not_part_of_all(self):
        from src import scene3d_toolbar as tb
        self.assertEqual(tb.SIMPLE, (tb.WHEN, tb.VIEWS))
        self.assertNotIn(tb.WHEN, tb.ALL)
        self.assertNotIn(tb.VIEWS, tb.ALL)

    def test_every_control_says_what_it_is(self):
        from PyQt6.QtWidgets import QComboBox, QSlider
        bar = self._simple(year=5, month=7, hour=15)
        self.assertEqual(bar.findChildren(QSlider), [])
        self.assertEqual([c.accessibleName()
                          for c in bar.findChildren(QComboBox)],
                         ["When", "Season", "Time of day"])
        self.assertEqual([b.text() for b in bar.findChildren(QPushButton)],
                         ["From the street", "From the house", "From above",
                          "Walk", "Reset view"])
        for w in bar.findChildren((QComboBox, QPushButton)):
            self.assertTrue(w.toolTip(), "a control with no tooltip")

    def test_a_list_moves_the_moment_once(self):
        bar = self._simple(year=5, month=7, hour=15)
        years, ticks = [], []
        bar.year_changed.connect(years.append)
        bar.time_changed.connect(lambda: ticks.append(1))
        box = bar._lists["year"][0]
        box.setCurrentIndex(box.findText("Tenth summer"))
        bar._on_list("year")
        self.assertEqual((bar.year(), years, len(ticks)), (10, [10], 1))
        bar._on_list("year")                   # the same stop again
        self.assertEqual(len(ticks), 1, "nothing changed, nothing announced")

    def test_a_window_tells_it_the_moment_without_an_echo(self):
        """The 3D preview keeps sliders of its own; telling the bar what they
        say must not come back as a change."""
        bar = self._simple(year=5, month=7, hour=15)
        heard = []
        bar.time_changed.connect(lambda: heard.append(1))
        bar.set_time(year=7, month=8, hour=17, quiet=True)
        self.assertEqual(heard, [])
        self.assertEqual([box.currentText() for box, _e in
                          bar._lists.values()],
                         ["Seventh summer", "August", "17:00"])
        bar.set_time(year=5, month=7, hour=15, quiet=True)
        self.assertEqual([box.count() for box, _e in bar._lists.values()],
                         [6, 4, 5], "an entry off the stops goes when it "
                                    "is no longer where the picture is")

    def test_a_list_is_wide_enough_for_whatever_it_comes_to_say(self):
        from src import scene3d_stops as stops
        bar = self._simple(year=5, month=7, hour=15)
        for key, (box, _entries) in bar._lists.items():
            widest = max(box.fontMetrics().horizontalAdvance(w)
                         for w in stops.every_word(key))
            self.assertGreaterEqual(box.minimumWidth(), widest + 30, key)

    def test_lists_and_sliders_in_one_bar_agree(self):
        from src.scene3d_toolbar import Scene3DToolBar, TIME, WHEN
        bar = Scene3DToolBar(groups=(WHEN, TIME), year=5, month=7, hour=15)
        bar._year.setValue(15)
        self.assertEqual(bar._lists["year"][0].currentText(),
                         "Fifteenth summer")
        box = bar._lists["year"][0]
        box.setCurrentIndex(box.findText("First summer"))
        bar._on_list("year")
        self.assertEqual((bar._year.value(), bar.year()), (1, 1))

    def test_a_view_is_asked_for_by_its_key(self):
        from src import scene3d_stops as stops
        bar = self._simple()
        asked = []
        bar.view_requested.connect(asked.append)
        for key, _words, _tip in stops.VIEWS:
            bar.view_buttons[key].click()
        self.assertEqual(asked, [k for k, _w, _t in stops.VIEWS])

    def test_a_view_the_scene_cannot_give_says_what_it_needs(self):
        bar = self._simple()
        house = bar.view_buttons["house"]
        tip = house.toolTip()
        bar.set_view_available("house", False, "No house is recorded.")
        self.assertFalse(house.isEnabled())
        self.assertEqual(house.toolTip(), "No house is recorded.")
        bar.set_view_available("house", True)
        self.assertTrue(house.isEnabled())
        self.assertEqual(house.toolTip(), tip)

    def test_walk_is_in_the_views_and_can_be_left(self):
        bar = self._simple()
        states = []
        bar.walk_toggled.connect(states.append)
        bar._walk_btn.click()
        self.assertTrue(bar.is_walking())
        bar._walk_btn.click()
        self.assertEqual(states, [True, False])
        bar.set_walking(True)
        self.assertEqual(states, [True, False], "set_walking does not emit")

    def test_the_sliders_bar_is_as_it_was(self):
        """The walk window's toolbar: nothing it had has moved."""
        from PyQt6.QtWidgets import QComboBox, QSlider
        from src.scene3d_toolbar import Scene3DToolBar
        bar = Scene3DToolBar(year=15)
        self.assertEqual(len(bar.findChildren(QSlider)), 3)
        self.assertEqual(len(bar.findChildren(QComboBox)), 1)     # Detail
        self.assertEqual(bar._year_lbl.text(), "yr 15")
        bar.set_year(0)
        # Year 0 is the design fully grown, said so since V4.11 ("now" was
        # never what it meant).
        self.assertEqual(bar._year_lbl.text(), "fully grown")
        seen = []
        bar.hour_changed.connect(seen.append)
        bar._hour.setValue(20)
        self.assertEqual((seen, bar.hour()), ([20], 20))


# ── The animations ───────────────────────────────────────────────────────────

class TestTheEditAnimations(unittest.TestCase):
    """Read as text — three.js tweens need a GPU and a real frame clock."""

    def _anim(self) -> str:
        return _read("html", "scene3d", "17-anim.js")

    def test_the_chunk_is_loaded_and_stepped(self):
        # The chunk list left the page in V3.39 (html/scene3d/chunks.js).
        chunks = _read("html", "scene3d", "chunks.js")
        self.assertIn("'scene3d/17-anim.js',", chunks)
        modes = _read("html", "scene3d", "08-modes.js")
        self.assertIn("stepTweens(t)", modes)
        # Same forward-reference guard stepThreads uses: this chunk loads after
        # the render loop is already running.
        self.assertIn("typeof stepTweens === 'function'", modes)

    def test_all_three_animations_exist(self):
        js = self._anim()
        for fn in ("function animatePlant", "function animatePull",
                   "function animateCatch"):
            self.assertIn(fn, js)

    @skip_without_node
    def test_a_frame_that_began_earlier_is_the_start_yet(self):
        """The loop says when its frame began, and on a busy computer that can
        be before the movement was asked for. Below 0 the eases run off the
        other way: a plant being pulled would swell (V5.30)."""
        got = run_node(
            "let clock = 1000, done = 0; const shares = [], _tweens = [];\n"
            "performance.now = () => clock;\n"
            + viewer_function("addTween", "17-anim.js")
            + viewer_function("stepTweens", "17-anim.js")
            + "addTween(500, (k) => shares.push(k), () => done++);"
              "for (const at of [200, 990, 1000, 1250, 1500, 1600]) stepTweens(at);"
              "console.log(JSON.stringify({ shares, done }));")
        self.assertEqual(got, {"shares": [0, 0, 0, 0.5, 1], "done": 1})

    def test_the_edit_happens_after_the_animation_not_before(self):
        """THE ordering contract. Every edit ends in a full scene rebuild,
        which destroys an animation already in flight — so the bridge call is
        the animation's completion callback, not the click handler's body."""
        editing = _read("html", "scene3d", "16-editing.js")
        for call in ("animatePlant(pt.x, pt.y, send)",
                     "animatePull(hit, send)",
                     "animateCatch(critter, send)"):
            self.assertIn(call, editing,
                          "an edit is not being animated before it is sent")

    def test_every_path_still_performs_the_edit(self):
        """These tweens own the user's action, not just its decoration. A
        missing animation must degrade to an instant edit, never to no edit."""
        editing = _read("html", "scene3d", "16-editing.js")
        self.assertEqual(editing.count("else send();"), 3,
                         "an animation path can swallow the edit")

    def test_pulling_animates_the_instance_that_was_clicked(self):
        """Several instances of a species share its id; pulling has to move
        exactly the one under the cursor, which scenePick says."""
        self.assertIn("mesh: h.object, nth: h.instanceId",
                      _read("html", "scene3d", "01-core.js"))
        js = self._anim()
        self.assertIn("{ mesh, nth: instanceId } = hit", js)
        self.assertIn("instanceMatrix.needsUpdate", js)

    def test_a_caught_creature_is_released(self):
        """P11, and the only version of a catching mechanic that does not
        teach a child to remove pollinators from a habitat."""
        js = self._anim()
        self.assertIn("critter.scale.copy(s0)", js)


class TestTheNet(unittest.TestCase):

    def test_caught_is_a_different_claim_from_seen(self):
        from src.map3d_widget import Scene3DBridge
        self.assertTrue(callable(getattr(Scene3DBridge, "caught", None)))
        self.assertIn("species_caught", dir(Scene3DBridge))

    def test_the_ledger_records_it_as_caught(self):
        src = _read("src", "reference_edit_flow.py")
        fn = next(n for n in ast.walk(ast.parse(src))
                  if isinstance(n, ast.FunctionDef) and n.name == "on_caught")
        self.assertIn("HOW_CAUGHT", ast.dump(fn))

    def test_the_viewer_knows_the_verb(self):
        editing = _read("html", "scene3d", "16-editing.js")
        self.assertIn("'net'", editing)
        self.assertIn("bridge.caught(", editing)


class TestTheMouseButtons(unittest.TestCase):
    """LEFT is the action button, RIGHT is the camera (V2.45, user feedback).

    V2.37 made LEFT pan — the Google Earth convention — which cost nothing
    while a left click only opened an information card. V2.43/V2.44 gave the
    left button real work (plant, pull, net), and a gesture that both pans the
    view and puts a tree in the ground is one you cannot use confidently.
    """

    def test_left_has_no_camera_verb(self):
        core = _read("html", "scene3d", "01-core.js")
        self.assertIn("LEFT: null", core)
        self.assertNotIn("LEFT: THREE.MOUSE.PAN", core)

    def test_right_rotates_and_middle_pans(self):
        core = _read("html", "scene3d", "01-core.js")
        self.assertIn("RIGHT: THREE.MOUSE.ROTATE", core)
        self.assertIn("MIDDLE: THREE.MOUSE.PAN", core)

    def test_panning_is_still_reachable_without_a_middle_button(self):
        """Trackpads. Arrow-key panning is the second home so the middle
        button is a convenience rather than a requirement."""
        core = _read("html", "scene3d", "01-core.js")
        self.assertIn("listenToKeyEvents", core)

    def test_the_context_menu_is_suppressed_in_every_mode(self):
        """OrbitControls only suppresses it while it is ENABLED, and walk mode
        and bee mode both disable it — which is exactly where a right-drag
        would otherwise pop a browser menu mid-look."""
        core = _read("html", "scene3d", "01-core.js")
        self.assertIn("'contextmenu'", core)
        self.assertIn("preventDefault", core)

    def test_look_around_is_the_right_button_in_every_mode(self):
        """The camera verb has to mean the same thing everywhere, or the rule
        is not a rule."""
        for chunk, flag in (("08-modes.js", "walkMode"), ("06-fly.js", "beeMode")):
            src = _read("html", "scene3d", chunk)
            # Anchor on the POINTERDOWN handler. Both chunks also have a
            # keydown handler opening with the same `if (!mode) return;`, and
            # matching the first occurrence tests the wrong block.
            i = src.index("renderer.domElement.addEventListener('pointerdown'")
            window = src[i:i + 600]
            self.assertIn(f"if (!{flag}) return;", window, chunk)
            self.assertIn("e.button !== 2", window,
                          f"{chunk} still looks around on the left button")

    def test_actions_are_still_the_left_button(self):
        for chunk in ("10-inspect.js", "16-editing.js"):
            self.assertIn("e.button !== 0", _read("html", "scene3d", chunk),
                          f"{chunk} no longer filters actions to the left button")

    def test_the_hints_tell_the_truth(self):
        """A hint that says "drag to look" after the button changed is worse
        than no hint."""
        for chunk in ("08-modes.js", "06-fly.js"):
            src = _read("html", "scene3d", chunk)
            if "to look" in src:
                self.assertIn("right-drag to look", src, chunk)


if __name__ == "__main__":
    unittest.main()
