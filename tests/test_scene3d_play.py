"""
tests/test_scene3d_play.py — the years and the seasons played through, in
whatever view one has (V5.43, F284;
``docs/plans/V5.43-the-years-and-the-seasons-pass.md``).

A tester, 20 December 2026: "The timelapse feature works only in bee mode and
should work from a landscape view too even in basic mode." Held here: which
moments a play goes through; that a step waits for its picture and is then
looked at; that whoever does something else stops it, and nothing else does;
that ▶ is chosen from an open list only; what the player in the picture says;
and, in the live viewer (the slow tier), that a step stands with all its
pictures on, that one month melts into the next, and that what is there when it
is over is the yard as it would have been built at once.
"""

from __future__ import annotations

import json
import os
import re
import unittest

from tests import test_scene3d_window as shared
from tests._support import run_node, skip_without_node, slow
from tests.test_kept_months import LIVE, _part
from tests.test_quick_scene import _PAGE, _js, live_yard

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class TheSteps(unittest.TestCase):

    def test_the_years_from_the_first_summer_to_the_twentieth(self):
        from src import scene3d_stops as stops
        for year in (0, 1, 5, 20):                # wherever it is begun
            self.assertEqual(stops.play_steps("year", year, 8),
                             [(y, 8) for y in (1, 2, 3, 4, 5, 7, 10, 15, 20)])

    def test_the_months_once_round(self):
        from src import scene3d_stops as stops
        steps = stops.play_steps("month", 5, 11)
        self.assertEqual(steps[:4], [(5, 11), (5, 12), (5, 1), (5, 2)])
        self.assertEqual((len(steps), steps[-1]), (13, steps[0]))
        self.assertEqual({y for y, _m in stops.play_steps("month", 0, 7)}, {0},
                         "a garden fully grown has seasons too")

    def test_how_long_a_step_is_looked_at(self):
        """A year's growth and a melt are over within their step; winter is two
        months of snow after another and goes by more quickly; and the whole of
        either is under half a minute."""
        from src import scene3d_play_flow as flow
        from src import scene3d_stops as stops
        for key in ("year", "month"):
            play, all_of_it = flow.Play(key, stops.play_steps(key, 5, 7)), 0
            for play.at in range(len(play.steps)):
                look = play.look_ms()
                all_of_it += look
                self.assertGreater(look, flow.MELT_MS[key] + 250)
                if key == "year" and play.at:
                    self.assertGreater(look, flow.GROW_MS + 400)
            self.assertLess(all_of_it, 25_000)
        looks = {m: None for m in range(1, 13)}
        play = flow.Play("month", stops.play_steps("month", 5, 7))
        for play.at in range(1, 13):
            looks[play.steps[play.at][1]] = play.look_ms()
        self.assertEqual({m for m, ms in looks.items() if ms == flow.WINTER_MS},
                         {12, 1, 2, 3}, "a month of snow after another, and not the one it comes in")

    def test_the_words_are_the_lists_own(self):
        from src import scene3d_stops as stops
        self.assertEqual(set(stops.PLAYS), {"year", "month"})
        for words, shows in stops.PLAYS.values():
            self.assertTrue(words.startswith("▶ Play the "))
            self.assertLess(len(shows), 70)


class _Window(unittest.TestCase):
    """A 3D window on a stand-in design, and what it sent its page."""

    _fake_main = shared.TestScene3DWindow._fake_main
    _window = shared.TestScene3DWindow._window

    @classmethod
    def setUpClass(cls):
        if not shared._qt_available():
            raise unittest.SkipTest("PyQt6/WebEngine not installed")
        shared.TestScene3DWindow.setUpClass.__func__(cls)

    def opened(self):
        win, sent = self._window()
        win.refresh()
        win.viewer.bridge.sceneShown()
        sent.clear()
        return win, sent

    def choose(self, win, key):
        """▶ under the stops of a list, as a click in the open one does."""
        box = win.when_bar._lists[key][0]
        box.may_play(True)
        row = box.findData("play")
        box.setCurrentIndex(row)
        box.activated.emit(row)

    def scenes(self, sent):
        return shared._scene_payloads(sent)

    def said(self, sent):
        """The last thing the player in the picture was told."""
        got = [re.search(r"permaSetPlay\((.*)\);$", js) for js in sent]
        return json.loads([m for m in got if m][-1].group(1))

    def time_is_up(self, win):
        self.assertTrue(win._play_timer.isActive())
        win._play_timer.stop()
        win._play_timer.timeout.emit()


