"""
tests/test_yard_overview.py — how your yard is doing (OV-1, OV-13, WD-7,
PY-12; V3.27; docs/homeowner/06-yard-overview.md).

Six items in a fixed order, in plain words, every number from the function the
advanced page and the PDF use; cover once grown, the bare ground, and the yard
either side of the house.
"""

import math
import os
import shutil
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
_TMP = temp_db()
import src.db.plants as _plants  # noqa: E402

from src import yard_overview as yo  # noqa: E402
from src import yard_overview_items as yi  # noqa: E402

try:
    import shapely  # noqa: F401
    _HAVE_SHAPELY = True
except ImportError:                                        # pragma: no cover
    _HAVE_SHAPELY = False

_LAT, _LNG = 53.5461, -113.4938
_M_LAT = 111320.0
_M_LNG = 111320.0 * math.cos(math.radians(_LAT))


def tearDownModule():
    shutil.rmtree(_TMP, ignore_errors=True)


def _db():
    _plants._DATA_DIR = _TMP
    _plants._DB_PATH = os.path.join(_TMP, "permadesign_test.db")
    _plants.init_db()


def _at(x, y):
    return _LAT + y / _M_LAT, _LNG + x / _M_LNG


def _square(east, north, w, h):
    pts = [(east, north), (east + w, north), (east + w, north + h),
           (east, north + h), (east, north)]
    return [[_LNG + x / _M_LNG, _LAT + y / _M_LAT] for x, y in pts]


def _feature(kind, ring, shape_type=None):
    props = {"element_type": kind}
    if shape_type:
        props["shape_type"] = shape_type
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Polygon", "coordinates": [ring]}}


def _project(*features, pin=True):
    sc = {"latitude": _LAT, "longitude": _LNG} if pin else {}
    return {"type": "FeatureCollection",
            "properties": {"project_name": "Test yard", "site_config": sc},
            "features": list(features)}


def _plant(project, pid, name, x, y):
    from src.project_store import ProjectStore
    lat, lng = _at(x, y)
    ProjectStore(project).add_plant(pid, name, lat, lng)


