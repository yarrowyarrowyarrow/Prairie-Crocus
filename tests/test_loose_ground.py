"""
tests/test_loose_ground.py — what the gravel and the wood chips of a yard take,
and what they cost (V5.22, F526 and F534).

The owner: "build gravel as it's own mulch so I can use this app to estimate the
cost of gravel paths". Held here: an amount is the ground's own size times its
depth, and never asked for ground that is not there; a price is the region
pack's and says whose it is; bringing it is in the price; and one path costs the
same wherever the app says it.
"""

import os
import re
import shutil
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import temp_db  # noqa: E402

_TMP = temp_db(prefix="permadesign_loose_ground_")

from src import loose_ground as lg  # noqa: E402
from src import yard_kinds as Y  # noqa: E402
from src.projection import Projector  # noqa: E402
from src.sourcing import format_cost  # noqa: E402

LAT, LNG = 53.5461, -113.4938
SITE = {"latitude": LAT, "longitude": LNG}
_AT = Projector(LAT, LNG)


def setUpModule():
    from src.db.plants import init_db
    init_db()


def tearDownModule():
    shutil.rmtree(_TMP, ignore_errors=True)


def _ll(x, y):
    lat, lng = _AT.to_latlng(x, y)
    return [lng, lat]


def _box(x, y, w, h):
    return [[_ll(x, y), _ll(x + w, y), _ll(x + w, y + h), _ll(x, y + h),
             _ll(x, y)]]


def area(key, x, y, w, h, **options):
    """A drawn ``key``, ``w`` by ``h`` metres."""
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": _box(x, y, w, h)},
            "properties": Y.drawn_props(key, **options)}


def outline(w=20, h=30):
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": _box(0, 0, w, h)},
            "properties": {"element_type": "property_boundary"}}


def yard(*features):
    return {"type": "FeatureCollection", "properties": {
        "site_config": dict(SITE)}, "features": list(features)}


def plant(name, x, y, **more):
    from src.db.plants import get_all_plants
    row = next(p for p in get_all_plants() if p["common_name"] == name)
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": _ll(x, y)},
            "properties": dict({"element_type": "plant",
                                "plant_id": row["id"], "common_name": name,
                                "feature_id": f"p{x}-{y}", "quantity": 1},
                               **more)}


def everything():
    """A yard with each of them: a gravel path and a wood-chip one, a bed under
    gravel and one under chips, and something growing in both."""
    return yard(outline(),
                area("path", 1, 1, 10, 1.2, surface="gravel"),
                area("path", 1, 4, 8, 1.0, surface="wood_chips", depth_cm=8),
                area("bed", 1, 8, 5, 4, covered="gravel"),
                area("bed", 8, 8, 5, 4),
                plant("Blanketflower", 2, 9), plant("Blanketflower", 9, 9))


class TheAmounts(unittest.TestCase):

    def _near(self, some, want):
        for got, value in zip(some, want):
            self.assertAlmostEqual(got, value, places=6)

    def test_a_gravel_path_is_gravel_on_a_base(self):
        """12 m², 10 cm deep: five of the gravel you see on five of road
        crush, from what it measures to 15 % more once it is tamped."""
        cubic = lg.path_cubic("gravel", 10, 12.0)
        self.assertEqual(set(cubic), {lg.GRAVEL, lg.ROAD_CRUSH})
        for some in cubic.values():
            self._near(some, (0.60, 0.69))

    def test_a_deeper_path_is_more_base_and_no_more_gravel(self):
        cubic = lg.path_cubic("gravel", 15, 12.0)
        self._near(cubic[lg.GRAVEL], (0.60, 0.69))
        self._near(cubic[lg.ROAD_CRUSH], (1.20, 1.38))

    def test_a_thin_one_is_gravel_alone(self):
        cubic = lg.path_cubic("gravel", 4, 12.0)
        self.assertEqual(set(cubic), {lg.GRAVEL})
        self._near(cubic[lg.GRAVEL], (0.48, 0.552))

    def test_wood_chips_have_no_base(self):
        cubic = lg.path_cubic("wood_chips", 8, 12.0)
        self.assertEqual(set(cubic), {lg.WOOD_CHIPS})
        self._near(cubic[lg.WOOD_CHIPS], (0.96, 1.104))

    def test_one_that_is_there_already_takes_nothing(self):
        self.assertEqual(lg.path_cubic("gravel", 0, 12.0), {})
        self.assertEqual(lg.path_cubic("wood_chips", 0, 12.0), {})

    def test_a_bed_takes_as_much_of_either(self):
        """Five to eight centimetres, the depth its mulch always was."""
        self._near(lg.cover_cubic(20.0), (1.0, 1.6))

    def test_how_deep_a_path_says_it_is(self):
        for said, want in ((None, 10.0), ("", 10.0), ("deep", 10.0),
                           (float("nan"), 10.0), ([15], 10.0), (15, 15.0),
                           (0, 0.0), (-4, 0.0), (400, 30.0)):
            with self.subTest(said=said):
                self.assertEqual(lg.depth_cm({"depth_cm": said}), want)
        self.assertEqual(lg.depth_cm({}), 10.0)     # drawn before V5.22