class TheWindowPlays(_Window):

    def test_the_years(self):
        from src import scene3d_play_flow as flow
        win, sent = self.opened()
        self.choose(win, "year")
        self.assertEqual(win.when_bar._lists["year"][0].currentText(), "First summer")
        first = self.scenes(sent)[-1]
        self.assertEqual((first["year"], first["month"], first["soft"]), (1, 7, 350))
        self.assertNotIn("ease_growth", first, "nothing grows back into a seedling")
        self.assertEqual(self.said(sent)["at"], 0)
        seen = [win._year.value()]
        for at in range(1, 9):
            self.assertEqual(win._play_timer.interval(), flow.WAIT_MS, "its picture is on its way")
            win.viewer.bridge.sceneShown()
            self.assertEqual(win._play_timer.interval(), flow.FIRST_MS if at == 1 else flow.YEAR_MS)
            sent.clear()
            self.time_is_up(win)
            now = self.scenes(sent)[-1]
            self.assertEqual((now["soft"], now["ease_growth"]), (350, flow.GROW_MS))
            self.assertEqual((self.said(sent)["at"], self.said(sent)["ended"]), (at, False))
            seen.append(win._year.value())
        self.assertEqual(seen, [1, 2, 3, 4, 5, 7, 10, 15, 20])
        win.viewer.bridge.sceneShown()
        sent.clear()
        self.time_is_up(win)
        self.assertTrue(self.said(sent)["ended"])
        self.assertEqual((win._year.value(), self.scenes(sent)), (20, []), "it ends where it is")
        self.assertEqual(win._play_timer.interval(), flow.END_MS)
        self.time_is_up(win)
        self.assertIsNone(self.said(sent), "and the player goes after a while")
        self.assertIsNone(win._play)

    def test_what_stands_is_not_sent_again(self):
        """In a window on the screen, which makes its scenes beside itself."""
        from src import scene3d_make_flow as make_flow
        from src import scene3d_play_flow as flow
        win, sent = self._window()
        win.show()
        win.refresh()
        win.viewer.bridge.sceneShown()
        sent.clear()
        self.choose(win, "month")
        self.assertEqual(self.scenes(sent), [], "July stands, and is the first")
        self.assertEqual((win._play.waits, win._play_timer.interval()), (False, flow.FIRST_MS))
        self.time_is_up(win)
        make_flow.finish(win)
        self.assertEqual([(s["month"], s["soft"]) for s in self.scenes(sent)], [(8, 550)])
        self.assertTrue(win._play.waits)
        win.viewer.bridge.sceneShown()
        self.assertEqual((win._play.waits, win._play_timer.interval()), (False, flow.MONTH_MS))

    def test_the_seasons_begin_with_the_month_that_stands(self):
        win, sent = self.opened()
        self.choose(win, "month")
        win.viewer.bridge.sceneShown()
        sent.clear()
        self.time_is_up(win)
        august = self.scenes(sent)[-1]
        self.assertEqual((august["year"], august["month"], august["soft"]), (5, 8, 550))
        self.assertNotIn("ease_growth", august)
        for _step in range(11):
            win.viewer.bridge.sceneShown()
            self.time_is_up(win)
        win.viewer.bridge.sceneShown()
        self.time_is_up(win)
        self.assertEqual((win._month.value(), win._play.ended), (7, True))
        win.viewer.bridge.playAsked("hold")       # the button says *Play again* now
        self.assertEqual((win._play.ended, win._play.at), (False, 0))

    def test_a_step_is_not_outrun(self):
        """A computer that is slow over a picture: nothing goes on before it
        stands, and what stands meanwhile says nothing of it."""
        win, sent = self.opened()
        self.choose(win, "year")
        win._page_busy = True
        win.viewer.bridge.scene_shown.emit()      # (make_flow's own slot is first, and says it is free)
        self.assertFalse(win._play.waits)
        self.time_is_up(win)
        self.assertTrue(win._play.waits)
        at = win._play.at
        win._maker.asked = (win._play.steps[at], None)            # it is still being made
        from src import scene3d_play_flow as flow
        flow._shown(win)
        self.assertTrue(win._play.waits, "the one before it was shown again, and not it")

    def test_held_and_on_again(self):
        from src import scene3d_play_flow as flow
        win, sent = self.opened()
        self.choose(win, "year")
        win.viewer.bridge.playAsked("hold")
        self.assertTrue(self.said(sent)["held"])
        self.assertFalse(win._play_timer.isActive())
        win.viewer.bridge.sceneShown()            # its picture comes while it is held
        self.assertFalse(win._play_timer.isActive())
        win.viewer.bridge.playAsked("hold")
        self.assertFalse(self.said(sent)["held"])
        self.assertEqual(win._play_timer.interval(), flow.ON_MS)

    def test_a_picture_or_a_plant_holds_it(self):
        """Nobody can aim at a year that goes by, nor name a file meanwhile."""
        from unittest import mock

        from src import scene3d_doors_flow as doors_flow
        from src import scene3d_edit_flow as edit_flow
        from src import scene3d_picture_flow as picture_flow
        from src.scene3d_doors import WALK
        win, _sent = self.opened()
        self.choose(win, "year")
        with mock.patch("PyQt6.QtWidgets.QFileDialog.getSaveFileName", return_value=("", "")):
            picture_flow.save_view(win)
        self.assertTrue(win._play.held)
        win.viewer.bridge.playAsked("hold")
        doors_flow.enter(win, WALK)
        self.assertFalse(win._play.held, "another door leaves it alone")
        win._pull_btn.setChecked(True)
        edit_flow.set_mode(win, "pull")
        self.assertTrue(win._play.held)

    def test_what_stops_it_and_what_does_not(self):
        from src import scene3d_doors_flow as doors_flow
        from src import scene3d_garden_flow as garden_flow
        from src.scene3d_doors import FLY, LOOK, WALK
        win, sent = self.opened()

        def list_says(text):
            box = win.when_bar._lists["month"][0]
            box.setCurrentIndex(box.findText(text))
            win.when_bar._on_list("month")
        stops = {
            "a slider": lambda: win._year.setValue(3),
            "a list": lambda: list_says("Winter"),
            "a month's bar": lambda: garden_flow.on_month(win, 9),
            "✕ or Esc": lambda: win.viewer.bridge.playAsked("stop"),
            "the Flyover": win._fly_btn.click,
            "another design": lambda: doors_flow.start_over(win),
        }
        for what, do in stops.items():
            with self.subTest(what):
                self.choose(win, "year")
                win.viewer.bridge.sceneShown()
                do()
                self.assertIsNone(win._play)
                self.assertFalse(win._play_timer.isActive())
                self.assertIsNone(self.said(sent))
                if win._fly_btn.isChecked():
                    win._fly_btn.click()
                win._push_timer.stop()
        self.choose(win, "month")
        for door in (WALK, FLY, LOOK):
            doors_flow.enter(win, door)
            self.assertIsNotNone(win._play, door)
        self.choose(win, "year")                  # the other list: that one plays instead
        self.assertEqual((win._play.key, self.said(sent)["key"]), ("year", "year"))
        win.close()
        self.assertIsNone(win._play)

    def test_it_takes_the_flyovers_place(self):
        win, sent = self.opened()
        win._fly_btn.click()
        self.choose(win, "month")
        self.assertFalse(win._fly_btn.isChecked())
        self.assertFalse(win.doors.isHidden())
        self.assertIsNotNone(win._play)

    def test_the_next_two_are_made_ready(self):
        from src import scene3d_ahead_flow as ahead
        from src import scene3d_play_flow as flow
        win, _sent = self.opened()
        self.assertIsNone(flow.to_come(win))
        self.choose(win, "year")
        self.assertEqual(flow.to_come(win), [(2, 7), (3, 7)])
        win.viewer.bridge.sceneShown()
        ahead._start(win)
        self.assertEqual(win._ahead_todo[:2], [(2, 7), (3, 7)])
        win._play.at = 7
        self.assertEqual(flow.to_come(win), [(20, 7)])
        win._play.at = 8
        self.assertIsNone(flow.to_come(win), "and then what the sliders could ask for")

    def test_one_that_is_chosen_by_its_name_melts_in(self):
        """A list and a month's bar say where to; a slider goes through what
        lies between, and whoever drags it is at the next before one is gone. A
        still is the scene and nothing else."""
        from src import scene3d_garden_flow as garden_flow
        win, sent = self.opened()
        box = win.when_bar._lists["year"][0]
        box.setCurrentIndex(box.findText("Tenth summer"))
        win.when_bar._on_list("year")
        got = self.scenes(sent)[-1]
        self.assertEqual((got["year"], got["soft"], got["ease_growth"]), (10, 350, True))
        win._push_timer.stop()
        garden_flow.on_month(win, 9)
        self.assertEqual(self.scenes(sent)[-1]["soft"], 350)
        win._push_timer.stop()
        win._month.setValue(10)
        self.assertNotIn("soft", self.scenes(sent)[-1])
        win._push_timer.stop()
        win._picked = (10, 11)
        win._month.blockSignals(True); win._month.setValue(11); win._month.blockSignals(False)
        win._push_scene(now=True)
        self.assertNotIn("soft", self.scenes(sent)[-1])


