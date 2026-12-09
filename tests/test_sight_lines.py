"""
A planting seen from where a person stands (V3.89, F304;
docs/plans/V3.89-seen-from-the-path.md): the sight line from a drawn path,
patio, deck or lawn (``src/sight_lines.py``), read by the planting grammar
(``bed_composition.Composer.blocks_view``) at every step that places a plant,
and a plan made with a walkway drawn, read back for it.

The owner: "id like to implement a way for it to factor in pathways i draw.
Like a sidewalk leading up to the house or a trail through a larger yard. So
the height is considered for these vantage points."
"""

import math
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src import bed_composition as BC  # noqa: E402
from src import sight_lines as SL  # noqa: E402
from src import yard_kinds  # noqa: E402

try:
    import shapely  # noqa: F401
    _HAVE_SHAPELY = True
except ImportError:
    _HAVE_SHAPELY = False

LAT0, LNG0 = 53.50, -113.50
KY = 111320.0
KX = 111320.0 * math.cos(math.radians(LAT0))


def _ll(east, north):
    """``(lat, lng)`` ``east``, ``north`` metres from the corner."""
    return (LAT0 + north / KY, LNG0 + east / KX)


def _lot(w, d):
    return [_ll(0, 0), _ll(w, 0), _ll(w, d), _ll(0, d)]


def _polygon(x0, y0, x1, y1, props):
    pts = [_ll(x0, y0), _ll(x1, y0), _ll(x1, y1), _ll(x0, y1), _ll(x0, y0)]
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Polygon",
                         "coordinates": [[[ln, la] for la, ln in pts]]}}


def _area(key, x0, y0, x1, y1):
    return _polygon(x0, y0, x1, y1, yard_kinds.drawn_props(key))


def _building(x0, y0, x1, y1):
    return _polygon(x0, y0, x1, y1, {
        "element_type": "canopy_footprint", "shape_type": "Building (OSM)",
        "height_m": 6.5})


def _fence(points):
    return {"type": "Feature", "properties": yard_kinds.drawn_props("fence"),
            "geometry": {"type": "LineString",
                         "coordinates": [[_ll(x, y)[1], _ll(x, y)[0]]
                                         for x, y in points]}}


def _row(i, ptype="wildflower", h=0.6, canopy=0.6):
    return {"id": i, "plant_type": ptype, "mature_height_meters": h,
            "mature_canopy_m": canopy, "common_name": f"plant {i}",
            "scientific_name": f"Genus{i} sp"}


LOW, MID, TALL = _row(1, h=0.2), _row(2, h=0.6), _row(3, h=1.5)
TREE = _row(9, "tree", h=12.0, canopy=8.0)


