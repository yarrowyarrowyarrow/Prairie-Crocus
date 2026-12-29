"""The design PDF's keyed plan (V4.31, F351): ``src/plan_drawing.py`` and its
page, ``src/pdf_plan_drawing.py``.

A small lot drawn here, so each rule is read off a design whose answer is
known: pieces that share a name share a number, said once within reach; the
key counts what is placed inside each place; places come before things
placed; what nobody named goes by what it is, and a tree already standing gets
no number.
"""

import os
import re
import unittest
from dataclasses import replace

from tests._support import faults, printed, qapp, section, temp_db

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

LAT, LNG = 53.5, -113.4
M_LAT = 111_320.0
M_LNG = 111_320.0 * 0.5948      # cos(53.5°)


def _ll(east_m, north_m):
    return (LAT + north_m / M_LAT, LNG + east_m / M_LNG)


def _square(e, n, size, **props):
    ring = [_ll(e, n), _ll(e + size, n), _ll(e + size, n + size),
            _ll(e, n + size), _ll(e, n)]
    return {"type": "Feature",
            "geometry": {"type": "Polygon",
                         "coordinates": [[[lng, lat] for lat, lng in ring]]},
            "properties": {"element_type": "custom_shape",
                           "shape_type": "polygon", **props}}


def _point(e, n, **props):
    lat, lng = _ll(e, n)
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": props}


def _lot(plants=(("101", "Wild Bergamot"), ("101", "Wild Bergamot"),
                 ("102", "Blue Grama"))):
    """A 40 m lot: three beds named "Bed" (two near each other, one 25 m
    off), a named path, an unnamed path, two benches, a tree standing."""
    from src.project_store import ProjectStore
    project = {"type": "FeatureCollection", "properties": {}, "features": [
        _square(0, 0, 40, element_type="property_boundary"),
        _square(2, 30, 4, kind="bed", label="Bed"),
        _square(8, 30, 4, kind="bed", label="Bed"),
        _square(30, 30, 4, kind="bed", label="Bed"),
        _square(2, 2, 20, kind="path", label="Gravel court"),
        _square(35, 2, 3, kind="path"),
        _point(20, 20, element_type="structure", struct_id="bench",
               name="Bench"),
        _point(22, 20, element_type="structure", struct_id="bench",
               name="Bench"),
        _point(38, 38, element_type="existing_tree", label="Old elm",
               canopy_radius_m=3.0),
    ]}
    store = ProjectStore(project)
    for i, (pid, name) in enumerate(plants):
        lat, lng = _ll(3 + i, 31 + i)            # inside the first bed
        store.add_plant(pid, name, round(lat, 7), round(lng, 7))
    return store.project


def _build(project):
    from src.plan_drawing import build_plan_drawing
    return build_plan_drawing(project, get_plant=lambda pid: {
        "plant_type": "perennial", "height_m": 0.6})


