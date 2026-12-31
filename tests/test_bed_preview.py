"""
tests/test_bed_preview.py — the beds a plan would lay, shown before any is kept
(V5.29, F567).

``src/bed_preview.py`` holds what is shown and what a person says of it;
``src/bed_preview_flow.py`` is the line above the map; and
``html/map/15-bed-preview.js`` draws the beds, run here under Node over a
stand-in for Leaflet and in Chromium over the real one
(``html/bed_preview_probe.html``). What the beds are is
``tests/test_bed_layout.py``'s; the plan made for them,
``tests/test_plan_my_yard.py``'s.
"""

import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp, run_node, skip_without_node  # noqa: E402
from tests.test_bed_layout import Lot, P, _HAVE_SHAPELY, _at  # noqa: E402
from src import bed_layout, bed_preview, plan_cover  # noqa: E402
from src.bed_preview import Asked, Offer, Preview  # noqa: E402
from src.project_store import laid, without_plan  # noqa: E402

_ROOT = Path(__file__).resolve().parent.parent
_SCRIPT = _ROOT / "html" / "map" / "15-bed-preview.js"


def _yard():
    """A back yard with a path up the middle, and so a bed on either side."""
    return Lot(size=(24, 36)).house(5, 9, 14, 9).area("path", 11, 27, 1.5, 9)


def _back(lot=None, **kw):
    return Preview((lot or _yard()).project, setting="back", **kw)


def _plant(pid, x, y, **props):
    return {"type": "Feature",
            "properties": dict(props, element_type="plant", plant_id=pid),
            "geometry": {"type": "Point", "coordinates": _at(x, y)}}


