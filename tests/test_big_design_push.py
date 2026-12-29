"""
tests/test_big_design_push.py — what the 3D window keeps between pushes, so
a big design's sliders answer sooner (V4.38, F340;
docs/plans/V4.38-the-planner-sees-the-lot.md).

On the example park (2,147 plants) a tick of the Season slider cost the
window about 0.27 s and a step of the Year slider from 10 to 15 about 0.6 s,
on the main thread. Most of a tick was 155 existing trees each opening the
database for its species; most of a long step was five years of the shade
simulation and the cards built again for every year, even one shown a moment
before. The owner's rule for F340 was that the answers must not change.
These tests hold it:

  * an existing tree's species is the row the database's query finds, read
    from the catalogue in memory without opening the database, and read
    again when the catalogue changes;
  * the years worked out while the window rests are the years a scene asks
    for: each scene the same with the work done ahead and without, the work
    not done twice, and the same work in pieces as at once;
  * the cards kept for the last few sets of plants shown (for the last few
    years until V4.45, F383), and *In this garden* for the last few years,
    are what a fresh build makes (the garden's in
    ``tests/test_garden_list.py``);
  * the window starts the work when its sliders rest, and stops it at a push
    and when it closes.

The park itself, timed, is ``tests/test_big_design_tick.py``'s (slow tier).
"""

import json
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

temp_db("big_design_push.db")

from src import existing_trees, scene_memo, walk_cards  # noqa: E402
from src.db import plants as db  # noqa: E402
from src.project_store import plant_feature  # noqa: E402
from src.scene_contract import build_scene  # noqa: E402

_WHEN = datetime(2026, 7, 15, 15)
_LAT, _LNG = 53.5, -113.5
_M = 111320.0                   # metres per degree of latitude
#: The Year slider's stops but Fully grown (``scene3d_ahead_flow.YEARS``,
#: which needs Qt to import).
_YEARS = (1, 2, 3, 4, 5, 7, 10, 15, 20)


def _ll(east: float, north: float) -> tuple:
    return (_LAT + north / _M,
            _LNG + east / (_M * math.cos(math.radians(_LAT))))


def _as_json(value) -> str:
    return json.dumps(value, sort_keys=True, default=repr)


def _query(name):
    """The catalogue row by the query ``plant_by_name`` made until V4.38."""
    conn = db.get_connection()
    try:
        row = conn.execute("SELECT id FROM plants WHERE scientific_name = ?",
                           (name,)).fetchone()
    finally:
        conn.close()
    return db.get_plant(row[0]) if row else None


def _tree(east, north, **props):
    lat, lng = _ll(east, north)
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": dict({"element_type": "existing_tree",
                                "height_m": 12.0, "canopy_radius_m": 3.0},
                               **props)}


def _shaded_design() -> dict:
    """Spruce and aspen with sun-loving wildflowers round and under them, a
    birch already there by name and a conifer nobody named: plants shaded
    out by year 20, and both kinds of existing tree. Looked up by scientific
    name, since ids change with a reseed."""
    rows = {p["scientific_name"]: p for p in db.get_all_plants()}
    trees = (rows["Picea glauca"], rows["Populus tremuloides"])
    forbs = sorted((p for p in rows.values()
                    if (p.get("plant_type") or "").lower() == "wildflower"
                    and p.get("sun_requirement") == "full_sun"),
                   key=lambda p: p["id"])[:4]
    rnd = random.Random(17)
    feats = []

    def place(row, east, north):
        lat, lng = _ll(east, north)
        feats.append(plant_feature({"plant_id": row["id"],
                                    "common_name": row["common_name"],
                                    "lat": lat, "lng": lng}))
    for k, (east, north) in enumerate(((-8, 0), (0, 5), (8, -2))):
        place(trees[k % 2], east, north)
        for _ in range(20):
            a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.5, 4.0)
            place(rnd.choice(forbs), east + r * math.cos(a),
                  north + r * math.sin(a))
    feats.append(_tree(12, 10, tree_species="Betula papyrifera",
                       tree_foliage="deciduous"))
    feats.append(_tree(-12, -10, tree_foliage="evergreen"))
    return {"type": "FeatureCollection", "properties": {"site_config": {}},
            "features": feats}


