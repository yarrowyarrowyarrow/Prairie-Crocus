"""
tests/test_city_trees.py — a city's own tree records in *Scan this area*
(V3.95, F306).

``src/city_trees.py`` asks a city's tree inventory and canopy map for a yard's
box, names the crowns the LiDAR measured after the trees the city looks
after, and sizes a city tree no crown was measured for from its trunk. The
suite has no network: each fetch is given a ``get``, and the rows are shaped
as Edmonton's open-data server sends them (strings for numbers).
"""

import os
import sys
import threading
import time
import unittest
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import city_trees as ct  # noqa: E402
from src.region import regions  # noqa: E402

BOX = {"south": 53.5, "north": 53.501, "west": -113.52, "east": -113.518}
#: The catalogue's trees as ``existing_trees.catalogue_trees()`` gives them.
CATALOGUE = [("Ulmus americana", "American Elm", "deciduous"),
             ("Picea glauca", "White Spruce", "evergreen"),
             ("Larix laricina", "Tamarack", "deciduous"),
             ("Juniperus scopulorum", "Rocky Mountain Juniper", "")]


def _pack():
    return regions()["edmonton"].scan


class TheQueries(unittest.TestCase):

    def test_the_inventory_is_asked_for_the_box(self):
        url = ct.inventory_url(_pack()["trees"], BOX)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        self.assertEqual(q["$where"], [
            "within_box(geometry_point,53.501,-113.52,53.5,-113.518)"])
        self.assertTrue(url.startswith("https://data.edmonton.ca/"))

    def test_the_canopy_map_only_for_its_tree_classes(self):
        url = ct.canopy_url(_pack()["canopy"], BOX)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        self.assertEqual(q["$select"], ["type,geometry_multipolygon"])
        self.assertIn("type in ('Tree-Conf','Tree-Dec')", q["$where"][0])


class TheFetch(unittest.TestCase):

    def test_an_answer_and_each_failure(self):
        self.assertEqual(ct.fetch("u", get=lambda u, timeout: ([{"a": 1}],
                                                                "")),
                         ([{"a": 1}], ""))
        self.assertEqual(ct.fetch("u", get=lambda u, timeout: (None,
                                                                "timeout")),
                         (None, "timeout"))
        self.assertEqual(ct.fetch("u", get=lambda u, timeout: (None, "")),
                         (None, "unreachable"))
        # An error object, not rows.
        self.assertEqual(ct.fetch("u", get=lambda u, timeout: (
            {"error": True}, "")), (None, "unreadable"))

    def test_a_slow_answer_is_asked_again_and_the_first_taken(self):
        calls, release = [], threading.Event()

        def get(url, timeout):
            calls.append(time.monotonic())
            if len(calls) == 1:
                release.wait(5)              # the server's slow answer
                return [{"slow": True}], ""
            return [{"fast": True}], ""
        started = time.monotonic()
        rows, why = ct.fetch("u", get=get, hedge_s=0.05)
        release.set()
        self.assertEqual((rows, why), ([{"fast": True}], ""))
        self.assertEqual(len(calls), 2)
        self.assertLess(time.monotonic() - started, 2.0)

    def test_a_quick_answer_is_not_asked_twice(self):
        calls = []
        ct.fetch("u", get=lambda u, timeout: calls.append(u) or ([], ""),
                 hedge_s=1.0)
        self.assertEqual(calls, ["u"])

    def test_a_failed_second_ask_does_not_hide_the_first_answer(self):
        release = threading.Event()
        calls = []

        def get(url, timeout):
            calls.append(url)
            if len(calls) == 1:
                release.wait(0.3)
                return [{"late": True}], ""
            return None, "timeout"
        rows, _why = ct.fetch("u", get=get, hedge_s=0.05)
        self.assertEqual(rows, [{"late": True}])