def _planned(lot, run="r1", **kw):
    """``lot``'s design after *Plant these*: the beds, with a plant in each."""
    beds = _back(lot, **kw)
    project = lot.project
    for f in beds.features():
        lng, lat = f["geometry"]["coordinates"][0][0]
        project["features"] += [laid(f, run)]
    project["features"] += [
        _plant(i, *P.to_xy(s["lat"], s["lng"]), plan_run=run)
        for i, s in enumerate(beds.spots())]
    return project


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class WhatIsShown(unittest.TestCase):

    def test_a_yard_with_a_house_gets_beds_all_ticked(self):
        p = _back()
        self.assertGreater(len(p.beds), 1)
        self.assertTrue(all(p.on))
        n, m2 = len(p.beds), round(sum(b.area for b in p.beds))
        self.assertTrue(p.words().startswith(f"{n} new beds, about "),
                        p.words())
        self.assertAlmostEqual(p.m2, m2, delta=1)

    def test_the_line_says_what_the_plan_window_does(self):
        """One estimate: the beds' ground, as ``plan_cover`` prices it."""
        p = _back()
        est = plan_cover.estimate(p.ground(), 0.70)
        self.assertIn(f"about {est['plants']:,} plants, "
                      f"${est['low']:,}–${est['high']:,}.", p.words())
        p.tick(0, False)
        fewer = plan_cover.estimate(p.ground(), 0.70)
        self.assertLess(fewer["plants"], est["plants"])
        self.assertIn(f"about {fewer['plants']:,} plants", p.words())
        for i in range(len(p.beds)):
            p.tick(i, False)
        self.assertEqual(p.words(), "No bed is ticked.")
        self.assertEqual(p.features(), [])

    def test_bigger_and_smaller_stop_somewhere(self):
        p = _back()
        was = p.m2
        self.assertTrue(p.can(True) and p.can(False))
        p.size(True)
        self.assertGreater(p.m2, 1.1 * was)
        steps = 0
        while p.can(True):
            p.size(True)
            steps += 1
            self.assertLess(steps, 10)
        self.assertLess(p.m2, 0.56 * p.yard.m2, "half the yard, no more")
        while p.can(False):
            p.size(False)
            steps += 1
            self.assertLess(steps, 30)
        self.assertGreaterEqual(p.m2, 0.9 * bed_layout.LEAST_M2)

    def test_bigger_stops_at_what_one_plan_fills(self):
        lot = Lot(size=(45, 50)).house(15, 9, 16, 10)
        p = _back(lot)
        for _ in range(10):
            if not p.can(True):
                break
            p.size(True)
        self.assertGreater(
            plan_cover.estimate(p.ground(), 0.70)["cover"], 0.60)

    def test_a_bed_left_out_stays_out(self):
        """The driveway it covers is still there, whatever is asked next."""
        p = _back()
        out = p.beds[0]
        p.tick(0, False)
        for ask in (p.other, lambda: p.size(True), p.other,
                    lambda: p.size(False)):
            ask()
            where = [b.equals(out) for b in p.beds].index(True)
            self.assertFalse(p.on[where])
            self.assertGreaterEqual(sum(p.on), 1)
            for bed, on in zip(p.beds, p.on):
                if on:
                    self.assertGreater(bed.distance(out), 2.3)
        # Put back, it is one of them, and the next may lie anywhere.
        p.tick(where, True)
        p.other()
        self.assertTrue(all(p.on))

    def test_every_one_left_out_is_asking_for_others(self):
        p = _back()
        for i in range(len(p.beds)):
            p.tick(i, False)
        p.other()
        self.assertTrue(p.beds)
        self.assertTrue(all(p.on))

    def test_a_budget_is_no_more_bed_than_it_fills(self):
        p = _back()
        whole = p.m2
        self.assertFalse(p.cut)
        p.ask(Asked(0.70, 900.0))
        self.assertTrue(p.cut)
        self.assertAlmostEqual(p.m2, plan_cover.area_for(900.0, 0.70),
                               delta=0.25 * p.m2)
        self.assertLess(p.m2, 0.5 * whole)
        est = plan_cover.estimate(p.ground(), 0.70)
        self.assertLess(est["low"], 900)
        self.assertGreater(est["high"], 900)
        p.ask(Asked(0.70, 40_000.0))
        self.assertFalse(p.cut)
        self.assertAlmostEqual(p.m2, whole, delta=1.0)
        p.ask(Asked(0.70, 1.0))             # a bed is a bed, however little
        self.assertGreaterEqual(p.m2, 0.9 * bed_layout.LEAST_M2)
        self.assertFalse(p.cut, "nothing true to say of what $1 fills")

    def test_a_strip_has_no_sizes_and_no_others(self):
        p = Preview(Lot(size=(14, 1.6)).project)
        self.assertEqual(len(p.beds), 1)
        self.assertFalse(p.can(True) or p.can(False) or p.can_differ())
        self.assertTrue(p.words().startswith("1 new bed, about 20 m²"))

    def test_none(self):
        p = Preview({"features": []})
        self.assertEqual((p.beds, p.spots(), p.features()), ([], [], []))
        self.assertFalse(p.can(True) or p.can_differ() or p.cut)
        self.assertEqual(p.words(), "No bed is ticked.")


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class ItFollowsTheDesign(unittest.TestCase):

    def test_a_driveway_drawn_meanwhile_is_gone_round(self):
        lot = _yard()
        p = _back(lot)
        self.assertFalse(p.read(lot.project), "nothing changed")
        spot = p.spots()[0]
        x, y = P.to_xy(spot["lat"], spot["lng"])
        lot.area("patio", x - 1.5, y - 1.5, 3, 3)
        self.assertTrue(p.read(lot.project))
        self.assertTrue(p.beds)
        from shapely.geometry import Polygon
        for bed in p.beds:
            on_map = Polygon([P.to_xy(b, a) for a, b in p.yard.ring(bed)])
            self.assertLess(on_map.intersection(lot.taken[-1]).area, 0.1)

    def test_a_plant_moved_changes_nothing(self):
        lot = _yard()
        p = _back(lot)
        project = lot.project
        project["features"].append(_plant(1, 14, 25))
        self.assertFalse(p.read(project))

    def test_what_was_left_out_for_a_thing_since_drawn_has_its_answer(self):
        """The driveway unticked, and then drawn: no bed is left there to
        tick, and the others are laid beside it."""
        lot = _yard()
        p = _back(lot)
        x0, y0, x1, y1 = p.beds[0].bounds
        out = p.beds[0]
        p.tick(0, False)
        (a, b), (c, d) = (P.to_xy(*p.yard.proj.to_latlng(*q))
                          for q in ((x0, y0), (x1, y1)))
        lot.area("path", a, b, c - a, d - b)
        self.assertTrue(p.read(lot.project))
        self.assertTrue(all(p.on))
        self.assertFalse(any(b.intersection(out).area > 0.5 * out.area
                             for b in p.beds))
        # Something drawn elsewhere: it is still left out.
        lot = _yard()
        p = _back(lot)
        p.tick(0, False)
        lot.area("patio", 9, 18.5, 3, 2)
        self.assertTrue(p.read(lot.project))
        self.assertEqual(p.on.count(False), 1)
        self.assertGreaterEqual(p.on.count(True), 1)

    def test_paved_over_there_is_nothing_to_show(self):
        lot = _yard()
        p = _back(lot)
        lot.area("patio", 0, 0, 24, 36)
        self.assertTrue(p.read(lot.project))
        self.assertEqual(p.beds, [])


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class ThePlanWindowsOffer(unittest.TestCase):

    def test_laid_once_for_each_yard(self):
        offer = Offer(_yard().project)
        back = offer.beds("back", "", False)
        self.assertIs(offer.beds("back", "", False), back)
        self.assertIsNot(offer.beds("front", "", False), back)
        self.assertEqual(offer.going, 0)
        self.assertIsNone(Offer(Lot(size=(12, 9)).area(
            "patio", 0, 0, 12, 9).project).beds("back", "", False))

    def test_the_last_plans_beds_make_way_for_new_ones(self):
        """Replaced, its ground is lawn again; added to, it is kept off."""
        project = _planned(_yard())
        offer = Offer(project, "r1")
        self.assertEqual(offer.going, len(_back().beds))
        instead = offer.beds("back", "", True)
        self.assertEqual([b.wkt for b in instead.beds],
                         [b.wkt for b in _back().beds])
        beside = offer.beds("back", "", False)
        if beside is not None:
            for new in beside.beds:
                for old in _back().beds:
                    self.assertGreater(new.distance(old), 2.2)

    def test_what_a_yard_has_already(self):
        offer = Offer(_planned(_yard()), "r1")
        self.assertEqual(offer.stands("back", ""), (True, True))
        self.assertEqual(offer.stands("front", ""), (False, False))
        self.assertEqual(Offer(_yard().project).stands("back", ""),
                         (False, False))

    def test_only_the_beds_kept_are_planted(self):
        """A bed drawn before stays as it is; a rain garden is planted by its
        own rule, once."""
        lot = (_yard().area("bed", 1, 20, 4, 3)
               .area("rain_garden", 20, 24, 4, 3).area("patio", 9, 19, 3, 2))
        project = lot.project
        ids = [f["properties"].get("shape_id") for f in project["features"]]
        bed, garden, patio = ids[-3:]

        def left(features):
            return [f["properties"].get("shape_id")
                    for f in bed_preview.only_beds(features, ["new"])]
        self.assertEqual(left(project["features"]),
                         [i for i in ids if i != bed])
        project["features"].append(_plant(5, 22, 25))
        self.assertNotIn(garden, left(project["features"]))
        self.assertIn(patio, left(project["features"]))
        self.assertIn(bed, [f["properties"].get("shape_id") for f in
                            bed_preview.only_beds(project["features"],
                                                  [bed])])


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class ThePageIsTold(unittest.TestCase):

    def test_each_bed_has_a_number_in_it(self):
        from src.geometry import point_in_ring
        p = _back()
        p.tick(1, False)
        spots = p.spots()
        self.assertEqual([s["n"] for s in spots],
                         list(range(1, len(p.beds) + 1)))
        self.assertEqual([s["on"] for s in spots], p.on)
        for i, s in enumerate(spots):
            ring = [[b, a] for a, b in s["ring"]]           # [lng, lat]
            self.assertTrue(point_in_ring(s["lat"], s["lng"], ring))
            self.assertEqual(bed_preview.spot_at(spots, s["lat"], s["lng"]),
                             i)
        self.assertIsNone(bed_preview.spot_at(spots, 53.5, -113.5))

    def test_the_calls(self):
        spots = _back().spots()
        said = bed_preview.show(spots, look=True)
        self.assertEqual(
            said, f"bedPreviewShow({json.dumps(spots)}, true, false);")
        self.assertEqual(bed_preview.clear(), "bedPreviewClear();")

    def test_what_is_kept_has_a_name_of_its_own(self):
        p = _back()
        p.tick(0, False)
        ids = [f["properties"]["shape_id"] for f in p.features()]
        self.assertEqual(len(ids), len(p.beds) - 1)
        self.assertNotEqual(ids, [f["properties"]["shape_id"]
                                  for f in p.features()])


