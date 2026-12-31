"""
tests/test_planting_places.py — each bed on its own, to plant from (F415,
V5.11), ``src/planting_places.py``.

Until V5.11 the numbered map was one picture of the whole lot: a bed was a pile
of overlapping numbers, and a bed with nothing drawn round it had no edge to
measure from. Small yards are drawn here in metres, so that each answer is
known: which bed a plant is in, where it stands from that bed's own corner, and
that every plant can be found by its number however crowded they are.
"""

import math
import random
import unittest
from collections import Counter

from src import planting_places as pp
from src.projection import Projector

ORIGIN = (53.5461, -113.4938)
PROJ = Projector(*ORIGIN)


def shape(points, **props):
    """A drawn thing whose corners are ``points`` in metres."""
    ring = [PROJ.to_latlng(*q) for q in [*points, points[0]]]
    return {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [
        [[lng, lat] for lat, lng in ring]]},
        "properties": {"element_type": "custom_shape",
                       "shape_type": "polygon", "kind": "bed", **props}}


def box(x, y, w, h, **props):
    return shape([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], **props)


def lot(w=40.0, h=20.0):
    f = box(0, 0, w, h)
    f["properties"] = {"element_type": "property_boundary"}
    return f


def turned(points, degrees):
    a = math.radians(degrees)
    return [(x * math.cos(a) - y * math.sin(a),
             x * math.sin(a) + y * math.cos(a)) for x, y in points]


def planted(points, kind=1):
    out = []
    for x, y in points:
        lat, lng = PROJ.to_latlng(x, y)
        out.append({"plant_id": kind, "common_name": f"Kind {kind}",
                    "lat": lat, "lng": lng})
    return out


def found_by_number(spots, k, frame=None) -> set:
    """The plants a person can find: the ones with a number of their own, and
    the ones a line joins to one of the same kind that has."""
    marks, ties = pp.numbered(spots, k, frame)
    has = {m.spot for m in marks}
    for i, j in ties:                       # to one numbered, or joined on to
        if spots[i].number == spots[j].number and j in has:
            has.add(i)
    return has


def places(features, plants):
    from src.planting_map import build_planting_map

    def row(pid):
        return {"id": pid, "common_name": f"Kind {pid}",
                "plant_type": "wildflower", "mature_spread_m": 0.5,
                "spacing_m": 0.4}
    project = {"type": "FeatureCollection", "properties": {},
               "features": features}
    return pp.places(project, build_planting_map(plants, project,
                                                 get_plant=row),
                     plants, get_plant=row)


class WhichBedAPlantIsIn(unittest.TestCase):

    BIG = [(0, 0), (10, 0), (10, 4), (0, 4)]
    RING = [(2, 1), (4, 1), (4, 3), (2, 3)]

    def test_the_smallest_ground_that_holds_it(self):
        """A ring of flowers inside a bed is a place of its own."""
        self.assertEqual(pp.homes([(3, 2), (8, 2)], [self.BIG, self.RING]),
                         [1, 0])

    def test_a_hands_width_outside_a_bed_is_still_that_bed(self):
        """Two flowers just over the edge of the example yard's front bed had a
        drawing of the whole yard to themselves."""
        self.assertEqual(pp.homes([(10.3, 2), (5, -0.5), (5, 4.55), (10.7, 2),
                                   (30, 30)], [self.BIG]),
                         [0, 0, 0, None, None])

    def test_beside_two_beds_it_is_the_nearer_ones(self):
        beds = [[(0, 0), (4, 0), (4, 4), (0, 4)],
                [(5, 0), (9, 0), (9, 4), (5, 4)]]
        self.assertEqual(pp.homes([(4.3, 2), (4.7, 2)], beds), [0, 1])

    def test_no_bed_at_all(self):
        self.assertEqual(pp.homes([(1, 1)], []), [None])


