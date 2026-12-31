"""The scenes the sliders ask for, made beside the 3D window (V4.86, F396;
docs/plans/V4.86-the-3d-scene-quicker.md).

The owner, 24 December 2026: "the sliders are not smooth whatsoever". The
window's own thread built each month's scene, a quarter of a second and more on
the example park, while it was supposed to be moving the slider's handle and
putting the view on the screen. Held here:

  * an hour changes nothing of a scene but its light, so it hands the page that
    and builds nothing;
  * a month or a year is made on another thread, and is to the letter the scene
    a window building it at once hands over;
  * the newest a slider asked for is the one that is shown; what was made is
    kept while the design is what it was, and no longer;
  * whatever reads the window finds it at the moment the sliders say;
  * a window that closes leaves no thread behind it.

What follows the picture, and what is made ready before it is asked for:
``tests/test_scene3d_settle.py``. The page's side: ``tests/test_quick_scene.py``.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import sys
import threading
import time
import unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, sent_scene, temp_db  # noqa: E402
from tests.test_scene3d_settle import WEB, Windows  # noqa: E402

temp_db("scene3d_make.db")

from src import scene_text, web_assets  # noqa: E402
from src.db import plants as db  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent

try:
    from src import scene3d_make_flow as make_flow
except ImportError:                                        # no Qt
    make_flow = None


def _yard(name: str = "the-pond-and-the-year") -> dict:
    """One of the yards of ``docs/walks``: that one has a house, a pond, trees,
    shrubs and beds."""
    from src.project import load_project
    db.init_db()
    return load_project(str(ROOT / "docs" / "walks" / f"{name}.perma.geojson"))


class AnHourIsItsLight(unittest.TestCase):

    def test_nothing_else_of_a_scene_hangs_on_it(self):
        """The one thing that lets an hour go to the page as two numbers: a
        part of the scene that came to depend on the hour would stand still
        while the slider moved."""
        from src.scene_contract import build_scene, light_at
        yard = _yard()
        for month in (1, 6, 10):
            noon = build_scene(yard, year=5, when=datetime(2026, month, 21, 12))
            self.assertGreater(len(noon["plants"]), 20)
            self.assertFalse(noon["is_night"])
            for hour in (1, 7, 17, 22):
                when = datetime(2026, month, 21, hour)
                with self.subTest(month=month, hour=hour):
                    self.assertEqual(
                        json.dumps(build_scene(yard, year=5, when=when)),
                        json.dumps(dict(noon, **light_at(noon["origin"], when))))


@unittest.skipIf(make_flow is None, "PyQt6 is not installed")
class OneThread(unittest.TestCase):

    def setUp(self):
        from PyQt6.QtCore import QObject
        self.app, self.parent = qapp(), QObject()
        self.maker = make_flow.Maker(self.parent)
        self.addCleanup(self.maker.stop)
        self.did, self.said = [], []

    def _until(self, ok):
        end = time.monotonic() + 30
        while not ok():
            self.assertLess(time.monotonic(), end, "it never came")
            self.app.processEvents()
            time.sleep(0.002)

    def _ask(self, rank, name, n):
        def work():
            self.did.append((n, threading.current_thread()))
            return n
        self.maker.beside(rank, name, work, self.said.append)

    def _held(self) -> threading.Event:
        """A job in hand that goes on until it is told."""
        go, begun = threading.Event(), threading.Event()
        self.addCleanup(go.set)
        self.maker.beside(make_flow.ASKED, "held",
                          lambda: (begun.set(), go.wait(30)), lambda _answer: None)
        self.assertTrue(begun.wait(30))
        return go

    def test_the_newest_of_a_name_and_the_most_pressing_first(self):
        go = self._held()
        for rank, name, n in ((make_flow.AHEAD, "ahead", 1), (make_flow.FOLLOWS, "follows", 2),
                              (make_flow.ASKED, "asked", 3), (make_flow.ASKED, "asked", 4),
                              (make_flow.AHEAD, "ahead", 5), (make_flow.AHEAD, "photos", 6)):
            self._ask(rank, name, n)
        self.maker.drop("photos")
        self.assertTrue(self.maker.hurried(make_flow.AHEAD), "a long job is told to give way")
        self.assertFalse(self.maker.hurried(make_flow.ASKED))
        go.set()
        self._until(lambda: len(self.said) == 3)
        self.assertEqual([n for n, _ in self.did], [4, 2, 5])
        self.assertEqual(self.said, [4, 2, 5])
        self.assertNotIn(threading.main_thread(), [t for _, t in self.did])

    def test_one_that_fails_is_said_and_stops_nothing(self):
        with self.assertLogs(make_flow._log, "ERROR"):
            self.maker.beside(make_flow.ASKED, "asked", lambda: 1 / 0, self.said.append)
            self._until(lambda: self.said)
        self.assertEqual(self.said, [None])
        with self.assertLogs(make_flow._log, "ERROR"):     # nor one whose answer cannot be used
            self.maker.beside(make_flow.ASKED, "asked", lambda: 1, lambda answer: answer.nothing)
            self._ask(make_flow.FOLLOWS, "follows", 2)
            self._until(lambda: len(self.said) == 2)
        self.assertEqual(self.said, [None, 2])

    def test_whoever_cannot_wait_has_it_now(self):
        """And what it brings with it. What is less pressing is waited for by
        nobody."""
        go = self._held()
        self._ask(make_flow.AHEAD, "ahead", 9)
        self.maker.beside(make_flow.ASKED, "asked", lambda: 1,
                          lambda n: (self.said.append(n), self._ask(make_flow.ASKED, "animals", 2)))
        threading.Timer(0.05, go.set).start()
        self.maker.finish()                      # (no event of the window's is let through for it)
        self.assertEqual([n for n in self.said if n != 9], [1, 2])
        self.maker.finish(make_flow.AHEAD)
        self.assertEqual(sorted(self.said), [1, 2, 9])

    def test_it_ends_with_the_window_and_begins_again(self):
        self._ask(make_flow.ASKED, "asked", 1)
        self._until(lambda: self.said == [1])
        thread = self.maker._thread
        self.assertTrue(thread.is_alive())
        self.maker.stop()
        self.assertFalse(thread.is_alive())
        self._ask(make_flow.ASKED, "asked", 2)
        self._until(lambda: self.said == [1, 2])

    def test_a_window_opened_again_while_the_last_job_goes_on(self):
        go = self._held()
        with mock.patch.object(self.maker._thread, "join"):          # (three seconds are up)
            self.maker.stop()
        self._ask(make_flow.ASKED, "asked", 3)
        go.set()
        self._until(lambda: self.said == [3])

    def test_what_is_kept(self):
        maker = self.maker
        maker.take_design({"features": []}, None)

        def made(month, written=True):
            it = make_flow.Made(maker.design, (5, month), {"x": "y" * 90})
            if written:
                self.assertEqual(scene_text.read(it.lines), it.scene)
            maker.keep(it)
            return it
        self.assertIsNone(make_flow.Made(maker.design, (5, 1), {"x": float("nan")}).lines,
                          "one with a number JSON has no word for")
        with mock.patch.object(make_flow, "KEPT_BYTES", 300):         # three of these
            old = [made(m) for m in (1, 2, 3)]
            maker.keep(old[0])                                        # asked for again
            made(4)
            self.assertEqual([m for _, m in maker.kept], [3, 1, 4])
            made(5, written=False)
            self.assertNotIn((5, 5), maker.kept, "one that was never written is not one to send again")
            with mock.patch.object(make_flow, "KEPT_BYTES", 10):
                made(6)
            self.assertEqual([m for _, m in maker.kept], [6], "the one that stands always is")
        first = maker.design
        self.assertFalse(maker.take_design({"features": []}, None), "what it was, to the letter")
        self.assertEqual((maker.design, [m for _, m in maker.kept]), (first, [6]))
        for at, state in enumerate((({"features": [1]}, None), ({"features": [1]}, {"grid": [[1.0]]})), 1):
            made(6)
            self.assertTrue(maker.take_design(*state))
            self.assertEqual(maker.design, first + at)
            self.assertFalse(maker.kept, "another state of the design, or of the ground under it")
        maker.keep(old[2])
        self.assertFalse(maker.kept, "nor one of the last that comes late")

    def test_what_is_kept_is_put_away(self):
        """Python looks through every list and dict there is, now and then, and whatever thread it does that on the window
        waits: 454 ms of the park's twenty-one months and years, kept as they were made, on a busy machine (V4.95)."""
        import gc
        plants = [{"id": f"p{i}", "plant_id": i % 7 or None, "at": {"x": i, "y": [i, 0.5]}} for i in range(900)]
        scene = {"year": 5, "month": 7, "origin": {"lat": 53.5, "lng": -113.5}, "views": {"house": {"eye": [1, 2]}},
                 "plants": plants, "surfaces": [{"ring": [[i, i]]} for i in range(200)], "terrain": None}
        said = json.dumps(scene)
        made = make_flow.Made(1, (5, 7), scene)
        self.assertEqual(made.brief, {k: scene[k] for k in ("year", "month", "origin", "views")})
        self.assertIs(made.scene, scene, "as it was made, until it is put away")
        self.assertEqual(made.kinds, (1, 2, 3, 4, 5, 6), "each kind once, and one without a number is none")
        lines = made.lines
        del scene, plants
        gc.collect()
        before = len(gc.get_objects())
        made.put_away()
        gc.collect()
        self.assertGreater(before - len(gc.get_objects()), 2900, "nine hundred plants, their places, and the ground")
        self.assertEqual(json.dumps(made.scene), said, "and all of it is there for whoever asks")
        self.assertIsNot(made.scene, made.scene, "a copy each time: nobody writes into what is kept")
        packed = made._packed
        made.put_away()
        self.assertIs(made._packed, packed, "once is enough")
        self.assertEqual((made.lines, made.kinds, made.said), (lines, (1, 2, 3, 4, 5, 6), made.brief))
        odd = make_flow.Made(1, (5, 8), {"month": 8, "plants": [], "x": float("nan")})
        odd.put_away()
        self.assertEqual(set(odd.said), {"month", "plants", "x"}, "one the page cannot fetch is handed over whole")

    def test_what_the_page_knows_a_scene_by(self):
        """A moment that says what it said goes by the number it had, whatever
        became of the design in between, and the page has it standing. A moment
        that says another thing never does (V4.88)."""
        maker = self.maker

        def told(design, month, says, hour="noon"):
            made = make_flow.Made(design, (5, month), {"month": month, "sun": hour, "plants": [says]})
            maker.known(made)
            return made.of
        july = told(1, 7, "a")
        self.assertEqual(told(1, 8, "b"), july, "another month of the same state")
        self.assertEqual(told(2, 7, "a", hour="dusk"), july, "its soil arrived, and its hour is not what it is")
        self.assertEqual(told(2, 8, "b"), july)
        self.assertEqual(told(2, 9, "c"), july, "one that was never asked for before")
        edited = told(3, 7, "a plant more")
        self.assertNotEqual(edited, july)
        self.assertEqual(told(3, 9, "c"), edited, "one of its months is another: none of the last are taken for its own")
        self.assertNotIn(told(4, 7, "a"), (july, edited), "and an edit undone is neither")
        no_words = [told(5, 7, float("nan")) for _ in range(2)]
        self.assertNotEqual(*no_words, "one that cannot be written out is like no other")

    def test_a_design_that_cannot_be_copied_is_new_each_time(self):
        with self.assertLogs(make_flow._log, "ERROR"):
            for _ in range(2):
                self.assertTrue(self.maker.take_design({"features": [threading.Lock()]}, None))
        self.assertFalse(self.maker.has_design())