def _a_kind_that_goes() -> dict:
    """:func:`_shaded_design` with one plant that the shade takes after the
    fifteenth summer and by the twentieth made the only one of a fifth kind:
    every kind stands until year 20, when that one does not."""
    project = _shaded_design()
    fifth = sorted((p for p in db.get_all_plants()
                    if (p.get("plant_type") or "").lower() == "wildflower"
                    and p.get("sun_requirement") == "full_sun"),
                   key=lambda p: p["id"])[4]

    def gone(year):
        scene = build_scene(project, year=year, when=_WHEN, wind=False)
        return {i for i, p in enumerate(p for p in scene["plants"]
                                        if p.get("plant_id") is not None
                                        and not p.get("recruit"))
                if p.get("gone")}
    one = min(gone(20) - gone(15))
    placed = [f for f in project["features"]
              if f["properties"].get("plant_id") is not None]
    placed[one]["properties"].update(plant_id=fifth["id"],
                                     common_name=fifth["common_name"])
    return project


def _work(memo) -> int:
    """Every year worked out, in pieces as small as they come; how many."""
    pieces = 1
    while scene_memo.work_ahead(memo, _YEARS, 0.0):
        pieces += 1
    return pieces


def _done(memo) -> tuple:
    sim = memo["succession"][2]
    return (len(sim._shade_cache),
            sum(len(run) for run in sim._stress_cache.values()))


class AnExistingTreesSpecies(unittest.TestCase):
    """``existing_trees.plant_by_name``: the catalogue in memory, the
    query's answer."""

    def test_the_row_the_query_finds_for_every_name(self):
        names = {p["scientific_name"] for p in db.get_all_plants()}
        self.assertGreater(len(names), 300)
        for name in sorted(names):
            self.assertEqual(existing_trees.plant_by_name(name),
                             _query(name), name)

    def test_no_row_for_a_name_the_catalogue_has_not(self):
        for name in ("Picea nonesuch", "picea glauca", "", None):
            self.assertIsNone(existing_trees.plant_by_name(name), name)
        self.assertIsNotNone(existing_trees.plant_by_name("Picea glauca"))

    def test_the_database_is_not_opened(self):
        """What made a slider tick slow: one connection a tree a tick."""
        names = [n for n, _common, _fol in existing_trees.catalogue_trees()]
        self.assertIn("Picea glauca", names)
        existing_trees.plant_by_name("Picea glauca")
        with mock.patch.object(db, "get_connection",
                               side_effect=AssertionError("opened")):
            for name in names:
                self.assertIsNotNone(existing_trees.plant_by_name(name), name)

    def test_a_fresh_copy_every_time(self):
        """As ``get_plant``: a caller that writes on its row cannot change
        the next caller's."""
        row = existing_trees.plant_by_name("Picea glauca")
        row["common_name"] = "Changed"
        self.assertEqual(
            existing_trees.plant_by_name("Picea glauca")["common_name"],
            _query("Picea glauca")["common_name"])

    def test_a_changed_catalogue_is_read_again(self):
        conn = db.get_connection()
        try:
            conn.execute("UPDATE plants SET scientific_name = ? "
                         "WHERE scientific_name = ?",
                         ("Picea glauca renamed", "Picea glauca"))
            conn.commit()
        finally:
            conn.close()
        self.addCleanup(self._rename_back)
        db.invalidate_plant_cache()
        self.assertIsNone(existing_trees.plant_by_name("Picea glauca"))
        self.assertEqual(existing_trees.plant_by_name("Picea glauca renamed"),
                         _query("Picea glauca renamed"))

    @staticmethod
    def _rename_back():
        conn = db.get_connection()
        try:
            conn.execute("UPDATE plants SET scientific_name = ? "
                         "WHERE scientific_name = ?",
                         ("Picea glauca", "Picea glauca renamed"))
            conn.commit()
        finally:
            conn.close()
        db.invalidate_plant_cache()

    def test_of_two_rows_with_one_name_the_querys(self):
        conn = db.get_connection()
        try:
            conn.execute("INSERT INTO plants (common_name, scientific_name, "
                         "plant_type) VALUES ('A second spruce', "
                         "'Picea glauca', 'tree')")
            conn.commit()
        finally:
            conn.close()
        self.addCleanup(self._drop_second)
        db.invalidate_plant_cache()
        got = existing_trees.plant_by_name("Picea glauca")
        self.assertEqual(got, _query("Picea glauca"))
        self.assertEqual(got["common_name"], "White Spruce")

    @staticmethod
    def _drop_second():
        conn = db.get_connection()
        try:
            conn.execute("DELETE FROM plants WHERE common_name = "
                         "'A second spruce'")
            conn.commit()
        finally:
            conn.close()
        db.invalidate_plant_cache()


