"""
tests/test_address_book.py — a region pack's own list of addresses (F453, V5.13).

OpenStreetMap's search knew 21 of 40 house lots taken at random in Edmonton.
The City's own list has them all, and an address found in it is sent nowhere.
"""

import gzip
import json
import os
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import address_book as ab  # noqa: E402
from src import property_data, region  # noqa: E402

#: A town of a few streets. No house in it is anybody's.
_TOWN = {
    "81 AVENUE NW": {10423: (53.5180, -113.4950), 10425: (53.5180, -113.4952),
                     10427: (53.5180, -113.4954), 10424: (53.5184, -113.4951)},
    "81 STREET NW": {10423: (53.5510, -113.4640), 10999: (53.5570, -113.4640)},
    "81A AVENUE NW": {10423: (53.5190, -113.4950)},
    "CANTOR LANDING SW": {629: (53.4000, -113.5500)},
    "MILL WOODS ROAD EAST NW": {1411: (53.4600, -113.4000)},
    "MILL WOODS ROAD NW": {2311: (53.4610, -113.4300)},
    "ST GEORGE'S CRESCENT NW": {41: (53.5500, -113.5400)},
    "KINGSWAY NW": {10425: (53.5600, -113.5000)},
}


def _book(streets=None, header=None):
    folder = tempfile.mkdtemp(prefix="sp_addresses_")
    path = os.path.join(folder, "addresses.txt.gz")
    text = ab.packed(header or {"town": "Prairieton", "province": "Alberta"},
                     streets or _TOWN)
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        fh.write(text)
    try:
        return ab._read(path)
    finally:
        shutil.rmtree(folder, ignore_errors=True)