class ThePlaces(unittest.TestCase):

    def test_each_bed_with_its_own_plants_and_the_rest_last(self):
        found = places(
            [lot(40, 30), box(2, 2, 6, 3, label="South bed"),
             box(20, 24, 6, 3, label="North bed"),
             box(10, 2, 8, 8, kind="lawn", label="Lawn")],
            planted([(3, 3), (4, 3)]) + planted([(21, 25)], 2)
            + planted([(12, 5), (30, 5)], 3))
        self.assertEqual([p.name for p in found],
                         ["North bed", "South bed", pp.ELSEWHERE])
        self.assertEqual([len(p.here) for p in found], [1, 2, 2])
        self.assertEqual([[e.here for e in p.key] for p in found],
                         [[1], [2], [2]])

    def test_pieces_of_one_name_are_one_place_when_they_touch(self):
        found = places([box(0, 0, 4, 2, label="Border"),
                        box(4, 0, 2, 6, label="Border"),
                        box(30, 0, 4, 2, label="Border")],
                       planted([(1, 1), (5, 5), (31, 1)]))
        self.assertEqual([(p.name, len(p.rings), len(p.here))
                          for p in found],
                         [("Border 1", 2, 2), ("Border 2", 1, 1)])

    def test_a_plant_is_measured_from_its_beds_own_corner(self):
        """Wherever the bed is on the lot: (0, 0) is the bed's lower left."""
        place, = places([lot(), box(12, 5, 6, 4, label="Bed")],
                        planted([(13, 7)]))
        spot, = place.here
        self.assertAlmostEqual(spot.x + place.left_m, 1.0, places=2)
        self.assertAlmostEqual(spot.y + place.foot_m, 2.0, places=2)
        self.assertAlmostEqual(place.width_m, 6.0, places=2)
        self.assertEqual(place.turn, 0.0)

    def test_a_plant_beside_the_bed_does_not_move_its_corner(self):
        """The drawing makes room for it on the left; 0 is still the bed's."""
        place, = places([box(0, 0, 6, 4, label="Bed")],
                        planted([(-0.4, 2), (1, 2)]))
        self.assertLess(place.left_m, -0.3)
        self.assertEqual(sorted(round(s.x + place.left_m, 2)
                                for s in place.here), [-0.4, 1.0])

    def test_a_bed_lying_at_an_angle_is_squared_to_the_page(self):
        """A tape along its edge follows the drawing's grid, and the north arrow
        turns instead."""
        corners = turned([(0, 0), (10, 0), (10, 2), (0, 2)], 30)
        stems = turned([(1, 1), (4, 1), (9, 0.5)], 30)
        place, = places([shape(corners, label="Bed")], planted(stems))
        self.assertAlmostEqual(place.width_m, 10.0, delta=0.05)
        self.assertAlmostEqual(place.height_m, 2.0, delta=0.05)
        self.assertAlmostEqual(place.turn, 30.0, delta=0.5)
        xs = sorted(s.x for s in place.here)
        self.assertAlmostEqual(xs[0], 1.0, delta=0.05)
        self.assertAlmostEqual(xs[1] - xs[0], 3.0, delta=0.05)

    def test_a_few_degrees_off_north_stays_north_up(self):
        corners = turned([(0, 0), (10, 0), (10, 4), (0, 4)], 3)
        place, = places([shape(corners)], planted([(5, 2)]))
        self.assertEqual(place.turn, 0.0)

    def test_a_bed_up_the_side_of_a_house_is_laid_along_the_page(self):
        place, = places([box(0, 0, 1.5, 12, label="Side bed")],
                        planted([(0.5, 1), (0.5, 11)]))
        self.assertGreater(place.width_m, place.height_m)
        self.assertAlmostEqual(abs(place.turn), 90.0)

    def test_nothing_drawn_at_all_is_the_yard(self):
        place, = places([], planted([(0, 0), (3, 2)]))
        self.assertEqual(place.name, pp.THE_YARD)
        self.assertEqual(place.rings, [])
        self.assertGreater(place.width_m, 3.0)       # with room round the stems

    def test_no_plants_no_places(self):
        self.assertEqual(places([lot(), box(1, 1, 4, 4)], []), [])


class CutToThePaper(unittest.TestCase):

    def setUp(self):
        random.seed(511)
        self.stems = [(random.uniform(0.2, 29.8), random.uniform(0.2, 11.8))
                      for _n in range(150)]
        self.place, = places([box(0, 0, 30, 12, label="Meadow")],
                             planted(self.stems))
        self.parts = pp.cut(self.place, 3, 2)

    def test_every_plant_is_in_one_part_and_no_more(self):
        self.assertEqual(sum(len(p.here) for p in self.parts), 150)
        self.assertEqual(sum(e.here for p in self.parts for e in p.key), 150)
        self.assertEqual([(p.part, p.parts) for p in self.parts],
                         [(n, 6) for n in range(1, 7)])

    def test_a_part_goes_on_counting_from_the_beds_corner(self):
        """Its figures say 11, 12, 13, so a tape from the bed's one corner
        finds a plant in any part of it."""
        stood = sorted((round(s.x + p.left_m, 3), round(s.y + p.foot_m, 3))
                       for p in self.parts for s in p.here)
        whole = sorted((round(s.x + self.place.left_m, 3),
                        round(s.y + self.place.foot_m, 3))
                       for s in self.place.here)
        self.assertEqual(stood, whole)

    def test_a_neighbour_over_the_cut_is_drawn_but_not_counted(self):
        near = [s for p in self.parts for s in p.spots if not s.inside]
        self.assertTrue(near)

    def test_a_part_with_nothing_planted_is_left_out(self):
        place, = places([box(0, 0, 30, 12)], planted([(1, 1), (2, 2)]))
        parts = pp.cut(place, 3, 2)
        self.assertEqual(len(parts), 1)

    def test_a_part_is_trimmed_to_what_it_holds(self):
        """A part of the park's grove was a page of empty squares with three
        plants in one corner: outside every bed there is nothing else to show."""
        place, = places([lot(60, 40)], planted([(2, 2), (3, 3), (58, 38)]))
        parts = pp.cut(place, 2, 2)
        self.assertEqual(len(parts), 2)
        for part in parts:
            self.assertLess(part.width_m, 8.0)
            self.assertLess(part.height_m, 8.0)
            for s in part.here:
                self.assertTrue(0 <= s.x <= part.width_m
                                and 0 <= s.y <= part.height_m)