class TheYearsAhead(unittest.TestCase):
    """``scene_memo.work_ahead`` on a design small enough for every run."""

    @classmethod
    def setUpClass(cls):
        cls.project = _shaded_design()

    def _opened(self) -> dict:
        """The window's memo after its first scene, the fifth summer."""
        memo = {}
        build_scene(self.project, year=5, when=_WHEN, memo=memo, wind=False)
        return memo

    def test_each_year_is_the_scene_it_would_have_been(self):
        memo = self._opened()
        self.assertGreater(_work(memo), len(_YEARS), "not done in pieces")
        for year in _YEARS + (0,):
            done = _done(memo)
            ahead = build_scene(self.project, year=year, when=_WHEN,
                                memo=memo, wind=False)
            self.assertEqual(_done(memo), done,
                             f"year {year} was worked out again")
            fresh = build_scene(self.project, year=year, when=_WHEN,
                                memo={}, wind=False)
            self.assertEqual(_as_json(ahead), _as_json(fresh), f"year {year}")
        at_20 = build_scene(self.project, year=20, when=_WHEN, wind=False)
        self.assertTrue(any(p.get("gone") == "shade" for p in at_20["plants"]),
                        "nothing shaded out by year 20: too little tested")
        self.assertTrue(at_20["timeline_notes"], "no notes to compare")

    def test_in_pieces_or_at_once_the_same_work(self):
        pieces, once = self._opened(), self._opened()
        _work(pieces)
        self.assertFalse(scene_memo.work_ahead(once, _YEARS, 60.0))
        a, b = pieces["succession"][2], once["succession"][2]
        self.assertEqual(a._shade_cache, b._shade_cache)
        self.assertEqual(a._stress_cache, b._stress_cache)

    def test_a_piece_ends_when_its_time_is_up(self):
        memo = self._opened()
        self.assertTrue(scene_memo.work_ahead(memo, _YEARS, 0.0))
        self.assertEqual(memo["ahead"][2:], [0, 16])
        self.assertTrue(scene_memo.work_ahead(memo, _YEARS, 0.0))
        self.assertEqual(memo["ahead"][2:], [0, 32], "it began again")

    def test_an_edited_design_begins_again(self):
        memo = self._opened()
        _work(memo)
        self.assertFalse(scene_memo.work_ahead(memo, _YEARS, 0.0))
        edited = json.loads(json.dumps(self.project))
        edited["features"].pop(1)
        build_scene(edited, year=5, when=_WHEN, memo=memo, wind=False)
        self.assertTrue(scene_memo.work_ahead(memo, _YEARS, 0.0))
        self.assertIs(memo["ahead"][0], memo["succession"][2])

    def test_nothing_to_work_on(self):
        self.assertFalse(scene_memo.work_ahead(None, _YEARS))
        self.assertFalse(scene_memo.work_ahead({}, _YEARS))
        memo = {}
        build_scene({"type": "FeatureCollection", "features": []}, year=5,
                    when=_WHEN, memo=memo, wind=False)
        self.assertFalse(scene_memo.work_ahead(memo, _YEARS))


class TheCardsKept(unittest.TestCase):
    """``walk_cards.kept``: the last few sets of cards, by their key."""

    def test_a_key_seen_again_builds_nothing(self):
        store, built = {}, []

        def make(name):
            def build():
                built.append(name)
                return {"plants": {"1": name}}
            return build
        a = walk_cards.kept(store, "a", make("a"))
        walk_cards.kept(store, "b", make("b"))
        self.assertIs(walk_cards.kept(store, "a", make("a again")), a)
        self.assertEqual(built, ["a", "b"])
        self.assertEqual(list(store), ["b", "a"], "the newest last")

    def test_the_oldest_let_go(self):
        store = {}
        for k in range(walk_cards.KEPT + 2):
            walk_cards.kept(store, k, lambda k=k: {"plants": {"1": k}})
        self.assertEqual(list(store),
                         list(range(2, walk_cards.KEPT + 2)))

    def test_an_empty_build_is_not_kept(self):
        """It is tried again at the next push, as before V4.38."""
        store = {}
        self.assertEqual(walk_cards.kept(store, "a", dict), {})
        self.assertEqual(store, {})