def _rows(*pairs):
    """A ``get_plant`` over ``{id: canopy metres}``."""
    table = {pid: {"id": pid, "common_name": f"P{pid}",
                   "mature_canopy_m": width} for pid, width in pairs}
    return lambda pid: table.get(pid)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class CoverOnceGrown(unittest.TestCase):

    def test_discs_clipped_to_the_area(self):
        p = _project(_feature("property_boundary", _square(0, 0, 10, 5)))
        _plant(p, 1, "P1", 2, 2.5)                       # 2 m disc, inside
        _plant(p, 2, "P2", 10, 2.5)                      # 2 m disc, half out
        c = yo.cover(p, get_plant=_rows((1, 2.0), (2, 2.0)))
        self.assertAlmostEqual(c["area_m2"], 50, delta=0.5)
        self.assertAlmostEqual(c["covered_m2"], 1.5 * math.pi, delta=0.1)
        self.assertEqual(yo.share_words(c["share"]), "less than a fifth")

    def test_the_plants_are_joined_once_until_one_changes(self):
        """V4.90: the Overview asks twice and Over time once more, and joining
        a park's two thousand discs takes a quarter of a second."""
        from unittest import mock
        import shapely
        p = _project(_feature("property_boundary", _square(0, 0, 10, 5)))
        _plant(p, 1, "P1", 2, 2.5)
        _plant(p, 2, "P2", 6, 2.5)
        rows = _rows((1, 2.0), (2, 2.0))
        real, joined = shapely.union_all, []

        def union_all(shapes, *a, **kw):
            joined.append(len(shapes))
            return real(shapes, *a, **kw)
        with mock.patch.object(shapely, "union_all", union_all):
            first = yo.cover(p, get_plant=rows)
            self.assertEqual(yo.cover(p, get_plant=rows), first)
            yo.bare_ground(p, get_plant=rows)
            self.assertEqual(joined.count(2), 1)
            wider = yo.cover(p, get_plant=_rows((1, 2.0), (2, 3.0)))
            self.assertGreater(wider["covered_m2"], first["covered_m2"])
            _plant(p, 1, "P1", 9, 2.5)
            more = yo.cover(p, get_plant=rows)
            self.assertAlmostEqual(more["covered_m2"] - first["covered_m2"],
                                   math.pi, delta=0.05)

    def test_the_share_words(self):
        for share, words in ((0.9, "almost all"), (0.31, "about a third"),
                             (0.75, "about three quarters"), (0.5,
                             "about half"), (0.41, "about two fifths"),
                             (0.1, "less than a fifth")):
            self.assertEqual(yo.share_words(share), words)

    def test_no_outline_no_cover(self):
        self.assertIsNone(yo.cover(_project()))

    def test_the_bare_ground_and_where_filling_plants(self):
        p = _project(_feature("property_boundary", _square(0, 0, 4, 3)))
        _plant(p, 1, "P1", 1, 1.5)
        grid = yo.fill_points(p, 0.6, get_plant=_rows((1, 2.0)))
        self.assertTrue(grid)
        for lat, lng in grid:
            x, y = (lng - _LNG) * _M_LNG, (lat - _LAT) * _M_LAT
            self.assertGreater(math.hypot(x - 1, y - 1.5), 0.99)
            self.assertTrue(0 <= x <= 4 and 0 <= y <= 3)

    def test_filling_leaves_a_trunk_and_a_conifer_alone(self):
        """F463 (V5.13): it put a grass on a tree's trunk and all through the
        ground under a spruce, where a plan plants nothing."""
        def tree(x, y, foliage):
            lat, lng = _at(x, y)
            return {"type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [lng, lat]},
                    "properties": {"element_type": "existing_tree",
                                   "canopy_radius_m": 2.0, "height_m": 9.0,
                                   "tree_foliage": foliage}}
        p = _project(_feature("property_boundary", _square(0, 0, 10, 5)),
                     tree(2.5, 2.5, "deciduous"), tree(7.5, 2.5, "evergreen"))
        off = {2.5: [], 7.5: []}
        for lat, lng in yo.fill_points(p, 0.4, get_plant=_rows()):
            x, y = (lng - _LNG) * _M_LNG, (lat - _LAT) * _M_LAT
            for middle, far in off.items():
                far.append(math.hypot(x - middle, y - 2.5))
        self.assertGreater(min(off[7.5]), 1.95)
        self.assertGreater(min(off[2.5]), 0.59)
        self.assertLess(min(off[2.5]), 1.0, "nor is it left bare")


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class WhatIsBuiltHere(unittest.TestCase):
    """V5.13: which buildings are on the map, for the Building form's first
    choice and for what Plan My Yard says is not drawn."""

    def test_by_name_and_a_nameless_one_by_its_size(self):
        def of(*features):
            return yo.buildings_here(_project(*features))
        lot = _feature("property_boundary", _square(0, 0, 15, 30))
        garage = _feature("canopy_footprint", _square(2, 25, 6, 6))
        garage["properties"].update(kind="building", building="garage")
        self.assertEqual(of(lot), set())
        self.assertEqual(of(lot, garage), {"garage"})
        house = _feature("canopy_footprint", _square(2, 10, 5, 5))
        house["properties"].update(kind="building", building="house")
        self.assertEqual(of(lot, garage, house), {"garage", "house"},
                         "a small house that says so is one")
        # A scan's outlines have no name.
        self.assertEqual(of(_feature("canopy_footprint",
                                     _square(2, 10, 11, 9),
                                     "Building (OSM)")), {"house"})
        self.assertEqual(of(_feature("canopy_footprint", _square(2, 25, 6, 6),
                                     "Building (OSM)")), set())
        tree = _feature("canopy_footprint", _square(2, 10, 11, 9))
        tree["properties"]["caster_kind"] = "tree"
        self.assertEqual(of(tree), set())

    def test_the_plan_window_is_told(self):
        lot = _feature("property_boundary", _square(0, 0, 15, 30))
        house = _feature("canopy_footprint", _square(2, 10, 11, 9),
                         "Building (OSM)")
        self.assertFalse(yo.where_areas(_project(lot))["house"])
        self.assertTrue(yo.where_areas(_project(lot, house))["house"])
        self.assertFalse(yo.where_areas(_project())["house"])

    def test_what_is_open_in_it_and_how_dark(self):
        """F471: the window's figures were for the ground as drawn: a bed a
        quarter under a spruce, or along a house's north wall, as any other."""
        lot = _feature("property_boundary", _square(0, 0, 15, 30))
        house = _feature("canopy_footprint", _square(2, 10, 11, 9))
        house["properties"].update(kind="building", caster_kind="building",
                                   building="house", height_m=6.0)
        north = _feature("custom_shape", _square(3, 19.3, 8, 2), "Garden Bed")
        south = _feature("custom_shape", _square(3, 2, 8, 2), "Garden Bed")
        got = yo.where_areas(_project(lot, house, north))["ground"]
        self.assertAlmostEqual(got["beds"].open_m2, 16.0, delta=0.2)
        self.assertGreater(got["beds"].narrow, 0.8)
        self.assertLess(got["yard"].narrow, 0.4)
        self.assertEqual(yo.where_areas(
            _project(lot, house, south))["ground"]["beds"].narrow, 0.0)
        lat, lng = _at(7, 3)
        for foliage, open_m2, narrow in (("evergreen", (7, 13), 0.0),
                                         ("deciduous", (14, 16), 0.4)):
            tree = {"type": "Feature",
                    "properties": {"element_type": "existing_tree",
                                   "canopy_radius_m": 2.0, "height_m": 9.0,
                                   "tree_foliage": foliage},
                    "geometry": {"type": "Point", "coordinates": [lng, lat]}}
            got = yo.where_areas(_project(lot, south, tree))
            self.assertAlmostEqual(got["beds_m2"], 16.0, delta=0.2)
            bed = got["ground"]["beds"]
            self.assertAlmostEqual(bed.m2, 16.0, delta=0.2)
            self.assertGreater(bed.open_m2, open_m2[0])
            self.assertLess(bed.open_m2, open_m2[1])
            self.assertAlmostEqual(bed.narrow, narrow, delta=0.12)
        self.assertEqual(yo.where_areas(_project())["ground"], {})


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class APlanForTheWholeYard(unittest.TestCase):
    """F471 (V5.13): a plan asked for anywhere in the outline is measured on
    the outline, whatever beds are drawn. The Overview had said "6 of 138 m2"
    of one that stood all over the yard."""

    def setUp(self):
        self.project = _project(
            _feature("property_boundary", _square(0, 0, 20, 10)),
            _feature("custom_shape", _square(1, 1, 5, 4), "Garden Bed"),
            _feature("custom_shape", _square(10, 1, 5, 4), "Lawn Area"))

    def _stand(self, run):
        self.project["features"].append(
            {"type": "Feature",
             "properties": {"element_type": "plant", "plant_id": 1,
                            "plan_run": run},
             "geometry": {"type": "Point", "coordinates": [_LNG, _LAT]}})

    def _m2(self):
        return round(yo.bed_area_m2(self.project))

    def test_as_long_as_it_stands(self):
        self.assertEqual(self._m2(), 20, "the beds, with no plan")
        yo.keep_where(self.project, "one", "yard")
        self.assertEqual(self._m2(), 20, "nothing of it stands")
        self._stand("one")
        self.assertTrue(yo.whole_yard(self.project))
        self.assertEqual(self._m2(), 180, "the outline less the lawn")
        self.assertAlmostEqual(
            yo.cover(self.project, get_plant=_rows((1, 2.0)))["area_m2"],
            180, delta=1)
        first = list(self.project["features"])
        # Replaced by one in the beds, and that undone.
        self.project["features"].pop()
        self._stand("two")
        yo.keep_where(self.project, "two", "beds")
        self.assertEqual(self._m2(), 20)
        self.project["features"][:] = first
        self.assertEqual(self._m2(), 180, "an undo has its answer again")
        # Added beside it instead: the first still stands all over.
        self._stand("two")
        self.assertEqual(self._m2(), 180)

    def test_what_there_is_to_clear(self):
        """The printed plan's years say the same ground as its page for it."""
        from src.lawn_zones import summary_of
        self.assertEqual(summary_of(self.project)["ground_m2"], 0,
                         "the beds alone, whose lawn says it")
        yo.keep_where(self.project, "one", "yard")
        self._stand("one")
        self.assertAlmostEqual(summary_of(self.project)["ground_m2"], 180,
                               delta=1)
        self.assertEqual(summary_of(None)["ground_m2"], 0)

    def test_a_bed_drawn_on_the_lawn_is_planted_ground(self):
        self.project["features"].append(_feature(
            "custom_shape", _square(12, 2, 2, 2), "Garden Bed"))
        self._stand("one")
        self.assertEqual(self._m2(), 24, "the beds")
        yo.keep_where(self.project, "one", "yard")
        self.assertEqual(self._m2(), 184,
                         "the outline less the lawn, but for the bed on it")
        said = yo.where_areas(self.project)
        self.assertEqual(round(said["yard_m2"]), 184)
        self.assertEqual(round(said["ground"]["yard"].m2), 184)
        # One drawn past the outline is no part of the yard.
        self.project["features"].append(_feature(
            "custom_shape", _square(30, 2, 2, 2), "Garden Bed"))
        self.assertEqual(self._m2(), 184)
        self.assertEqual(round(yo.where_areas(self.project)["yard_m2"]), 184)

    def test_what_the_design_says(self):
        for n in range(yo.WHERE_KEPT + 5):
            yo.keep_where(self.project, f"run{n}", "yard")
        said = self.project["properties"][yo.WHERE]
        self.assertEqual(len(said), yo.WHERE_KEPT)
        last = f"run{yo.WHERE_KEPT + 4}"
        self.assertEqual(list(said)[-1], last)
        self.assertEqual(yo.where_asked(self.project, last), "yard")
        self.assertEqual(yo.where_asked(self.project, "run0"), "")

    def test_a_file_that_says_anything_else(self):
        for said in (None, "yard", ["yard"], {"one": ["yard"]}, {"one": 1}):
            with self.subTest(said):
                self.project["properties"][yo.WHERE] = said
                self._stand(["one"])
                self._stand("one")
                self.assertFalse(yo.whole_yard(self.project))
                yo.keep_where(self.project, "one", "yard")
                self.assertTrue(yo.whole_yard(self.project))
                del self.project["features"][-2:]

    def test_without_shapely(self):
        yo.keep_where(self.project, "one", "yard")
        self._stand("one")
        with mock.patch.dict(sys.modules, {"shapely": None}):
            self.assertAlmostEqual(yo.bed_area_m2(self.project), 180, delta=1)
            self.project["features"].pop()
            self.assertAlmostEqual(yo.bed_area_m2(self.project), 20, delta=1)


