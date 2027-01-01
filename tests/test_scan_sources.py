"""
tests/test_scan_sources.py — every source *Scan this area* reads, at once
(V3.95, F306).

``src/scan_sources.py`` asks the map (the offline pack, else the map tiles,
else OpenStreetMap's query servers), the city's LiDAR and its two tree records
for a yard at the same time, measures what stands there, and puts it into the
design: measured buildings and trees, the heights of buildings an earlier scan
left at OpenStreetMap's placeholder, and in place of the trees an earlier scan
guessed. Every reader is injected: the suite has no network, and the geometry
is ``tests/test_lidar_features.py``'s.
"""

import os
import sys
import threading
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import frontage  # noqa: E402
from src import lidar_features  # noqa: E402
from src import scan_sources as ss  # noqa: E402
from src.osm_features import UNREACHABLE, Unanswered  # noqa: E402

BOX = {"south": 53.5, "north": 53.501, "west": -113.52, "east": -113.518}
SCAN = {
    "trees": {"name": "the test inventory", "url": "https://example.org/t",
              "point": "p", "owner_words": "a City tree",
              "fields": {"common": "species", "botanical": "species_botanical",
                         "genus": "genus", "trunk_cm": "dbh", "lat": "latitude",
                         "lng": "longitude", "where": "location_type"}},
    "canopy": {"name": "the test canopy map", "url": "https://example.org/c",
               "shape": "g", "kind": "type",
               "foliage": {"Tree-Conf": "evergreen", "Tree-Dec": "deciduous"}},
}
CATALOGUE = [("Ulmus americana", "American Elm", "deciduous")]
INVENTORY = [
    # Named by a crown the LiDAR measured.
    {"latitude": "53.5002", "longitude": "-113.519", "species": "Elm, American",
     "species_botanical": "Ulmus americana", "genus": "Ulmus", "dbh": "40",
     "location_type": "Boulevard"},
    # No crown: planted since the survey.
    {"latitude": "53.5003", "longitude": "-113.5188", "species": "Ash, Green",
     "species_botanical": "Fraxinus pennsylvanica", "genus": "Fraxinus",
     "dbh": "6", "location_type": "Boulevard"},
    # In the box but outside the yard the heights were read for.
    {"latitude": "53.5009", "longitude": "-113.5185", "species": "Spruce, Blue",
     "genus": "Picea"},
]


def ring(lat, lng, d=0.00005):
    return [[lng - d, lat - d], [lng + d, lat - d], [lng + d, lat + d],
            [lng - d, lat + d], [lng - d, lat - d]]


class Survey:
    name, flown = "the test survey", "June 2025"


class Heights:
    """What ``measure`` is given; only ``in_yard`` is read here."""
    bbox = BOX

    @staticmethod
    def in_yard(lat, lng):
        return lat < 53.5008


def fake_measure(heights, outlines, seeds, *, canopy=(), **_kw):
    """``lidar_features.measure`` with no geometry: every outline's roof seen
    at 7.5 m and moved 3 m east, a garage of its own, a crown for the first
    city tree and one nobody named."""
    from src.lidar_features import _move_ring
    out = []
    for item in outlines:
        got = dict(item, height_m=7.5, height_measured=True)
        got["footprint"] = _move_ring(item["footprint"], 0.0, 3.0)
        got["lng"] = item["lng"] + 3.0 / 66200.0
        out.append(got)
    out.append({"kind": "building", "lat": 53.5004, "lng": -113.5195,
                "height_m": 3.1, "radius_m": 2.5, "source": "lidar",
                "footprint": ring(53.5004, -113.5195),
                "label": "Building (LiDAR)", "height_measured": True})
    first = next((s for s in seeds if s[2]["common"] == "Elm, American"),
                 None)
    trees = [{"kind": "tree", "lat": first[0], "lng": first[1],
              "height_m": 14.2, "radius_m": 5.1, "label": "Tree (LiDAR)",
              "source": "lidar", "foliage": "deciduous", "seed": first[2],
              "detect_confidence": "measured (LiDAR)", "dedupe_m": 4.0}
             ] if first else []
    trees += [{"kind": "tree", "lat": 53.5006, "lng": -113.5192,
              "height_m": 9.0, "radius_m": 3.0, "label": "Tree (LiDAR)",
              "source": "lidar", "foliage": "evergreen", "seed": None,
              "detect_confidence": "measured (LiDAR)", "dedupe_m": 2.4}]
    return {"buildings": out, "trees": trees, "moved_m": (3.0, 0.0)}