class TheRows(unittest.TestCase):

    def test_the_inventory_rows(self):
        rows = [{"latitude": "53.5005", "longitude": "-113.519",
                 "species": "Ash, Green",
                 "species_botanical": "Fraxinus pennsylvanica Patmore",
                 "genus": "Fraxinus", "diameter_breast_height": "17",
                 "planted_date": "1990-05-01T00:00:00.000",
                 "location_type": "Boulevard"},
                {"species": "no place"},
                {"latitude": "53.5", "longitude": "nan"},
                "not a row",
                {"latitude": "53.5001", "longitude": "-113.5185",
                 "planted_date": "unknown"}]
        got = ct.parse_inventory(rows, _pack()["trees"])
        self.assertEqual(len(got), 2)
        self.assertEqual(got[0], {
            "lat": 53.5005, "lng": -113.519, "common": "Ash, Green",
            "botanical": "Fraxinus pennsylvanica Patmore",
            "genus": "Fraxinus", "trunk_cm": 17.0, "planted": "1990",
            "where": "Boulevard"})
        self.assertEqual((got[1]["planted"], got[1]["trunk_cm"]), ("", None))

    def test_the_canopy_rows(self):
        ring = [[-113.519, 53.5], [-113.5189, 53.5], [-113.5189, 53.5001],
                [-113.519, 53.5]]
        rows = [{"type": "Tree-Conf", "geometry_multipolygon": {
                    "type": "MultiPolygon", "coordinates": [[ring], [ring]]}},
                {"type": "Tree-Dec", "geometry_multipolygon": {
                    "type": "Polygon", "coordinates": [ring]}},
                {"type": "Shrub", "geometry_multipolygon": {
                    "type": "Polygon", "coordinates": [ring]}},
                {"type": "Tree-Dec", "geometry_multipolygon": {
                    "type": "Polygon", "coordinates": [ring[:3]]}}]
        got = ct.parse_canopy(rows, _pack()["canopy"])
        self.assertEqual([f for _r, f in got],
                         ["evergreen", "evergreen", "deciduous"])
        self.assertEqual(got[0][0], ring)


class TheNames(unittest.TestCase):

    def test_a_city_name_said_the_usual_way_round(self):
        self.assertEqual(ct.plain_common("Ash, Green"), "Green Ash")
        self.assertEqual(ct.plain_common("Spruce, Colorado "),
                         "Colorado Spruce")
        self.assertEqual(ct.plain_common("Linden"), "Linden")

    def test_evergreen_by_the_catalogue_then_by_botany(self):
        self.assertEqual(ct.foliage_of_genus("Picea", CATALOGUE), "evergreen")
        # A larch is a conifer that drops its needles.
        self.assertEqual(ct.foliage_of_genus("Larix", CATALOGUE), "deciduous")
        # The catalogue's juniper says nothing; botany does.
        self.assertEqual(ct.foliage_of_genus("Juniperus", CATALOGUE),
                         "evergreen")
        self.assertEqual(ct.foliage_of_genus("Pinus", []), "evergreen")
        self.assertEqual(ct.foliage_of_genus("Tilia", []), "deciduous")
        self.assertIsNone(ct.foliage_of_genus("", CATALOGUE))

    def test_a_tree_of_ours_is_drawn_as_itself(self):
        got = ct.names_for({"botanical": "Ulmus americana Brandon",
                            "common": "Elm, American"}, CATALOGUE)
        self.assertEqual(got, {"tree_species": "Ulmus americana",
                               "label": "American Elm",
                               "tree_foliage": "deciduous"})

    def test_a_variety_of_a_tree_is_that_tree(self):
        got = ct.names_for({"botanical": "Picea glauca var. albertiana",
                            "common": "Spruce, White"}, CATALOGUE)
        self.assertEqual(got, {"tree_species": "Picea glauca",
                               "label": "White Spruce",
                               "tree_foliage": "evergreen"})

    def test_a_tree_not_ours_keeps_the_citys_name(self):
        """It is its own kind where the app knows that (V5.39, F585:
        ``town_trees``), else the kind nearest to it, else neither."""
        got = ct.names_for({"botanical": "Fraxinus pennsylvanica Patmore",
                            "common": "Ash, Green", "genus": "Fraxinus"},
                           CATALOGUE)
        self.assertEqual(got, {"label": "Green Ash",
                               "tree_species": "Fraxinus pennsylvanica",
                               "tree_foliage": "deciduous"})
        got = ct.names_for({"botanical": "Prunus cerasus Evans",
                            "common": "Cherry, Sour"}, CATALOGUE)
        self.assertEqual(got["tree_species"], "Prunus cerasus")
        # No common name: the scientific one; no genus field: the name's.
        got = ct.names_for({"botanical": "Picea abies"}, CATALOGUE)
        self.assertEqual(got, {"label": "Picea abies",
                               "tree_like": "Picea glauca",
                               "tree_foliage": "evergreen"})
        got = ct.names_for({"botanical": "Acer saccharinum",
                            "common": "Maple, Silver"}, CATALOGUE)
        self.assertEqual(got, {"label": "Silver Maple",
                               "tree_foliage": "deciduous"})
        self.assertEqual(ct.names_for({}, CATALOGUE)["label"], "Tree")

    def test_what_the_card_says(self):
        self.assertEqual(ct.record_words(
            {"where": "Boulevard", "trunk_cm": 17.0, "planted": "1990"},
            "a City tree"),
            "A City tree (boulevard), trunk 17 cm, planted 1990")
        self.assertEqual(ct.record_words({}), "A city tree")


