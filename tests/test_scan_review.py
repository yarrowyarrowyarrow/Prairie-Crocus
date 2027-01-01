"""
tests/test_scan_review.py — which row of the scan's review is which find on
the map (V3.96, F307).

The owner could not tell which row was which building or tree, so choosing
which to keep was guesswork. ``src/scan_review_map.py`` says where each find
is and which one a click is in; ``html/map/14-scan-review.js`` numbers, rings
and hides them, run here under Node over a stand-in for Leaflet. The dialog
itself is ``tests/test_features_scan.py``'s; ``html/scan_review_probe.html`` runs
the chunk over the real Leaflet, in Chromium.
"""

import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import run_node, skip_without_node  # noqa: E402
from src import scan_review_map as srm  # noqa: E402

_ROOT = Path(__file__).resolve().parent.parent
_SCRIPT = _ROOT / "html" / "map" / "14-scan-review.js"


def _tree(lng, lat, radius=3.0):
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": {"element_type": "existing_tree", "height_m": 11.0,
                           "canopy_radius_m": radius, "label": "Tree (LiDAR)"}}


def _building(lng, lat, d=0.0001, shape_id="shape_b1"):
    ring = [[lng, lat], [lng + d, lat], [lng + d, lat + d], [lng, lat + d],
            [lng, lat]]
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring]},
            "properties": {"element_type": "canopy_footprint", "height_m": 6.0,
                           "shape_id": shape_id, "source": "lidar"}}


class WhereEachFindIs(unittest.TestCase):

    def test_a_tree_is_its_crown_and_a_building_its_outline(self):
        tree = srm.spot(_tree(-113.5, 53.5, radius=4.0), 1)
        self.assertEqual(tree, {"n": 1, "lat": 53.5, "lng": -113.5,
                                "struct_id": "existing_tree", "radius": 4.0})
        b = srm.spot(_building(-113.5, 53.5), 2)
        self.assertEqual(b["shape_id"], "shape_b1")
        self.assertEqual(b["ring"][1], [53.5, -113.4999])    # [lat, lng]
        self.assertAlmostEqual(b["lat"], 53.50005, places=6)
        self.assertIsNone(srm.spot({"geometry": {}}, 3))
        # A sapling is still big enough to point at.
        self.assertEqual(srm.spot(_tree(-113.5, 53.5, radius=0.2), 1)
                         ["radius"], srm.MIN_RADIUS_M)

    def test_the_map_finds_a_tree_where_it_drew_it(self):
        """The page matches a tree's layer by its kind and place, so the
        spot's must be what ``project_to_map_data`` drew it with."""
        from src.project import project_to_map_data
        feature = _tree(-113.512345678, 53.512345678)
        drawn, = project_to_map_data({"features": [feature]})["structures"]
        spot = srm.spot(feature, 1)
        self.assertEqual((drawn["struct_def"]["id"], drawn["lat"],
                          drawn["lng"]),
                         (spot["struct_id"], spot["lat"], spot["lng"]))

    def test_what_is_only_offered_is_told_how_to_look(self):
        """The driveway the review offers (V5.37) is in no design, so the map
        has no layer of it to ring or to take off."""
        from src import yard_kinds
        drive = {"type": "Feature", "geometry": _building(
            -113.5, 53.5)["geometry"],
            "properties": yard_kinds.drawn_props("driveway")}
        kind = yard_kinds.BY_KEY["driveway"]
        self.assertEqual(srm.spot(drive, 2, offer=True)["offer"], {
            "fill": kind.colours[0], "stroke": kind.colours[1],
            "opacity": kind.colours[2]})
        self.assertNotIn("offer", srm.spot(drive, 2))

    def test_a_click_is_in_the_find_it_falls_in(self):
        spots = [srm.spot(_building(-113.5, 53.5), 1),
                 srm.spot(_tree(-113.4997, 53.5, radius=3.0), 2),
                 srm.spot(_tree(-113.49965, 53.5, radius=3.0), 3),
                 None]
        self.assertEqual(srm.spot_at(spots, 53.50002, -113.49998), 0)
        # Two crowns overlap: the nearest middle (a number is clicked on its
        # own find's).
        self.assertEqual(srm.spot_at(spots, 53.5, -113.4997), 1)
        self.assertEqual(srm.spot_at(spots, 53.5, -113.49965), 2)
        self.assertIsNone(srm.spot_at(spots, 53.501, -113.5))

    def test_the_calls_the_page_is_sent(self):
        spot = srm.spot(_tree(-113.5, 53.5), 1)
        self.assertEqual(srm.show([spot, None]),
                         f"scanReviewShow({json.dumps([spot])});")
        self.assertEqual(srm.ring(None, "hover"),
                         'scanReviewRing(null, "hover");')
        self.assertTrue(srm.hide(spot, True).endswith(", true);"))
        self.assertEqual(srm.clear(), "scanReviewClear();")


