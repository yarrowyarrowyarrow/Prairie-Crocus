"""The design PDF's keyed plan (V4.31, F351): ``src/plan_drawing.py`` and its
page, ``src/pdf_plan_drawing.py``.

A small lot drawn here, so each rule is read off a design whose answer is
known: pieces that share a name share a number, said once within reach; the
key counts what is placed inside each place; places come before things
placed; an unnamed shape and a tree already standing get no number.
"""

import os
import shutil
import subprocess
import tempfile
import unittest

from tests._support import parsed, qapp, temp_db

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
                         ["area", "area", "object"])
        self.assertEqual(self.by_name["Bench"].pieces, 2)
        # Reading order: the beds' row (north) before the court's.
        self.assertLess(self.by_name["Bed"].number,
                        self.by_name["Gravel court"].number)

    def test_an_unnamed_shape_and_a_standing_tree_get_no_number(self):
        self.assertEqual(sorted(self.by_name), ["Bed", "Bench",
                                                "Gravel court"])
        self.assertEqual(self.pd.trees, 1)

    def test_the_words(self):
        from src.plan_drawing import key_lines
        self.assertEqual(key_lines(self.by_name["Bed"]),
                         ("Bed (×3)", "48 m², 3 plants of 2 kinds",
                          "Most: Wild Bergamot, Blue Grama"))
        self.assertEqual(key_lines(self.by_name["Gravel court"])[1],
                         "400 m², nothing planted")
        self.assertEqual(key_lines(self.by_name["Bench"]),
                         ("Bench (×2)", "", ""))

    def test_a_design_that_names_nothing_has_no_key(self):
        project = _lot()
        for f in project["features"]:
            (f.get("properties") or {}).pop("label", None)
            (f.get("properties") or {}).pop("name", None)
        self.assertEqual(_build(project).key, [])
        self.assertEqual(_build({}).key, [])


class ThePage(unittest.TestCase):

    def test_the_pdf_draws_the_page_before_the_planting_map(self):
        src = parsed("src/pdf_export.py")[0]
        self.assertIn("plan_page(painter, printer, w, h, project, dpi_scale)",
                      src)
        self.assertLess(src.index("plan_page(painter"),
                        src.index("build_planting_map(placed_plants"))

    def test_the_page_is_in_the_pdf_with_its_key(self):
        try:
            self._app = qapp()       # held: a dropped one is destroyed
        except ImportError:
            self.skipTest("PyQt6 not installed")
        if not shutil.which("pdftotext"):
            self.skipTest("pdftotext not installed")
        temp_db()
        from src.db.plants import get_all_plants, init_db
        init_db()
        rows = get_all_plants()[:2]
        project = _lot(plants=[(r["id"], r["common_name"]) for r in rows])
        from src.pdf_export import export_pdf
        from src.project_store import ProjectStore
        out = os.path.join(tempfile.mkdtemp(prefix="plan_drawing_"), "p.pdf")
        export_pdf(out, project, list(ProjectStore(project).placed_plants),
                   [], notes="")
        text = " ".join(subprocess.run(
            ["pdftotext", out, "-"], capture_output=True, text=True,
            encoding="utf-8").stdout.split())
        for words in ("The plan, keyed", "Bed (×3)", "Gravel court",
                      "Bench (×2)", "Trees already standing (1)"):
            self.assertIn(words, text)


if __name__ == "__main__":
    unittest.main()