class FrontAndBack(unittest.TestCase):
    """PY-12: the yard either side of the house, the street to the south
    when no road is known."""

    def test_a_lot_with_its_house(self):
        p = _project(_feature("property_boundary", _square(0, 0, 15, 30)),
                     _feature("canopy_footprint", _square(2, 10, 11, 9),
                              "Building (OSM)"))
        parts = yo.yard_parts(p)
        total = yo.bed_area_m2(p)
        self.assertAlmostEqual(parts["front"] + parts["back"], total, delta=1)
        self.assertAlmostEqual(parts["front"], 15 * 14.5 - 11 * 4.5, delta=1)
        self.assertTrue(parts["assumed"])
        self.assertEqual(yo.parts_words(parts),
                         "Front yard about 170 m², back yard about 180 m².")

    def test_no_house_one_yard_no_outline_none(self):
        p = _project(_feature("property_boundary", _square(0, 0, 10, 10)))
        self.assertEqual(set(yo.yard_parts(p)), {"whole"})
        self.assertEqual(yo.parts_words(yo.yard_parts(p)), "")
        self.assertIsNone(yo.yard_parts(_project()))


class AnimalsByEnglishName(unittest.TestCase):
    """WD-7: an animal is named only by an English name."""

    def test_latin_and_generic_names_are_not_english(self):
        self.assertEqual(yi.english_name(
            {"name": "Andrena amphibola", "scientific_name":
             "Andrena amphibola"}), "")
        self.assertEqual(yi.english_name({"name": "A Leafcutter Bee"}), "")
        self.assertEqual(yi.english_name({"name": "Cedar Waxwing"}),
                         "Cedar Waxwing")