class WhatADesignTakes(unittest.TestCase):

    def test_an_outline_alone_takes_nothing(self):
        ground = lg.of(yard(outline()))
        self.assertEqual((ground.paths, ground.beds_m2, ground.cubic),
                         ((), 0.0, {}))
        self.assertFalse(ground.besides_mulch)

    def test_a_path_alone_is_the_path_and_no_mulch(self):
        """It had asked for wood chips over the whole yard: the planting area
        of a design with no bed is its outline."""
        ground = lg.of(yard(outline(),
                            area("path", 1, 1, 10, 1.2, surface="gravel")))
        ((surface, deep, m2, what),) = ground.paths
        self.assertEqual((surface, deep, what), ("gravel", 10.0, "path"))
        self.assertAlmostEqual(m2, 12.0, places=1)
        self.assertEqual(ground.beds_m2, 0.0)
        self.assertEqual(ground.of(lg.WOOD_CHIPS), (0.0, 0.0))
        self.assertTrue(ground.besides_mulch)

    def test_what_is_paid_by_the_stone_is_not_counted(self):
        for surface in ("flagstone", "pavers", "stepping_stones"):
            with self.subTest(surface):
                ground = lg.of(yard(outline(), area("path", 1, 1, 10, 1.2,
                                                    surface=surface)))
                self.assertFalse(ground.besides_mulch)
                self.assertEqual(ground.cubic, {})

    def test_a_path_from_an_older_design_is_a_new_one(self):
        path = area("path", 1, 1, 10, 1.2, surface="gravel")
        del path["properties"]["depth_cm"]
        ((_s, deep, _m2, _what),) = lg.of(yard(outline(), path)).paths
        self.assertEqual(deep, Y.PATH_DEPTH_CM)

    def test_a_path_that_is_there_already_costs_nothing(self):
        ground = lg.of(yard(outline(), area("path", 1, 1, 10, 1.2,
                                            surface="gravel", depth_cm=0)))
        self.assertEqual((ground.paths, ground.cubic), ((), {}))
        self.assertFalse(ground.besides_mulch)

    def test_where_two_paths_cross_the_ground_counts_once(self):
        """As the deeper of the two: a hole is dug once."""
        ground = lg.of(yard(
            outline(), area("path", 1, 5, 10, 1.2, surface="gravel"),
            area("path", 5, 1, 1.2, 10, surface="gravel", depth_cm=15)))
        self.assertEqual({row[1]: round(row[2], 1) for row in ground.paths},
                         {15.0: 12.0, 10.0: 10.6})
        self.assertEqual([row[1] for row in ground.paths],
                         [15.0, 10.0])                    # the largest first

    def test_two_of_one_depth_are_one_row(self):
        ground = lg.of(yard(
            outline(), area("path", 1, 1, 5, 1, surface="gravel"),
            area("path", 1, 4, 5, 1, surface="gravel")))
        ((_s, _deep, m2, _what),) = ground.paths
        self.assertAlmostEqual(m2, 10.0, places=1)

    def test_a_patio_of_gravel_is_laid_as_a_path_is(self):
        """The owner, of the second park: "should not include hardscaping.
        replace with gravel" (F537). A patio could not be gravel until then."""
        patio = area("patio", 1, 1, 4, 3, surface="gravel")
        ((surface, deep, m2, what),) = lg.of(yard(outline(), patio)).paths
        self.assertEqual((surface, deep, what), ("gravel", 10.0, "patio"))
        self.assertAlmostEqual(m2, 12.0, places=1)
        self.assertEqual(lg.words_for(patio), lg.words_for(
            area("path", 1, 1, 4, 3, surface="gravel")))
        for paving in ("pavers", "flagstone", "concrete"):
            ground = lg.of(yard(outline(),
                                area("patio", 1, 1, 4, 3, surface=paving)))
            self.assertEqual((ground.paths, ground.cubic), ((), {}), paving)

    def test_a_path_that_runs_into_a_patio(self):
        """One gravel, one row, and the ground they share is laid once."""
        project = yard(outline(),
                       area("patio", 1, 1, 4, 4, surface="gravel"),
                       area("path", 3, 2, 10, 1, surface="gravel"))
        ((_s, _deep, m2, what),) = lg.of(project).paths
        self.assertEqual(what, "path and patio")
        self.assertAlmostEqual(m2, 16 + 10 - 2, places=1)
        self.assertEqual(lg.what_for(lg.of(project)),
                         "For 24 m² of gravel path and patio 10 cm deep.")

    def test_a_path_drawn_along_its_middle(self):
        from src import path_line
        points = [[p[1], p[0]] for p in (_ll(1, 1), _ll(9, 1), _ll(9, 7))]
        path = path_line.feature(points, {"width_m": 1.2, "surface": "gravel",
                                          "depth_cm": 12})
        ((surface, deep, m2, _what),) = lg.of(yard(outline(), path)).paths
        self.assertEqual((surface, deep), ("gravel", 12.0))
        self.assertAlmostEqual(m2, 14 * 1.2, delta=0.1)

    def test_a_bed_is_under_what_it_says(self):
        for covered, want in ((None, (0.0, 20.0)), ("wood_chips", (0.0, 20.0)),
                              ("gravel", (20.0, 0.0))):
            with self.subTest(covered=covered):
                bed = area("bed", 1, 1, 5, 4)
                bed["properties"].pop("covered")
                if covered:
                    bed["properties"]["covered"] = covered
                ground = lg.of(yard(outline(), bed))
                self.assertAlmostEqual(ground.gravel_m2, want[0], places=1)
                self.assertAlmostEqual(ground.chips_m2, want[1], places=1)
                self.assertEqual(ground.besides_mulch, covered == "gravel")

    def test_a_rock_garden_is_under_gravel_without_being_asked(self):
        ground = lg.of(yard(outline(), area("rock_garden", 1, 1, 5, 4)))
        self.assertAlmostEqual(ground.gravel_m2, 20.0, places=1)
        self.assertAlmostEqual(ground.chips_m2, 0.0, places=6)

    def test_every_square_metre_has_one_cover(self):
        """Never both, and together what the beds' mulch always was."""
        from src.mulch_rings import mulch_area_m2
        project = yard(outline(), area("bed", 1, 1, 5, 4, covered="gravel"),
                       area("bed", 4, 1, 5, 4), area("mulch", 1, 10, 3, 3),
                       plant("Saskatoon Berry", 15, 20, mulch_ring=True))
        ground = lg.of(project)
        self.assertAlmostEqual(ground.beds_m2, mulch_area_m2(project),
                               places=6)
        self.assertAlmostEqual(ground.gravel_m2, 20.0, places=1)
        self.assertGreater(ground.chips_m2, 12.0 + 9.0)      # and the ring

    def test_a_ring_round_a_plant_in_a_gravel_bed_is_not_bought(self):
        bed = area("bed", 1, 1, 8, 8, covered="gravel")
        alone = lg.of(yard(outline(), bed))
        ringed = lg.of(yard(outline(), bed,
                            plant("Saskatoon Berry", 5, 5, mulch_ring=True)))
        self.assertAlmostEqual(ringed.chips_m2, alone.chips_m2, places=6)
        self.assertEqual(ringed.of(lg.WOOD_CHIPS), (0.0, 0.0))


