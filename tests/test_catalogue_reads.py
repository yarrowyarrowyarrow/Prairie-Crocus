"""
tests/test_catalogue_reads.py — the catalogue's answers, asked once for a 3D
window (V4.45, F383; docs/plans/V4.45-a-push-that-asks-once.md).

The design's 3D window keeps a ``catalogue_reads.Reads``, and the creatures
and *In this garden* ask it what the catalogue says about the plants
standing, so a push no longer reads the same rows again. What makes that
safe is held here:

  * every answer a Reads holds is what a fresh read gives, after pushes of
    every month, an hour of night and the years: the readers change nothing
    they are handed, and nothing kept goes stale;
  * the creatures, the support counts and the drawer are the same with a
    Reads as without one;
  * a question is read once; an empty answer, and one asked with its own
    connection, are not kept; the last ``KEPT`` of a kind are; a moved
    database is read afresh; ``FRESH`` keeps nothing;
  * the window asks one Reads across its pushes, and a new one when it is
    opened again.

The example park, compared with V4.44's code at 80 moments, is in the plan.
"""

import math
import os
import random
import sys
import unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402

temp_db("catalogue_reads.db")

from src import catalogue_reads, garden_list, through_the_year  # noqa: E402
from src import what_it_feeds as feeds  # noqa: E402
from src.db import fauna  # noqa: E402
from src.db import plants as db  # noqa: E402
from src.project_store import plant_feature  # noqa: E402
from src.scene_contract import build_scene, standing_plants  # noqa: E402
from src.scene_wildlife import support_by_taxon, wildlife_for_scene  # noqa: E402

_LAT, _LNG = 53.5, -113.5
_M = 111320.0
#: In this design every kind stands to year 15 and one is gone by year 20;
#: year 10 has the same kinds as year 5 in other numbers, and year 15 also
#: lists them in another order. A moment of each season and one of night.
_YEARS = (0, 5, 10, 15, 20)
_MOMENTS = ((7, 13), (1, 13), (4, 13), (9, 13), (7, 23))


def _design() -> dict:
    """Spruce and aspen with sun-loving wildflowers round and under them, one
    kind of them close beside the spruces and nowhere else: by year 10 some
    are shaded out, and by year 20 every one of that kind, so the years bring
    the same kinds in other numbers and then fewer kinds."""
    rows = {p["scientific_name"]: p for p in db.get_all_plants()}
    trees = (rows["Picea glauca"], rows["Populus tremuloides"])
    forbs = sorted((p for p in rows.values()
                    if (p.get("plant_type") or "").lower() == "wildflower"
                    and p.get("sun_requirement") == "full_sun"),
                   key=lambda p: p["id"])[:4]
    rnd = random.Random(7)
    feats = []

    def place(row, east, north):
        lat = _LAT + north / _M
        lng = _LNG + east / (_M * math.cos(math.radians(_LAT)))
        feats.append(plant_feature({"plant_id": row["id"],
                                    "common_name": row["common_name"],
                                    "lat": lat, "lng": lng}))
    for k, (east, north) in enumerate(((-8, 0), (0, 5), (8, -2))):
        place(trees[k % 2], east, north)
        for i in range(20):
            close = k % 2 == 0 and i < 5
            a = rnd.uniform(0, 2 * math.pi)
            r = rnd.uniform(*((0.3, 1.0) if close else (0.5, 4.0)))
            place(forbs[0] if close else rnd.choice(forbs[1:]),
                  east + r * math.cos(a), north + r * math.sin(a))
    return {"type": "FeatureCollection", "properties": {"site_config": {}},
            "features": feats}


def _scenes(project) -> list:
    memo = {}
    return [build_scene(project, year=y,
                        when=datetime(2026, m, 15, h), memo=memo, wind=False)
            for y in _YEARS for m, h in _MOMENTS]


def _pids(scene) -> list:
    return [p["plant_id"] for p in standing_plants(scene) if p.get("plant_id")]


def _records(scene):
    o = scene.get("origin") or {}
    return feeds.yard_records(o.get("lat"), o.get("lng"))


def _plain(value):
    """``value`` with every set in one order, to compare two answers: two
    equal sets need not list their members in the same order."""
    if isinstance(value, dict):
        return sorted((repr(k), _plain(v)) for k, v in value.items())
    if isinstance(value, (set, frozenset)):
        return sorted((_plain(v) for v in value), key=repr)
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def _same(a, b) -> bool:
    return _plain(a) == _plain(b)