class TheKey(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.pd = _build(_lot())
        cls.by_name = {e.name: e for e in cls.pd.key}

    def test_pieces_that_share_a_name_share_a_number(self):
        bed = self.by_name["Bed"]
        self.assertEqual(bed.pieces, 3)
        self.assertEqual(len([e for e in self.pd.key if e.name == "Bed"]), 1)
        self.assertAlmostEqual(bed.area_m2, 48.0, delta=0.5)

    def test_a_number_is_said_once_within_reach(self):
        from src.plan_drawing import REACH_M
        marks = dict(self.pd.marks)[self.by_name["Bed"].number]
        # The two beds 6 m apart share one mark; the one 28 m off has its own.
        self.assertEqual(len(marks), 2)
        (x1, y1), (x2, y2) = marks
        self.assertGreaterEqual(((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5,
                                REACH_M)

    def test_the_key_counts_the_plants_inside_each_place(self):
        bed = self.by_name["Bed"]
        self.assertEqual((bed.plants, bed.kinds), (3, 2))
        self.assertEqual(bed.most, ["Wild Bergamot", "Blue Grama"])
        self.assertEqual(self.by_name["Gravel court"].plants, 0)

    def test_places_come_first_then_things_placed_numbered_from_one(self):
        self.assertEqual([e.number for e in self.pd.key],
                         list(range(1, len(self.pd.key) + 1)))
        self.assertEqual([e.what for e in self.pd.key],
                         ["area", "area", "area", "object"])
        self.assertEqual(self.by_name["Bench"].pieces, 2)
        # Reading order: the beds' row (north) before the court's.
        self.assertLess(self.by_name["Bed"].number,
                        self.by_name["Gravel court"].number)

    def test_an_unnamed_shape_goes_by_what_it_is(self):
        """It had no number until V5.13; a tree standing has none still."""
        self.assertEqual(sorted(self.by_name), ["Bed", "Bench",
                                                "Gravel court", "Path"])
        self.assertEqual(self.pd.trees, 1)

    def test_the_scans_word_is_no_name(self):
        """V5.13: the key had begun "Building (x3), 460 m2", of which two were
        neighbours' and a hand's width of each showed."""
        lot = _lot()
        roof = {"element_type": "canopy_footprint", "kind": "building",
                "shape_type": "Building (OSM)", "source": "osm"}
        lot["features"] += [
            _square(24, 5, 9, label="Building", **roof),
            _square(39, 5, 9, label="Building", **roof),
            _square(24, 18, 5, label="The old barn", **roof)]
        self.assertEqual(sorted(e.name for e in _build(lot).key),
                         ["Bed", "Bench", "Gravel court", "Path",
                          "The old barn"])

    def test_the_words(self):
        from src.plan_drawing import key_lines
        self.assertEqual(key_lines(self.by_name["Bed"]),
                         ("Bed (×3)", "48 m², 3 plants of 2 kinds",
                          "Most: Wild Bergamot, Blue Grama"))
        # A path with nothing in it is a path; an empty bed is a job (V5.11).
        self.assertEqual(key_lines(self.by_name["Gravel court"])[1], "400 m²")
        self.assertEqual(key_lines(replace(
            self.by_name["Bed"], plants=0, kinds=0, most=[]))[1],
            "48 m², nothing planted")
        self.assertEqual(key_lines(self.by_name["Bench"]),
                         ("Bench (×2)", "", ""))

    def test_a_fruit_tree_counts_where_it_stands(self):
        # It is to plant and is none of the design's plants (V5.21, F530): an
        # orchard of six had "nothing planted" in it.
        from src import fruit_trees
        from src.plan_drawing import key_lines
        project = _lot()
        for (e, n), which in (((32, 32), "apple"), ((33, 33), "pear"),
                              ((9, 31), "plum"), ((10, 10), "cherry")):
            project["features"].append(_point(
                e, n, **fruit_trees.props_for(which, 4.0, 3.0)))
        project["features"] += [
            _square(24, 10, 9, kind="native_lawn", label="The orchard"),
            _point(27, 13, **fruit_trees.props_for("apple", 4.5, 4.5)),
            _point(30, 16, element_type="existing_tree", label="Old apple",
                   tree_species="Malus domestica", canopy_radius_m=2.0)]
        pd = _build(project)
        said = {e.name: key_lines(e)[1] for e in pd.key}
        self.assertEqual(said["The orchard"], "81 m², 1 fruit tree")
        self.assertEqual(said["Bed"],
                         "48 m², 3 plants of 2 kinds and 3 fruit trees")
        # On the gravel and in no bed; what stood there already is not counted.
        self.assertEqual(said["Gravel court"], "400 m², 1 fruit tree")
        self.assertEqual((pd.trees, said["Apple tree"]), (2, ""))

    def test_a_design_with_nothing_drawn_has_no_key(self):
        project = _lot()
        for f in project["features"]:
            (f.get("properties") or {}).pop("label", None)
            (f.get("properties") or {}).pop("name", None)
        self.assertEqual([(e.name, e.pieces) for e in _build(project).key],
                         [("Bed", 3), ("Path", 2)])
        project["features"] = [
            f for f in project["features"]
            if f["properties"].get("element_type") != "custom_shape"]
        self.assertEqual(_build(project).key, [])
        self.assertEqual(_build({}).key, [])


class ThePage(unittest.TestCase):

    TITLE = "Your yard, place by place"

    @classmethod
    def setUpClass(cls):
        try:
            import PyQt6.QtPrintSupport                    # noqa: F401
        except ImportError:                                # pragma: no cover
            raise unittest.SkipTest("PyQt6 not installed")
        cls._app = qapp()            # held: a dropped one is destroyed
        temp_db()
        from src.db.plants import get_all_plants, init_db
        init_db()
        rows = get_all_plants()[:2]
        cls.project = _lot(plants=[(r["id"], r["common_name"]) for r in rows])
        cls.said = printed(cls.project)

    def test_the_page_is_in_the_pdf_with_its_key(self):
        text = section(self.said, self.TITLE)
        for words in ("Bed (×3)", "Gravel court", "Bench (×2)",
                      "Trees already standing (1)"):
            self.assertIn(words, text)

    def test_it_comes_before_the_drawings_of_the_beds(self):
        at = [s.words for s in self.said]
        self.assertLess(at.index(self.TITLE),
                        at.index("Where each plant goes"))

    def test_every_number_of_the_key_is_on_the_drawing(self):
        """The example yard's key read "1 House next door" with no 1 to find:
        that house is over the edge of the drawing, and so was its number."""
        from src.onboarding import build_example_project
        from src.pdf_sheet import SECTION
        example, _missing = build_example_project()
        for project in (self.project, example):
            said = printed(project)
            self.assertEqual(faults(said), [])
            title = next(s for s in said if s.words == self.TITLE)
            below = min((s.y for s in said if s.page == title.page
                         and s.y > title.y and s.points == SECTION.points),
                        default=1e9)
            numbers = [int(s.words) for s in said if s.page == title.page
                       and title.y < s.y < below
                       and re.fullmatch(r"\d+", s.words)]
            key = _real(project).key
            self.assertGreater(len(key), 2)
            for e in key:                       # in the key, and on the drawing
                self.assertGreaterEqual(numbers.count(e.number), 2, e.name)

    def test_a_bed_nobody_named_goes_by_its_own_pages_name(self):
        """A homeowner's key read "1 Downspout (×3)" and nothing else, and the
        next page sent them to *Bed 1* (V5.13): few people name a bed."""
        from src import planting_places
        from src.onboarding import build_example_project
        from src.planting_map import build_planting_map
        from src.project_store import ProjectStore
        project, _missing = build_example_project()
        for f in project["features"]:
            if f["properties"].get("element_type") == "custom_shape":
                f["properties"]["label"] = ""
        placed = ProjectStore(project).placed_plants
        pages = [p.name for p in planting_places.places(
            project, build_planting_map(placed, project), placed)]
        self.assertEqual(sorted(pages), [f"Bed {n}" for n in range(1, 6)]
                         + ["Rain garden"])
        key = [e.name for e in _real(project).key]
        # In the pages' order, so Bed 1 is number 1 where no bed has a name;
        # then what else is drawn, by what it is.
        self.assertEqual(key[:6], pages)
        self.assertIn("Lawn", key[6:])

    def test_a_beds_count_is_the_one_on_its_own_drawing(self):
        """Two plants stood a hand's width outside the example yard's front bed
        and were in no bed's count."""
        from collections import Counter
        from src import planting_places
        from src.onboarding import build_example_project
        from src.planting_map import build_planting_map
        from src.project_store import ProjectStore
        project, _missing = build_example_project()
        placed = ProjectStore(project).placed_plants
        drawn = Counter()
        for place in planting_places.places(
                project, build_planting_map(placed, project), placed):
            drawn[re.sub(r" \d+$", "", place.name)] += len(place.here)
        key = {e.name: e.plants for e in _real(project).key if e.plants}
        self.assertEqual(key, dict(drawn))


def _real(project):
    """The keyed plan with the catalogue's own rows, as it is printed."""
    from src.plan_drawing import build_plan_drawing
    return build_plan_drawing(project)


if __name__ == "__main__":
    unittest.main()