# A stand-in for Leaflet and the map's globals: enough for the chunk to number,
# ring and hide, and to say what is on the map.
_STUB = """
var onMap = [], clicked = [];
function layer(kind, opts) {
  var l = {kind: kind, opts: opts || {}, handlers: {}, opacity: 1,
    addTo: function(m) { if (onMap.indexOf(l) < 0) onMap.push(l); return l; },
    on: function(ev, fn) { l.handlers[ev] = fn; return l; },
    setIcon: function(i) { l.opts.icon = i; },
    setStyle: function(s) { for (var k in s) l.opts[k] = s[k]; },
    setOpacity: function(o) { l.opacity = o; }};
  return l;
}
var panes = {};
var map = {
  getPane: function(n) { return panes[n]; },
  createPane: function(n) { panes[n] = {style: {}}; return panes[n]; },
  removeLayer: function(l) { var i = onMap.indexOf(l);
                             if (i >= 0) onMap.splice(i, 1); },
  hasLayer: function(l) { return onMap.indexOf(l) >= 0; }};
var L = {
  marker: function(at, o) { var l = layer('tag', o); l.at = at; return l; },
  divIcon: function(o) { return o; },
  circle: function(at, o) { var l = layer('circle', o); l.at = at; return l; },
  polygon: function(pts, o) { var l = layer('polygon', o); l.pts = pts;
                              return l; },
  extend: function(a, b) { for (var k in b) a[k] = b[k]; return a; },
  DomEvent: {stop: function() {}}};
var bridge = {onMapClick: function(lat, lng) { clicked.push([lat, lng]); }};
var tree = layer('tree'); tree._pdStruct = {structId: 'existing_tree',
                                            lat: 53.5, lng: -113.5};
var other = layer('tree'); other._pdStruct = {structId: 'existing_tree',
                                              lat: 53.6, lng: -113.5};
var house = layer('shape');
var structureMarkers = {m1: tree, m2: other};
var shapeLayers = {shape_b1: house};
tree.addTo(map); other.addTo(map); house.addTo(map);
function kinds() { return onMap.map(function(l) { return l.kind; }); }
"""


def _run(steps):
    """The chunk over the stand-in, then ``steps`` (JS that sets ``out``)."""
    script = "\n".join([_STUB, _SCRIPT.read_text(encoding="utf-8"),
                        "var out = {};", steps,
                        "console.log(JSON.stringify(out));"])
    return run_node(script)