# A stand-in for Leaflet and the map's globals (test_scan_review.py's, with
# what this chunk asks for besides).
_STUB = """
var onMap = [], clicked = [], fitted = [], currentMode = 'none', heard = {};
function toolInHand() { return currentMode !== 'none' && currentMode !== 'select'; }
function layer(kind, opts) {
  var l = {kind: kind, opts: opts || {}, handlers: {}, el: {style: {}},
    addTo: function(m) { onMap.push(l); return l; },
    on: function(ev, fn) { l.handlers[ev] = fn; return l; },
    getElement: function() { return l.el; }};
  if (kind === 'tag') l.getIcon = function() { return l.opts.icon; };
  return l;
}
var panes = {overlayPane: {style: {}}, areasPane: {style: {}}};
var inSight = true, zoomTo = 20;
var map = {
  getPane: function(n) { return panes[n]; },
  createPane: function(n) { panes[n] = {style: {}}; return panes[n]; },
  getContainer: function() { return {
    addEventListener: function(ev, fn) { heard[ev] = fn; },
    removeEventListener: function(ev, fn) { if (heard[ev] === fn) delete heard[ev]; }}; },
  getBounds: function() { return {pad: function() {
    return {contains: function() { return inSight; }}; }}; },
  getZoom: function() { return 20; }, getBoundsZoom: function() { return zoomTo; },
  fitBounds: function(b) { fitted.push(b); },
  removeLayer: function(l) { var i = onMap.indexOf(l);
                             if (i >= 0) onMap.splice(i, 1); }};
var L = {
  marker: function(at, o) { var l = layer('tag', o); l.at = at; return l; },
  divIcon: function(o) { return o; },
  latLngBounds: function() { return {extend: function() {},
                                     pad: function() { return 'round them'; }}; },
  polygon: function(pts, o) { var l = layer('bed', o); l.pts = pts; return l; },
  DomEvent: {stop: function(e) { e.stopped = true; }}};
var bridge = {onMapClick: function(lat, lng) { clicked.push([lat, lng]); }};
"""