def get(url, timeout):
    if url.startswith(SCAN["trees"]["url"]):
        return list(INVENTORY), ""
    return [], ""


class TheMap(unittest.TestCase):
    """The offline pack, else the map tiles, else the query servers."""

    def _readers(self, pack=None, tiles=None, overpass=None):
        asked = []

        def read(name, answer):
            def fn(bbox, why=None):
                asked.append(name)
                if answer is None and why is not None:
                    why.append(Unanswered("h", UNREACHABLE, name))
                return answer
            return fn
        return asked, {"pack": lambda b: (asked.append("pack") or pack),
                       "tiles": read("tiles", tiles),
                       "overpass": read("overpass", overpass)}

    def test_the_pack_first_with_the_tiles_streets(self):
        asked, readers = self._readers(
            pack=[{"kind": "building"}],
            tiles={"buildings": [{"kind": "x"}], "roads": [{"kind": "road"}]})
        got = ss.map_items(BOX, why=[], **readers)
        self.assertEqual(asked, ["pack", "tiles"])
        self.assertEqual(got["from"], ss.FROM_PACK)
        self.assertEqual(got["buildings"], [{"kind": "building"}])
        self.assertEqual(got["roads"], [{"kind": "road"}])

    def test_the_tiles_before_the_query_servers(self):
        deck = {"kind": "bridge", "line": [[0, 0], [1, 1]]}
        asked, readers = self._readers(
            tiles={"buildings": [{"kind": "building"}], "roads": [],
                   "bridges": [deck]},
            overpass={"buildings": []})
        got = ss.map_items(BOX, why=[], **readers)
        self.assertEqual(asked, ["pack", "tiles"])
        self.assertEqual(got["from"], ss.FROM_TILES)
        self.assertEqual(got["bridges"], [deck])      # V3.96

    def test_the_query_servers_last_and_then_why(self):
        why = []
        asked, readers = self._readers(overpass={"buildings": [], "trees": [
            {"kind": "tree"}], "roads": []})
        got = ss.map_items(BOX, why=why, **readers)
        self.assertEqual(asked, ["pack", "tiles", "overpass"])
        self.assertEqual(got["from"], ss.FROM_OVERPASS)
        self.assertEqual(got["trees"], [{"kind": "tree"}])
        why = []
        _asked, readers = self._readers()
        got = ss.map_items(BOX, why=why, **readers)
        self.assertEqual([u.detail for u in got["failed"]],
                         ["tiles", "overpass"])

    def test_a_broken_pack_is_no_pack(self):
        def broken(_b):
            raise OSError("disk")
        _asked, readers = self._readers(tiles={"buildings": [], "roads": []})
        readers["pack"] = broken
        with self.assertLogs(ss.log, "ERROR"):
            got = ss.map_items(BOX, why=[], **readers)
        self.assertEqual(got["from"], ss.FROM_TILES)