class TheListsOwnPlay(_Window):

    def test_only_from_an_open_list(self):
        """The wheel over a closed list and the arrow keys go from stop to
        stop, and the last of them is not to begin it."""
        from PyQt6.QtCore import QPoint, QPointF, Qt
        from PyQt6.QtGui import QWheelEvent
        from PyQt6.QtTest import QTest
        win, _sent = self.opened()
        box = win.when_bar._lists["year"][0]
        last = box.count() - 3
        self.assertEqual(box.itemText(last), "Fully grown")
        self.assertEqual(box.itemText(box.count() - 1), "▶ Play the years")
        for _turn in range(8):
            QTest.keyClick(box, Qt.Key.Key_Down)
            self._app.sendEvent(box, QWheelEvent(
                QPointF(4, 4), box.mapToGlobal(QPointF(4, 4)), QPoint(0, 0), QPoint(0, -120),
                Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                Qt.ScrollPhase.NoScrollPhase, False))
        QTest.keyClick(box, Qt.Key.Key_End)
        self.assertEqual(box.currentText(), "Fully grown")
        self.assertIsNone(win._play)
        item = box.model().item(box.count() - 1)
        self.assertFalse(item.isEnabled())
        box.showPopup()
        self.assertTrue(item.isEnabled())
        box.hidePopup()
        for _ in range(5):
            self._app.processEvents()
        self.assertFalse(item.isEnabled())

    def test_every_list_ends_as_it_should(self):
        win, _sent = self.opened()
        ends = {key: box.itemText(box.count() - 1) for key, (box, _e) in win.when_bar._lists.items()}
        self.assertEqual(ends, {"year": "▶ Play the years", "month": "▶ Play the seasons", "hour": "Night"})
        for key in ("year", "month"):
            box = win.when_bar._lists[key][0]
            self.assertTrue(box.itemData(box.count() - 1, 3), "its tip")       # Qt.ItemDataRole.ToolTipRole
            self.assertFalse(box.model().item(box.count() - 2).isSelectable(), "a line over it")

    def test_no_other_window_offers_it(self):
        from src.scene3d_toolbar import Scene3DToolBar
        bar = Scene3DToolBar(groups=("when",), year=5, month=7, hour=15)
        self.addCleanup(bar.deleteLater)
        self.assertEqual(bar.plays(), {})
        for box, _entries in bar._lists.values():
            self.assertEqual(box.findData("play"), -1)

    def test_beside_the_map_the_menu_has_it(self):
        from PyQt6.QtWidgets import QMenu
        win, _sent = self.opened()
        win.doors._fill_moment_menu()
        ends = {m.title(): m.actions()[-1] for m in win.doors._moment_menu.findChildren(QMenu)}
        self.assertEqual({t: a.text() for t, a in ends.items()},
                         {"When": "▶ Play the years", "Season": "▶ Play the seasons", "Time of day": "Night"})
        ends["Season"].trigger()
        self.assertEqual(win._play.key, "month")