_BEDS = json.dumps([
    {"n": 1, "lat": 53.5, "lng": -113.5, "on": True,
     "ring": [[53.5, -113.5], [53.5, -113.4], [53.6, -113.4]]},
    {"n": 2, "lat": 53.7, "lng": -113.5, "on": False,
     "ring": [[53.7, -113.5], [53.7, -113.4], [53.8, -113.4]]}])


def _run(steps):
    script = "\n".join([_STUB, _SCRIPT.read_text(encoding="utf-8"),
                        "var out = {};", steps,
                        "console.log(JSON.stringify(out));"])
    return run_node(script)


@skip_without_node
class TheMapDrawsThem(unittest.TestCase):

    def test_numbered_and_the_left_out_an_outline(self):
        got = _run(f"""
            bedPreviewShow({_BEDS}, false, false);
            out.kinds = onMap.map(function(l) {{ return l.kind; }});
            out.fill = [onMap[0].opts.fillOpacity, onMap[2].opts.fillOpacity];
            out.html = onMap[1].opts.icon.html;
            out.title = [onMap[1].opts.title, onMap[3].opts.title];
            out.z = [panes.bedPreviewPane.style.zIndex,
                     panes.bedPreviewTagPane.style.zIndex];""")
        self.assertEqual(got["kinds"], ["bed", "tag", "bed", "tag"])
        self.assertGreater(got["fill"][0], 0.4)
        self.assertLess(got["fill"][1], 0.1)
        self.assertIn(">1</div>", got["html"])
        self.assertIn("font:700 13px", got["html"])       # none under 12 px
        self.assertIn("width:28px", got["html"])          # a 24 px target
        self.assertEqual(got["title"], ["Bed 1: click to leave it out",
                                        "Bed 2: click to put it back"])
        self.assertLess(got["z"][0], got["z"][1])

    def test_a_click_is_the_beds_own_place_and_a_tools_is_the_tools(self):
        got = _run(f"""
            bedPreviewShow({_BEDS}, false, false);
            var e = {{}};
            onMap[0].handlers.click(e); onMap[3].handlers.click({{}});
            out.clicked = clicked.slice(); out.stopped = e.stopped;
            currentMode = 'shape';
            var tool = {{}};
            onMap[0].handlers.click(tool);
            heard.mousemove();
            out.after = [clicked.length, tool.stopped || false,
                         onMap[1].el.style.pointerEvents];
            currentMode = 'none'; heard.mousemove();
            out.back = onMap[1].el.style.pointerEvents;
            currentMode = 'select'; onMap[0].handlers.click({{}});
            out.selecting = clicked.length;""")
        self.assertEqual(got["clicked"], [[53.5, -113.5], [53.7, -113.5]])
        self.assertTrue(got["stopped"])
        self.assertEqual(got["after"], [2, False, "none"])
        self.assertEqual(got["back"], "")
        self.assertEqual(got["selecting"], 3)

    def test_closed_the_map_is_as_it_was(self):
        got = _run(f"""
            bedPreviewShow({_BEDS}, false, true);
            out.faint = [panes.overlayPane.style.opacity,
                         panes.areasPane.style.opacity];
            bedPreviewShow({_BEDS}, false, false);
            out.count = onMap.length;
            out.clear = panes.overlayPane.style.opacity;
            bedPreviewClear();
            out.closed = [onMap.length, Object.keys(heard).length];""")
        self.assertEqual(got["faint"], [0.35, 0.35])
        self.assertEqual((got["count"], got["clear"]), (4, ""))
        self.assertEqual(got["closed"], [0, 0])

    def test_the_view_is_left_alone_when_they_are_all_in_it(self):
        got = _run(f"""
            bedPreviewShow({_BEDS}, true, false); out.near = fitted.length;
            zoomTo = 23; bedPreviewShow({_BEDS}, true, false);
            out.tiny = fitted.length;
            zoomTo = 20; inSight = false; bedPreviewShow({_BEDS}, true, false);
            out.off = fitted;
            bedPreviewShow({_BEDS}, false, false);
            out.quiet = fitted.length;
            bedPreviewShow([], true, false); out.none = fitted.length;""")
        self.assertEqual((got["near"], got["tiny"]), (0, 1))
        self.assertEqual(got["off"], ["round them", "round them"])
        self.assertEqual((got["quiet"], got["none"]), (2, 2))