class TheSixItems(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        _db()
        from src.onboarding import build_example_project
        cls.example, _ = build_example_project()
        t = time.perf_counter()
        cls.items = yi.overview(cls.example)
        cls.seconds = time.perf_counter() - t
        cls.by_key = {it.key: it for it in cls.items}

    def test_the_fixed_order_and_a_status_word_each(self):
        """O7 as the owner amended it in V3.55 (the seasons first), and §4
        rule 7."""
        self.assertEqual([it.key for it in self.items],
                         ["flowers", "food", "native", "cover", "street",
                          "cost"])
        for it in self.items:
            self.assertIn(it.status_word, ("Looks good", "Worth a look",
                                           "To plan for"))
            self.assertTrue(it.lines)

    def test_under_three_hundred_words_and_plain(self):
        self.assertLessEqual(yi.word_count(self.items), 300)
        text = yi.as_text(self.items)
        for word in ("species", "/100", "_", "score"):
            self.assertNotIn(word, text)
        for pid in {p["plant_id"] for p in
                    __import__("src.project_store", fromlist=["x"])
                    .ProjectStore(self.example).placed_plants}:
            sci = (_plants.get_plant(pid) or {}).get("scientific_name")
            self.assertNotIn(sci, text)

    def test_numbers_come_from_their_sources(self):
        """§4 rule 5: one number, one source."""
        from src import sourcing, what_it_feeds as w
        from src.maintenance_calendar import (build_maintenance_calendar,
                                              ground_of)
        from src.project_store import ProjectStore
        placed = ProjectStore(self.example).placed_plants
        ids = {p["plant_id"] for p in placed}
        counts = w.food_counts(ids)
        self.assertTrue(self.by_key["food"].lines[0].startswith(
            "Recorded as food for " + w.food_words(counts).split(" for ")[1]))
        from src import through_the_year as ty
        self.assertIn(ty.caterpillars(placed)["headline"],
                      self.by_key["food"].lines)
        lo, hi = sourcing.estimate_cost(placed)
        self.assertIn(sourcing.format_cost(lo, hi),
                      self.by_key["cost"].lines[0])
        # Its structures too, as the item counts them (the example has a
        # brush pile and a bee hotel since V3.54).
        # And its ground (V3.80): the hours are the bed's, not the plants'.
        band = build_maintenance_calendar(
            placed, yi._gather(self.example, None).structures,
            ground=ground_of(self.example)).bands[0]
        self.assertIn(f"{band.hours_low:,.0f}–{band.hours_high:,.0f} hours",
                      self.by_key["cost"].lines[1])
        gaps = w.month_by_month(ids)["gaps"]
        self.assertEqual(self.by_key["flowers"].status == yi.LOOK, bool(gaps))

    def test_the_example_reads_as_the_plan_says(self):
        """§6.1, with the catalogue as it is now. The example has been the
        owner's chosen lot since V3.54, planned by Plan My Yard front and back
        (docs/plans/V3.54-the-example-lot.md), and since V3.80 lighter and
        more varied, at *Over two or three summers*: 399 plants of 16 kinds
        became 95 of 21 (docs/plans/V3.80-more-kinds-fewer-plants.md),
        re-planted with today's rules in V4.15, 141 of 20
        (docs/plans/V4.15-the-house-working.md), and since V5.13 planted in
        the app itself, the front bed by hand: 516 of 40, on 148 m² of beds
        for 80 (F491)."""
        # V3.55: named animals, not counts by group, and no "few birds"
        # flag, which the catalogue's thin bird records raised on nearly
        # every design, this one included (the owner: "drop the flag").
        food = self.by_key["food"]
        self.assertRegex(food.lines[0], r"^Recorded as food for \d+ kinds of "
                                        r"wildlife, among them the ")
        # Three animals by English name (V3.55); which three is the plan's.
        self.assertRegex(food.lines[0], r"among them the [^,]+, [^,]+ and "
                                        r"[^,]+\.$")
        self.assertNotIn("Few birds", " ".join(food.lines))
        self.assertEqual(food.status, yi.GOOD)
        self.assertIn("Enough caterpillars for a nest of chickadees.",
                      food.lines)
        self.assertEqual(food.target, yi.YEAR)
        # The example is in Edmonton: the count is of animals recorded near
        # it, or too thinly recorded to tell (F190, V3.79).
        self.assertIn(yi.NEAR_CAVEAT.format(place="Edmonton"), food.lines)
        self.assertEqual(self.by_key["flowers"].status, yi.GOOD)
        # Planted full since V5.13, for the owner's "upgrade and improve"; to
        # two fifths from V3.80, on their answer of 29 November 2026.
        cover = self.by_key["cover"]
        self.assertIn("about two thirds", cover.lines[0])
        self.assertEqual(cover.status, yi.GOOD)
        self.assertEqual(self.by_key["native"].status, yi.GOOD)
        self.assertEqual(self.by_key["street"].status, yi.GOOD)
        # Five of five since V4.15: tall at the back, measured from the
        # street (to the east), not from the north.
        self.assertIn("5 of 5 signs of care", self.by_key["street"].lines[0])
        self.assertIn("at Edmonton native nurseries",
                      self.by_key["cost"].lines[0])
        self.assertIn(yi.heading(self.example).split(" · ")[-1],
                      "516 plants, 40 kinds")
        # The first year is the beds' work (V3.80), not 680 hours.
        self.assertRegex(self.by_key["cost"].lines[1],
                         r"^First year: \d{2,3}–\d{2,3} hours of work")

    def test_a_plant_the_catalogue_has_lost_keeps_its_name(self):
        """An old design may hold kinds that have left the list
        (``design_plants``), and read "19 of 20 kinds are native around
        Edmonton. is not.", on the Overview and on paper (V5.11). What the
        app has no record of is not said to come from elsewhere (P9), and is
        not offered a swap that would find nothing."""
        project = _project()
        _plant(project, 0, "Goodland Apple", 1, 1)
        _plant(project, 0, "Evans Cherry", 2, 1)
        item = next(it for it in yi.overview(project) if it.key == "native")
        self.assertRegex(
            item.lines[0], r"^0 of 2 kinds of plant are native around \w+\. "
            r"Evans Cherry and Goodland Apple are not in the catalogue\.$")
        self.assertEqual((item.status, item.target), (yi.LOOK, "page:planted"))
        self.assertEqual(item.figure["away"], [])

        from src import design_native
        here = design_native.rule(project["properties"]["site_config"])
        away = next(r for r in _plants.get_all_plants() if not here(r))
        _plant(project, away["id"], away["common_name"], 3, 1)
        item = next(it for it in yi.overview(project) if it.key == "native")
        self.assertIn(f"{away['common_name']} is not. Evans Cherry and "
                      "Goodland Apple are not in the catalogue.", item.lines[0])
        self.assertEqual(item.target, f"swap:{away['id']}")

    def test_the_street_item_leads_to_the_3d_preview(self):
        """The owner's M2 (V3.44): one door from the Overview to the 3D
        preview, on the item that asks how it will look from the street,
        whatever that item's status. It is a link beside the item's one
        action, and its target turns no switch (D1)."""
        from unittest import mock
        from src import cues_to_care

        class Cue:                 # no sign of care: the item has a step
            def __init__(self, key):
                self.key, self.present = key, False
        cues = [Cue(k) for k in yi._CUES]
        with mock.patch.object(cues_to_care, "assess", lambda *a, **k: cues):
            street = next(it for it in yi.overview(self.example)
                          if it.key == "street")
        self.assertEqual(street.more, yi.SEE_3D)
        self.assertEqual(yi.SEE_3D, ("See it in 3D", "view3d:street"))
        self.assertEqual(street.action, "Draw a mown strip",
                         "the item keeps its own next step")
        others = [it.more for it in self.items if it.key != "street"]
        self.assertFalse([m for m in others if m and "view3d" in m[1]])

    def test_a_street_item_that_looks_good_has_the_door_too(self):
        from unittest import mock
        from src import cues_to_care

        class Cue:
            def __init__(self, key):
                self.key, self.present = key, True
        cues = [Cue(k) for k in yi._CUES]
        with mock.patch.object(cues_to_care, "assess", lambda *a, **k: cues):
            street = next(it for it in yi.overview(self.example)
                          if it.key == "street")
        self.assertEqual(street.status, yi.GOOD)
        self.assertEqual(street.action, "")
        self.assertEqual(street.more, yi.SEE_3D)

    def test_no_bylaw_sentence(self):
        """O5: Edmonton's pack carries no street rule."""
        self.assertNotIn("bylaw", yi.as_text(self.items).lower())

    def test_fast(self):
        self.assertLess(self.seconds, 1.5)

    def test_an_off_list_plant_is_named_with_a_swap(self):
        from src import native_here
        names = native_here.native_names("edmonton")
        away = next(r for r in _plants.get_all_plants()
                    if r["scientific_name"] not in names)
        p = _project(_feature("property_boundary", _square(0, 0, 5, 5)))
        _plant(p, away["id"], away["common_name"], 2, 2)
        item = next(it for it in yi.overview(p) if it.key == "native")
        self.assertEqual(item.status, yi.LOOK)
        self.assertIn(f"{away['common_name']} is not", item.lines[0])
        self.assertEqual(item.target, f"swap:{away['id']}")

    def test_empty_and_unpinned(self):
        empty = yi.overview(_project())
        self.assertEqual([it.key for it in empty], ["empty"])
        self.assertEqual(empty[0].lines, [yi.EMPTY])
        p = _project(pin=False)
        row = _plants.get_all_plants()[0]
        _plant(p, row["id"], row["common_name"], 1, 1)
        by = {it.key: it for it in yi.overview(p)}
        self.assertEqual(by["native"].target, "site:pin")
        self.assertEqual(by["cover"].target, "draw")


if __name__ == "__main__":
    unittest.main()