class _InPrairieton(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.book = _book()

    def setUp(self):
        patch = mock.patch.object(ab, "book_for", return_value=self.book)
        patch.start()
        self.addCleanup(patch.stop)

    def labels(self, text, **kw):
        return [(h["match"], h["label"]) for h in ab.find(text, **kw)]


class TestWhatWasTyped(_InPrairieton):

    HOUSE = [("house", "10423 81 Avenue NW, Prairieton, Alberta")]

    def test_however_it_is_typed(self):
        for text in ("10423 81 Avenue NW", "10423 81 ave", "10423 - 81 Ave.",
                     "10423-81 Avenue nw", "10423 81st avenue",
                     "10423, 81 Avenue NW, Prairieton, Alberta, T6E 1X6, "
                     "Canada",
                     "10423 81 ave prairieton ab t6e1x6", "#12, 10423 81 Ave",
                     "12-10423 81 Avenue", "Suite 12 10423 81 ave",
                     "10423B 81 Avenue"):
            with self.subTest(text):
                self.assertEqual(self.labels(text), self.HOUSE)

    def test_a_letter_in_the_street_is_another_street(self):
        for text in ("10423 81A Avenue", "10423 81 a ave"):
            with self.subTest(text):
                self.assertEqual(self.labels(text), [
                    ("house", "10423 81A Avenue NW, Prairieton, Alberta")])

    def test_names_as_people_write_them(self):
        for text, label in (
                ("41 St. Georges Cres", "41 St George's Crescent NW"),
                ("41 saint george’s crescent", "41 St George's Crescent NW"),
                ("629 cantor ldg", "629 Cantor Landing SW"),
                ("1411 mill woods rd e", "1411 Mill Woods Road East NW"),
                ("10425 Kingsway", "10425 Kingsway NW")):
            with self.subTest(text):
                self.assertEqual(self.labels(text), [
                    ("house", f"{label}, Prairieton, Alberta")])

    def test_what_was_left_out_is_asked_and_not_guessed(self):
        """81 what? Both, for the person to choose from."""
        self.assertEqual(sorted(self.labels("10423 81")), [
            ("like", "10423 81 Avenue NW, Prairieton, Alberta"),
            ("like", "10423 81 Street NW, Prairieton, Alberta")])
        # …and the street that has not that number is still a street.
        self.assertEqual(self.labels("10425 81"), [
            ("like", "10425 81 Avenue NW, Prairieton, Alberta"),
            ("near", "10425 81 Street NW, Prairieton, Alberta")])
        self.assertEqual(self.labels("1411 mill woods road"), [
            ("like", "1411 Mill Woods Road East NW, Prairieton, Alberta")])

    def test_another_quarter_of_the_city_is_offered(self):
        self.assertEqual(self.labels("629 Cantor Landing NW"), [
            ("like", "629 Cantor Landing SW, Prairieton, Alberta")])

    def test_a_number_nobody_has_is_the_nearest_and_says_so(self):
        hit, = ab.find("10421 81 Avenue")
        self.assertEqual(hit["match"], ab.NEAR)
        self.assertEqual(hit["address"],
                         "10421 81 Avenue NW, Prairieton, Alberta")
        self.assertEqual((hit["lat"], hit["lng"]), (53.5180, -113.4950))

    def test_a_number_off_the_end_of_the_street_is_not_here(self):
        """A slip, or another town's 81 Avenue: the outside search is asked."""
        self.assertEqual(ab.find("4916 81 Avenue"), [])

    def test_what_is_not_an_address_here(self):
        for text in ("10423 81 Avenue, Leduc", "81 Avenue", "Prairieton",
                     "53.5461, -113.4938", "53.5461 -113.4938", "10423", "",
                     None, "Hawrelak Park", "12 Elise Close"):
            with self.subTest(text):
                self.assertEqual(ab.find(text), [])

    def test_a_street_misspelled(self):
        hit, = ab.like("629 Canter Landing")
        self.assertEqual((hit["match"], hit["label"]),
                         ("like", "629 Cantor Landing SW, Prairieton, Alberta"))
        hit, = ab.like("631 Canter Landing")
        self.assertEqual((hit["match"], hit["address"]),
                         ("near", "631 Cantor Landing SW, Prairieton, Alberta"))
        self.assertEqual(ab.like("12 Elise Close, St. Albert"), [])

    def test_a_map_somewhere_else_is_another_town(self):
        """…unless this one is named."""
        calgary = (51.05, -114.07)
        self.assertEqual(self.labels("10423 81 Avenue", near=calgary), [])
        self.assertEqual(
            self.labels("10423 81 Avenue, Prairieton", near=calgary),
            self.HOUSE)
        self.assertEqual(self.labels("10423 81 Avenue", near=(53.5, -113.5)),
                         self.HOUSE)


class TestTheOutsideSearch(_InPrairieton):

    STREET = {"label": "Main Street, Leduc, Alberta, T9E 1A1, Canada",
              "lat": 53.26, "lng": -113.55, "house_number": "", "rank": 26}
    HOUSE = dict(STREET, label="12, Main Street, Leduc, Alberta, T9E 1A1, "
                               "Canada", house_number="12", rank=30)

    def test_the_house_wins_wherever_it_is(self):
        rows = ab.settle("12 Main Street, Leduc", [],
                         [self.STREET, self.HOUSE])
        self.assertEqual([(r["match"], r["label"]) for r in rows],
                         [("", "12 Main Street, Leduc, Alberta")])
        own = ab.find("10421 81 Avenue")
        house = dict(self.HOUSE, house_number="10421")
        self.assertEqual(ab.settle("10421 81 Avenue", own, [house])[0]["lat"],
                         53.26)

    def test_a_street_stands_in_for_its_house(self):
        row, = ab.settle("12 Main Street, Leduc", [], [self.STREET])
        self.assertEqual((row["match"], row["label"], row["address"]),
                         ("near",) + ("12 Main Street, Leduc, Alberta",) * 2)

    def test_a_street_in_pieces_is_one_row(self):
        """However far apart they lie: four rows of the same words were
        offered for one boulevard, and nobody could have told which was
        theirs. The map goes to the middle one, as near as all of them fit."""
        def piece(lng, half=0.001):
            return dict(self.STREET, lng=lng, label="Main Street, Leduc, "
                        "Alberta, T9E 1B7, Canada",
                        box=["53.2599", "53.2601", str(lng - half),
                             str(lng + half)])
        rows = ab.settle("12 Main Street, Leduc", [], [
            piece(-113.57), piece(-113.545), piece(-113.55), piece(-113.53)])
        self.assertEqual([r["label"] for r in rows],
                         ["12 Main Street, Leduc, Alberta"])
        self.assertEqual(rows[0]["lng"], -113.55)
        self.assertEqual(rows[0]["box"], (53.2599, 53.2601, -113.571, -113.529))
        self.assertEqual(ab.view_of(rows[0]), (53.26, -113.55, 16))
        elsewhere = dict(self.STREET, label="Main Street, Calmar, Alberta")
        self.assertEqual(len(ab.settle("12 Main Street", [],
                                       [self.STREET, elsewhere])), 2)

    def test_the_view_is_the_place_s_own(self):
        """A street, all of it, but never so far off that a lot is a speck,
        nor so near that no name is in sight; a town from further off; and
        beside a number that is known, as near as to a pin."""
        def zoom(across, rank=26, **more):
            return ab.view_of(dict(self.STREET, rank=rank, box=[
                53.26, 53.26, -113.55 - across / 2, -113.55 + across / 2],
                **more))[2]
        self.assertEqual([zoom(a) for a in (0.0, 0.002, 0.005, 0.01, 0.3)],
                         [18, 18, 17, 16, 16])
        self.assertEqual([zoom(a, rank=16) for a in (0.0, 0.03, 0.1, 9.0)],
                         [16, 14, 13, 12])
        self.assertEqual(ab.view_of(self.STREET)[2], 18, "a point has no size")
        beside, = ab.find("10499 81 Avenue")
        self.assertEqual((beside["match"], ab.view_of(beside)[2]),
                         ("near", 19))

    def test_a_town_has_no_address_to_keep(self):
        row, = ab.settle("Leduc", [], [
            {"label": "Leduc, Alberta, Canada", "lat": 53.26, "lng": -113.55,
             "house_number": "", "rank": 16}])
        self.assertEqual((row["match"], row["label"], row["address"]),
                         ("near", "Leduc, Alberta", ""))

    def test_a_place_with_a_door_is_a_place(self):
        """A school or a church: rank 30, and no house number."""
        row, = ab.settle("Leduc Public Library", [], [
            {"label": "Leduc Public Library, 2, Alexandra Park, Leduc, "
                      "Alberta, Canada", "lat": 53.26, "lng": -113.55,
             "house_number": "2", "rank": 30}])
        self.assertEqual(row["match"], "")

    def test_the_town_s_own_street_before_another_s(self):
        own = ab.find("10421 81 Avenue")
        self.assertEqual(ab.settle("10421 81 Avenue", own, [self.STREET]), own)

    def test_no_connection(self):
        """…is a failure only when there is nothing of our own to offer."""
        own = ab.find("10421 81 Avenue")
        self.assertEqual(ab.settle("10421 81 Avenue", own, None), own)
        self.assertEqual(
            [h["match"] for h in ab.settle("629 Canter Landing", [], None)],
            ["like"])
        self.assertIsNone(ab.settle("12 Main Street, Leduc", [], None))
        self.assertEqual(ab.settle("12 Main Street, Leduc", [], []), [])

    def test_the_label_without_its_tail(self):
        self.assertEqual(
            ab.short("10423, 81 Avenue NW, Strathcona, Edmonton, Alberta, "
                     "T6E 1X6, Canada"),
            "10423 81 Avenue NW, Strathcona, Edmonton, Alberta")
        self.assertEqual(ab.short("Ritchie, Edmonton, Alberta, Canada"),
                         "Ritchie, Edmonton, Alberta")
        self.assertEqual(ab.short(""), "")


class TestAClickOnTheMap(_InPrairieton):

    def test_the_lot_it_is_on(self):
        self.assertEqual(ab.at(53.51812, -113.49518),
                         "10425 81 Avenue NW, Prairieton, Alberta")

    def test_nobody_s_lot(self):
        self.assertEqual(ab.at(53.5300, -113.4950), "")
        self.assertEqual(ab.at(None, "x"), "")


class TestAStreetsSign(unittest.TestCase):

    def test_as_the_sign_has_it(self):
        for name, sign in (
                ("81A AVENUE NW", "81A Avenue NW"),
                ("MCCONACHIE WAY NW", "McConachie Way NW"),
                ("MACTAGGART DRIVE NW", "MacTaggart Drive NW"),
                ("AUSTIN O'BRIEN ROAD NW", "Austin O'Brien Road NW"),
                ("KING'S COURT NW", "King's Court NW"),
                ("HOLLICK-KENYON WAY NW", "Hollick-Kenyon Way NW"),
                ("VILLAGE ON THE GREEN NW", "Village on the Green NW"),
                ("E L SMITH ROAD NW", "E L Smith Road NW")):
            with self.subTest(name):
                self.assertEqual(ab.proper(name), sign)


class TestTheFile(unittest.TestCase):

    def test_what_goes_in_comes_out(self):
        book = _book()
        self.assertEqual({s.name: s.houses() for s in book.streets}, _TOWN)

    def test_a_damaged_list_is_no_list(self):
        folder = tempfile.mkdtemp(prefix="sp_addresses_")
        self.addCleanup(shutil.rmtree, folder, True)
        for k, bytes_ in enumerate((b"", b"not a gzip",
                                    gzip.compress(b"{}\nA\t1\t1\t1\n"),
                                    gzip.compress(b"no header\n"))):
            path = os.path.join(folder, f"{k}.gz")
            with open(path, "wb") as fh:
                fh.write(bytes_)
            with self.subTest(k), self.assertLogs(
                    "sitepattern.src.address_book", "WARNING"):
                self.assertIsNone(ab._read(path))

    def test_a_pack_without_one(self):
        self.assertIsNone(ab.book_for(None))
        self.assertIsNone(ab.book_for(SimpleNamespace(
            key="nowhere", address_search={"placeholder": "x"})))

    def test_a_pack_says_whose_it_is(self):
        self.assertEqual(region.addresses_errors(["x"]),
                         ["address_search.addresses must be an object"])
        wrong = region.addresses_errors({"file": "a.gz", "town": "X",
                                         "url": "http://x"})
        self.assertIn("licence", wrong[0])
        self.assertIn("https", wrong[1])


class TestTheListThatShips(unittest.TestCase):
    """The City's own, as it is in the pack."""

    @classmethod
    def setUpClass(cls):
        cls.pack = region.default()
        cls.block = cls.pack.address_search["addresses"]
        cls.path = region.addresses_path(cls.pack.key, cls.block["file"])

    def test_it_is_all_there_and_small(self):
        with gzip.open(self.path, "rt", encoding="utf-8") as fh:
            header = json.loads(fh.readline())
            lines = fh.read().splitlines()
        self.assertGreater(header["addresses"], 300_000)
        self.assertEqual(header["streets"], len(lines))
        self.assertEqual(header["licence"], self.block["licence"])
        self.assertLess(os.path.getsize(self.path), 1_000_000)
        # A number, a street and a point; nothing about anybody.
        self.assertTrue(all(line.count("\t") == 3 for line in lines))

    def test_a_public_building_from_the_street_and_back(self):
        asked = mock.patch.object(property_data, "_http_get_json",
                                  side_effect=AssertionError("asked"))
        with asked:
            hit, = ab.find("1 Sir Winston Churchill Square")
            self.assertEqual(hit["match"], ab.HOUSE)
            self.assertAlmostEqual(hit["lat"], 53.5455, places=2)
            self.assertAlmostEqual(hit["lng"], -113.490, places=2)
            self.assertEqual(ab.at(hit["lat"], hit["lng"]), hit["label"])

    def test_every_address_is_in_its_region(self):
        book = ab.book_for(self.pack)
        for street in book.streets[::97]:
            for place in street.houses().values():
                self.assertIs(region.at(*place), self.pack, street.name)


if __name__ == "__main__":
    unittest.main()
