"""The picture first, and the next ones ready (V4.86, F396;
docs/plans/V4.86-the-3d-scene-quicker.md): the 3D window's own part.

A year at which the kinds that stand change cost the window 0.7 to 0.9 s of
its own on a garden of 129 plants (the cards behind a click, *In this garden*,
who visits), while the slider stood still and the new year waited to be shown.
Held here:

  * a window on the screen hands over the scene and works those out once the
    page says it is shown, and not before; a page that says nothing is not
    waited for for ever;
  * whatever reads them finds them of the scene that was handed over: the
    creature, the drawer, a still;
  * while the sliders rest, the scenes a slider could go to next are handed to
    the page, the nearest first, each once for a design, none of them shown,
    and each the scene the slider's own step hands over.

All of it is worked out on a thread beside the window: ``tests/
test_scene3d_make.py``, which has its windows from here.
"""

import json
import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, sent_scene, temp_db  # noqa: E402

temp_db("scene3d_settle.db")

from src.db import plants as db  # noqa: E402
from src.project_store import plant_feature  # noqa: E402

try:
    from PyQt6 import QtWebEngineWidgets  # noqa: F401
    WEB = True
except ImportError:
    WEB = False

_LAT, _LNG = 53.5, -113.5
_AFTER = ("permaSetDossier(", "permaSetGarden(")


def _design() -> dict:
    """A dozen wildflowers in a row, no outline."""
    rows = sorted((p for p in db.get_all_plants()
                   if (p.get("plant_type") or "").lower() == "wildflower"),
                  key=lambda p: p["id"])[:4]
    feats = [plant_feature({"plant_id": rows[i % 4]["id"],
                            "common_name": rows[i % 4]["common_name"],
                            "lat": _LAT, "lng": _LNG + i * 1e-5})
             for i in range(12)]
    return {"type": "FeatureCollection", "features": feats, "properties": {}}


@unittest.skipUnless(WEB, "PyQt6-WebEngine is not installed")
class Windows(unittest.TestCase):
    """A 3D window over a dozen wildflowers, and what it says to its page."""

    @classmethod
    def setUpClass(cls):
        db.init_db()
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
        cls._app = qapp()

    def window(self, shown=True):
        class _Main:
            pass
        main = _Main()
        main._project = _design()
        from src.scene3d_window import Scene3DWindow
        win = Scene3DWindow(main)
        win._start_terrain_fetch = lambda: None
        win._start_photo_warm = lambda: self.warmed.append(1)
        self.warmed, sent = [], []
        win.viewer.run_js = sent.append
        self.addCleanup(win.deleteLater)
        self.addCleanup(win.close)
        if shown:
            win.show()
        return win, sent

    @staticmethod
    def slide(win, slider, value):
        """A slider moved to ``value``, once, as the first step of a drag is."""
        slider.blockSignals(True)
        slider.setValue(value)
        slider.blockSignals(False)
        win._push_timer.stop()
        win._on_controls_changed()

    @staticmethod
    def names(sent) -> list:
        return [re.match(r"window\.(\w+)", js).group(1) for js in sent]


