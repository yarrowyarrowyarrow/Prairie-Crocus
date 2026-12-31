"""
tests/test_first_price.py: the price said before a plan is made is the plan's
(F411, V5.05).

Plan My Yard says how many plants and how much before anything is planted. The
review of V5.04 found 400 m² quoted at 690 plants and $6,200 to $13,100, and
planned with 300 at $2,700 to $5,500; a smaller yard was quoted too little. So
this plans whole yards, as the window opens, and holds its words to them.
"""

import math
import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402

temp_db()

from src import plan_notes, sourcing, yard_overview  # noqa: E402
from src.llm_design import generate_design_offline  # noqa: E402
from src.plan_cover import COVER_TARGETS, estimate  # noqa: E402

LAT, LNG = 53.5461, -113.4938
SITE = {"latitude": LAT, "longitude": LNG, "hardiness_zone": 3}
AS_IT_OPENS = ["local_native", "pollinator", "well_behaved", "low_cost"]
#: A bed, three yards, and a lot past what one plan can fill.
YARDS = ((20, "now", "back"), (60, "summers", "front"), (106, "now", "front"),
         (150, "summers", "back"), (400, "now", "back"))


def plan(area_m2, key, setting, goals=AS_IT_OPENS):
    """``(plants, low, high, cover)`` of a plan of a plain yard, half as wide
    again as it is deep."""
    w = math.sqrt(area_m2 * 1.5)
    dlat = area_m2 / w / 111_320
    dlng = w / (111_320 * math.cos(math.radians(LAT)))
    made = generate_design_offline(
        site_config=SITE, goals=goals, setting=setting,
        cover=COVER_TARGETS[key],
        boundary=[(LAT, LNG), (LAT, LNG + dlng), (LAT + dlat, LNG + dlng),
                  (LAT + dlat, LNG)])
    low, high = sourcing.estimate_cost(made.placed_plants)
    return (len(made.placed_plants), low, high,
            yard_overview.cover(made.as_dict())["share"])


def beside_a_house(bed, *trees, setting="back", variant=0):
    """``(what the window says of the bed, the plan)`` of a bed on a lot 24 m
    by 26, a house of two storeys 10 to 18 m up it. Boxes in metres."""
    from src.projection import Projector
    at = Projector(LAT, LNG)

    def ring(x0, y0, x1, y1):
        return [list(reversed(at.to_latlng(x, y))) for x, y in
                ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]

    def drawn(element_type, box, **props):
        return {"type": "Feature",
                "properties": dict(props, element_type=element_type),
                "geometry": {"type": "Polygon", "coordinates": [ring(*box)]}}
    lot = drawn("property_boundary", (0, 0, 24, 26))
    yard = [drawn("canopy_footprint", (4, 10, 18, 18), kind="building",
                  caster_kind="building", building="house", height_m=6.0),
            drawn("custom_shape", bed, shape_type="Garden Bed")]
    for x, y, r, foliage in trees:
        lat, lng = at.to_latlng(x, y)
        yard.append({"type": "Feature",
                     "properties": {"element_type": "existing_tree",
                                    "canopy_radius_m": r, "height_m": 9.0,
                                    "tree_foliage": foliage},
                     "geometry": {"type": "Point", "coordinates": [lng, lat]}})
    areas = yard_overview.where_areas({"features": [lot] + yard})
    made = generate_design_offline(
        site_config=SITE, goals=AS_IT_OPENS, setting=setting, variant=variant,
        cover=COVER_TARGETS["now"], existing_features=yard,
        boundary=[(q[1], q[0])
                  for q in lot["geometry"]["coordinates"][0]])
    return areas, made