class TheUnmeasured(unittest.TestCase):

    def test_size_grows_with_the_trunk_and_stops(self):
        self.assertEqual(ct.size_from_trunk(None), (3.2, 0.6))
        self.assertEqual(ct.size_from_trunk(30), (11.4, 3.3))
        self.assertEqual(ct.size_from_trunk(200), (20.0, 8.0))
        small, big = ct.size_from_trunk(10), ct.size_from_trunk(40)
        self.assertLess(small[0], big[0])
        self.assertLess(small[1], big[1])

    def test_a_column_is_as_narrow_as_its_kind(self):
        aspen = {"lat": 53.5005, "lng": -113.519, "genus": "Populus",
                 "common": "Aspen, Swedish Columnar", "trunk_cm": 30.0,
                 "botanical": "Populus tremula Erecta"}
        item = ct.unmeasured_item(aspen, CATALOGUE, "a City tree")
        self.assertEqual((item["height_m"], item["radius_m"]), (11.4, 1.1))
        self.assertEqual(ct.unmeasured_item({**aspen, "trunk_cm": None},
                                            CATALOGUE, "")["radius_m"], 0.3)
        # Every other kind keeps the rule's own.
        for name in ("Tilia cordata", "Picea pungens", "Ulmus americana", ""):
            self.assertEqual(ct.size_from_trunk(30, name), (11.4, 3.3), name)

    def test_a_city_tree_no_crown_was_measured_for(self):
        item = ct.unmeasured_item(
            {"lat": 53.5005, "lng": -113.519, "common": "Spruce, Colorado",
             "botanical": "Picea pungens", "genus": "Picea",
             "trunk_cm": 30.0, "planted": "2021", "where": "Park"},
            CATALOGUE, "a City tree")
        self.assertEqual(item["kind"], "tree")
        self.assertEqual((item["height_m"], item["radius_m"]), (11.4, 3.3))
        self.assertEqual(item["label"], "Colorado Spruce")
        self.assertEqual(item["foliage"], "evergreen")
        self.assertEqual(item["source"], "city")
        # It says it is an estimate (P9).
        self.assertIn("estimated", item["detect_confidence"])
        self.assertEqual(item["extra"]["tree_record"],
                         "A City tree (park), trunk 30 cm, planted 2021")


class TheMeasuredCrowns(unittest.TestCase):

    def test_a_crown_the_city_named_and_one_it_classed(self):
        named = {"kind": "tree", "label": "Tree", "source": "lidar",
                 "seed": {"botanical": "Ulmus americana",
                          "common": "Elm, American", "trunk_cm": 50.0,
                          "where": "Boulevard"}}
        classed = {"kind": "tree", "label": "Tree", "source": "lidar",
                   "foliage": "evergreen"}
        bare = {"kind": "tree", "label": "Tree", "source": "lidar"}
        ct.name_crowns([named, classed, bare], CATALOGUE, "a City tree",
                       "the canopy map")
        self.assertNotIn("seed", named)
        self.assertEqual(named["label"], "American Elm")
        self.assertEqual(named["foliage"], "deciduous")
        self.assertEqual(named["source"], "city+lidar")
        self.assertEqual(named["extra"]["tree_species"], "Ulmus americana")
        self.assertEqual(named["extra"]["tree_record"],
                         "A City tree (boulevard), trunk 50 cm")
        # The class is the city's, and the card says so.
        self.assertEqual(classed["extra"], {"foliage_from": "the canopy map"})
        self.assertEqual(classed["source"], "lidar")
        # Nobody's record: nothing said of it.
        self.assertEqual(bare["extra"], {})
        self.assertEqual(bare["label"], "Tree")


if __name__ == "__main__":
    unittest.main()