class ThePictureFirst(Windows):

    def _turns(self, win, most=20) -> int:
        """The settle timer's turns until it has nothing left (or ``most``),
        with what each works out beside the window."""
        from src import scene3d_make_flow as make_flow
        n = 0
        while win._settle_left and n < most:
            win._settle_timer.timeout.emit()
            win._maker.finish(make_flow.AHEAD)
            n += 1
        self.assertLess(n, 20)
        return n

    def test_what_follows_it_waits_for_the_pages_word(self):
        win, sent = self.window()
        win.refresh()
        self.assertTrue(any("permaOfferScene(" in js for js in sent))
        self.assertTrue(any("permaSetWildlife(" in js for js in sent),
                        "the animals live on the plants: they go with them")
        for what in _AFTER:
            self.assertFalse(any(what in js for js in sent), what)
        self.assertEqual(self.warmed, [])
        waits = win._settle_timer.interval()
        win.viewer.bridge.sceneShown()
        self.assertLess(win._settle_timer.interval(), waits)
        self.assertGreater(self._turns(win), 2, "one piece a turn")
        for what in _AFTER:
            self.assertEqual(sum(what in js for js in sent), 1, what)
        self.assertEqual(self.warmed, [1])
        self.assertTrue(win._ahead_timers[0].isActive(), "then it rests")

    def test_a_page_that_says_nothing_is_not_waited_for_for_ever(self):
        win, sent = self.window()
        win.refresh()
        first = win._settle_timer.interval()
        self._turns(win)
        self.slide(win, win._month, 9)
        win._maker.finish()
        self.assertTrue(win._settle_timer.isActive())
        self.assertLess(win._settle_timer.interval(), first,
                        "a page that is loading is given longer")

    def test_a_slider_that_moves_on_starts_the_wait_again(self):
        win, sent = self.window()
        win.refresh()
        win.viewer.bridge.sceneShown()
        self.assertEqual(self._turns(win, 1), 1)        # one piece of it
        self.slide(win, win._month, 8)
        win._maker.finish()
        self.assertGreaterEqual(len(win._settle_left), 4, "all of it again")
        self._turns(win)
        drawer = [js for js in sent if "permaSetGarden(" in js][-1]
        self.assertEqual(json.loads(drawer[drawer.index("{"):-2])["month"], 8)

    def test_a_piece_worked_out_for_the_month_before_is_nobodys(self):
        """The slider moves on while the cards of the last scene are being put
        together: what comes of them is not laid over the new one's."""
        from src import scene3d_make_flow as make_flow
        win, sent = self.window()
        win.refresh()
        win.viewer.bridge.sceneShown()
        self._turns(win, 1)
        turn = win._settle_turn
        with mock.patch.object(win, "_cards_for", return_value=(lambda: 1, self.fail)):
            win._settle_timer.timeout.emit()
            self.slide(win, win._month, 8)
            win._maker.finish(make_flow.AHEAD)
        self.assertGreater(win._settle_turn, turn)

    def test_whoever_reads_them_finds_them(self):
        win, sent = self.window()
        win.refresh()
        self.assertIsNotNone(win._current_creature())
        self.assertFalse(win._settle_left)
        self.assertEqual(sum("permaSetDossier(" in js for js in sent), 1)
        self.slide(win, win._month, 8)
        del sent[:]
        win.doors.garden_btn.setChecked(True)
        names = self.names(sent)
        self.assertLess(names.index("permaOfferScene"), names.index("permaSetGarden"))
        self.assertLess(names.index("permaSetGarden"),
                        names.index("permaShowGarden"),
                        "the drawer opened on the month before")

    def test_a_still_and_a_window_out_of_sight_have_them_at_once(self):
        win, sent = self.window()
        win._push_scene(now=True)
        self.assertTrue(any("permaSetScene(" in js for js in sent))
        for what in _AFTER:
            self.assertEqual(sum(what in js for js in sent), 1, what)
        win, sent = self.window(shown=False)
        win.refresh()
        for what in _AFTER:
            self.assertEqual(sum(what in js for js in sent), 1, what)

    def test_closing_leaves_nothing_waiting(self):
        win, sent = self.window()
        win.refresh()
        win.close()
        self.assertFalse(win._settle_timer.isActive())
        self.assertFalse(win._settle_left)