class TestTheFirstPriceIsThePlans(unittest.TestCase):

    def test_plants_price_and_cover(self):
        """These five within 30% of what was said; past what one plan can
        fill, one plan covers a sixth of the ground more than the next."""
        for area, key, setting in YARDS:
            with self.subTest(area=area, key=key, setting=setting):
                said = estimate(area, COVER_TARGETS[key])
                plants, low, high, cover = plan(area, key, setting)
                self.assertLess(abs(plants / said["plants"] - 1), 0.30,
                                (plants, said))
                self.assertLess(abs(low / said["low"] - 1), 0.30, (low, said))
                self.assertLess(abs(high / said["high"] - 1), 0.30,
                                (high, said))
                full = said["cover"] == COVER_TARGETS[key]
                self.assertLess(abs(cover - said["cover"]),
                                0.08 if full else 0.15, (cover, said))

    def test_a_front_bed_of_a_usual_size(self):
        """F509: a bed of 15 to 25 m², drawn in front of a house, cost a
        quarter more than the window had said, and one in seven half as much
        again: its shrubs are small and many. The bed and the two next plans of
        *Try another* are read together, for one plan is not the next."""
        paid = said = 0.0
        for bed in ((4, 4, 9, 8), (4, 3, 10, 7.5)):
            for variant in (0, 1, 2):
                areas, made = beside_a_house(bed, setting="front",
                                             variant=variant)
                est = estimate(areas["ground"]["beds"], COVER_TARGETS["now"])
                low, high = sourcing.estimate_cost(made.placed_plants)
                paid, said = paid + low + high, said + est["low"] + est["high"]
        self.assertLess(abs(paid / said - 1), 0.20, (paid / 6, said / 6))

    def test_the_plans_own_note_says_it_the_same_way(self):
        """V5.09 (F418): the window said "about $4,600–$9,500" and the note a
        minute later "About $4,567–$9,544"."""
        from src import plan_notes
        with mock.patch.object(sourcing, "estimate_cost",
                               return_value=(4567.0, 9544.0)):
            said = plan_notes._cost_line(mock.Mock(site=SITE, placed=[]))
        self.assertTrue(said.startswith("About $4,600–$9,500"), said)
        self.assertEqual(
            [sourcing.about(n) for n in (0, 43, 96, 212, 961, 1049, 4567)],
            [0, 40, 100, 200, 950, 1000, 4600])

    def test_a_plan_of_berries_has_a_price_of_its_own(self):
        """*Food for people* left a plan few kinds to fill with, and the words
        said *up to*. Flowers fill the ground the berries leave since V5.13
        (F447). With the kinds that spread left out (V5.25, F551) such a plan
        came to twice what the window said: it has its own price now, and a
        small front bed is no longer planted twice over at its street edge. Of
        206 such plans to fill the ground now, 185 cost within a quarter."""
        with_berries = AS_IT_OPENS + ["food_producing"]
        for area, key, setting in ((20, "now", "back"), (60, "now", "front"),
                                   (150, "now", "back"), (12, "summers", "front"),
                                   (20, "summers", "front")):
            plants, low, high, cover = plan(area, key, setting, with_berries)
            said = estimate(area, COVER_TARGETS[key], food=True)
            with self.subTest(area=area, key=key, setting=setting):
                self.assertLess(abs(plants / said["plants"] - 1), 0.30,
                                (plants, said))
                if key == "now":             # the only price the window says
                    self.assertLess(abs((low + high) / (said["low"]
                                    + said["high"]) - 1), 0.30, (low, said))
                self.assertLess(abs(cover - said["cover"]), 0.08)

    def test_a_bed_in_the_shade_and_beds_under_a_tree(self):
        """F471 (V5.13): the figures were for the ground as drawn. A bed along
        a north wall, or under a leafy tree, takes narrow plants, and more of
        them: one was quoted 55 of the 100 it held. A bed half under a spruce
        is planted closer on the rest, and holds fewer. Of 840 plans, 70 in a
        hundred came within a quarter of what was said, and now 82; of those
        as the window opens, 71 and now 89."""
        for name, bed, trees in (
                ("north wall", (5, 18.3, 15, 20.3), ()),
                ("elm", (4, 2, 12, 6), ((8, 4, 2.4, "deciduous"),)),
                ("spruce", (4, 2, 12, 6), ((8, 4, 2.4, "evergreen"),))):
            with self.subTest(name):
                areas, made = beside_a_house(bed, *trees)
                said = estimate(areas["ground"]["beds"], COVER_TARGETS["now"])
                as_drawn = estimate(areas["beds_m2"], COVER_TARGETS["now"])
                plants = len(made.placed_plants)
                self.assertLess(abs(plants / said["plants"] - 1), 0.25,
                                (plants, said))
                self.assertGreater(
                    abs(plants / as_drawn["plants"] - 1),
                    abs(plants / said["plants"] - 1), "no nearer than it was")

    def test_a_point_or_two_is_no_shortfall(self):
        """A plan says it fell short where the window would have: "about 69%,
        not 70%" stood under *What I could not do* until V5.05."""
        for reached, said in ((0.69, False), (0.66, False), (0.64, True),
                              (0.27, True)):
            with mock.patch("src.plan_notes.leave") as leave:
                plan_notes.note_cover(None, {
                    "added": 0, "cover": reached, "stopped": "limit"}, 0.70)
            self.assertEqual(leave.called, said, reached)

    def test_the_words_carry_these_figures(self):
        try:
            import PyQt6                                     # noqa: F401
        except ImportError:
            self.skipTest("PyQt6 not installed in this env")
        from src.generate_design_dialog import fullness_words
        said = estimate(400, COVER_TARGETS["now"])
        self.assertEqual(
            [int(n.replace(",", "")) for n in
             re.findall(r"\d[\d,]*", fullness_words("now", 400))],
            [said["plants"], said["low"], said["high"]])
        berries = estimate(60, COVER_TARGETS["now"], food=True)
        self.assertGreater(berries["low"], estimate(60, 0.70)["low"])
        self.assertIn(f"${berries['low']:,}–${berries['high']:,}",
                      fullness_words("now", 60, food=True))


if __name__ == "__main__":
    unittest.main()