def _no_chromium():
    from tests.test_scene3d_render import _find_chromium
    return _find_chromium() is None


@unittest.skipIf(_no_chromium(), "no Chromium binary (set CHROME= to run)")
class OnTheRealMap(unittest.TestCase):
    """``html/bed_preview_probe.html``, pressed by the browser's own hit
    test."""
    m = None

    @classmethod
    def setUpClass(cls):
        from tests.test_boundary_press import _run_probe
        cls.m = _run_probe("bed_preview_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    def _clicks(self, name):
        return [c[1:] for c in self.m[name]["python"] if c[0] == "onMapClick"]

    def test_over_everything_drawn_and_planted(self):
        self.assertEqual(self.m["open"], {"beds": 2, "numbers": 2,
                                          "faint": ["0.35", "0.35"]})
        self.assertEqual(self.m["kept_the_view"],
                         {"off": 0, "zoom": 20, "one": True, "far": False})
        self.assertEqual(self.m["again"],
                         {"beds": 1, "numbers": 1, "faint": ["", ""]})
        self.assertEqual(self.m["closed"],
                         {"beds": 0, "numbers": 0, "faint": ["", ""]})

    def test_a_press_anywhere_in_a_bed_is_one_click_at_its_number(self):
        for name, lng in (("on_a_plant", -113.4937), ("on_a_bed", -113.4937),
                          ("on_its_number", -113.4937),
                          ("on_one_left_out", -113.4934)):
            (lat, at), = self._clicks(name)
            self.assertAlmostEqual(lat, 53.5462, places=9, msg=name)
            self.assertAlmostEqual(at, lng, places=9, msg=name)
            self.assertEqual(self.m[name]["map"], 0, name)
        (_lat, at), = self._clicks("on_the_lawn")
        self.assertNotAlmostEqual(at, -113.4937, places=6)
        self.assertEqual(self.m["on_the_lawn"]["map"], 1)

    def test_with_a_tool_in_hand_the_click_is_the_tools(self):
        """And where it was pressed: Leaflet gives a click on a marker the
        marker's own place, and a corner landed at the number's middle."""
        for name in ("with_a_tool", "a_tool_on_its_number"):
            self.assertEqual(self.m[name]["map"], 1, name)
            self.assertEqual(self.m[name]["on"], "bedPreview", name)
        self.assertAlmostEqual(self.m["a_tool_on_its_number"]["off_px"], 8.5,
                               delta=1.0)
        self.assertEqual(self.m["its_number_again"]["on"], "bedPreviewTag")

    def test_one_out_of_sight_brings_the_map(self):
        stayed, looked = self.m["looked"]
        self.assertEqual((stayed["off"], stayed["far"]), (0, False))
        self.assertTrue(looked["one"] and looked["far"], looked)


def _qt():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except Exception:  # noqa: BLE001
        return False


@unittest.skipUnless(_qt() and _HAVE_SHAPELY, "needs PyQt6 and shapely")
class TheLineAboveTheMap(unittest.TestCase):
    """``bed_preview_flow`` over a window that is only what it asks of one."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = qapp()

    def setUp(self):
        from PyQt6.QtCore import QObject, pyqtSignal
        from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget

        class Bridge(QObject):
            map_clicked = pyqtSignal(float, float)

        class Map(QLabel):
            def __init__(self):
                super().__init__("map")
                self.bridge, self.said = Bridge(), []

            def run_js(self, js):
                self.said.append(js)

        class Plan(QLabel):
            def follow(self, project):
                self.followed = project

        class Main(QWidget):
            def __init__(self):
                super().__init__()
                col = QVBoxLayout(self)
                self.map_widget, self.plan_bar = Map(), Plan("Your plan")
                col.addWidget(self.plan_bar)
                col.addWidget(self.map_widget)
                self.put_down = 0

            def _cancel_draw(self):
                self.put_down += 1
        self.main = Main()
        self.lot = _yard()
        self.main._project = self.lot.project
        self.main.show()
        self.addCleanup(self.main.deleteLater)
        self.planted = []

    def _begin(self, **kw):
        from src import bed_preview_flow
        self.beds = Preview(self.main._project, setting="back", **kw)
        bed_preview_flow.begin(self.main, self.beds, self.planted.append)
        return self.main.bed_bar

    def _shown(self):
        return [js for js in self.main.map_widget.said
                if js.startswith("bedPreviewShow")]

    def test_it_stands_just_above_the_map(self):
        self.main.plan_bar.hide()
        bar = self._begin()
        col = self.main.layout()
        self.assertEqual(col.indexOf(bar) + 1,
                         col.indexOf(self.main.map_widget))
        self.assertTrue(bar.isVisible())
        self.assertEqual(bar.label.text(), self.beds.words())
        self.assertEqual([t.text() for t in bar.ticks],
                         [str(i + 1) for i in range(len(self.beds.beds))])
        self.assertTrue(self._shown()[-1].endswith(", true, false);"))
        self.assertEqual(self.main.put_down, 1, "the tool in hand")
        self.assertEqual(self.planted, [])

    def test_with_the_3d_beside_the_map_it_is_above_them_both(self):
        """The map's parent is a splitter then (``scene3d_dock``), with no
        column in it; and a strip put in that splitter would be a third pane."""
        from PyQt6.QtWidgets import QSplitter, QWidget
        col = self.main.layout()
        pane = QSplitter(self.main)
        at = col.indexOf(self.main.map_widget)
        pane.addWidget(self.main.map_widget)
        pane.addWidget(QWidget())
        col.insertWidget(at, pane)
        bar = self._begin()
        self.assertTrue(bar.isVisible())
        self.assertEqual(col.indexOf(bar) + 1, col.indexOf(pane))
        self.assertEqual(pane.count(), 2)

    def test_it_fits_the_map_of_a_small_laptop(self):
        """1366 wide at 150%, beside a side panel at its narrowest: some
        590 px. It wanted 715, and *Bigger* ran off the edge."""
        bar = self._begin()
        self.assertLess(bar.minimumSizeHint().width(), 580)
        self.main.resize(590, 500)
        self.app.processEvents()
        inside = bar.rect().right()
        for button in (*bar.buttons.values(), bar.close_button):
            self.assertLessEqual(button.geometry().right(), inside)
        hint = bar.hint
        self.assertGreaterEqual(hint.height(),
                                hint.heightForWidth(hint.width()))

    def test_plant_these(self):
        bar = self._begin()
        bar.ticks[0].click()
        bar.buttons["Plant these"].click()
        self.assertEqual(self.planted, [self.beds])
        self.assertEqual(self.beds.on.count(False), 1)
        # Busy: nothing more to press, and it stays until the plan is made.
        self.assertEqual(bar.label.text(), "Planting…")
        self.assertFalse(any(b.isEnabled() for b in bar.buttons.values()))
        self.assertFalse(any(t.isEnabled() for t in bar.ticks))
        bar.buttons["Plant these"].click()
        self.main.map_widget.bridge.map_clicked.emit(
            self.beds.spots()[1]["lat"], self.beds.spots()[1]["lng"])
        self.assertEqual((len(self.planted), self.beds.on.count(False)),
                         (1, 1))
        from src import bed_preview_flow
        bed_preview_flow.set_busy(self.main, False)            # it failed
        self.assertTrue(bar.buttons["Plant these"].isEnabled())
        self.assertEqual(bar.label.text(), self.beds.words())

    def test_a_click_on_a_bed_is_its_tick(self):
        bar = self._begin()
        spot = self.beds.spots()[1]
        clicked = self.main.map_widget.bridge.map_clicked
        clicked.emit(spot["lat"], spot["lng"])
        self.assertFalse(bar.ticks[1].isChecked())
        self.assertIn('"on": false', self._shown()[-1])
        clicked.emit(spot["lat"] + 1e-5, spot["lng"])          # the lawn
        clicked.emit(spot["lat"], spot["lng"])
        self.assertTrue(bar.ticks[1].isChecked())

    def test_none_ticked_there_is_nothing_to_plant(self):
        bar = self._begin()
        for tick in bar.ticks:
            tick.click()
        self.assertFalse(bar.buttons["Plant these"].isEnabled())
        self.assertTrue(bar.buttons["Other beds"].isEnabled())
        bar.buttons["Other beds"].click()
        self.assertTrue(bar.buttons["Plant these"].isEnabled())

    def test_other_beds_and_sizes(self):
        bar = self._begin()
        first, words = self._shown()[-1], bar.label.text()
        bar.buttons["Other beds"].click()
        self.assertNotEqual(self._shown()[-1], first)
        bar.buttons["Bigger"].click()
        self.assertNotEqual(bar.label.text(), words)
        self.assertEqual(len(bar.ticks), len(self.beds.beds))
        for _ in range(12):
            if bar.buttons["Bigger"].isEnabled():
                bar.buttons["Bigger"].click()
        self.assertFalse(bar.buttons["Bigger"].isEnabled())
        self.assertTrue(bar.buttons["Smaller"].isEnabled())

    def test_closed_the_last_plans_line_is_back(self):
        from PyQt6.QtCore import QEvent, Qt
        from PyQt6.QtGui import QKeyEvent
        bar = self._begin()
        self.assertFalse(self.main.plan_bar.isVisible())
        bar.keyPressEvent(QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Escape,
                                    Qt.KeyboardModifier.NoModifier))
        self.assertFalse(bar.isVisible())
        self.assertTrue(self.main.plan_bar.isVisible())
        self.assertIs(self.main.plan_bar.followed, self.main._project)
        self.assertEqual(self.main.map_widget.said[-1], "bedPreviewClear();")
        self.assertIsNone(self.main._bed_preview)
        self.assertEqual(self.planted, [])
        # Opened again, a click is heard once.
        bar = self._begin()
        bar.buttons["Other beds"].click()
        self.assertEqual(self.beds.variant, 1)

    def test_it_goes_round_what_is_drawn_meanwhile(self):
        from src import bed_preview_flow
        bar = self._begin()
        before = self._shown()[-1]
        s = self.beds.spots()[0]
        x, y = P.to_xy(s["lat"], s["lng"])
        self.lot.area("path", x - 1, y - 1, 2, 2)
        self.main._project = self.lot.project
        bed_preview_flow.request(self.main)
        self.main._bed_preview._again()                  # its timer's
        self.assertNotEqual(self._shown()[-1], before)
        self.assertTrue(self._shown()[-1].endswith(", false, false);"),
                        "the map stays where the person has it")
        self.assertTrue(bar.isVisible())
        self.lot.area("patio", 0, 0, 24, 36)             # no room for any
        self.main._project = self.lot.project
        self.main._bed_preview._again()
        self.assertFalse(bar.isVisible())

    def test_nothing_open_nothing_to_do(self):
        from src import bed_preview_flow
        for ask in (bed_preview_flow.put_away, bed_preview_flow.request,
                    lambda main: bed_preview_flow.set_busy(main, True)):
            ask(self.main)
            ask(mock.Mock(spec=[]))

    def test_a_design_put_away_takes_it_along(self):
        """New and Open (``opened_design``), and a plan being made is not
        planted in the other design."""
        source = (_ROOT / "src" / "opened_design.py").read_text(
            encoding="utf-8")
        self.assertIn("bed_preview_flow.put_away(main)", source)
        self.assertIn("main._generation.forget()", source)
        follow = (_ROOT / "src" / "follow_design.py").read_text(
            encoding="utf-8")
        self.assertIn("bed_preview_flow.request(main)", follow)


class ThePageLoadsIt(unittest.TestCase):

    def test_the_map_page_loads_it_last(self):
        page = (_ROOT / "html" / "map.html").read_text(encoding="utf-8")
        scripts = [line.strip() for line in page.splitlines()
                   if line.strip().startswith('<script src="map/')]
        self.assertEqual(scripts[-1],
                         '<script src="map/15-bed-preview.js"></script>')


if __name__ == "__main__":
    unittest.main()