class TheWindowsAnswers(unittest.TestCase):
    """The readers over a design's years, as the window pushes them."""

    @classmethod
    def setUpClass(cls):
        cls.scenes = _scenes(_design())
        kinds = {frozenset(_pids(s)) for s in cls.scenes}
        assert len(kinds) >= 2, "the design must lose a kind over the years"

    def _pushed(self, reads):
        """What the window sends for each scene: the creatures, the support
        and the drawer (its memo as the window keeps it)."""
        memo, out = {}, []
        for sc in self.scenes:
            if reads is None:
                support = support_by_taxon(_pids(sc))
                wild = wildlife_for_scene(sc)
                drawer = garden_list.build(sc, records=_records(sc), memo=memo)
            else:
                support = reads.support_by_taxon(_pids(sc))
                wild = wildlife_for_scene(sc, reads=reads)
                drawer = garden_list.build(sc, records=_records(sc),
                                           memo=memo, reads=reads)
            out.append((wild, support, drawer))
        return out

    def test_the_same_answers_with_a_reads_as_without(self):
        fresh = self._pushed(None)
        kept = self._pushed(catalogue_reads.Reads())
        self.assertTrue(any(w for w, _s, _d in fresh), "no creature at all")
        self.assertTrue(any(d.get("recorded") for _w, _s, d in fresh),
                        "no animal named in the drawer")
        for i, (a, b) in enumerate(zip(fresh, kept)):
            self.assertTrue(_same(a, b), f"scene {i} differs with a Reads")

    def test_every_answer_kept_is_a_fresh_reads(self):
        """After every push: the readers changed nothing they were handed
        (an answer is shared), and nothing kept is stale."""
        reads = catalogue_reads.Reads()
        self._pushed(reads)
        self._pushed(reads)                 # and again, all from what is kept
        asked = {kind: len(store) for kind, store in reads._kept.items()}
        self.assertEqual(
            set(asked), {"fauna_for_plants", "support_by_taxon", "plant_months",
                         "animal_seasons", "lep_activity_seasons",
                         "bee_morphology", "lep_morphology", "bird_morphology",
                         "lep_kinds", "plant_food", "animals_fed",
                         "_plant_rows"})
        fresh = catalogue_reads.FRESH
        for kind, store in reads._kept.items():
            ask = getattr(fresh, kind.lstrip("_"))   # _plant_rows: plant_rows
            for args, value in store.items():
                self.assertTrue(_same(value, ask(*args)),
                                f"{kind}{args[:1]} is not what a fresh read gives")

    def test_a_push_while_the_same_kinds_stand_opens_no_database(self):
        """Year 0's other moments, and the drawer built again without its
        memo: every question the push asks is one already answered."""
        reads = catalogue_reads.Reads()
        first = self.scenes[0]
        records = _records(first)
        wildlife_for_scene(first, reads=reads)
        garden_list.build(first, records=records, reads=reads)
        reads.support_by_taxon(_pids(first))
        same = self.scenes[1:len(_MOMENTS)]
        self.assertEqual({frozenset(_pids(s)) for s in same},
                         {frozenset(_pids(first))})
        with mock.patch("sqlite3.connect",
                        side_effect=AssertionError("the database opened")):
            for sc in same:
                wildlife_for_scene(sc, reads=reads)
                garden_list.build(sc, records=records, reads=reads)
                reads.support_by_taxon(_pids(sc))