class TheGather(unittest.TestCase):

    def setUp(self):
        orig = lidar_features.measure
        lidar_features.measure = fake_measure
        self.addCleanup(setattr, lidar_features, "measure", orig)
        self.map = {"buildings": [
            {"kind": "building", "lat": 53.5001, "lng": -113.5195,
             "footprint": ring(53.5001, -113.5195), "height_m": 5.0,
             "source": "osm"},
            {"kind": "building", "lat": 53.5007, "lng": -113.5185,
             "height_m": 5.0, "source": "osm"}],           # no outline
            "roads": [], "from": ss.FROM_TILES}

    def _gather(self, lidar=(Heights(), ""), **kw):
        return ss.gather(BOX, catalogue=CATALOGUE, scan=SCAN,
                         survey=kw.pop("survey", Survey()),
                         read_map=lambda b: self.map,
                         read_lidar=lambda b, s, cache_dir=None: lidar,
                         get=get, **kw)

    def test_the_maps_bridges_reach_the_measure(self):
        """V3.96: a deck the map calls a bridge is no building."""
        seen = {}

        def spy(heights, outlines, seeds, *, bridges=(), **kw):
            seen["bridges"] = bridges
            return fake_measure(heights, outlines, seeds, **kw)
        lidar_features.measure = spy
        self.map["bridges"] = [{"kind": "bridge", "line": [[1, 2], [3, 4]]}]
        self._gather()
        self.assertEqual(seen["bridges"], [[[1, 2], [3, 4]]])

    def test_measured_and_named(self):
        old = [{"lat": 53.5005, "lng": -113.519,
                "footprint": ring(53.5005, -113.519)},
               {"lat": 53.5005, "lng": -113.518}]          # no ring: skipped
        got = self._gather(outlines=old)
        self.assertTrue(got["measured"])
        self.assertEqual((got["records"], got["named"]), (3, 1))
        # The map's outlined building measured, the one with none as it
        # came, then the LiDAR's own roof.
        self.assertEqual([(b.get("source"), b["height_m"])
                          for b in got["buildings"]],
                         [("osm", 7.5), ("osm", 5.0), ("lidar", 3.1)])
        # The outline already in the design: its index, its height, moved.
        (i, height, footprint, _roof), = got["updates"]
        self.assertEqual((i, height), (0, 7.5))
        self.assertNotEqual(footprint, old[0]["footprint"])
        # The named crown, the crown nobody named, and the city tree the
        # survey saw no crown for (the one outside the yard is not added).
        labels = [(t["label"], t["source"]) for t in got["trees"]]
        self.assertEqual(labels, [("American Elm", "city+lidar"),
                                  ("Tree (LiDAR)", "lidar"),
                                  ("Green Ash", "city")])
        self.assertNotIn("seed", got["trees"][0])
        self.assertEqual(got["trees"][1]["extra"],
                         {"foliage_from": "the test canopy map"})
        self.assertIn("estimated", got["trees"][2]["detect_confidence"])

    def test_without_the_lidar_the_city_trees_are_estimated(self):
        got = self._gather(lidar=(None, "unreachable"))
        self.assertFalse(got["measured"])
        self.assertEqual(got["lidar_why"], "unreachable")
        self.assertEqual([t["source"] for t in got["trees"]], ["city"] * 3)
        self.assertEqual(got["updates"], [])
        words = ss.words(got)
        self.assertIn("Couldn't reach the test survey", words)
        self.assertIn("canopy-height map instead", words)

    def test_where_there_is_no_survey_none_is_asked(self):
        asked = []
        got = ss.gather(BOX, catalogue=CATALOGUE, scan={},
                        read_map=lambda b: self.map,
                        read_lidar=lambda *a, **k: asked.append(a),
                        get=lambda u, timeout: asked.append(u))
        self.assertEqual(asked, [])
        self.assertIsNone(got["lidar_why"])
        self.assertFalse(got["measured"])
        # Only how long it took: nothing measured, nothing that failed.
        self.assertRegex(ss.words(got), r"^\(\d+\.\d s\)$")

    def test_a_source_that_breaks_does_not_end_the_scan(self):
        def broken(_b):
            raise RuntimeError("a bug in the map reader")
        with self.assertLogs(ss.log, "ERROR"):
            got = ss.gather(BOX, catalogue=CATALOGUE, scan=SCAN,
                            survey=Survey(), read_map=broken,
                            read_lidar=lambda b, s, cache_dir=None: (
                                Heights(), ""), get=get)
        self.assertEqual(got["map"], {"failed": []})
        self.assertTrue(got["measured"])

    def test_every_source_at_once(self):
        live, most = [0], [0]
        lock = threading.Lock()

        def slow(answer):
            def fn(*_a, **_k):
                with lock:
                    live[0] += 1
                    most[0] = max(most[0], live[0])
                time.sleep(0.2)
                with lock:
                    live[0] -= 1
                return answer
            return fn
        ss.gather(BOX, catalogue=CATALOGUE, scan=SCAN, survey=Survey(),
                  read_map=slow(self.map),
                  read_lidar=slow((Heights(), "")), get=slow(([], "")))
        # The map, the LiDAR, the inventory and the canopy map.
        self.assertEqual(most[0], 4)

    def test_the_words(self):
        got = self._gather()
        words = ss.words(got, updated=2, replaced=3)
        # V3.96: the owner found the panel said too much.
        self.assertEqual(words, "Measured from the test survey (June 2025); "
                                "1 tree named by the city. Measured 2 "
                                "buildings already on the map. Replaced 3 "
                                "guessed trees. (%.1f s)" % got["seconds"])
        # The outlines' move is the log's.
        with self.assertLogs(ss.log, "INFO") as said:
            ss.words(got)
        self.assertIn("moved 3.0 m east", said.output[0])