def _qt_available() -> bool:
    try:
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        return True
    except Exception:                                      # noqa: BLE001
        return False


@unittest.skipUnless(_qt_available(), "PyQt6/WebEngine not installed")
class TheWindow(unittest.TestCase):
    """The design's 3D window: the work when it rests, the cards it keeps."""

    @classmethod
    def setUpClass(cls):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        QApplication.setAttribute(
            Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        cls._app = qapp()

    def _window(self, project=None):
        class _Main:
            pass
        main = _Main()
        main._project = project or _shaded_design()
        from src.scene3d_window import Scene3DWindow
        with mock.patch.object(Scene3DWindow, "_start_terrain_fetch",
                               lambda self: None):
            win = Scene3DWindow(main)
        win._start_terrain_fetch = lambda: None
        win._start_photo_warm = lambda: None
        captured = []
        win.viewer.run_js = lambda js: captured.append(js)
        self.addCleanup(win.deleteLater)
        self.addCleanup(win.close)
        return win, captured

    @staticmethod
    def _tick(win, slider, value):
        """A slider moved and its scene pushed, without the push throttle."""
        slider.blockSignals(True)
        slider.setValue(value)
        slider.blockSignals(False)
        win._push_scene()

    def test_the_years_are_worked_out_once_it_rests(self):
        """Beside the window since V4.86 (``scene3d_make_flow``)."""
        from src import scene3d_ahead_flow as ahead_flow
        from src import scene3d_make_flow as make_flow
        self.assertEqual(ahead_flow.YEARS, _YEARS)
        win, _captured = self._window()
        win._push_scene()
        win.viewer.bridge.sceneShown()          # (what is next waits for the page's word, V4.88)
        rest, before = win._ahead_timers[0], _done(win._memo)
        self.assertTrue(rest.isActive())
        rest.timeout.emit()                     # the sliders have rested
        win._maker.finish(make_flow.AHEAD)
        done = _done(win._memo)
        self.assertNotEqual(done, before, "nothing was worked out")
        self.assertFalse(scene_memo.work_ahead(win._memo, _YEARS),
                         "it never finished")
        self._tick(win, win._year, 20)
        self.assertEqual(_done(win._memo), done, "year 20 worked out again")

    def test_a_push_stops_it_and_rests_again(self):
        win, _captured = self._window()
        win._push_scene()
        win.viewer.bridge.sceneShown()
        rest = win._ahead_timers[0]
        rest.stop()
        rest.timeout.emit()
        self.assertTrue(win._ahead_todo)
        turn = win._ahead_turn
        self._tick(win, win._month, 4)
        self.assertEqual(win._ahead_todo, [])
        self.assertNotEqual(win._ahead_turn, turn,
                            "what was in hand is still somebody's")
        self.assertTrue(rest.isActive())

    def test_closing_the_window_stops_it(self):
        win, _captured = self._window()
        win._push_scene()
        rest, work = win._ahead_timers
        rest.timeout.emit()
        win.close()
        self.assertFalse(rest.isActive() or work.isActive())

    def test_plants_shown_a_moment_ago_build_no_cards(self):
        """The cards follow the plants standing, not the year (V4.45, F383):
        in this design every kind stands until year 20, when the only one of
        its kind has died in the shade."""
        from src import scene3d_make_flow as make_flow
        win, captured = self._window(_a_kind_that_goes())
        built = []

        def build(scene, **_kw):
            built.append(int(scene.get("year") or 0))
            return {"plants": {"1": {"name": "x"}}, "fauna": {}}

        def sent():
            return sum("permaSetDossier(" in js for js in captured)
        with mock.patch("src.walk_cards.build", side_effect=build):
            win.refresh()
            for year in (10, 15, 7):
                self._tick(win, win._year, year)
            self.assertEqual((built, sent()), ([5], 1),
                             "the same kinds stand: one set, sent once")
            for year in (20, 10, 20, 5):
                self._tick(win, win._year, year)
            self.assertEqual(built, [5, 20])
            self.assertEqual(sent(), 5, "the viewer holds one set: each sent")
            win._on_photos_warmed()              # a photo: every card anew
            win._maker.finish(make_flow.FOLLOWS)
            self._tick(win, win._year, 20)
            self.assertEqual(built, [5, 20, 5, 20])
            win.refresh()                        # opened again: anew too
            self.assertEqual(built[-1], 20)
            self.assertEqual(len(built), 5)


if __name__ == "__main__":
    unittest.main()