class EveryPlantByItsNumber(unittest.TestCase):

    def _bed(self, many, kinds, size):
        random.seed(many)
        return [pp.Spot(n % kinds + 1, n % kinds + 1, "", random.uniform(
            0, size), random.uniform(0, size), 0.2, "", 0.3)
            for n in range(many)]

    def test_each_has_its_own_or_a_line_to_one_of_its_kind_that_has(self):
        for many, kinds, size, k in ((40, 5, 8, 20), (150, 12, 8, 12),
                                     (200, 30, 6, 20)):
            spots = self._bed(many, kinds, size)
            self.assertEqual(found_by_number(spots, k), set(range(many)),
                             (many, k))

    def test_no_number_is_over_another(self):
        for many, kinds, size, k in ((150, 12, 8, 12), (200, 30, 6, 9)):
            spots = self._bed(many, kinds, size)
            marks, _ties = pp.numbered(spots, k)
            boxes = [pp.number_box(m.x, m.y, spots[m.spot].number)
                     for m in marks]
            for n, a in enumerate(boxes):
                for b in boxes[n + 1:]:
                    self.assertFalse(a[0] < b[2] and b[0] < a[2]
                                     and a[1] < b[3] and b[1] < a[3])

    def test_a_number_stands_on_its_plant_where_there_is_room(self):
        spots = [pp.Spot(n + 1, n + 1, "", n * 2.0, 0.0, 0.2, "", 0.3)
                 for n in range(6)]
        marks, ties = pp.numbered(spots, 20)
        self.assertEqual(ties, [])
        for m in marks:
            self.assertFalse(m.lead)
            self.assertAlmostEqual(m.x, spots[m.spot].x * 20)

    def test_a_number_beside_its_plant_is_inside_the_drawing(self):
        """One beside a plant at the edge was put past the edge, where the
        drawing is cut off: a line to nothing."""
        spots = [pp.Spot(n + 1, n + 1, "", 4.0, 2.0, 0.2, "", 0.3)
                 for n in range(12)]
        frame = (-5.0, -5.0, 4.0 * 20 + 5, 4.0 * 20 + 5)
        out = [pp.number_box(m.x, m.y, spots[m.spot].number)[2] > frame[2]
               for m in pp.numbered(spots, 20)[0]]
        self.assertTrue(any(out), "none would have been cut off")
        marks, _ties = pp.numbered(spots, 20, frame)
        self.assertGreater(len(marks), 8)
        for m in marks:
            a, b, c, d = pp.number_box(m.x, m.y, spots[m.spot].number)
            self.assertTrue(frame[0] <= a and frame[1] <= b
                            and c <= frame[2] and d <= frame[3])

    def test_how_clear_a_bed_is_is_the_share_with_their_own(self):
        """``clear`` leaves out the work of finding the others a place, and
        picks the size a bed is drawn at: it has to say what is then drawn."""
        for many, kinds, size, k in ((40, 5, 8, 20), (150, 12, 8, 12),
                                     (300, 90, 6, 14)):
            place = pp.Place("Bed", spots=self._bed(many, kinds, size))
            marks, _ties = pp.numbered(place.spots, k)
            own = sum(not m.lead for m in marks)
            self.assertAlmostEqual(pp.clear(place, k), own / many)

    def test_a_neighbour_over_a_cut_has_no_number(self):
        spots = self._bed(20, 4, 6)
        for s in spots[:5]:
            s.inside = False
        marks, ties = pp.numbered(spots, 20)
        self.assertFalse({m.spot for m in marks} & set(range(5)))
        self.assertFalse({i for t in ties for i in t} & set(range(5)))


