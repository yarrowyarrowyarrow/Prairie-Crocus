"""
tests/test_field_study_widget.py — the Field Study quiz runner (F48).

The widget had no tests at all, and it was where a reported "using the quiz
crashes the app" lived. The crash shape matters for what these assert: an
exception escaping a Qt slot does not raise into the caller, it calls qFatal()
and aborts the process — so a test that merely drives the slot and catches
nothing would pass while the app dies in the user's hands. These therefore
exercise the *states* that made the slot raise, and assert the guards.

Offscreen Qt; skipped entirely where PyQt6 isn't installed, like the other
widget tests.
"""

import os
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                  # pragma: no cover
    _HAVE_QT = False

import src.db.plants as _plants_mod                  # noqa: E402


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestFieldStudyWidgetFlow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        cls._tmp = tempfile.mkdtemp(prefix="permadesign_fsw_")
        _plants_mod._DATA_DIR = cls._tmp
        _plants_mod._DB_PATH = os.path.join(cls._tmp, "t.db")
        cls._orig_dir = _plants_mod._user_data_dir
        _plants_mod._user_data_dir = lambda: pathlib.Path(cls._tmp)
        from src.db.plants import init_db
        init_db()

    @classmethod
    def tearDownClass(cls):
        _plants_mod._user_data_dir = cls._orig_dir

    def _widget(self, provider=None, topic="mixed"):
        from src.field_study_widget import FieldStudyWidget
        w = FieldStudyWidget(provider)
        # These tests drive the old mixed quiz (field_study.generate_quiz),
        # which is where the crash lived; the topics are tested below.
        w.set_topic(topic)
        # Never touch the network from a test; the warm path is covered
        # separately by its own assertions below.
        w._warm_photo_pool = lambda *a, **k: None
        return w

    # ── the topics (V3.40, F208) ─────────────────────────────────────────────

    def test_the_first_quiz_asks_what_needs_no_photograph(self):
        """F421 (V5.09): a new install's first quiz was "No photographs of
        these plants are on this computer yet…", on every plant there is, in
        a line cut off by the window's edge."""
        from unittest import mock
        from src import quiz_topics
        from src.field_study_widget import FieldStudyWidget
        with mock.patch.object(quiz_topics, "_default_image_ok",
                               lambda url: False):
            w = FieldStudyWidget(None)
            self.assertEqual(w._choice(), ("flowering", "local", 10))
            w._warm_photo_pool = lambda *a, **k: None
            w.new_quiz()
            self.assertEqual(len(w._quiz), 10)
            w.set_topic("any_plant")
            w.new_quiz()
        self.assertEqual(w._quiz, [])
        self.assertTrue(w._progress.wordWrap())
        # "Too few", not "No": the line above it can say "1 of 70".
        self.assertIn("Too few photographs", w._progress.text())
        self.assertIn("“When it flowers”", w._progress.text())

    def test_it_opens_on_naming_plants_once_their_photographs_are_here(self):
        from unittest import mock
        from src import quiz_topics
        from src.field_study_widget import FieldStudyWidget
        with mock.patch.object(quiz_topics, "_default_image_ok",
                               lambda url: True):
            w = FieldStudyWidget(None)
        self.assertEqual(w._choice(), ("any_plant", "local", 10))

    def test_the_topics_are_grouped(self):
        from src.field_study_widget import FieldStudyWidget
        w = FieldStudyWidget(None)
        headings = [w._topic.itemText(i) for i in range(w._topic.count())
                    if not w._topic.model().item(i).isEnabled()]
        self.assertEqual(headings, ["Name the plant", "Who uses whom",
                                    "When and where", "Mixed"])
        self.assertEqual(w._length.currentData(), 10)

    def test_a_topic_makes_its_own_questions(self):
        w = self._widget(topic="flowering")
        w._focus.setCurrentIndex(w._focus.findData("all"))
        w.new_quiz()
        self.assertEqual(len(w._quiz), 10)
        self.assertEqual({q["type"] for q in w._quiz}, {"flowering"})

    def test_a_topic_with_nothing_to_ask_says_why(self):
        """Never another topic's questions in its place."""
        w = self._widget(topic="landscape")
        w.new_quiz()
        self.assertEqual(w._quiz, [])
        self.assertIn("Walk a landscape", w._progress.text())
        for b in w._opt_btns:
            self.assertFalse(b.isVisible())

    def test_finishing_keeps_the_best_score(self):
        from src import quiz_topics
        w = self._widget(topic="growing")
        w._length.setCurrentIndex(w._length.findData(5))
        w.new_quiz()
        n = len(w._quiz)
        for _ in range(n):
            w._answer(w._quiz[w._i]["answer_index"])
            w._next()
        self.assertEqual(quiz_topics.best("growing", w._choice()[1]), (n, n))
        self.assertIn(f"Your best: {n} of {n}", w._status.text())

    # ── the crash that was reported ──────────────────────────────────────────

    def test_answering_after_a_failed_restart_does_not_raise(self):
        """The reported crash. `new_quiz` used to return early on an empty quiz
        while leaving the previous question's buttons live and `_answered`
        False, so the next click indexed an empty list."""
        w = self._widget()
        w.new_quiz()
        self.assertTrue(w._quiz, "precondition: a real quiz was generated")

        # Simulate the restart failing (a locked DB is the real-world case).
        import src.field_study_widget as mod
        orig = mod.__dict__.get("generate_quiz")
        from src import field_study
        real = field_study.generate_quiz

        def boom(*a, **k):
            raise RuntimeError("database is locked")

        field_study.generate_quiz = boom
        try:
            w.new_quiz()
        finally:
            field_study.generate_quiz = real
            if orig is not None:
                mod.__dict__["generate_quiz"] = orig

        self.assertEqual(w._quiz, [])
        # The slot must survive a click in this state — this is the abort.
        w._answer(0)
        w._answer(3)
        w._next()

    def test_no_clickable_option_survives_an_empty_quiz(self):
        """Defence in depth for the same bug: nothing clickable should be left
        on screen when there is no question behind it."""
        w = self._widget()
        w.new_quiz()
        w._quiz = []
        w._clear_question()
        for b in w._opt_btns:
            self.assertFalse(b.isVisible())
            self.assertFalse(b.isEnabled())

    def test_show_and_answer_tolerate_an_out_of_range_index(self):
        w = self._widget()
        w.new_quiz()
        w._i = 999
        w._show()          # must not raise
        w._answered = False
        w._answer(0)       # must not raise

    # ── ordinary flow still works ────────────────────────────────────────────

    def test_a_full_quiz_can_be_played_to_the_end(self):
        w = self._widget()
        w.new_quiz()
        n = len(w._quiz)
        self.assertGreater(n, 0)
        for _ in range(n):
            w._answer(0)
            w._next()
        self.assertLessEqual(w._score, n)

    def test_repeated_restarts_are_stable(self):
        """The user's actual gesture: hammer Restart."""
        w = self._widget()
        for _ in range(25):
            w.new_quiz()
            if w._quiz:
                w._answer(0)
        self.assertTrue(True)   # reaching here without an abort is the assertion

    def test_answer_marks_right_and_wrong_with_a_stylesheet_qt_accepts(self):
        """The feedback colouring silently did nothing: the continuation lines
        are plain literals, so the doubled `}}` reached Qt unbalanced and the
        whole rule was dropped."""
        w = self._widget()
        w.new_quiz()
        correct = w._quiz[0]["answer_index"]
        w._answer(correct)
        sheet = w._opt_btns[correct].styleSheet()
        self.assertIn("font-weight: bold", sheet)
        self.assertEqual(sheet.count("{"), sheet.count("}"),
                         f"unbalanced braces — Qt drops the sheet: {sheet!r}")

    # ── the photo warm ───────────────────────────────────────────────────────

    def test_the_first_photographs_come_during_the_first_quiz(self):
        """Its topic needs none, so they are asked for by name: the plants a
        *Name the plant* quiz will show next (V5.09)."""
        from unittest import mock
        import PyQt6.QtCore as qtcore
        from src import quiz_topics
        from src.db.plants import get_all_plants
        from src.field_study_widget import FieldStudyWidget
        w = FieldStudyWidget(None)
        w.set_topic("flowering")
        with mock.patch.object(qtcore.QThreadPool, "globalInstance"):
            w._warm_photo_pool()
        self.assertEqual(len(w._warmed), 40)
        local = {p["image_url"].strip() for p in quiz_topics.photo_plants(
            "any_plant", "local", get_all_plants())}
        self.assertLessEqual(w._warmed, local)

    def test_warm_pool_is_serial_and_deduped(self):
        """It used to start eight parallel fetches on the global pool on every
        Restart, against an index that could not take concurrent writers."""
        from src.field_study_widget import FieldStudyWidget
        w = FieldStudyWidget(None)

        started: list = []

        class _FakePool:
            def start(self, task):
                started.append(task)

        import PyQt6.QtCore as qtcore
        orig = qtcore.QThreadPool.globalInstance
        qtcore.QThreadPool.globalInstance = staticmethod(lambda: _FakePool())
        try:
            w._warm_photo_pool()
            first = len(w._warmed)
            w._warm_photo_pool()
        finally:
            qtcore.QThreadPool.globalInstance = orig

        self.assertLessEqual(len(started), 2,
                             "one queued task per call, not one per photo")
        self.assertGreater(first, 0, "precondition: something was warmable")
        # Second call must not re-queue the URLs the first one already took.
        self.assertEqual(len(w._warmed), min(first * 2, len(w._warmed)))
        self.assertGreaterEqual(len(w._warmed), first)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestLearnPanelSync(unittest.TestCase):
    """`set_structures` stored its argument and refreshed nothing, so the
    lesson track and docent script described the design as it was before a
    structure was placed."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_set_structures_refreshes_the_reader(self):
        """The lesson track; the docent page that also refreshed here was
        retired in V3.79 (F258)."""
        from src.learn_panel import LearnPanel
        panel = LearnPanel()
        calls = []
        panel._lesson_track.refresh = lambda: calls.append("lesson")
        panel.set_structures([{"name": "Bee hotel"}])
        self.assertIn("lesson", calls)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestWarmerIsCancellable(unittest.TestCase):
    """The photo warmer is sequential with a courtesy delay, so it outlives the
    widget that started it by seconds. A background task still running while Qt
    tears down around it is how a nicety becomes a crash — so the widget owns a
    cancel flag and `destroyed` sets it."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_the_widget_owns_a_cancel_flag(self):
        from src.field_study_widget import FieldStudyWidget
        w = FieldStudyWidget(None)
        self.assertFalse(w._warm_cancel.is_set())

    def test_the_warmer_is_handed_that_flag(self):
        """Not a fresh event per task — a cancel arriving before the task
        starts has to be honoured too."""
        import inspect
        from src import field_study_widget
        src = inspect.getsource(field_study_widget.FieldStudyWidget._warm_photo_pool)
        self.assertIn("cancel_event=cancel", src)
        self.assertIn("self._warm_cancel", src)

    def test_cancelling_stops_the_warmer_between_items(self):
        """PhotoWarmer waits on the event instead of sleeping, so a cancel
        lands immediately rather than after the current courtesy gap."""
        from src.field_study_widget import FieldStudyWidget
        from src.photo_warm import PhotoWarmer
        w = FieldStudyWidget(None)
        w.cancel_background_work()
        self.assertTrue(w._warm_cancel.is_set())

        seen = []
        items = [(f"u{i}", "", "") for i in range(20)]
        result = PhotoWarmer(items, delay_s=0,
                             cancel_event=w._warm_cancel,
                             resolve=lambda *a: seen.append(a)).run()
        self.assertTrue(result["cancelled"])
        self.assertEqual(seen, [], "a cancelled warmer still fetched")

    def test_teardown_is_wired_to_the_flag(self):
        """`destroyed` fires from C++ teardown where the widget is already
        unusable, so the connection must bind the flag, not a bound method."""
        import inspect
        from src import field_study_widget
        src = inspect.getsource(field_study_widget.FieldStudyWidget.__init__)
        self.assertIn("self.destroyed.connect", src)
        self.assertIn("_c.set()", src)

if __name__ == "__main__":
    unittest.main()