class IntoTheDesign(unittest.TestCase):

    def _project(self):
        house = ring(53.5005, -113.519)
        return {"features": [
            {"type": "Feature",
             "geometry": {"type": "Polygon", "coordinates": [house]},
             "properties": {"element_type": "canopy_footprint",
                            "source": "osm", "height_m": 5.0,
                            "lat": 53.5005, "lng": -113.519}},
            # A building someone drew: not the scan's to measure.
            {"type": "Feature",
             "geometry": {"type": "Polygon",
                          "coordinates": [ring(53.5002, -113.5185)]},
             "properties": {"element_type": "canopy_footprint",
                            "height_m": 4.0, "lat": 53.5002,
                            "lng": -113.5185}},
            self._tree(53.5006, -113.5192, "canopy-height"),
            self._tree(53.5003, -113.5193, "canopy-height",
                       tree_species="Picea glauca"),
            self._tree(53.5001, -113.5194, None),
            self._tree(53.5020, -113.5194, "canopy-height"),     # not here
            {"type": "Feature", "geometry": {"type": "LineString",
                                             "coordinates": [[0, 0], [1, 1]]},
             "properties": {"element_type": frontage.ROAD_ELEMENT_TYPE}},
        ]}

    @staticmethod
    def _tree(lat, lng, source, **props):
        p = {"element_type": "existing_tree", "height_m": 8.0}
        if source:
            p["source"] = source
        p.update(props)
        return {"type": "Feature",
                "geometry": {"type": "Point", "coordinates": [lng, lat]},
                "properties": p}

    def test_what_an_earlier_scan_left(self):
        project = self._project()
        feats, outlines = ss.unmeasured_outlines(project, BOX)
        self.assertEqual(feats, [project["features"][0]])
        self.assertEqual(outlines[0]["footprint"],
                         project["features"][0]["geometry"]["coordinates"][0])
        project["features"][0]["properties"]["height_measured"] = True
        # Measured before V4.17, with no roof's form: measured again.
        self.assertEqual(len(ss.unmeasured_outlines(project, BOX)[0]), 1)
        # With its roof's form and nothing of its low parts (before V5.36):
        # once more, and its outline is the map's own, as a scan left it.
        project["features"][0]["properties"]["roof_form"] = "gable"
        (again,) = ss.unmeasured_outlines(project, BOX)[1]
        self.assertTrue(again["seen"])
        # Looked at, and none found: not again.
        project["features"][0]["properties"]["roof_parts"] = []
        self.assertEqual(ss.unmeasured_outlines(project, BOX), ([], []))
        guessed = ss.guessed_trees(project, BOX)
        self.assertEqual(guessed, [project["features"][2]])

    def _gathered(self, project, moved=True):
        """A rescan: the map's copy of the house, moved onto its roof and
        measured, as ``gather`` returns it."""
        old = project["features"][0]
        east = 3.0 if moved else 0.0
        new_ring = lidar_features._move_ring(
            old["geometry"]["coordinates"][0], 0.0, east)
        house = {"kind": "building", "lat": 53.5005,
                 "lng": -113.519 + east / 66200.0, "footprint": new_ring,
                 "height_m": 7.5, "height_measured": True, "source": "osm"}
        tree = {"kind": "tree", "lat": 53.5007, "lng": -113.5186,
                "height_m": 11.0, "radius_m": 4.0, "label": "Tree (LiDAR)",
                "source": "lidar", "dedupe_m": 3.2}
        return {"map": {"buildings": [dict(house, height_m=5.0)],
                        "roads": [], "from": ss.FROM_TILES},
                "buildings": [house], "trees": [tree], "measured": True,
                "updates": [(0, 7.5, new_ring if moved else None)],
                "moved_m": (east, 0.0)}

    def test_a_rescan_measures_moves_and_replaces(self):
        project = self._project()
        feats, _o = ss.unmeasured_outlines(project, BOX)
        got = ss.apply_to_project(project, self._gathered(project), bbox=BOX,
                                  outline_feats=feats)
        self.assertEqual((got["updated"], got["replaced"]), (1, 1))
        house = project["features"][0]["properties"]
        self.assertEqual(house["height_m"], 7.5)
        self.assertTrue(house["height_measured"])
        self.assertAlmostEqual(house["lng"], -113.519 + 3.0 / 66200.0,
                               places=5)
        # The map's copy of the house is the same house, not a second one,
        # though both moved 3 m: the old one was moved first.
        buildings = [f for f in project["features"]
                     if f["properties"]["element_type"] == "canopy_footprint"]
        self.assertEqual(len(buildings), 2)
        # The guessed tree is gone; the one named, the one placed by hand
        # and the one outside the box stay; the measured one came.
        trees = [f["properties"].get("source") for f in project["features"]
                 if f["properties"]["element_type"] == "existing_tree"]
        self.assertEqual(trees, ["canopy-height", None, "canopy-height",
                                 "lidar"])
        self.assertEqual(got["trees_added"], 1)

    def test_an_outline_moved_but_not_measured_moves_all_the_same(self):
        project = self._project()
        feats, _o = ss.unmeasured_outlines(project, BOX)
        gathered = self._gathered(project)
        gathered["updates"] = [(0, None, gathered["updates"][0][2])]
        gathered["buildings"][0].pop("height_measured")
        got = ss.apply_to_project(project, gathered, bbox=BOX,
                                  outline_feats=feats)
        house = project["features"][0]["properties"]
        self.assertEqual(got["updated"], 0)
        self.assertEqual(house["height_m"], 5.0)
        self.assertNotIn("height_measured", house)
        self.assertAlmostEqual(house["lng"], -113.519 + 3.0 / 66200.0,
                               places=5)
        self.assertEqual(sum(1 for f in project["features"]
                             if f["properties"]["element_type"]
                             == "canopy_footprint"), 2)

    def test_the_streets_are_kept_when_none_were_read(self):
        project = self._project()
        ss.apply_to_project(project, self._gathered(project), bbox=BOX)
        self.assertEqual(sum(1 for f in project["features"]
                             if f["properties"]["element_type"]
                             == frontage.ROAD_ELEMENT_TYPE), 1)
        # The query servers answering with none says there are none.
        gathered = self._gathered(project)
        gathered["map"]["from"] = ss.FROM_OVERPASS
        ss.apply_to_project(project, gathered, bbox=BOX)
        self.assertEqual(sum(1 for f in project["features"]
                             if f["properties"]["element_type"]
                             == frontage.ROAD_ELEMENT_TYPE), 0)

    def test_unmeasured_trees_leave_the_guesses_alone(self):
        project = self._project()
        gathered = self._gathered(project, moved=False)
        gathered["measured"] = False
        gathered["map"]["trees"] = [{"kind": "tree", "lat": 53.5004,
                                     "lng": -113.5187, "height_m": 6.0,
                                     "radius_m": 2.0, "source": "osm"}]
        got = ss.apply_to_project(project, gathered, bbox=BOX)
        self.assertEqual(got["replaced"], 0)
        sources = [f["properties"].get("source") for f in project["features"]
                   if f["properties"]["element_type"] == "existing_tree"]
        self.assertEqual(sources.count("canopy-height"), 3)
        self.assertIn("osm", sources)

    def test_the_lidars_buildings_when_the_map_failed(self):
        project = {"features": []}
        gathered = {"map": {"failed": [Unanswered("h", UNREACHABLE, "x")]},
                    "buildings": [{"kind": "building", "lat": 53.5004,
                                   "lng": -113.5195, "height_m": 3.1,
                                   "radius_m": 2.5, "source": "lidar",
                                   "footprint": ring(53.5004, -113.5195),
                                   "height_measured": True}],
                    "trees": [], "measured": True}
        got = ss.apply_to_project(project, gathered, bbox=BOX)
        self.assertIn("failed", got["osm"])
        self.assertEqual(got["osm"]["added"], 1)
        props = project["features"][0]["properties"]
        self.assertEqual((props["source"], props["height_m"]), ("lidar", 3.1))
        self.assertTrue(props["height_measured"])