@skip_without_node
class ThePlayer(unittest.TestCase):
    """The page's half, under Node (``html/scene3d/28ea-play.js``)."""

    def test_what_it_says(self):
        got = run_node(_part("01-core.js", "const _HUD_MONTHS = ") + "const whenWords = (y, m) => 'summer ' + y;"
                       + _part("28ea-play.js", "let PLAY = null;", "function playRuns(", "function playWords(", "function playBeen(", "function playButton(") + """
const says = { key: 'year', steps: [[1, 7], [2, 7], [3, 7]], at: 1, held: false, ended: false };
const out = { words: [playWords('year', 2, 7), playWords('month', 2, 9), playWords('month', 2, undefined)],
  been: [playBeen(says, { year: 1, month: 7 }), playBeen(says, { year: 2, month: 7 }), playBeen(says, null)],
  button: [playButton(says), playButton(Object.assign({}, says, { held: true })), playButton(says, true), playButton(Object.assign({}, says, { ended: true }))],
  runs: [playRuns()] };
PLAY = says; out.runs.push(playRuns()); PLAY = Object.assign({}, says, { ended: true }); out.runs.push(playRuns());
console.log(JSON.stringify(out));""")
        self.assertEqual(got["words"], ["summer 2", "September", ""])
        self.assertEqual(got["been"], [1, 2, 1], "a step is filled in when its picture is there")
        self.assertEqual(got["button"], [["pause", "Pause (Space)"], ["on", "Go on (Space)"], ["pause", "Pause"], ["again", "Play again"]])
        self.assertEqual(got["runs"], [False, True, False])

    def test_a_year_that_is_watched_grows_slowly_at_both_ends(self):
        got = run_node(_part("05b-grow.js", "const GROW_MS = ", "function grownRatio(") + """
const at = (k, w) => +grownRatio(0.2, k, w).toFixed(4);
console.log(JSON.stringify([[0, 0.1, 0.5, 0.9, 1, 2].map((k) => at(k, true)), [0, 0.1, 0.5, 0.9, 1].map((k) => at(k))]));""")
        self.assertEqual(got[0], [0.2, 0.2224, 0.6, 0.9776, 1, 1])
        self.assertGreater(got[1][1], 2 * got[0][1] - 0.2, "a slider's step has most of it at once")

    def test_it_begins_to_grow_when_it_is_seen(self):
        """A picture that is slow to come took the growth with it: the clock of
        one that is watched starts with the first frame that shows it."""
        got = run_node("let now = 0, _viewNo = 7, _grow = null; const performance = { now: () => now }, at = [], finishGrowth = () => { _grow = null; at.push('over'); }, _applyGrowth = (k) => at.push(+k.toFixed(3));"
                       + _part("05b-grow.js", "function stepGrowth(") + """
const go = (no) => { now = 1000; _viewNo = 7; at.length = 0; _grow = { t0: 1000, ms: 1000, no }; for (const [t, v] of [[1400, 7], [1900, 7], [2000, 8], [2500, 9], [3200, 10]]) { now = t; _viewNo = v; stepGrowth(); } return at.slice(); };
console.log(JSON.stringify([go(7), go(null)]));""")
        self.assertEqual(got[0], [0, 0, 0.1, 0.6, "over"])
        self.assertEqual(got[1], [0.4, 0.9, "over"])

    def test_the_sheet(self):
        """Nothing melts where nothing stood or nobody looks; where the eye moves it is four times as quick; one that
        is caught half gone is laid over what it has uncovered; and its room is given back."""
        got = run_node(_part("28eb-melt.js", "const MELT = ", "let _mlt = null;", "const _mltEye = ", "let _mltMoved = ", "function meltFrom(", "function stepMelt(", "function _meltGone(") + """
let now = 5000, _viewNo = 3, designGroup = {}, opacity = '0.25', unseen = false, lively = 0, wait = null;
const performance = { now: () => now }, document = { hidden: false }, pageUnseen = () => unseen, stayLively = (ms) => { lively = ms; }, getComputedStyle = () => ({ opacity });
globalThis.setTimeout = (f) => { wait = f; return 1; }; globalThis.clearTimeout = () => { wait = null; };
const renderer = { domElement: { width: 900, height: 600 } }, camera = { matrixWorld: { elements: new Float64Array(16) } }, runs = [], drew = [];
const _meltSheet = () => { const pen = { globalAlpha: 1, drawImage() { drew.push(this.globalAlpha); } }; return { sheet: { width: 300, height: 150, style: {}, animate(_k, o) { const r = { ms: o.duration, playbackRate: 1, updatePlaybackRate(x) { this.playbackRate = x; }, cancel() { this.gone = true; } }; runs.push(r); return r; } }, pen, ms: 0, no: 0, run: null, goes: 0 }; };
const out = {};
designGroup = null; meltFrom(500); designGroup = {}; unseen = true; meltFrom(500); unseen = false; document.hidden = true; meltFrom(500); document.hidden = false; _viewNo = 0; meltFrom(500); _viewNo = 3; meltFrom(0);
out.none = [_mlt, drew.length];
stepMelt(now); now += 1000;                                            // the eye has been still for a second
meltFrom(500); out.first = [_mlt.ms, _mlt.sheet.width, _mlt.sheet.style.display, drew.slice(), lively];
stepMelt(now); out.before = runs.length;                               // (no frame of the new one yet)
_viewNo++; stepMelt(now); out.begun = [runs.length, runs[0].ms, runs[0].playbackRate];
meltFrom(500); out.again = [drew.slice(1), runs[0].gone, _mlt.run, _mlt.ms];
_viewNo++; stepMelt(now); camera.matrixWorld.elements[12] += 1; stepMelt(now); out.hurries = runs[1].playbackRate;
runs[1].onfinish(); out.gone = [_mlt.sheet.style.display, _mlt.ms, _mlt.sheet.width]; wait(); out.room = _mlt.sheet.width;
meltFrom(500); out.moving = [_mlt.ms, drew.length];
console.log(JSON.stringify(out));""")
        self.assertEqual(got["none"], [None, 0])
        self.assertEqual(got["first"], [500, 900, "block", [1], 1000])
        self.assertEqual((got["before"], got["begun"]), (0, [1, 500, 1]))
        self.assertEqual(got["again"], [[0.75], True, None, 500], "what stands shows through by three quarters, and is laid on so")
        self.assertEqual(got["hurries"], 4)
        self.assertEqual((got["gone"], got["room"]), (["none", 0, 900], 1))
        self.assertEqual(got["moving"], [125, 3])

    def test_how_it_is_shown_is_no_part_of_a_scene(self):
        """Or the next hour of a moment that melted in would be a scene to build."""
        got = run_node(_part("28h-quick.js", "function _qkBody(", "let _qkOf = null", "function sunMoved(") + """
const at = (h, how) => Object.assign({ year: 5, month: 7, plants: [{ x: 1 }], sun: { altitude_deg: h }, is_night: false }, how), was = at(40, { soft: 0, ease_growth: 1300 });
console.log(JSON.stringify([sunMoved(was, at(30)), sunMoved(at(40), at(30, { soft: 350 })), sunMoved(was, at(30, { plants: [] })), sunMoved(was, at(40))]));""")
        self.assertEqual(got, [True, True, False, False])

    def test_it_is_asked_for_once(self):
        """The same month is set down again for another reason (its bodies came): it does not melt into itself."""
        got = run_node("const melted = [], set = []; const window = { permaSetScene: (sc) => { set.push(sc.month); return 'done'; } }; const meltFrom = (ms) => melted.push(ms);"
                       + _js("28eb-melt.js")[_js("28eb-melt.js").rindex("\n(function () {"):] + """
const sc = { month: 8, soft: 550 }; const back = [window.permaSetScene(sc), window.permaSetScene(sc), window.permaSetScene({ month: 9 })];
console.log(JSON.stringify([melted, set, back, sc.soft]));""")
        self.assertEqual(got, [[550], [8, 8, 9], ["done"] * 3, 0])