class WhatItCosts(unittest.TestCase):

    def test_the_prices_are_the_packs(self):
        from src import region
        pack = region.default().ground_prices
        for site in (SITE, {}, None):                  # no pin yet, too
            at = lg.prices(site)
            for key in region.GROUND_PRICES + ("load_m3", "note"):
                self.assertEqual(at[key], pack[key], (site, key))

    def test_a_pack_with_none_has_an_estimate_that_says_so(self):
        for pack in (None, types.SimpleNamespace(),
                     types.SimpleNamespace(ground_prices={})):
            with mock.patch("src.region.for_site", return_value=pack):
                self.assertEqual(lg.prices(SITE), lg.COARSE)
        self.assertIn("Canadian", lg.COARSE["note"])

    def test_the_least_at_the_low_price_and_the_most_at_the_high(self):
        at = {lg.ROAD_CRUSH: (50, 80), lg.GRAVEL: (100, 200),
              "delivery": (120, 150), "load_m3": 9, "note": "at a test yard"}
        cost = lg.cost(lg.path_cubic("gravel", 10, 20.0), at)
        self.assertEqual(dict((m, d) for m, _some, d in cost.rows),
                         {lg.ROAD_CRUSH: (50.0, 92.0),
                          lg.GRAVEL: (100.0, 230.0)})
        self.assertEqual(cost.materials, (150.0, 322.0))
        # Both in one load, or each in its own.
        self.assertEqual((cost.loads, cost.delivery), ((1, 2), (120.0, 300.0)))
        self.assertEqual((cost.low, cost.high), (270.0, 622.0))
        self.assertEqual(cost.note, "at a test yard")

    def test_how_many_loads(self):
        at = dict(lg.COARSE, load_m3=9)
        for cubic, want in (({lg.GRAVEL: (9.0, 9.0)}, (1, 1)),
                            ({lg.GRAVEL: (0.1, 0.1)}, (1, 1)),
                            ({lg.GRAVEL: (9.0, 9.1)}, (1, 2)),
                            ({lg.GRAVEL: (4, 5), lg.ROAD_CRUSH: (5, 6)},
                             (1, 2)),
                            ({lg.GRAVEL: (19.2, 22.1),
                              lg.ROAD_CRUSH: (38.5, 44.3)}, (7, 8))):
            with self.subTest(cubic=cubic):
                self.assertEqual(lg.cost(cubic, at).loads, want)

    def test_no_gravel_is_no_price_and_no_delivery(self):
        for cubic in ({}, {lg.WOOD_CHIPS: (1.0, 2.0)}, {lg.GRAVEL: (0, 0)}):
            cost = lg.cost(cubic, lg.COARSE)
            self.assertEqual((cost.rows, cost.low, cost.high), ((), 0, 0))

    def test_the_wood_chips_are_priced_as_the_gravel_is(self):
        """V5.25 (F555): at the yards' price, with bringing them apart, in
        loads of their own. They had an older price with the delivery in it,
        and looked cheaper beside gravel than they are."""
        at = {lg.WOOD_CHIPS: (50, 90), lg.GRAVEL: (100, 200),
              "delivery": (120, 150), "load_m3": 9, "note": "at a test yard"}
        both = {lg.WOOD_CHIPS: (8.0, 10.0), lg.GRAVEL: (2.0, 3.0)}
        chips = lg.chips_cost(both, at)
        self.assertEqual(chips.rows,
                         ((lg.WOOD_CHIPS, (8.0, 10.0), (400.0, 900.0)),))
        self.assertEqual((chips.loads, chips.delivery), ((1, 2), (120.0, 300.0)))
        self.assertEqual((chips.low, chips.high), (520.0, 1200.0))
        self.assertEqual(chips.note, "at a test yard")
        self.assertEqual(lg.cost(both, at),               # neither moves the
                         lg.cost({lg.GRAVEL: (2.0, 3.0)}, at))       # other
        self.assertEqual(lg.chips_cost({lg.GRAVEL: (2.0, 3.0)}, at).rows, ())

    def test_chips_cost_less_than_gravel_but_not_by_much(self):
        """What the yards round Edmonton ask, a m³, before bringing it."""
        at = lg.prices(SITE)
        self.assertEqual(at[lg.WOOD_CHIPS], [55, 92])
        self.assertLess(at[lg.WOOD_CHIPS][0], at[lg.ROAD_CRUSH][0])
        self.assertLess(at[lg.WOOD_CHIPS][1], at[lg.GRAVEL][0])


