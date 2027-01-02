"""
tests/test_delete_clicked.py — *Delete* takes away the one thing that was
clicked last (V5.48, F589).

A bed clicked on the map shows its corners, and a person who draws on computers
presses *Delete* first. Until V5.48 that did nothing: the key took only what
*Select* or a Shift-click had picked. Run against V5.45, the map's half below
fails for every kind but a fence and a note, which a click picked already.

Three parts. **The map**, in the real page in headless Chromium
(``html/clicked_probe.html``): each thing of a small yard is clicked, with a
steady hand and with one that slips by two pixels, and *Delete* is pressed.
**The design**: what the page then tells Python takes that one thing out, in one
undo step, and the status line says what went. **What stays**: a click and
*Delete* leave what marks what is really there, and the app says so.
"""

import json
import os
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
temp_db()

from src import clicked_thing, yard_kinds as yk  # noqa: E402
from tests.test_scene3d_render import _find_chromium  # noqa: E402

try:
    from PyQt6.QtCore import QCoreApplication  # noqa: F401
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

# The probe's yard: a metre or so to a tenth of D.
LAT, LNG, D = 53.5461, -113.4938, 0.0001


def _at(n, e):
    return LAT + n * D, LNG + e * D


def _plant(pid, n, e):
    lat, lng = _at(n, e)
    return {"plants": [{"plantId": pid, "lat": lat, "lng": lng}]}


def _object(sid, n, e):
    return {"structures": [[sid, *_at(n, e)]]}


#: What goes when it is clicked, and what Python is told of it. A plant is told
#: alone: two of these stand in a row, one in a community and two in a plan.
GOES = {
    "bed": {"shapes": ["bed"]}, "bench": _object("bench", -0.4, -4),
    "fence": {"lines": ["fence"]}, "measure": {"measurements": ["measure"]},
    "note": {"notes": ["note"]}, "apple": _object("existing_tree", -1.6, -1.6),
    "loose": _plant(7, -0.7, 2.4), "row1": _plant(8, -0.6, 0.4),
    "com1": _plant(9, -0.6, -2.4), "plan1": _plant(9, 1.4, -3.5),
    "plan3": _plant(10, -2.0, -3.2),
}

#: What marks what is really there, and how the page names it to Python.
STAYS = {
    "house": ("shape", "house"), "drive": ("shape", "drive"),
    "walk": ("shape", "walk"), "wild": ("shape", "wild"),
    "tree": ("structure", "existing_tree"),
    "mark": ("structure", "existing_building"), "outline": ("boundary", "outline"),
}


def _plain(told):
    """What Python was told of one *Delete*: the kinds it names, without the
    marker's own id (made new each time the page draws), to seven places."""
    out = {k: v for k, v in told.items() if v and k != "clicked"}
    if "structures" in out:
        out["structures"] = [[s[1], round(s[2], 7), round(s[3], 7)]
                             for s in out["structures"]]
    for p in out.get("plants", []):
        p.update(lat=round(p["lat"], 7), lng=round(p["lng"], 7))
    return out