@unittest.skipIf(make_flow is None, "PyQt6 is not installed")
class TheWholePark(unittest.TestCase):
    """The example park is the longest scene there is: 4.5 megabytes written out."""

    def test_every_month_and_year_within_reach_is_kept(self):
        """From one moment the sliders can go to twenty others. With sixteen gigabytes there is room for them all, and for the
        one more that is asked for before each (V4.95): sixteen were, so the last five of the park were never made ready."""
        from src import machine_memory, onboarding, scene_contract
        from src import scene3d_ahead_flow as ahead_flow
        db.init_db()
        project, missing = onboarding.build_example_project(example=onboarding.example_for("ravine_park"))
        self.assertEqual(missing, [])
        text = scene_text.scene(scene_contract.build_scene(project, year=20, when=datetime(2026, 7, 15, 15)))
        third = make_flow.KEPT_BYTES // (1 + machine_memory.at_least(8) + machine_memory.at_least(16))
        moments = [(5, 7)] + ahead_flow.to_come(5, 7)
        self.assertEqual(len(set(moments)), 21)
        self.assertLessEqual((len(moments) + 1) * len(text), 3 * third)
        self.assertGreater(third, 6 * len(text), "and the nearest six with next to no memory")


@unittest.skipUnless(WEB, "PyQt6-WebEngine is not installed")
class TheSliders(Windows):

    def setUp(self):
        self.built = []                                # the threads scenes were built on
        from src import scene_contract
        real = scene_contract.build_scene

        def build(*args, **kw):
            self.built.append(threading.current_thread())
            return real(*args, **kw)
        patch = mock.patch.object(scene_contract, "build_scene", build)
        patch.start()
        self.addCleanup(patch.stop)

    def _open(self):
        """A window that stands: its first scene shown, and what follows it done."""
        win, sent = self.window()
        win.refresh()
        win.viewer.bridge.sceneShown()
        win._current_creature()
        del sent[:], self.built[:]
        return win, sent

    def _until(self, ok):
        end = time.monotonic() + 30
        while not ok():
            self.assertLess(time.monotonic(), end, "it never came")
            self._app.processEvents()
            time.sleep(0.002)

    @staticmethod
    def _offers(sent) -> list:
        return [sent_scene(js) for js in sent if "permaOfferScene(" in js]

    def test_an_hour_builds_nothing_and_sends_its_light(self):
        from src.scene_contract import light_at
        win, sent = self._open()
        for hour in (16, 17, 18):
            self.slide(win, win._hour, hour)
        self.assertEqual(self.names(sent), ["permaMoveLight"] * 3)
        said = [json.loads(js[js.index("({") + 1:-2]) for js in sent]
        origin = win._scene["origin"]
        self.assertEqual(said, [json.loads(json.dumps(light_at(origin, win._when().replace(hour=h))))
                                for h in (16, 17, 18)])
        self.assertEqual({k: win._scene[k] for k in ("sun", "is_night")},
                         light_at(origin, win._when()))
        del sent[:]
        self.slide(win, win._hour, 18)
        self.assertEqual(sent, [], "it did not move")
        self.assertEqual(self.built, [])

    def test_the_night_brings_its_animals(self):
        """The moths and the bats, for the day's pollinators."""
        win, sent = self._open()
        self.slide(win, win._hour, 23)
        self.assertEqual(self.names(sent), ["permaMoveLight"], "the dark at once")
        self._until(lambda: "permaSetWildlife" in self.names(sent))
        self.assertTrue(win._scene["is_night"])
        self.slide(win, win._hour, 14)
        self.assertEqual(self.names(sent), ["permaMoveLight", "permaSetWildlife"] * 2,
                         "and the day's are kept")
        self.assertEqual(self.built, [])

    def test_a_month_is_made_beside_the_window(self):
        win, sent = self._open()
        self.slide(win, win._month, 10)
        self.assertEqual(self.names(sent), ["permaMoveLight"], "October's light on what stands")
        self._until(lambda: self._offers(sent))
        self.assertEqual(len(self.built), 1)
        self.assertIsNot(self.built[0], threading.main_thread())
        names = self.names(sent)
        self.assertLess(names.index("permaOfferScene"), names.index("permaSetWildlife"))
        # The scene a window building it at once hands over.
        from src.scene_contract import build_scene
        plain = build_scene(win._main._project, year=5, when=win._when())
        self.assertEqual(self._offers(sent), [json.loads(json.dumps(plain))])
        self.assertEqual(json.loads(json.dumps(win._scene)), json.loads(json.dumps(plain)))

    def test_a_slider_dragged_on_is_given_the_last(self):
        win, sent = self._open()
        go = threading.Event()
        self.addCleanup(go.set)
        win._maker.beside(make_flow.ASKED, "held", lambda: go.wait(30), lambda _: None)
        for month in (8, 9, 10, 11):
            self.slide(win, win._month, month)
        go.set()
        self._until(lambda: self._offers(sent))
        win._maker.finish()
        self.assertEqual([s["month"] for s in self._offers(sent)], [11])
        self.assertEqual(len(self.built), 1)

    def test_one_it_has_passed_by_is_shown_to_a_page_with_nothing_to_do(self):
        """So a slow machine shows a month on the way, and a busy page is not
        given one it would have to make for nothing."""
        for busy, shown in ((False, [8, 9]), (True, [9])):
            with self.subTest(busy=busy):
                win, sent = self._open()
                go, begun = threading.Event(), threading.Event()
                self.addCleanup(go.set)
                order = win._maker.order

                def slowly(*args, **kw):
                    work = order(*args, **kw)
                    return lambda: (begun.set(), go.wait(30), work())[2]
                with mock.patch.object(win._maker, "order", slowly):
                    self.slide(win, win._month, 8)
                    self.assertTrue(begun.wait(30))
                    self.slide(win, win._month, 9)
                win._page_busy = busy
                go.set()
                self._until(lambda: win._maker.asked is None)
                self.assertEqual([s["month"] for s in self._offers(sent)], shown)

    def test_one_that_comes_late_does_not_take_the_place_of_what_the_slider_says(self):
        """The slider went on to August and back before August was made (or to a
        month that was there already): what it says stands, the page has
        nothing to do, and August arrives. Nothing would have put it right."""
        for to, shown in ((7, []), (9, [9])):
            with self.subTest(to=to):
                win, sent = self._open()
                self.slide(win, win._month, 9)
                self._until(lambda: self._offers(sent))
                self.slide(win, win._month, 7)
                win._current_creature()
                del sent[:]
                go, begun = threading.Event(), threading.Event()
                self.addCleanup(go.set)
                order = win._maker.order

                def slowly(*args, **kw):
                    work = order(*args, **kw)
                    return lambda: (begun.set(), go.wait(30), work())[2]
                with mock.patch.object(win._maker, "order", slowly):
                    self.slide(win, win._month, 8)
                    self.assertTrue(begun.wait(30))
                    self.slide(win, win._month, to)
                win.viewer.bridge.sceneShown()
                go.set()
                self._until(lambda: (5, 8) in win._maker.kept)
                win._maker.finish()
                self.assertEqual([s["month"] for s in self._offers(sent)], shown)
                self.assertEqual((win._scene["month"], win._maker.shown), (to, (5, to)))

    def test_going_back_is_no_work(self):
        win, sent = self._open()
        self.slide(win, win._month, 8)
        self._until(lambda: self._offers(sent))
        del sent[:], self.built[:]
        self.slide(win, win._month, 7)
        self.assertEqual([s["month"] for s in self._offers(sent)], [7], "at once")
        self.assertEqual(self.built, [])

    def test_a_slider_unpacks_nothing(self):
        """Every month it passes is there, put away: the page is told which, the light and the animals go with it, and all of it is
        read once, by the lists, when it rests (V4.95)."""
        win, sent = self._open()
        for month in (8, 9, 10):
            self.slide(win, win._month, month)
            self._until(lambda: self._offers(sent) and self._offers(sent)[-1]["month"] == month)
        win._current_creature()
        self.assertEqual({at: made._scene is None for at, made in win._maker.kept.items()},
                         {(5, 7): False, (5, 8): True, (5, 9): True, (5, 10): True}, "what is made beside the window is put away there")
        del sent[:], self.built[:]
        read, real = [], make_flow.Made.scene
        with mock.patch.object(make_flow.Made, "scene",
                               property(lambda made: read.append((threading.current_thread() is threading.main_thread(), made.moment)) or real.fget(made))):
            for month in (9, 8, 9, 10):
                self.slide(win, win._month, month)
                self.slide(win, win._hour, 5 + month)
            self.assertEqual(read, [], "not one of them")
            self.assertEqual([s["month"] for s in self._offers(sent)], [9, 8, 9, 10])
            self.assertEqual(self.names(sent).count("permaSetWildlife"), 4)
            win.viewer.bridge.sceneShown()
            win._current_creature()
            self.assertEqual([r for r in read if r[0]], [(True, (5, 10))], "by the lists, once")
        self.assertEqual(self.built, [])
        from src.scene_contract import build_scene
        plain = build_scene(win._main._project, year=5, when=win._when())
        self.assertEqual(json.loads(json.dumps(win._scene)), json.loads(json.dumps(plain)), "October at the hour the slider says")

    def test_what_the_app_has_for_good_is_looked_through_no_more(self):
        """Python goes through everything it has now and then, and the window waits: what is there when the window first rests is
        there for as long as the app runs, and is left out from then on (V4.95). Once: whatever comes later may go again."""
        from src import scene3d_ahead_flow as ahead_flow
        win, _sent = self._open()
        with mock.patch.object(ahead_flow.gc, "freeze") as told:
            win._page_busy = True
            ahead_flow._start(win)
            told.assert_not_called()                       # its picture is not there yet
            win._page_busy = False
            for _ in range(3):
                ahead_flow._start(win)
            told.assert_called_once_with()

    def test_opened_again_nothing_is_made(self):
        """The owner, 24 December 2026: "It takes 20 s from when I click the
        3d preview button for the image to actually load". Of a design nobody
        has touched since, the second opening is the first one's picture."""
        win, sent = self._open()
        self.slide(win, win._month, 8)
        self._until(lambda: self._offers(sent))
        win.viewer.bridge.sceneShown()
        first = [json.loads(re.search(r"\((\{.*\})\);$", js).group(1)) for js in sent if "permaOfferScene(" in js]
        for of in (win._main._project, json.loads(json.dumps(win._main._project))):
            with self.subTest("opened again" if of is win._main._project else "the same design read anew"):
                win._main._project = of
                win.close()
                self._app.processEvents()
                self.assertEqual(web_assets._texts, {}, "the page has none of them to fetch meanwhile")
                del sent[:], self.built[:]
                win.show()
                win.refresh()
                self.assertEqual(self.built, [])
                again = [json.loads(re.search(r"\((\{.*\})\);$", js).group(1)) for js in sent if "permaOfferScene(" in js]
                self.assertEqual(again, first, "the page is told of the same scene of the same state")
                self.assertEqual([s["month"] for s in self._offers(sent)], [8], "and could fetch it")
                self.assertIn("permaSetWildlife", self.names(sent))
                win.viewer.bridge.sceneShown()
                win._current_creature()
                self.assertIn("permaSetDossier", self.names(sent), "the cards are read afresh")
        # Something was planted meanwhile.
        win.close()
        features = win._main._project["features"]
        features.append(json.loads(json.dumps(features[0])))
        del sent[:], self.built[:]
        win.show()
        win.refresh()
        self.assertEqual(len(self.built), 1)
        self.assertEqual([len(s["plants"]) for s in self._offers(sent)], [len(features)])

    def test_opened_again_at_another_hour(self):
        """By night, of a month that was made by day: its moths and bats."""
        win, sent = self._open()
        win.close()
        win._hour.setValue(23)
        win._push_timer.stop()
        del sent[:], self.built[:]
        win.show()
        win.refresh()
        self.assertEqual(self.built, [])
        self.assertEqual([s["is_night"] for s in self._offers(sent)], [True])
        self.assertEqual(set(win._maker.kept[(5, 7)].wild), {False, True})

    def test_the_animals_and_the_lists_are_of_the_moment(self):
        """A flight, the tour and the drawer read what the window shows: none of
        them may find the month before."""
        win, sent = self._open()
        self.slide(win, win._month, 10)
        self.assertIsNotNone(win._current_creature())
        self.assertEqual((win._scene["month"], win._maker.asked), (10, None))
        self.assertEqual([s["month"] for s in self._offers(sent)], [10])
        later = []
        self.slide(win, win._month, 11)
        make_flow.after(win, lambda: later.append(len(self._offers(sent))))
        self.assertEqual(later, [], "the Flyover's shower waits for its month")
        self._until(lambda: later)
        self.assertEqual(later, [2])
        make_flow.after(win, lambda: later.append("now"))
        self.assertEqual(later, [2, "now"])

    def test_an_edit_is_made_again_and_the_last_ones_are_forgotten(self):
        win, sent = self._open()
        self.slide(win, win._month, 8)
        self._until(lambda: self._offers(sent))
        features = win._main._project["features"]
        features.append(json.loads(json.dumps(features[0])))
        features[-1]["geometry"]["coordinates"][0] += 5e-5
        del sent[:], self.built[:]
        win.follow_design()
        self.assertEqual(self._offers(sent), [], "beside the window, an edit too")
        self._until(lambda: self._offers(sent))
        self.assertEqual(len(self._offers(sent)[0]["plants"]), len(features))
        self.assertEqual(list(win._maker.kept), [(5, 8)], "July is of the design before")

    def test_what_changes_after_it_was_asked_is_not_mixed_in(self):
        """The thread works from a copy: a plant put down while it does is the
        next scene's."""
        win, sent = self._open()
        n = len(win._main._project["features"])
        go = threading.Event()
        self.addCleanup(go.set)
        win._maker.beside(make_flow.ASKED, "held", lambda: go.wait(30), lambda _: None)
        self.slide(win, win._month, 9)
        win._main._project["features"].clear()
        go.set()
        self._until(lambda: self._offers(sent))
        self.assertEqual(len(self._offers(sent)[0]["plants"]), n)

    def test_one_that_cannot_be_made_there_is_made_here(self):
        """And if it cannot be made at all, that is said where it always was."""
        win, sent = self._open()
        with mock.patch.object(win._maker, "order", lambda *a, **k: lambda: 1 / 0), \
                self.assertLogs(make_flow._log, "ERROR"):
            self.slide(win, win._month, 9)
            self._until(lambda: self._offers(sent))
        self.assertEqual([s["month"] for s in self._offers(sent)], [9])
        self.assertIs(self.built[-1], threading.main_thread())

    def test_a_window_out_of_sight_has_its_scene_at_once(self):
        win, sent = self.window(shown=False)
        win.refresh()
        self.slide(win, win._month, 9)
        self.assertEqual([s["month"] for s in self._offers(sent)], [7, 9])
        self.assertEqual({t for t in self.built}, {threading.main_thread()})

    def test_closing_leaves_no_thread(self):
        win, sent = self._open()
        self.slide(win, win._month, 9)
        thread = win._maker._thread
        win.close()
        self.assertFalse(thread is not None and thread.is_alive())
        for _ in range(5):
            self._app.processEvents()
        self.assertEqual(self._offers(sent), [])


if __name__ == "__main__":
    unittest.main()