@skip_without_node
class TheMapNumbersRingsAndHides(unittest.TestCase):

    TREE = json.dumps({"n": 1, "lat": 53.5, "lng": -113.5,
                       "struct_id": "existing_tree", "radius": 3.0})
    HOUSE = json.dumps({"n": 2, "lat": 53.50005, "lng": -113.49995,
                        "shape_id": "shape_b1",
                        "ring": [[53.5, -113.5], [53.5, -113.4999],
                                 [53.5001, -113.4999]]})

    DRIVE = json.dumps({"n": 3, "lat": 53.4999, "lng": -113.49995,
                        "shape_id": "shape_d1",
                        "offer": {"fill": "#90979b", "stroke": "#5f676b",
                                  "opacity": 0.45},
                        "ring": [[53.5, -113.5], [53.5, -113.4999],
                                 [53.4998, -113.4999], [53.4998, -113.5]]})

    def test_what_is_offered_is_a_broken_line_until_it_is_ticked(self):
        got = _run(f"""
            var drive = {self.DRIVE};
            function look() {{ return onMap.filter(function(l) {{
              return l.kind === 'polygon'; }}).map(
              function(l) {{ return [l.opts.color, l.opts.dashArray,
                l.opts.fillColor, l.opts.fillOpacity, l.opts.interactive]; }});
            }}
            scanReviewShow([{self.HOUSE}, drive]);
            out.kinds = kinds();
            out.offered = look();
            scanReviewHide(drive, false);
            out.ticked = look();
            out.dim = onMap[onMap.length - 1].opacity;
            scanReviewHide(drive, true);
            out.again = look();
            scanReviewClear();
            out.closed = kinds();""")
        # Under its number, and over nothing that is the design's.
        self.assertEqual(got["kinds"], ["tree", "tree", "shape", "tag",
                                        "polygon", "tag"])
        (color, dash, fill, opacity, clicks), = got["offered"]
        self.assertEqual((color, fill, clicks), ("#ffffff", "#90979b", False))
        self.assertTrue(dash)
        self.assertEqual(got["ticked"], [["#5f676b", "", "#90979b", 0.45,
                                          False]])
        self.assertEqual(got["dim"], 1)
        self.assertEqual(got["again"], got["offered"])
        self.assertEqual(got["closed"], ["tree", "tree", "shape"])

    def test_every_find_is_numbered_and_its_number_chooses_it(self):
        got = _run(f"""
            scanReviewShow([{self.TREE}, {self.HOUSE}]);
            out.kinds = kinds();
            out.html = onMap.filter(function(l) {{ return l.kind === 'tag'; }})
                            .map(function(l) {{ return l.opts.icon.html; }});
            onMap[3].handlers.click({{}});
            out.clicked = clicked;
            out.pane = panes.scanReviewPane.style.zIndex;""")
        self.assertEqual(got["kinds"], ["tree", "tree", "shape", "tag", "tag"])
        self.assertIn(">1</div>", got["html"][0])
        self.assertIn("font:700 12px", got["html"][0])   # no text under 12 px
        self.assertIn("width:26px", got["html"][0])      # a 24 px target
        self.assertEqual(got["clicked"], [[53.5, -113.5]])
        self.assertEqual(got["pane"], 645)

    def test_the_chosen_is_ringed_and_one_ring_at_a_time(self):
        got = _run(f"""
            scanReviewShow([{self.TREE}, {self.HOUSE}]);
            scanReviewRing({self.TREE}, 'chosen');
            out.first = onMap.filter(function(l) {{
              return l.kind === 'circle'; }}).map(function(l) {{
              return [l.opts.radius, l.opts.interactive, l.opts.weight]; }});
            out.tag = onMap[3].opts.icon.html.indexOf('#ffd54f') >= 0;
            scanReviewRing({self.HOUSE}, 'chosen');
            scanReviewRing({self.TREE}, 'hover');
            out.after = kinds();
            out.untagged = onMap[3].opts.icon.html.indexOf('#ffd54f') < 0;""")
        self.assertEqual(got["first"], [[3.0, False, 5]])
        self.assertTrue(got["tag"])
        self.assertEqual(got["after"], ["tree", "tree", "shape", "tag", "tag",
                                        "polygon", "circle"])
        self.assertTrue(got["untagged"])

    def test_an_unticked_find_leaves_the_map_and_comes_back(self):
        got = _run(f"""
            scanReviewShow([{self.TREE}, {self.HOUSE}]);
            scanReviewHide({self.TREE}, true);
            scanReviewHide({self.HOUSE}, true);
            out.hidden = kinds();
            out.dim = onMap.filter(function(l) {{
              return l.kind === 'tag'; }}).map(function(l) {{
              return l.opacity; }});
            scanReviewHide({self.TREE}, false);
            out.back = map.hasLayer(tree) && !map.hasLayer(house);
            scanReviewRing({self.TREE}, 'chosen');
            scanReviewClear();
            out.closed = kinds();""")
        # Only the tree at that place, not the other one, and the outline.
        self.assertEqual(got["hidden"], ["tree", "tag", "tag"])
        self.assertEqual(got["dim"], [0.5, 0.5])
        self.assertTrue(got["back"])
        self.assertEqual(sorted(got["closed"]), ["shape", "tree", "tree"])

    def test_a_find_the_layers_switch_had_hidden_stays_hidden(self):
        """Only what the review took off comes back with it."""
        got = _run(f"""
            map.removeLayer(tree);
            scanReviewHide({self.TREE}, true);
            scanReviewClear();
            out.tree = map.hasLayer(tree);""")
        self.assertFalse(got["tree"])