@unittest.skipIf(_find_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class OnTheMap(unittest.TestCase):
    m = None

    @classmethod
    def setUpClass(cls):
        from tests.test_boundary_press import _run_probe
        cls.m = _run_probe("clicked_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    def _each(self, keys, check):
        """``check(key, what the page said of it)``, for both hands."""
        for key in keys:
            for hand in ("steady", "slips"):
                with self.subTest(clicked=key, hand=hand):
                    check(key, self.m["each"][key][hand])

    def test_what_was_clicked_goes_and_nothing_else(self):
        def check(key, got):
            self.assertEqual(got["gone"], [key])
            self.assertEqual(got["again"], [], "a second Delete took more")
        self._each(GOES, check)

    def test_python_is_told_once_what_it_was(self):
        """In the one call a selection's Delete makes, so it is one undo step,
        and marked as a click's, so the app says what went."""
        def check(key, got):
            self.assertEqual(len(got["told"]), 1)
            self.assertEqual(got["others"], [])
            self.assertIs(got["told"][0].get("clicked"), True)
            self.assertEqual(_plain(got["told"][0]),
                             _plain(json.loads(_in_payload(GOES[key]))))
        self._each(GOES, check)

    def test_it_shows_that_it_was_clicked(self):
        """What Delete would take can be seen: a bed's corners, a plant lit, a
        tree in the hand, and all the rest picked, with the badge that says so."""
        def check(key, got):
            s = got["shows"]
            if key == "bed":
                self.assertEqual(s["corners"], "bed")
            elif key == "apple":
                self.assertEqual(s["hand"], "apple")
            elif key in ("loose", "row1", "com1", "plan1", "plan3"):
                self.assertEqual(s["plant"], key)
            else:
                self.assertEqual((len(s["picked"]), s["badge"]), (1, True))
            self.assertIs(s["offered"], True, "Edit › Delete is greyed out")
        self._each(GOES, check)

    def test_what_marks_what_is_there_stays(self):
        """Its right-click takes it off the map. Python is told which it is, and
        says why nothing went; Edit › Delete is not offered for it."""
        def check(key, got):
            self.assertEqual((got["gone"], got["again"]), ([], []))
            told = [t["stays"] for t in got["told"]]
            self.assertEqual(len(told), 1)
            kind, name = STAYS[key]
            self.assertEqual(told[0]["kind"], kind)
            self.assertIn(name, (told[0].get("shapeId"), told[0].get("structId"),
                                 told[0].get("boundaryId")))
            self.assertFalse(got["shows"]["offered"])
        self._each(STAYS, check)

    def test_what_shows_nothing_says_nothing(self):
        """Open ground outside the outline, and a door, which is its wall's."""
        self._each(("door", "ground"), lambda _key, got: self.assertEqual(
            (got["gone"], got["told"], got["others"]), ([], [], [])))

    def test_backspace_is_the_same_key(self):
        """What a Mac calls delete. The page takes it while it has the focus."""
        self.assertEqual(self.m["backspace"], {
            "bed": ["bed"], "bench": ["bench"], "loose": ["loose"], "house": []})

    def test_only_the_last_click_counts(self):
        """Until V5.48 a fence stayed picked when a bed was clicked after it,
        and Delete took the fence."""
        for pair, got in self.m["last"].items():
            with self.subTest(pair=pair):
                last = pair.split(" then ")[1]
                self.assertEqual(got["gone"], [last] if last in GOES else [])
                self.assertEqual(got["shows"]["offered"], last in GOES)

    def test_what_lets_go_of_it(self):
        """Escape, a tool taken up (and put down again), the pin on its way or
        just dropped there, a menu open, the map drawn again, and a View switch
        that hides it: nothing goes that no longer shows it was clicked."""
        for how, got in self.m["let_go"].items():
            for key, gone in (got.items() if isinstance(got, dict) else [("", got)]):
                with self.subTest(how=how, clicked=key):
                    self.assertEqual(gone, [])

    def test_what_is_picked_goes_as_it_always_did(self):
        picked = self.m["picked"]
        self.assertEqual(sorted(picked["shows"]["picked"]), ["plant", "structure"])
        for got, want in ((picked, ["bench", "loose"]), (self.m["box"], ["fence"])):
            self.assertEqual(got["first"]["gone"], want)
            self.assertNotIn("clicked", got["first"]["told"][0],
                             "the app would say of it what it says of a click")
        self.assertEqual(picked["then"], ["bed"], "its corners are still out")
        # And a click before Shift picked something is no longer the last one.
        after = self.m["picked_after"]
        self.assertEqual((after["shows"]["corners"], after["first"]["gone"],
                          after["then"]), ("bed", ["loose"], []))

    def test_shift_adds_to_what_a_click_picked(self):
        """An object too, as the guide says of anything: until V5.48 a
        Shift-click on one did nothing."""
        got = self.m["clicked_and_shift"]
        self.assertEqual((got["shows"]["picked"], got["gone"]),
                         (["line", "structure"], ["bench", "fence"]))
        self.assertEqual(self.m["clicked_and_shift_tree"]["gone"], ["fence"])

    def test_taking_a_kind_away_that_is_not_here_takes_nothing(self):
        """Design › Planted picks a kind on the map and deletes what is picked:
        with none of it there, the bed that was clicked stays."""
        self.assertEqual(self.m["none_of_a_kind"], [])

    def test_a_kind_the_catalogue_has_lost_is_picked_by_its_name(self):
        """Every one of those is number 0 on the map (F430): *Remove all* on
        one kind's row had taken the others with it."""
        got = self.m["lost_kind"]
        self.assertEqual(got["gone"], ["susan1", "susan2"])
        self.assertEqual([p["plantId"] for p in got["told"][0]["plants"]], [0, 0])

    def test_a_drag_is_not_a_click(self):
        self.assertEqual((self.m["dragged"]["shows"]["picked"],
                          self.m["dragged"]["gone"]), ([], []))

    def test_it_goes_from_where_it_was_dragged_to(self):
        """Python finds an object by where it stands."""
        got = self.m["clicked_and_dragged"]
        self.assertEqual(got["gone"], ["bench"])
        self.assertEqual(got["told"][0][2:], got["at"])
        self.assertGreater(abs(got["at"][1] - got["from"][1]), 1e-5)
        self.assertEqual(self.m["bed_dragged"]["gone"], ["bed"])
        got = self.m["plant_dragged"]                  # and a plant the same way
        self.assertEqual(got["gone"], ["plan1"])
        self.assertEqual([got["told"][0]["lat"], got["told"][0]["lng"]], got["at"])
        self.assertGreater(abs(got["at"][1] - got["from"][1]), 1e-5)

    def test_a_fence_with_its_corners_out(self):
        self.assertEqual(self.m["fence_corners"], {"handles": 2, "gone": ["fence"]})

    def test_a_picked_object_looks_picked(self):
        """Yellow, as all that is picked is; it was only drawn heavier."""
        self.assertEqual(self.m["inks"]["clicked"]["color"], "#fdd835")
        self.assertEqual(self.m["inks"]["before"], self.m["inks"]["after"])


# ── The design ──────────────────────────────────────────────────────────────

def _ring(s, w, n, e):
    return [[lng, lat] for lat, lng in
            (_at(s, w), _at(s, e), _at(n, e), _at(n, w), _at(s, w))]


def _area(key, sid, box, label="", **options):
    props = dict(yk.drawn_props(key, **options), shape_id=sid, label=label)
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Polygon", "coordinates": [_ring(*box)]}}


def _point(n, e, **props):
    lat, lng = _at(n, e)
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Point", "coordinates": [lng, lat]}}


def _yard():
    """The probe's yard as a design holds it."""
    from src.measurements import measurement_feature
    names = {7: "Yarrow", 8: "Harebell", 9: "Wild Bergamot", 10: "Smooth Aster"}
    feats = [
        {"type": "Feature", "properties": {"element_type": "property_boundary",
                                           "boundary_id": "outline"},
         "geometry": {"type": "Polygon", "coordinates": [_ring(-3, -6, 3, 6)]}},
        _area("bed", "bed", (0.6, -5, 2.2, -2)),
        _area("building", "house", (0.6, 0, 2.2, 2.6), building="house",
              label="Aunt's place"),
        _area("driveway", "drive", (0.6, 3.2, 2.2, 4.2)),
        _area("path", "walk", (0.6, 4.6, 2.2, 5.2), surface="concrete"),
        _area("remnant", "wild", (-2.9, 4, -2.3, 5.6)),
        _point(-0.4, -4, element_type="structure", struct_id="bench", name="Bench"),
        _point(-1.6, 3, element_type="existing_tree", struct_id="existing_tree",
               label="Elm", height_m=9.0, canopy_radius_m=2.0),
        _point(-1.6, -1.6, element_type="existing_tree", struct_id="existing_tree",
               label="Apple tree", to_plant=True, height_m=4.0, canopy_radius_m=1.5),
        _point(-1.0, -5, element_type="annotation", annotation_id="note",
               text="Keep clear"),
        measurement_feature("measure", [_at(-0.2, 2), _at(-0.2, 4.6)]),
        {"type": "Feature", "properties": dict(yk.drawn_props("fence"),
                                               hedge_id="fence"),
         "geometry": {"type": "LineString", "coordinates": [
             list(reversed(_at(-2.4, -5))), list(reversed(_at(-2.4, 3)))]}},
    ]
    from src.project_store import plant_feature
    for pid, n, e, group in ((7, -0.7, 2.4, "one"), (8, -0.6, 0.4, "row"),
                             (8, -0.6, 1.0, "row"), (9, -0.6, -2.4, "com"),
                             (10, -0.6, -1.8, "com"), (9, 1.4, -3.5, "plan"),
                             (10, 1.0, -4.3, "plan"), (10, -2.0, -3.2, "plan")):
        lat, lng = _at(n, e)
        feats.append(plant_feature({"plant_id": pid, "common_name": names[pid],
                                    "lat": lat, "lng": lng,
                                    "placement_group_id": group,
                                    "feature_id": f"pf_{pid}_{n}_{e}"}))
    return feats


def _in_payload(told, **more):
    """``told`` as the page sends it, every kind in it and a marker's id first."""
    out = {"plants": [], "boundaries": [], "structures": [], "shapes": [],
           "measurements": [], "sunpath": False, **told, **more}
    out["structures"] = [["struct_1", *s] for s in out["structures"]]
    return json.dumps(out)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class InTheDesign(unittest.TestCase):
    """Through the real handler and the real undo, the map's redraw stubbed."""

    #: What the status line calls each.
    CALLED = {"bed": "Bed", "bench": "Bench", "fence": "Fence",
              "measure": "Measurement", "note": "Note", "apple": "Apple tree",
              "loose": "Yarrow", "row1": "Harebell", "com1": "Wild Bergamot",
              "plan1": "Wild Bergamot", "plan3": "Smooth Aster"}

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def setUp(self):
        import src.controllers.persistence as pmod
        from src.controllers.map_events import MapEventRouter
        from src.project_store import ProjectStore
        store = ProjectStore()
        store.project["features"] += _yard()
        store.rebuild_index()
        self.said = []
        bar = SimpleNamespace(showMessage=lambda words, *_ms: self.said.append(words))
        main = self.main = SimpleNamespace(
            AUTOSAVE_INTERVAL_MS=300000, _store=store, _project=store.project,
            _placed_plants=store.placed_plants, _modified=False, _undo_stack=[],
            _redo_stack=[], _max_undo=50, _act_undo=mock.Mock(), _act_redo=mock.Mock(),
            toolbar=None, map_widget=mock.Mock(), site_panel=mock.Mock(),
            plant_panel=mock.Mock(), statusBar=lambda: bar, windowTitle=lambda: "t",
            setWindowTitle=lambda _t: None, _sync_planning_panel=lambda: None,
            _set_mode_label=lambda *_a: None)
        ctl = self.ctl = pmod.PersistenceController(main)
        ctl.render_project_to_map = lambda **_k: None
        ctl._apply_view_state = lambda _v: None
        main._persistence = ctl
        main._mark_modified, main._push_undo = ctl._mark_modified, ctl._push_undo
        self.router = MapEventRouter(main)

    def _features(self):
        return json.loads(json.dumps(self.main._project["features"]))

    def test_one_thing_goes_in_one_step_and_undo_brings_it_back(self):
        for key, told in GOES.items():
            with self.subTest(clicked=key):
                self.setUp()
                before = self._features()
                self.router._on_selection_deleted(_in_payload(told, clicked=True))
                after = self._features()
                self.assertEqual(len(after), len(before) - 1)
                self.assertTrue(all(f in before for f in after))
                self.assertEqual(self.said, [
                    f"{self.CALLED[key]} removed. Ctrl+Z brings it back."])
                self.assertEqual(len(self.main._undo_stack), 1)
                self.ctl._do_undo()
                self.assertEqual(self._features(), before)
                self.assertEqual(self.main._store.check_consistency(), [])

    def test_what_was_picked_goes_without_a_word_as_it_did(self):
        self.router._on_selection_deleted(_in_payload({"shapes": ["bed"]}))
        self.assertEqual(self.said, [])
        self.assertEqual(len(self.main._undo_stack), 1)

    def test_what_stays_changes_nothing_and_says_why(self):
        """By what it is, never by a name on it: "Aunt's place stays" is not
        what a person needs to hear."""
        words = {"house": "house", "drive": "driveway", "walk": "path",
                 "wild": "wild ground", "tree": "tree", "mark": "building",
                 "outline": "outline"}
        for key, (kind, name) in STAYS.items():
            with self.subTest(clicked=key):
                self.setUp()
                before = self._features()
                item = {"kind": kind, {"shape": "shapeId", "structure": "structId",
                                       "boundary": "boundaryId"}[kind]: name}
                self.router._on_selection_deleted(json.dumps({"stays": item}))
                self.assertEqual(self.said, [
                    f"The {words[key]} stays: it marks what is really there. "
                    "Right-click it to remove it."])
                self.assertEqual(self._features(), before)
                self.assertEqual(self.main._undo_stack, [])

    def test_a_payload_that_names_nothing_here_says_nothing(self):
        for bad in ({"stays": {"kind": "shape", "shapeId": "gone"}},
                    {"stays": "house"}, {"stays": {}}, {"clicked": True}):
            self.router._on_selection_deleted(json.dumps(bad))
        self.assertEqual((self.said, self.main._undo_stack), ([], []))


class WhatItIsCalled(unittest.TestCase):

    def _name(self, **props):
        return clicked_thing.name_of({"properties": props})

    def test_by_its_name_if_it_has_one(self):
        bed = yk.drawn_props("bed")
        self.assertEqual(self._name(**bed), "Bed")
        self.assertEqual(self._name(**dict(bed, label="Front bed")), "Front bed")
        self.assertEqual(len(self._name(**dict(bed, label="x" * 500))), 60)
        self.assertEqual(self._name(**yk.drawn_props("bed", raised_cm=40)), "Raised bed")
        self.assertEqual(self._name(element_type="structure", struct_id="bench"), "Bench")
        self.assertEqual(self._name(element_type="structure", struct_id="no such"),
                         "Object")

    def test_every_kind_has_words(self):
        """And none a sentence breaks on: no colon, no comma, no bracket."""
        for kind in yk.KINDS:
            props = ({"element_type": "structure", "struct_id": kind.struct_ids[0]}
                     if kind.verb == yk.OBJECT else yk.drawn_props(kind.key))
            with self.subTest(kind=kind.key):
                words = clicked_thing.words_of({"properties": props})
                self.assertRegex(words, r"^[A-Z][a-z]+( [a-z]+)*$")

    def test_what_a_scan_or_an_older_copy_named(self):
        for props, want in (
                ({"shape_type": "Building (OSM)", "label": "Building (OSM)"}, "Building"),
                ({"shape_type": "Imported footprint"}, "Building"),
                ({"shape_type": "Tree canopy", "caster_kind": "tree"}, "Tree")):
            self.assertEqual(clicked_thing.words_of({"properties": dict(
                props, element_type="canopy_footprint", height_m=5.0)}), want)


class WhatStays(unittest.TestCase):
    """The rule for a drawn area, and that the map is handed it."""

    def test_each_kind(self):
        """What the Yard list has under Already here, and wild ground to keep."""
        stays = {k.key for k in yk.KINDS if k.verb == yk.AREA
                 and clicked_thing.stays({"properties": yk.drawn_props(k.key)})}
        self.assertEqual(stays, {"building", "driveway", "remnant"})

    def test_height_and_where_it_came_from(self):
        path = yk.drawn_props("path", surface="concrete")
        for more, want in (({}, False), ({"source": "scan"}, True),
                           ({"source": "osm"}, True), ({"source": "example"}, False),
                           ({"height_m": 2.5}, True), ({"height_m": None}, False)):
            self.assertIs(clicked_thing.stays({"properties": dict(path, **more)}),
                          want, more)
        gravel = yk.drawn_props("path", surface="gravel", depth_cm=10)
        self.assertFalse(clicked_thing.stays({"properties": gravel}))
        self.assertTrue(clicked_thing.stays({"properties": dict(gravel, depth_cm=0)}),
                        "a person said it is there already")
        for props in (yk.drawn_props("bed", raised_cm=90),
                      yk.drawn_props("deck", deck_cm=100)):
            self.assertFalse(clicked_thing.stays({"properties": props}),
                             "a bed or a deck that is raised was built by somebody")

    def test_the_map_is_told_of_each_area(self):
        from src.project import feature_to_shape
        for f in _yard():
            shape = feature_to_shape(f) if "shape_id" in f["properties"] else None
            if shape is not None:
                self.assertIs(shape["stays"], shape["shape_id"] in (
                    "house", "drive", "wild"), shape["shape_id"])

    @unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
    def test_the_map_is_told_while_one_is_drawn(self):
        """The Yard list hands the tool the same answer, or a driveway could go
        by a click until the design was next opened."""
        from src.db.plants import init_db
        from src.yard_palette import YardPalette
        init_db()
        app = qapp()                                   # held, or Qt ends the run
        self.addCleanup(app.processEvents)
        palette = YardPalette()
        self.addCleanup(palette.deleteLater)
        for key, want in (("driveway", True), ("building", True), ("remnant", True),
                          ("bed", False), ("path", False), ("custom", False)):
            palette.choose(key)
            self.assertIs(palette.payload()["stays"], want, key)

    @unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
    def test_what_the_scan_offered_and_a_person_kept(self):
        """A walk is a path like any other, so the scan says that it put it
        there (``source``, docs/PROJECT_FILE_FORMAT.md)."""
        from src import features_scan_flow
        from src.project import feature_to_shape
        main = mock.Mock(_persistence=None, _project={"features": []})
        walk = _area("path", "walk", (0.6, 4.6, 2.2, 5.2), surface="concrete")
        self.assertFalse(feature_to_shape(walk)["stays"])
        features_scan_flow.remove(main, [], add=[walk])
        self.assertEqual(main._project["features"], [walk])
        self.assertTrue(feature_to_shape(walk)["stays"])


if __name__ == "__main__":
    unittest.main()