class TheLine(unittest.TestCase):

    def test_a_plant_may_be_taller_the_further_it_stands(self):
        self.assertAlmostEqual(SL.tallest(0), SL.BASE_M)
        self.assertAlmostEqual(SL.tallest(-2), SL.BASE_M, msg="inside")
        self.assertAlmostEqual(SL.tallest(3) - SL.tallest(0), 3 * SL.SIGHT)
        # A border's tallest plant two thirds of its width back, read from
        # the edge (the plan's sources), with a low edge allowed at the path.
        self.assertAlmostEqual(SL.SIGHT, 2.0 / 3.0)
        self.assertLess(SL.BASE_M, BC.GROUND_M)

    def test_the_words_for_a_low_plant_beside_a_viewpoint(self):
        self.assertEqual(SL.beside("path"),
                         "Beside the path, low enough to see over")
        self.assertEqual(SL.beside(""), SL.beside("path"))
        for noun in SL.NOUNS.values():
            self.assertIn(noun, SL.beside(noun))

    def test_every_viewpoint_kind_has_its_word(self):
        self.assertEqual(set(SL.NOUNS), set(yard_kinds.BED_VIEWPOINTS))


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class WhereAPersonStands(unittest.TestCase):
    """A 1 m path across a 20 x 10 m yard, from y 4 to y 5."""

    def setUp(self):
        from src.projection import Projector
        self.proj = Projector(LAT0, LNG0)
        self.path = _area("path", 0, 4, 20, 5)

    def test_paths_patios_decks_and_lawns_are_where_people_stand(self):
        drawn = [self.path, _area("patio", 0, 0, 3, 3),
                 _area("deck", 4, 0, 6, 2), _area("lawn", 7, 0, 10, 3),
                 _area("native_lawn", 11, 0, 13, 3),
                 _area("bed", 14, 0, 18, 3), _building(0, 7, 6, 10),
                 _fence([(0, 10), (20, 10)])]
        views = SL.views_for(self.proj, drawn)
        self.assertEqual(views.nouns, ["path", "patio", "deck", "lawn"])

    def test_beds_buildings_and_lines_are_not(self):
        views = SL.views_for(self.proj, [
            _area("bed", 0, 0, 5, 5), _building(0, 7, 6, 10),
            _fence([(0, 10), (20, 10)])])
        self.assertFalse(views)
        self.assertIsNone(views.distance(1, 1))
        self.assertEqual(views.nearest(1, 1), (None, ""))
        self.assertTrue(views.allows(5.0, 1, 1), "nothing to see over")

    def test_how_far_a_spot_is_from_the_path(self):
        views = SL.views_for(self.proj, [self.path])
        x, y = self.proj.to_xy(*_ll(10, 7))
        self.assertAlmostEqual(views.distance(x, y), 2.0, delta=0.02)
        d, noun = views.nearest(x, y)
        self.assertAlmostEqual(d, 2.0, delta=0.02)
        self.assertEqual(noun, "path")
        self.assertEqual(views.distance(*self.proj.to_xy(*_ll(10, 4.5))),
                         0.0)

    def test_a_plant_is_allowed_by_its_height_and_its_distance(self):
        views = SL.views_for(self.proj, [self.path])
        one_m = self.proj.to_xy(*_ll(10, 6))
        self.assertTrue(views.allows(0.5, *one_m))
        self.assertFalse(views.allows(1.5, *one_m))
        self.assertTrue(views.allows(1.5, *self.proj.to_xy(*_ll(10, 8))))
        self.assertTrue(views.allows(0, *one_m), "no height recorded (P9)")


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheGrammarReadsIt(unittest.TestCase):
    """The same path through a 20 x 10 m yard, as the plan's composer."""

    def setUp(self):
        self.comp = BC.Composer.for_plan(
            boundary=_lot(20, 10), features=[_area("path", 0, 4, 20, 5)],
            rows=[LOW, MID, TALL])

    def test_a_tall_plant_beside_the_path_blocks_the_view(self):
        self.assertTrue(self.comp.blocks_view(TALL, *_ll(10, 6)))
        self.assertFalse(self.comp.blocks_view(LOW, *_ll(10, 6)))
        self.assertFalse(self.comp.blocks_view(TALL, *_ll(10, 8.5)),
                         "far enough back to stand behind")

    def test_trees_vines_and_water_plants_keep_their_own_rules(self):
        for own in (TREE, _row(8, "vine", h=4.0),
                    _row(7, "aquatic", h=1.5)):
            self.assertFalse(self.comp.blocks_view(own, *_ll(10, 6)),
                             own["plant_type"])

    def test_it_is_part_of_forward_wherever_the_depth_says_it_fits(self):
        """Depth is a share of the way from the bed's front to its back: a
        spot near a back line close to the path is deep, and a tall plant
        fits it by depth while it stands a metre from the path."""
        with mock.patch.object(self.comp, "depth", return_value=1.0):
            self.assertTrue(self.comp.forward(TALL, *_ll(10, 6)))
            self.assertFalse(self.comp.forward(TALL, *_ll(10, 8.5)))
            self.comp.views = None
            self.assertFalse(self.comp.forward(TALL, *_ll(10, 6)),
                             "with no viewpoint, as V3.88")

    def test_with_nothing_drawn_to_stand_on_nothing_changes(self):
        comp = BC.Composer.for_plan(boundary=_lot(20, 10),
                                    features=[_area("bed", 0, 0, 20, 10)],
                                    rows=[LOW, MID, TALL])
        self.assertIsNone(comp.views)
        self.assertFalse(comp.blocks_view(TALL, *_ll(10, 6)))

    def test_the_plant_page_says_a_low_plant_beside_the_path_is_seen_over(self):
        spots = [_ll(x, y) for x in (2, 6, 10, 14, 18)
                 for y in (5.3, 5.6, 6.0, 3.7, 3.4)]
        said = {self.comp.why(LOW, *p) for p in spots}
        self.assertIn(SL.beside("path"), said)
        far = {self.comp.why(LOW, *_ll(x, 9.8)) for x in (2, 10, 18)}
        self.assertNotIn(SL.beside("path"), far)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class ACommunityKeepsTheLineWhole(unittest.TestCase):
    """A seeded community keeps its own layout (F302), so the whole of it is
    seated where every member keeps the line, or not there."""

    def setUp(self):
        self.comp = BC.Composer.for_plan(
            boundary=_lot(20, 10), features=[_area("path", 0, 4, 20, 5)],
            rows=[LOW, MID, TALL])
        rows = {r["id"]: r for r in (LOW, MID, TALL)}
        community = {"members": [
            {"plant_id": LOW["id"], "offset_x": 0.0, "offset_y": 0.0},
            {"plant_id": TALL["id"], "offset_x": 0.0, "offset_y": 1.0}]}
        self._patches = [
            mock.patch("src.db.plants.get_plant", side_effect=rows.get),
            mock.patch("src.db.polycultures.get_polyculture_by_id",
                       return_value=community)]
        for p in self._patches:
            p.start()

    def tearDown(self):
        for p in self._patches:
            p.stop()

    def test_a_community_whose_tall_member_would_stand_by_the_path(self):
        from src.llm_design import _community_sight
        keeps = _community_sight(self.comp, 7)
        # Its tall member a metre north of the anchor: 1.5 m from the path
        # at y 5.5, 4.5 m at y 8.5.
        self.assertFalse(keeps(_ll(10, 5.5)))
        self.assertTrue(keeps(_ll(10, 8.5)))
        # South of the path the tall member stands a metre nearer it: 0.5 m
        # from it at y 3.5, 2.5 m at y 1.5.
        self.assertFalse(keeps(_ll(10, 2.5)))
        self.assertTrue(keeps(_ll(10, 0.5)))

    def test_nothing_to_keep_with_no_viewpoint_or_no_community(self):
        from src.llm_design import _community_sight
        self.assertIsNone(_community_sight(None, 7))
        self.assertIsNone(_community_sight(self.comp, None))
        self.comp.views = None
        self.assertIsNone(_community_sight(self.comp, 7))


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class APlanWithAWalkwayDrawn(unittest.TestCase):
    """A 15 x 9 m front yard, the street south, the house north of it and a
    1.2 m walkway from the sidewalk to the door (the plan's "walk" yard)."""

    @classmethod
    def setUpClass(cls):
        import src.db.plants as plants
        cls._saved = (plants._DATA_DIR, plants._DB_PATH)
        tmp = tempfile.mkdtemp(prefix="sight_lines_")
        plants._DATA_DIR, plants._DB_PATH = tmp, os.path.join(tmp, "t.db")
        plants.init_db()
        from src import llm_design
        from src.db.plants import get_plant
        from src.onboarding import FIRST_RUN_GOALS
        from src.projection import Projector
        cls.get_plant = staticmethod(get_plant)
        house = _building(2.0, 9.5, 13.0, 21.0)
        cls.walk = _area("path", 9.6, 0.0, 10.8, 9.0)
        feats = [house, cls.walk]
        boundary = _lot(15, 9)
        site = {"latitude": _ll(7, 5)[0], "longitude": _ll(7, 5)[1],
                "yard_setting": "front"}
        cls.made = llm_design.generate_design_offline(
            site_config=site, boundary=boundary, goals=list(FIRST_RUN_GOALS),
            density="balanced", cover=0.70, existing_features=list(feats),
            setting="front", street_side="south", variant=0).as_dict()
        cls.proj = Projector(sum(p[0] for p in boundary) / 4,
                             sum(p[1] for p in boundary) / 4)
        cls.views = SL.views_for(cls.proj, feats)
        cls.plants = []
        for f in cls.made["features"]:
            props = f.get("properties") or {}
            if not props.get("plant_id"):
                continue
            lng, lat = f["geometry"]["coordinates"][:2]
            row = get_plant(props["plant_id"]) or {}
            cls.plants.append((row, cls.views.distance(
                *cls.proj.to_xy(lat, lng)), props.get("why_here") or []))

    @classmethod
    def tearDownClass(cls):
        import src.db.plants as plants
        plants._DATA_DIR, plants._DB_PATH = cls._saved

    def test_the_plan_has_plants_beside_the_walkway(self):
        near = [p for p in self.plants if p[1] is not None and p[1] <= 1.0]
        self.assertGreater(len(near), 10, "a walkway is not a keep-out band")

    def test_nothing_herbaceous_stands_above_the_line(self):
        """Every flower, grass and groundcover keeps the line. A tall shrub
        with nowhere in a small yard to stand clear of it is placed where it
        fits best, as V3.88 places it (the plan, left alone)."""
        over = [(r.get("common_name"), round(d, 2))
                for r, d, _w in self.plants
                if r.get("plant_type") not in ("tree", "shrub", "vine",
                                               "aquatic")
                and d is not None and BC.height_of(r) > SL.tallest(d) + 1e-9]
        self.assertEqual(over, [])

    def test_beside_the_walkway_it_is_low(self):
        near = [r for r, d, _w in self.plants if d is not None and d <= 1.0]
        self.assertTrue(near)
        self.assertEqual([r.get("common_name") for r in near
                          if BC.is_tall(r)], [], "nothing 90 cm or taller")

    def test_no_plant_stands_on_the_walkway(self):
        on = [r.get("common_name") for r, d, _w in self.plants
              if d is not None and d <= 0.0]
        self.assertEqual(on, [])

    def test_its_plant_pages_say_why_a_plant_by_the_walkway_is_low(self):
        said = [w for _r, _d, whys in self.plants for w in whys
                if w == SL.beside("path")]
        self.assertTrue(said)


if __name__ == "__main__":
    unittest.main()