class InWords(unittest.TestCase):

    def test_how_much(self):
        for some, want in (((2.44, 2.81), "2.4–2.8 m³"),
                           ((0.31, 0.34), "0.3 m³"),
                           ((0.01, 0.04), "under 0.1 m³")):
            self.assertEqual(lg.cubic_words(some), want)
        self.assertEqual(lg.yard_words((1.0, 2.0)), "1.3–2.6 cubic yards")

    def test_how_many_loads(self):
        self.assertEqual([lg.load_words(n) for n in
                          ((1, 1), (1, 2), (2, 2), (2, 5))],
                         ["1 load", "1 or 2 loads", "2 loads", "2 to 5 loads"])

    def test_a_price_in_two_figures(self):
        for low, high, want in ((126, 243, "$130–$240"), (8.7, 16.6, "$9–$17"),
                                (1234, 2355, "$1,200–$2,400"),
                                (0.2, 0.9, "$1"), (101, 104, "$100")):
            self.assertEqual(lg.about(low, high), want)

    def test_one_path_in_words(self):
        path = area("path", 1, 1, 10, 1.2, surface="gravel")
        ((_s, deep, m2, _what),) = lg.of(yard(path)).paths
        cost = lg.cost(lg.path_cubic("gravel", deep, m2), lg.prices(SITE))
        self.assertEqual(lg.words_for(path),
                         f"Gravel: about {lg.about(*cost.materials)}, "
                         "plus delivery")
        chips = area("path", 1, 1, 10, 1.2, surface="wood_chips")
        ((_s, deep, m2, _what),) = lg.of(yard(chips)).paths
        cost = lg.chips_cost(lg.path_cubic("wood_chips", deep, m2),
                             lg.prices(SITE))
        self.assertEqual(lg.words_for(chips),
                         f"Wood chips: about {lg.about(*cost.materials)}, "
                         "plus delivery; often free")

    def test_what_has_no_price_of_its_own_says_none(self):
        for thing in (area("path", 1, 1, 5, 1, surface="flagstone"),
                      area("path", 1, 1, 5, 1, surface="gravel", depth_cm=0),
                      area("patio", 1, 1, 5, 5), area("lawn", 1, 1, 5, 5),
                      area("bed", 1, 1, 5, 5), area("mulch", 1, 1, 5, 5),
                      {"type": "Feature", "geometry": None, "properties": {}},
                      {}):
            self.assertEqual(lg.words_for(thing), "")

    def test_a_bed_under_gravel_says_its_own(self):
        for key in ("bed", "mulch"):
            self.assertIn("Gravel: about $", lg.words_for(
                area(key, 1, 1, 5, 5, covered="gravel")))
        self.assertIn("Gravel: about $",
                      lg.words_for(area("rock_garden", 1, 1, 5, 5)))

    def test_before_it_is_drawn(self):
        """What the form says of a metre of path is what the drawn path says,
        a metre."""
        gravel = Y.drawn_props("path", surface="gravel")
        per = lg.words_per(gravel, 1.2, "a metre", SITE)
        self.assertRegex(per, r"^Gravel: about \$\d+–\$\d+ a metre, "
                              "plus delivery$")
        long = lg.words_for(area("path", 1, 1, 100, 1.2, surface="gravel"))
        a_metre, hundred = ([int(n.replace(",", "")) for n in
                             re.findall(r"\$([\d,]+)", said)]
                            for said in (per, long))
        for one, many in zip(a_metre, hundred):   # both in two figures
            self.assertLess(abs(one * 100 - many) / many, 0.1)
        self.assertRegex(
            lg.words_per(Y.drawn_props("path", surface="wood_chips"), 1.2,
                         "a metre", SITE),
            r"^Wood chips: about \$\d+–\$\d+ a metre, plus delivery; "
            "often free$")
        self.assertEqual(lg.words_per(dict(gravel, depth_cm=0), 1.2),
                         "Nothing to buy")
        self.assertEqual(lg.words_per(Y.drawn_props("path"), 1.2), "")
        self.assertEqual(lg.words_per(Y.drawn_props("bed"), 1.2), "")

    def test_what_it_is_for(self):
        self.assertEqual(lg.what_for(lg.of(everything())),
                         "For 12 m² of gravel path 10 cm deep, 8 m² of "
                         "wood-chip path 8 cm deep, 20 m² of beds under "
                         "gravel, and 20 m² of beds under wood chips.")
        self.assertEqual(lg.what_for(lg.Ground()), "")