#: A few steps of a play in the live viewer, and what stood at the moment each was set down.
_SCRIPT = LIVE.replace("MONTHS", "['july', 'august', 'october', 'july_7']") + """
const copyOf = (from) => { const c = document.createElement('canvas'); c.width = from.width; c.height = from.height; const pen = c.getContext('2d'); pen.drawImage(from, 0, 0); return pen.getImageData(0, 0, c.width, c.height).data; };
const unlike = (a, b) => { let n = Math.abs(a.length - b.length); for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) n++; return n; };
const shows = (id) => getComputedStyle(document.getElementById(id)).display;
const asked = []; _bridge.playAsked = (what) => asked.push(what);
const downs = [], set = window.permaSetScene;
window.permaSetScene = function (sc) {
  const was = copyOf(renderer.domElement), r = set.apply(this, arguments), m = document.getElementById('melt'), up = !!m && m.style.display === 'block';
  downs.push({ at: [sc.year, sc.month], lacks: lateDue(), says: document.getElementById('play-says').textContent, been: document.querySelectorAll('#play-dots .been').length,
    sheet: up && [unlike(was, copyOf(m)), was.some((v, i) => i % 4 < 3 && v > 0), _mlt.ms], grows: growing() && [_grow.ms, _grow.at.h[0] === _grow.at.rh[0]] });
  return r;
};
const step = async (sc, how, what) => { const o = Object.assign({}, sc, how); downs.length = 0; permaOfferScene(o); await until(() => lastSceneObj === o, what); return downs.slice(); };
const plays = (key, steps, at) => permaSetPlay(key && { key: key, steps: steps, at: at, held: false, ended: false });
const none = () => { const was = [HAND_CARD.keep, SPRIG.keep, WOODY_PARTS.sheets]; HAND_CARD.keep = SPRIG.keep = WOODY_PARTS.sheets = 0; handTrims(); [HAND_CARD.keep, SPRIG.keep, WOODY_PARTS.sheets] = was; };
const lacks = (month) => { const st = _kpAll.find((k) => k.sc.month === month); return st ? _ltDue(_stWearsOf(st)) : null; };
const gone = () => until(() => !_mlt.ms && _mlt.sheet.width === 1, 'the sheet has gone, and its room with it');
const press = (code) => { const e = new KeyboardEvent('keydown', { code: code, bubbles: true, cancelable: true }); document.body.dispatchEvent(e); return e.defaultPrevented; };
AHEAD.still = 1e9; MELT.keep = 50;                       // (nobody rests: nothing is looked ahead at)
permaOfferScene(all.july); await there(all.july, 'July'); permaShowView('street'); await settled();
out.before = [shows('player'), document.body.classList.contains('playing')];

// 1. August, which nobody has seen; and it is the August that would be built at once.
const months = [[5, 7], [5, 8], [5, 7]];
plays('month', months, 1); out.asked = [document.getElementById('play-says').textContent, document.querySelectorAll('#play-dots .been').length, shows('player')];
out.august = await step(all.august, { soft: 500 }, 'August'); await gone(); await settled();
Object.assign(out, { built: await beside(all.august) });

// 2. July, which was kept, and has lost its pictures to the limit meanwhile.
none(); out.lost = lacks(7); plays('month', months, 2);
out.july = await step(all.july, { soft: 500 }, 'July'); await gone(); await settled();

// 3. Two years on: they grow, and then are what they would have been.
plays('year', [[5, 7], [7, 7]], 1);
out.years = await step(all.july_7, { soft: 350, ease_growth: 1300 }, 'the seventh summer'); await until(() => !growing(), 'they have grown'); await gone(); await settled();
Object.assign(out, { grown: await beside(all.july_7) });

// 4. Its keys, its buttons, and Space once it is over.
const still = () => (typeof _wildSpeed === 'undefined' ? null : _wildSpeed);
out.keys = [press('Space'), press('Escape')]; document.getElementById('play-go').click(); document.getElementById('play-stop').click(); out.told = asked.slice();
plays(null); out.after = [shows('player'), press('Escape'), asked.length];

// 5. A slider's month stands as it did, before its pictures; and nothing melts into it.
keptForget(); none(); out.slider = await step(all.october, {}, 'October'); await settled();

// 6. Two asked for one right after the other: how it is shown is what was said last, of another year and of the same.
const quickly = async (one, two, what) => { downs.length = 0; permaOfferScene(one); permaOfferScene(two); await until(() => downs.length, what); return downs.slice(); };
out.past = await quickly(Object.assign({}, all.july, { ease_growth: true }), Object.assign({}, all.july_7, { ease_growth: 1300 }), 'the seventh summer again'); await until(() => !growing(), 'it has grown'); await settled();
keptForget(); out.same = await quickly(Object.assign({}, all.august), Object.assign({}, all.august, { soft: 500, ease_growth: 1300 }), 'August again'); await settled();
return out;
"""