class TheStore(unittest.TestCase):
    """``catalogue_reads.Reads``' own rules."""

    def setUp(self):
        self.ids = [r[0] for r in db.get_connection().execute(
            "SELECT DISTINCT plant_id FROM plant_fauna ORDER BY plant_id "
            "LIMIT 12")]

    def test_asked_once_and_the_same_object_back(self):
        reads = catalogue_reads.Reads()
        with mock.patch.object(fauna, "fauna_for_plants",
                               wraps=fauna.fauna_for_plants) as asked:
            a = reads.fauna_for_plants(self.ids[:3])
            b = reads.fauna_for_plants(self.ids[:3])
        self.assertIs(a, b)
        self.assertEqual(asked.call_count, 1)
        self.assertEqual(a, fauna.fauna_for_plants(self.ids[:3]))

    def test_the_order_of_the_ids_is_the_question_where_it_may_matter(self):
        """The animal rows come in the query's order for the ids in the order
        given, so another order is another question; where the function
        sorts the ids itself, or counts a set, it is the same question."""
        reads = catalogue_reads.Reads()
        ids = self.ids[:4]
        back = list(reversed(ids))
        self.assertIsNot(reads.fauna_for_plants(ids),
                         reads.fauna_for_plants(back))
        self.assertIsNot(reads.animals_fed(ids), reads.animals_fed(back))
        for ask in (reads.plant_months, reads.plant_food, reads.plant_rows,
                    reads.support_by_taxon):
            self.assertIs(ask(ids), ask(back + ids[:1]), ask.__name__)

    def test_an_empty_answer_is_asked_again(self):
        reads = catalogue_reads.Reads()
        with mock.patch.object(fauna, "fauna_for_plants",
                               return_value=[]) as asked:
            reads.fauna_for_plants([1])
            reads.fauna_for_plants([1])
        self.assertEqual(asked.call_count, 2)

    def test_a_question_with_its_own_connection_is_not_kept(self):
        reads = catalogue_reads.Reads()
        reads.plant_food(self.ids[:2], connect=db.get_connection)
        self.assertNotIn("plant_food", reads._kept)
        self.assertEqual(reads.plant_food(self.ids[:2], connect=db.get_connection),
                         feeds.plant_food(self.ids[:2]))

    def test_the_last_few_of_a_kind_are_kept(self):
        reads = catalogue_reads.Reads()
        n = catalogue_reads.KEPT
        sets = [[i] for i in self.ids[:n + 1]]
        first = reads.plant_months(sets[0])
        for s in sets[1:n]:
            reads.plant_months(s)
        self.assertIs(reads.plant_months(sets[0]), first, "asked: the latest")
        reads.plant_months(sets[n])               # one more: the oldest goes
        kept = reads._kept["plant_months"]
        self.assertEqual(len(kept), n)
        self.assertIn((tuple(sets[0]),), kept)
        self.assertNotIn((tuple(sets[1]),), kept)

    def test_a_moved_database_is_read_afresh(self):
        reads = catalogue_reads.Reads()
        a = reads.animal_seasons()
        with mock.patch.object(db, "_DB_PATH", db._DB_PATH + ".moved"), \
                mock.patch("src.what_it_feeds.animal_seasons",
                           return_value={1: frozenset({7})}):
            self.assertEqual(reads.animal_seasons(), {1: frozenset({7})})
        self.assertIsNot(reads.animal_seasons(), a, "and back: afresh again")

    def test_fresh_keeps_nothing(self):
        catalogue_reads.FRESH.fauna_for_plants(self.ids[:2])
        catalogue_reads.FRESH.animal_seasons()
        self.assertEqual(catalogue_reads.FRESH._kept, {})

    def test_the_drawers_animals_by_either_path(self):
        """``through_the_year.candidates`` asks the Reads it is given."""
        placed = [{"plant_id": i} for i in self.ids[:6] for _ in range(2)]
        reads = catalogue_reads.Reads()
        self.assertTrue(_same(through_the_year.candidates(placed, reads=reads),
                              through_the_year.candidates(placed)))
        self.assertIn("animals_fed", reads._kept)


def _qt_available():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        from PyQt6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
        return True
    except Exception:                                      # noqa: BLE001
        return False


@unittest.skipUnless(_qt_available(), "PyQt6/WebEngine not installed")
class TheWindow(unittest.TestCase):
    """The design's 3D window asks one Reads across its pushes."""

    @classmethod
    def setUpClass(cls):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        QApplication.setAttribute(
            Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        cls._app = qapp()

    def _window(self):
        class _Main:
            pass
        main = _Main()
        main._project = _design()
        from src.scene3d_window import Scene3DWindow
        with mock.patch.object(Scene3DWindow, "_start_terrain_fetch",
                               lambda self: None):
            win = Scene3DWindow(main)
        win._start_terrain_fetch = lambda: None
        win._start_photo_warm = lambda: None
        win.viewer.run_js = lambda js: None
        self.addCleanup(win.deleteLater)
        self.addCleanup(win.close)
        return win

    @staticmethod
    def _tick(win, slider, value):
        slider.blockSignals(True)
        slider.setValue(value)
        slider.blockSignals(False)
        win._push_scene()

    def test_a_tick_asks_the_catalogue_nothing_while_the_kinds_stand(self):
        """Opened, the window asks the catalogue; then the Season slider's
        ticks and a step to the tenth summer (the same kinds in other
        numbers, so the drawer is built again) are answered from what it
        kept: the creatures and the drawer by its Reads, the cards and the
        Fly door's list by their own keeping."""
        win = self._window()
        with mock.patch.object(fauna, "fauna_for_plants",
                               wraps=fauna.fauna_for_plants) as rows, \
                mock.patch.object(feeds, "animals_fed",
                                  wraps=feeds.animals_fed) as fed:
            win.refresh()
            opened = (rows.call_count, fed.call_count)
            for month in (4, 9, 1, 7):
                self._tick(win, win._month, month)
            drawers = list(win._garden_memo)
            self._tick(win, win._year, 10)
            self.assertNotIn(list(win._garden_memo)[-1], drawers,
                             "the drawer was not built again: too little tested")
            self.assertEqual((rows.call_count, fed.call_count), opened)
        self.assertGreater(min(opened), 0, "nothing asked when opened")
        self.assertIn("fauna_for_plants", win._reads._kept)
        self.assertIn("animals_fed", win._reads._kept)

    def test_opened_again_it_asks_afresh(self):
        win = self._window()
        win.refresh()
        first = win._reads
        self.assertTrue(first._kept, "the push asked nothing of it")
        win.refresh()
        self.assertIsNot(win._reads, first)


if __name__ == "__main__":
    unittest.main()