class OnePriceEverywhere(unittest.TestCase):
    """The Overview, the printed plan, the text plan and the sheet that says
    what to do first all read ``loose_ground``."""

    @classmethod
    def setUpClass(cls):
        from src.planting_plan import build_planting_plan
        from src.project_store import ProjectStore
        cls.project = everything()
        cls.placed = list(ProjectStore(cls.project).placed_plants)
        cls.ground = lg.of(cls.project)
        cls.cost = lg.cost(cls.ground.cubic, lg.prices(SITE))
        cls.chips = lg.chips_cost(cls.ground.cubic, lg.prices(SITE))
        cls.plan = build_planting_plan(
            cls.placed, bed_area_m2=cls.ground.beds_m2, site_config=SITE,
            ground=cls.ground)

    def _money(self, project):
        from src.yard_overview_items import overview
        item = next(i for i in overview(project) if i.key == "cost")
        return item, {what: (lo, hi) for what, lo, hi in item.figure["money"]}

    def test_the_overview(self):
        item, money = self._money(self.project)
        self.assertEqual(money["Gravel, delivered"],
                         (self.cost.low, self.cost.high))
        self.assertEqual(money["Mulch, often free"],
                         (self.chips.low, self.chips.high))
        self.assertIn(lg.chips_sentence(self.chips), item.figure["caveat"])
        self.assertIn(lg.sentence(self.cost), item.figure["caveat"])
        self.assertIn(lg.NOT_COUNTED, item.figure["caveat"])

    def test_a_yard_with_no_gravel_says_nothing_of_it(self):
        item, money = self._money(yard(outline(), area("bed", 8, 8, 5, 4),
                                       plant("Blanketflower", 9, 9)))
        self.assertEqual(set(money), {"Plants", "Mulch, often free"})
        self.assertNotIn("ravel", item.figure["caveat"])

    def test_a_path_before_anything_is_planted(self):
        """The owner may want the path's price and nothing else."""
        project = yard(outline(),
                       area("path", 1, 1, 10, 1.2, surface="gravel"))
        _item, money = self._money(project)
        cost = lg.cost(lg.of(project).cubic, lg.prices(SITE))
        self.assertEqual(money, {"Gravel, delivered": (cost.low, cost.high)})
        from src.yard_overview_items import overview
        self.assertEqual([i.key for i in overview(yard(outline()))], ["empty"])

    def test_the_chips_in_a_sentence(self):
        said = lg.chips_sentence(self.chips)
        ((_m, some, _d),) = self.chips.rows
        for words in (f"Mulch: {lg.cubic_words(some)} of wood chips, often "
                      "free. Bought, ", format_cost(*self.chips.materials),
                      format_cost(*self.chips.delivery),
                      f"to bring them in {lg.load_words(self.chips.loads)}, "
                      "at Edmonton landscape yards."):
            self.assertIn(words, said)

    def test_the_planting_plans_total(self):
        self.assertEqual(self.plan.gravel, self.cost)
        self.assertEqual(self.plan.chips, self.chips)
        self.assertEqual((self.plan.mulch_low, self.plan.mulch_high),
                         (self.chips.low, self.chips.high))
        self.assertAlmostEqual(
            self.plan.grand_low,
            self.plan.plants_low + self.chips.low + self.cost.low, places=2)
        self.assertAlmostEqual(
            self.plan.grand_high,
            self.plan.plants_high + self.chips.high + self.cost.high, places=2)

    def test_the_list_adds_up_to_the_price(self):
        rows = lg.to_buy(self.cost, self.chips)
        self.assertEqual([words.split(":")[0].split(",")[0]
                          for words, _cost in rows],
                         ["Gravel", "Road crush for the base", "Wood chips",
                          "Bringing the gravel", "Bringing the wood chips"])
        for n, whole in ((0, self.cost.low + self.chips.low),
                         (1, self.cost.high + self.chips.high)):
            self.assertAlmostEqual(sum(cost[n] for _w, cost in rows),
                                   whole, places=2)
        self.assertEqual(lg.to_buy(lg.Cost(), lg.Cost()), [])

    def test_whose_prices_they_are(self):
        at = "at Edmonton landscape yards"
        self.assertEqual(lg.yard_goods(self.cost, self.chips),
                         ("wood chips and gravel", at))
        self.assertEqual(lg.yard_goods(self.cost, lg.Cost()), ("gravel", at))
        self.assertEqual(lg.yard_goods(lg.Cost(), self.chips),
                         ("wood chips", at))
        self.assertEqual(lg.yard_goods(lg.Cost(), lg.Cost()), ("", ""))

    def test_the_text_plan(self):
        from src import planting_plan_export as export
        text = export.document(self.project, self.placed)
        for words, cost in lg.to_buy(self.cost, self.chips):
            self.assertIn(words, text)
            self.assertIn(format_cost(*cost), text)
        for words in (lg.what_for(self.ground), lg.NOT_COUNTED,
                      format_cost(self.plan.grand_low, self.plan.grand_high)):
            self.assertIn(words, text)

    def test_the_text_plan_of_a_path_alone(self):
        """A list to take to the landscape yard, and nothing about plants."""
        from src import planting_plan_export as export
        project = yard(outline(),
                       area("path", 1, 1, 10, 1.2, surface="gravel"))
        text = export.document(project, [])
        self.assertIn("Lay the gravel path", text)
        self.assertIn("Gravel: 0.6–0.7 m³", text)
        for gone in ("0 plants", "species)", "nursery", "wood chip"):
            self.assertNotIn(gone, text)
        self.assertEqual(export.document(yard(outline()), []), "")

    def test_what_to_do_first_asks_for_the_amounts_that_are_priced(self):
        from src.site_prep import build_site_prep
        prep = build_site_prep(SITE, self.placed, ground=self.ground,
                               bed_area_m2=self.ground.beds_m2)
        said = {s.title: s.detail for s in prep.steps}
        gravel = self.ground.of(lg.GRAVEL)
        self.assertIn(lg.cubic_words(gravel), prep.gravel_line)
        self.assertIn(lg.cubic_words(self.ground.of(lg.ROAD_CRUSH)),
                      prep.gravel_line)
        self.assertEqual((prep.mulch_m3_low, prep.mulch_m3_high),
                         tuple(round(v, 1) for v in
                               self.ground.of(lg.WOOD_CHIPS)))
        self.assertIn("5 cm of road crush, roughly 0.6–0.7 m³",
                      said["Lay the gravel path"])
        self.assertIn("8 cm of wood chip", said["Lay the wood-chip path"])
        self.assertIn(lg.cubic_words(lg.cover_cubic(self.ground.gravel_m2)),
                      said["Spread the gravel after planting"])
        order = [s.order for s in prep.steps]
        self.assertEqual(order, list(range(1, len(order) + 1)))

    def test_its_upkeep_is_the_gravels_and_the_chips_own(self):
        from src import maintenance_calendar as mc

        def said(project, placed):
            cal = mc.build_maintenance_calendar(
                placed, [], ground=mc.ground_of(project))
            return ([c["task"] for c in cal.structure_care],
                    " ".join(t for band in cal.bands for t in band.tasks))
        under_chips = yard(outline(), area("bed", 1, 1, 5, 4),
                           plant("Blanketflower", 2, 2))
        under_gravel = yard(outline(), area("bed", 1, 1, 5, 4,
                                            covered="gravel"),
                            plant("Blanketflower", 2, 2))
        placed = self.placed[:1]
        care, tasks = said(under_chips, placed)
        self.assertNotIn(mc.GRAVEL_CARE[1], care)
        self.assertIn("Top up thin mulch", tasks)
        care, tasks = said(under_gravel, placed)
        self.assertIn(mc.GRAVEL_CARE[1], care)
        self.assertNotIn("thin mulch", tasks)