@slow("the viewer opened by the clock on the wall, and a few months drawn in software")
class ThePicturePlays(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15), ("august", 8, 15), ("october", 10, 15), ("july_7", 7, 15, 7)))
        routes["/__yard/play.js"] = _SCRIPT.encode()
        routes["/__play.html"] = (_PAGE % ("?threads=1&memory=15.7", "play")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__play.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_a_step_stands_with_all_its_pictures(self):
        """A slider's month is given them after. One that is played would be seen to change twice."""
        for step, at in (("august", [5, 8]), ("july", [5, 7]), ("years", [7, 7])):
            self.assertEqual([(d["at"], d["lacks"]) for d in self.got[step]], [(at, 0)], step)
        self.assertGreater(self.got["lost"], 5, "the kept month had lost some")
        self.assertGreater(self.got["slider"][0]["lacks"], 5, "nobody plays any more")

    def test_what_stood_lies_over_it_and_goes(self):
        for step, ms in (("august", 500), ("july", 500), ("years", 350)):
            unlike, something, lasts = self.got[step][0]["sheet"]
            self.assertEqual((unlike, something), (0, True), "the sheet is what was on the screen")
            self.assertEqual(lasts, ms)
        self.assertFalse(self.got["slider"][0]["sheet"])

    def test_then_it_is_what_would_be_built(self):
        for it in (self.got["built"], self.got["grown"]):
            self.assertGreater(it["meshes"], 40)
            self.assertEqual((it["other"], it["light"], it["pixels"]), (0, [], [0, 0, 0, 0]))

    def test_the_years_grow(self):
        self.assertEqual(self.got["years"][0]["grows"], [1300, True], "from the size they stood in")
        self.assertFalse(self.got["august"][0]["grows"])

    def test_how_it_is_shown_is_what_was_said_last(self):
        """Each of these took over from one that was on its way."""
        self.assertEqual([(d["at"], d["grows"]) for d in self.got["past"]], [([7, 7], [1300, True])])
        (same,) = self.got["same"]
        self.assertEqual((same["at"], same["grows"][0], same["sheet"][2]), ([5, 8], 1300, 500))

    def test_the_words_are_of_what_stands(self):
        """The window has asked for August, which is a second away."""
        self.assertEqual(self.got["asked"], ["July", 1, "flex"])
        self.assertEqual([(d["says"], d["been"]) for d in self.got["august"] + self.got["july"] + self.got["years"]],
                         [("August", 2), ("July", 3), ("Seventh summer", 2)])

    def test_its_keys_and_its_place(self):
        self.assertEqual(self.got["before"], ["none", False])
        self.assertEqual((self.got["keys"], self.got["told"]), ([True, True], ["hold", "stop", "hold", "stop"]))
        self.assertEqual(self.got["after"], ["none", False, 4], "and then the keys are the picture's again")


if __name__ == "__main__":
    unittest.main()