def _no_chromium():
    from tests.test_scene3d_render import _find_chromium
    return _find_chromium() is None


@unittest.skipIf(_no_chromium(), "no Chromium binary (set CHROME= to run)")
class OnTheRealMap(unittest.TestCase):
    """``html/scan_review_probe.html``: the chunk over the real Leaflet in the
    real map.html, pressed by the browser's own hit test. What the stand-in
    above cannot hold."""
    m = None

    @classmethod
    def setUpClass(cls):
        from tests.test_boundary_press import _run_probe
        cls.m = _run_probe("scan_review_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    def test_a_number_is_on_top_and_its_click_reaches_python_once(self):
        self.assertEqual(self.m["drawn"], [True, True])
        self.assertEqual(self.m["open"], {"numbers": 2, "rings": 2})
        self.assertEqual(self.m["tag"]["text"], "2")
        (call,) = self.m["tag"]["clicks"]
        self.assertEqual(call[0], "onMapClick")
        self.assertAlmostEqual(call[1], 53.54615, places=6)   # its middle
        self.assertAlmostEqual(call[2], -113.49375, places=6)

    def test_an_offered_driveway_is_seen_and_takes_no_press(self):
        """A click on it, off its number, is a click on the map there: the
        review reads that and chooses its row."""
        self.assertEqual(self.m["offer"]["numbers"], 3)
        self.assertEqual(self.m["offer"]["rings"], 1)
        self.assertTrue(self.m["offer"]["broken"])
        self.assertFalse(self.m["offer"]["broken_when_ticked"])
        ((name, lat, lng),) = self.m["offer"]["clicks"]
        self.assertEqual(name, "onMapClick")
        self.assertAlmostEqual(lat, 53.5461 - 0.00003, places=5)
        self.assertAlmostEqual(lng, -113.4938 + 0.00002, places=5)
        self.assertEqual(self.m["offer"]["closed"], {"numbers": 0, "rings": 0})

    def test_the_rings_take_no_press_from_what_they_ring(self):
        """A crown or an outline under a ring keeps its own press (moving
        it, editing its corners)."""
        self.assertIn("leaflet-areas-pane", self.m["in_crown"]["pane"])
        self.assertIn("leaflet-overlay-pane", self.m["in_outline"]["pane"])

    def test_the_yard_stays_in_the_picture(self):
        """F457: choosing a row took the map to that find, and it stayed at a
        neighbour's house when the review had closed."""
        v = self.m["view"]
        home = {"off": 0, "zoom": 20, "yard": True, "far": False}
        self.assertEqual(v["near"], home)
        self.assertTrue(v["far"]["yard"] and v["far"]["far"], v["far"])
        self.assertLess(v["far"]["zoom"], 20)
        self.assertEqual(v["clicked"], v["far"], "a click moved the map")
        self.assertEqual(v["back"], home)
        self.assertEqual(v["far_again"], v["far"])
        self.assertEqual(v["closed"], home)
        before, after = v["by_hand"]
        self.assertEqual(before, after, "the person's own view was taken away")

    def test_unticked_off_the_map_and_all_back_when_it_closes(self):
        self.assertEqual(self.m["hidden"], [False, False])
        self.assertEqual(self.m["ticked_again"], [True, False])
        self.assertEqual(self.m["closed"], {"tree": True, "house": True,
                                            "pane": {"numbers": 0,
                                                     "rings": 0}})


class ThePageLoadsIt(unittest.TestCase):

    def test_the_map_page_loads_it_after_what_it_reads(self):
        page = (_ROOT / "html" / "map.html").read_text(encoding="utf-8")
        scripts = [line.strip() for line in page.splitlines()
                   if line.strip().startswith('<script src="map/')]
        at = scripts.index('<script src="map/14-scan-review.js"></script>')
        for before in ("05-features.js", "06-overlays.js", "01-core.js"):
            self.assertLess(scripts.index(
                f'<script src="map/{before}"></script>'), at)


if __name__ == "__main__":
    unittest.main()