class WhatCoversTheGround(unittest.TestCase):
    """The table's half (``yard_kinds``): one answer a bed."""

    def test_what_each_kind_is_under(self):
        for key, options, want in (
                ("bed", {}, Y.WOOD_CHIPS), ("bed", {"covered": "gravel"},
                                            Y.GRAVEL),
                ("bed", {"covered": "gravel", "raised_cm": 30}, Y.GRAVEL),
                ("mulch", {}, Y.WOOD_CHIPS),
                ("mulch", {"covered": "gravel"}, Y.GRAVEL),
                ("rock_garden", {}, Y.GRAVEL), ("rain_garden", {},
                                                Y.WOOD_CHIPS),
                ("path", {"surface": "gravel"}, ""), ("lawn", {}, ""),
                ("patio", {}, ""), ("pond", {}, "")):
            with self.subTest(key, **options):
                self.assertEqual(Y.covered_with(area(key, 0, 0, 4, 4,
                                                     **options)), want)
        self.assertEqual(Y.covered_with(outline()), "")

    def test_a_file_cannot_put_it_where_nobody_is_asked(self):
        """A rain garden is not asked, and *Covered with* is one of two."""
        rain = area("rain_garden", 0, 0, 4, 4)
        rain["properties"]["covered"] = "gravel"
        self.assertEqual(Y.covered_with(rain), Y.WOOD_CHIPS)
        bed = area("bed", 0, 0, 4, 4)
        for odd in ("lava", 3, None, ["gravel"]):
            bed["properties"]["covered"] = odd
            self.assertEqual(Y.covered_with(bed), Y.WOOD_CHIPS)

    def test_gravel_is_mulch_and_looks_like_gravel(self):
        for thing in (area("bed", 0, 0, 4, 4, covered="gravel"),
                      area("mulch", 0, 0, 4, 4, covered="gravel")):
            self.assertTrue(Y.is_mulched(thing))
            self.assertEqual(Y.look_of(thing), "gravel")
        self.assertTrue(Y.is_mulched(area("rock_garden", 0, 0, 4, 4)))
        self.assertEqual(Y.look_of(area("rock_garden", 0, 0, 4, 4)), "rock")
        self.assertEqual([Y.look_of(area(k, 0, 0, 4, 4))
                          for k in ("bed", "mulch")], ["bed", "mulch"])
        self.assertFalse(Y.is_mulched(area("path", 0, 0, 4, 4,
                                           surface="gravel")))

    def test_the_maps_words(self):
        from src.project import kind_words
        for key, options, want in (
                ("bed", {}, "Bed"), ("bed", {"covered": "gravel"},
                                     "Bed: gravel"),
                ("bed", {"covered": "gravel", "raised_cm": 30},
                 "Raised bed, 30 cm: gravel"),
                ("mulch", {"covered": "gravel"}, "Mulch: gravel"),
                ("rock_garden", {}, "Rock garden"),
                ("path", {"surface": "gravel"}, "Path: gravel"),
                ("patio", {"surface": "gravel"}, "Patio: gravel")):
            self.assertEqual(kind_words(area(key, 0, 0, 4, 4, **options)),
                             want)

    def test_the_depth_is_asked_of_loose_ground_alone(self):
        for key, surfaces in (("path", Y.PATH_SURFACES),
                              ("patio", Y.PATIO_SURFACES)):
            for surface, _words in surfaces:
                props = Y.drawn_props(key, surface=surface)
                self.assertEqual("depth_cm" in props,
                                 surface in ("gravel", "wood_chips"),
                                 (key, surface))

    def test_a_patio_of_gravel_is_not_paving(self):
        """Not on the map, not in 3D, and rain goes into it."""
        for surface, paved in (("pavers", True), ("flagstone", True),
                               ("concrete", True), ("gravel", False)):
            patio = area("patio", 0, 0, 4, 4, surface=surface)
            self.assertEqual(Y.is_paved(patio), paved, surface)
            self.assertEqual(Y.look_of(patio), surface)
            self.assertEqual(patio["properties"]["fill_color"]
                             == Y.GRAVEL_COLOURS[0], not paved, surface)
        self.assertEqual(Y.drawn_props("path", surface="gravel")["fill_color"],
                         Y.BY_KEY["path"].colours[0])     # a path's own, all

    def test_answered_anew(self):
        """*Details…*: what is no longer asked goes, a colour a person chose
        stays, and the map's own follow."""
        path = area("path", 0, 0, 4, 4, surface="gravel", depth_cm=15)
        path["properties"].update(shape_id="s1", label="The front path")
        stone = Y.answered(path, {"surface": "flagstone", "depth_cm": 15})
        self.assertNotIn("depth_cm", stone)
        self.assertEqual((stone["surface"], stone["shape_id"],
                          stone["label"]), ("flagstone", "s1",
                                            "The front path"))
        mulch = area("mulch", 0, 0, 4, 4)
        self.assertEqual(Y.answered(mulch, {"covered": "gravel"})
                         ["fill_color"], Y.GRAVEL_COLOURS[0])
        mulch["properties"]["fill_color"] = "#123456"
        self.assertEqual(Y.answered(mulch, {"covered": "gravel"})
                         ["fill_color"], "#123456")

    def test_which_have_details_to_change(self):
        for key, want in (("path", True), ("bed", True), ("mulch", True),
                          ("patio", True), ("lawn", False), ("deck", False),
                          ("building", False), ("pond", False)):
            self.assertEqual(Y.has_details(area(key, 0, 0, 4, 4)), want, key)
        self.assertFalse(Y.has_details(outline()))


if __name__ == "__main__":
    unittest.main()