def _roof(lat, lng, half, **props):
    """A scanned roof ``2 * half`` metres across."""
    d_lat, d_lng = half / 111_320.0, half / 66_200.0
    return {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [
        [[lng + e * d_lng, lat + n * d_lat] for e, n in
         ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]]},
        "properties": {"element_type": "canopy_footprint", "kind": "building",
                       "label": "Building", "source": "osm",
                       "shape_type": "Building (OSM)", **props}}


class TheHouseIsCalledOne(unittest.TestCase):
    """V5.13: every roof a scan found was called "Building", the person's own
    among fourteen, on the map and on the printed plan."""

    LOT = {"type": "Feature", "properties": {
        "element_type": "property_boundary"}, "geometry": {
        "type": "Polygon", "coordinates": [[
            [-113.5203, 53.4998], [-113.5197, 53.4998], [-113.5197, 53.5002],
            [-113.5203, 53.5002], [-113.5203, 53.4998]]]}}

    def _named(self, *roofs, lot=True):
        project = {"features": [*([self.LOT] if lot else []), *roofs]}
        for _twice in range(2):                       # and so after a rescan
            ss.name_the_house(project)
        return [(r["properties"].get("building"), r["properties"]["label"])
                for r in roofs]

    def test_the_lots_own_and_no_neighbours(self):
        from src.project import kind_words
        from src.sun_shade import describe_feature
        house = _roof(53.5, -113.52, 6, height_m=7.8)
        self.assertEqual(
            self._named(house, _roof(53.5, -113.519, 8),
                        _roof(53.50015, -113.5202, 3)),
            [("house", ""), (None, "Building"), (None, "Building")])
        self.assertEqual(kind_words(house), "House")
        self.assertEqual(describe_feature(house), "House · 8 m tall")

    def test_only_where_it_is_known(self):
        still = [(None, "Building")]
        self.assertEqual(self._named(_roof(53.5, -113.52, 6), lot=False),
                         still, "no outline to say whose it is")
        self.assertEqual(self._named(_roof(53.5, -113.52, 2.5)), still,
                         "a shed, in a lot whose house nobody mapped")
        self.assertEqual(self._named(_roof(53.5, -113.519, 6)), still,
                         "the nearest house, and not in the outline")
        self.assertEqual(
            self._named(_roof(53.5, -113.52, 6, label="The old place")),
            [(None, "The old place")], "it has a name")

    def test_the_map_says_so_at_once(self):
        """It said "Building" until the design was saved and opened again: what
        a scan had just added was of no kind."""
        from src.osm_features import add_features_to_project
        from src.project import feature_to_shape
        project = {"features": [self.LOT]}
        ring = _roof(53.5, -113.52, 6)["geometry"]["coordinates"][0]
        add_features_to_project([{"kind": "building", "lat": 53.5,
                                  "lng": -113.52, "footprint": ring}],
                                project)
        ss.name_the_house(project)
        shape = feature_to_shape(project["features"][1])
        self.assertEqual((shape["label"], shape["kind"], shape["kind_words"]),
                         ("", "building", "House"))

    def test_a_scan_does_it(self):
        house = _roof(53.5, -113.52, 6)
        project = {"features": [self.LOT, house]}
        ss.apply_to_project(project, {"map": {"failed": []}}, bbox=BOX)
        self.assertEqual(house["properties"]["building"], "house")


if __name__ == "__main__":
    unittest.main()