class AsItIsPrinted(unittest.TestCase):
    """``pdf_places.parts_of`` picks the size and the cuts that leave no plant
    without its number, however crowded the bed."""

    @classmethod
    def setUpClass(cls):
        try:
            import PyQt6.QtPrintSupport                    # noqa: F401
        except ImportError:                                # pragma: no cover
            raise unittest.SkipTest("PyQt6 not installed in this env")
        from tests._support import qapp
        cls._app = qapp()

    def test_no_plant_goes_without_in_a_crowded_bed(self):
        from src import pdf_places
        random.seed(5)
        for many, kinds, wide, tall in ((200, 30, 6, 6), (500, 40, 9, 6),
                                        (300, 60, 14, 3)):
            place, = places([box(0, 0, wide, tall, label="Bed")], [
                p for n in range(many) for p in planted([
                    (random.uniform(0.1, wide - 0.1),
                     random.uniform(0.1, tall - 0.1))], n % kinds + 1)])
            parts = pdf_places.parts_of(place, 189.9, 246.0)
            self.assertEqual(sum(len(p.here) for p, _fit in parts), many)
            for part, fit in parts:
                mine = {i for i, s in enumerate(part.spots) if s.inside}
                self.assertEqual(
                    found_by_number(part.spots, fit.k,
                                    pdf_places._frame(part, fit.k)), mine,
                    (many, part.part, part.parts, fit.k))
                self.assertLessEqual(fit.height, 246.0)

    def _drawn(self, found) -> list:
        """What is written when ``found`` are drawn (``pdf_sheet.Said``)."""
        import os
        import shutil
        import tempfile
        from types import SimpleNamespace

        from src import pdf_places
        from src.pdf_sheet import Paper
        folder = tempfile.mkdtemp(prefix="places_")
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        paper = Paper(os.path.join(folder, "p.pdf"))
        pdf_places.draw(paper, found, SimpleNamespace(
            type_key=[("Wildflowers", "#ab47bc")]))
        paper.close()
        return paper.said

    def test_a_bed_of_more_kinds_than_a_page_can_list(self):
        """Its key alone was longer than the paper, no size fitted, and the plan
        was printed without any of its beds."""
        from tests._support import faults
        random.seed(3)
        kinds = 200
        found = places([box(0, 0, 10, 6, label="Bed")], [
            p for n in range(3 * kinds) for p in planted([
                (random.uniform(0.1, 9.9), random.uniform(0.1, 5.9))],
                n % kinds + 1)])
        said = self._drawn(found)
        self.assertEqual(faults(said), [])
        names = {s.words for s in said}
        self.assertEqual({f"Kind {n + 1}" for n in range(kinds)} - names,
                         set())

    def test_a_farm_has_its_metres_on_the_page(self):
        """Figures of three letters and more ran off the left of the paper, and
        along the foot stood in each other."""
        from tests._support import faults
        random.seed(4)
        for size in (300, 800, 4200, 5000):
            found = places([lot(size, size)], [
                p for n in range(60) for p in planted([
                    (random.uniform(1, size - 1),
                     random.uniform(1, size - 1))], n % 9 + 1)])
            said = self._drawn(found)
            self.assertEqual(faults(said), [], size)
            figures = {s.words for s in said}
            self.assertTrue({"200", "400", "4,000"} & figures, size)


class TheWholeYard(unittest.TestCase):
    """The first page's drawing."""

    def _yard(self, features, plants):
        return pp.yard({"type": "FeatureCollection", "properties": {},
                        "features": features}, plants,
                       get_plant=lambda pid: {"id": pid, "plant_type": "shrub",
                                              "mature_spread_m": 1.0})

    def test_every_plant_and_what_is_drawn(self):
        plants = planted([(3, 3), (4, 3)]) + planted([(30, 15)], 2)
        yard = self._yard([lot(), box(2, 2, 6, 3, label="Bed")], plants)
        self.assertEqual(Counter(s.plant_id for s in yard.spots),
                         Counter({1: 2, 2: 1}))
        self.assertEqual(len(yard.rings), 1)
        self.assertIn("Bed", [r.words for r in yard.around])
        for s in yard.spots:
            self.assertTrue(0 < s.x < yard.width_m and 0 < s.y < yard.height_m)

    def test_each_building_says_which_it_is(self):
        """V5.13: the house and the garage were both "Building", on the first
        page and on the drawing of every bed beside them."""
        def foot(x, y, side, **props):
            f = box(x, y, side, side)
            f["properties"] = {"element_type": "canopy_footprint",
                               "shape_type": "Building", "kind": "building",
                               "height_m": 5.0, **props}
            return f
        drawn = [lot(), foot(1, 1, 8, building="house"),
                 foot(12, 1, 6, building="garage"),
                 foot(22, 1, 3, building="shed"), foot(28, 1, 5),
                 foot(1, 12, 5, building="house", label="Gran's flat")]
        yard = self._yard(drawn, planted([(20, 15)]))
        self.assertEqual([r.words for r in yard.around],
                         ["House", "Garage", "Shed", "Building", "Gran's flat"])

    def test_nothing_drawn_is_no_picture(self):
        self.assertIsNone(self._yard([], []))


if __name__ == "__main__":
    unittest.main()