class TheNextOnesReady(Windows):

    @staticmethod
    def _rest(win, sent, room=99, then=0) -> list:
        """The sliders have rested: every piece of the work, with a page that
        says of each scene when it is ready and has room for ``room``, and
        ``then`` for what it says next. ``(year, month)`` of each that was
        handed over."""
        from src import scene3d_make_flow as make_flow
        got, seen = [], len(sent)
        rest, breath = win._ahead_timers
        win.viewer.bridge.sceneShown()
        rest.timeout.emit()
        for _ in range(100):
            breath.stop()
            win._maker.finish(make_flow.AHEAD)
            for js in sent[seen:]:
                if "permaForesee(" in js:
                    scene = sent_scene(js)
                    got.append((scene["year"], scene["month"]))
                    win.viewer.bridge.sceneForeseen(2 if len(got) < room else then)
            seen = len(sent)
            if not breath.isActive():
                return got
            breath.timeout.emit()
        raise AssertionError("it never finished")

    def test_the_nearest_first_and_each_once(self):
        from src import scene3d_ahead_flow as ahead
        from src.time_track import YEAR_TRACK
        for year in YEAR_TRACK:
            for month in (1, 5, 12):
                todo = ahead.to_come(year, month)
                self.assertEqual(len(todo), len(set(todo)))
                self.assertEqual(
                    set(todo), ({(year, m) for m in range(1, 13)}
                                | {(y, month) for y in YEAR_TRACK})
                    - {(year, month)})
        self.assertEqual(ahead.to_come(5, 12)[:4],
                         [(5, 1), (5, 11), (7, 12), (4, 12)])

    def test_not_before_the_page_has_shown_the_one_that_stands(self):
        """A page forgets what it was given to make ready when it sets a scene
        down. A slow one was given the next month while it still made this
        one, never said another word of it, and nothing was ready."""
        from src import scene3d_make_flow as make_flow
        win, sent = self.window()
        win.refresh()
        win._current_creature()                  # (its lists are not waited for so long)
        rest, _breath = win._ahead_timers
        for month in (7, 8):
            with self.subTest(month=month):
                self.slide(win, win._month, month)
                win._current_creature()
                self.assertTrue(win._page_busy)
                del sent[:]
                for _ in range(2):
                    rest.stop()
                    rest.timeout.emit()
                    win._maker.finish(make_flow.AHEAD)
                    self.assertEqual([js for js in sent if "permaForesee(" in js], [])
                    self.assertFalse(rest.isActive(), "it looks again and again")
                win.viewer.bridge.sceneShown()
                self.assertTrue(rest.isActive())
                self.assertEqual(self._rest(win, sent, room=2)[0], (5, month + 1))
        win.viewer.bridge.sceneShown()           # and a word nobody waits for starts nothing
        rest.stop()
        win.viewer.bridge.sceneShown()
        self.assertFalse(rest.isActive())

    def test_in_another_detail_they_are_wanted_again(self):
        """The page makes the scene again beside the one that stands, and what
        it had been given to make ready was for the Detail before (V4.90,
        html/scene3d/28l-detail.js). So they are handed over again, when it says
        that the new one is on the screen: whether somebody chose it, or the
        page lowered it to keep moving."""
        from src import scene3d_make_flow as make_flow
        win, sent = self.window()
        rest, _breath = win._ahead_timers
        win._detail.setCurrentIndex(1)
        for shown in (False, True):
            if shown:
                win.refresh()
                win._current_creature()
                self.assertEqual(self._rest(win, sent, room=2)[0], (5, 8))
            for level, change in ((2, win._detail.setCurrentIndex), (1, win.viewer.detail_lowered.emit)):
                with self.subTest(shown=shown, level=level):
                    del sent[:]
                    change(level)
                    self.assertEqual(win._detail.currentIndex(), level)
                    self.assertEqual([js for js in sent if "permaOfferQuality(" in js],
                                     [f"window.permaOfferQuality && window.permaOfferQuality({level});"] if level == 2 else [])
                    self.assertEqual(win._page_busy, shown, "with no scene yet there is nothing to wait for")
                    if not shown:
                        continue
                    rest.stop()
                    rest.timeout.emit()
                    win._maker.finish(make_flow.AHEAD)
                    self.assertEqual([js for js in sent if "permaForesee(" in js], [], "not before the page has shown it")
                    self.assertEqual(self._rest(win, sent, room=2)[:2], [(5, 8), (5, 6)])

    def test_the_slider_that_moved_goes_on_the_way_it_was_going(self):
        from src import scene3d_ahead_flow as ahead
        for here, was, first in (((5, 8), (5, 7), [(5, 9), (5, 7), (7, 8), (4, 8)]),
                                 ((5, 6), (5, 7), [(5, 5), (5, 7), (7, 6), (4, 6)]),
                                 ((5, 1), (5, 12), [(5, 2), (5, 12)]), ((5, 12), (5, 1), [(5, 11), (5, 1)]),
                                 ((7, 6), (5, 6), [(10, 6), (5, 6), (7, 7), (7, 5)]),
                                 ((4, 6), (5, 6), [(3, 6), (5, 6), (4, 7), (4, 5)])):
            with self.subTest(here=here, was=was):
                self.assertEqual(ahead.to_come(*here, was)[:len(first)], first)
                self.assertEqual(set(ahead.to_come(*here, was)), set(ahead.to_come(*here)))
        win, sent = self.window()
        win.refresh()
        win._current_creature()
        self.slide(win, win._month, 6)
        win._current_creature()
        self.assertEqual(self._rest(win, sent)[:2], [(5, 5), (5, 7)])
        win._hour.setValue(9)                    # an hour says nothing of the way
        self.assertEqual(self._rest(win, sent)[:2], [(5, 5), (5, 7)])

    def test_they_are_handed_over_and_not_shown(self):
        win, sent = self.window()
        win.refresh()
        win._current_creature()                  # (what follows the picture)
        del sent[:]
        got = self._rest(win, sent)
        self.assertEqual(got[:2], [(5, 8), (5, 6)], "it opens in July")
        self.assertEqual(len(got), 11 + 9)
        self.assertEqual({n for n in self.names(sent)}, {"permaForesee"},
                         "something was shown")

    def test_one_at_a_time_and_the_nearest_are_kept(self):
        """All twenty handed over at once were all made, and the last pushed
        the first out: the month next door was the one that was not there."""
        win, sent = self.window()
        win.refresh()
        win._current_creature()
        with mock.patch.object(win.viewer.bridge, "sceneForeseen"):
            self.assertEqual(len(self._rest(win, sent)), 1, "and then the page's word")
        self.assertEqual(self._rest(win, sent, room=3), [(5, 8), (5, 6), (7, 7)])
        win.viewer.bridge.sceneForeseen(2)
        self.assertFalse(win._ahead_timers[1].isActive(), "it had no room")
        # Where the slider stops they are gone through again: the month it
        # came from is next door now.
        self.slide(win, win._month, 8)
        win.viewer.bridge.sceneForeseen(2)       # of before it moved
        self.assertFalse(win._ahead_timers[1].isActive())
        win._current_creature()
        self.assertEqual(self._rest(win, sent, room=3), [(5, 9), (5, 7), (7, 8)])

    def test_the_years_go_on_where_there_is_no_room_for_another_months_pictures(self):
        """Another year of the month that stands is drawn with the same ones
        (V4.88): the page has room for it when it has none for August."""
        from src.time_track import YEAR_TRACK
        win, sent = self.window()
        win.refresh()
        win._current_creature()
        got = self._rest(win, sent, room=2, then=1)
        self.assertEqual(got[:2], [(5, 8), (5, 6)])
        self.assertEqual({m for _, m in got[2:]}, {7})
        self.assertEqual({y for y, _ in got[2:]}, set(YEAR_TRACK) - {5})

    def test_it_stops_before_the_nearest_is_pushed_out(self):
        """The window keeps only so many scenes: the one after those would have
        cost it the first, which is the one a slider asks for next."""
        from src import scene3d_make_flow as make_flow
        win, sent = self.window()
        win.refresh()
        win._current_creature()
        longest = 1.1 * len(win._maker.kept[(5, 7)].lines)
        with mock.patch.object(make_flow, "KEPT_BYTES", 4 * longest):
            got = self._rest(win, sent)
            self.assertEqual(got, [(5, 8), (5, 6), (7, 7)])
            self.assertEqual(list(win._maker.kept), [(5, 7), *got])
            # And from where it goes next: what was there longest goes, not the one it stands on.
            self.slide(win, win._month, 8)
            win._current_creature()
            got = self._rest(win, sent)
            self.assertEqual(got, [(5, 9), (5, 7), (7, 8)])
            self.assertEqual(set(win._maker.kept), {(5, 8), *got})

    def test_it_is_the_scene_the_sliders_step_hands_over(self):
        """And that step has nothing left to build."""
        win, sent = self.window()
        win.refresh()
        with mock.patch("src.web_assets._TEXTS_HELD", 99):      # (all of them are read afterwards)
            self._rest(win, sent)
        ahead = next(s for s in map(sent_scene, (js for js in sent if "permaForesee(" in js))
                     if (s["year"], s["month"]) == (5, 8))
        del sent[:]
        with mock.patch("src.scene_contract.build_scene", side_effect=AssertionError("built again")):
            self.slide(win, win._month, 8)
        self.assertEqual([sent_scene(js) for js in sent if "permaOfferScene(" in js], [ahead])

    def test_a_slider_goes_before_what_nobody_has_asked_for(self):
        """The years' shade is a long job: it is done in pieces, and between two
        of them it asks whether something more pressing waits."""
        from src import scene3d_ahead_flow as ahead
        from src import scene3d_make_flow as make_flow
        win, sent = self.window()
        win.refresh()
        win._current_creature()
        win.viewer.bridge.sceneShown()
        pieces = []

        def piece(*_args):
            pieces.append(1)
            if len(pieces) == 3:                 # a slider moves while it works
                win._maker.beside(make_flow.ASKED, "asked", lambda: len(pieces), done.append)
            return len(pieces) < 6
        done = []
        with mock.patch.object(ahead.scene_memo, "work_ahead", piece):
            win._ahead_timers[0].timeout.emit()
            win._maker.finish(make_flow.AHEAD)
        self.assertEqual((done, len(pieces)), ([3], 6), "and is taken up again after it")


if __name__ == "__main__":
    unittest.main()
