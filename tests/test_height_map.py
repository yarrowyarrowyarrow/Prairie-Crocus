"""
The plan drawn by how tall each plant grows, as a page of the design PDF
(V3.89, F303; docs/plans/V3.89-seen-from-the-path.md): ``src/height_map.py``
decides what is drawn, ``src/pdf_height_map.py`` draws it.

The owner: "I like the height map. Maybe lets include this in the pdf export
document as another map/visual."
"""

import math
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from src import bed_composition as BC  # noqa: E402
from tests._support import qapp  # noqa: E402
from src import height_map as HM  # noqa: E402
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
    return (LAT0 + north / KY, LNG0 + east / KX)


def _ring(x0, y0, x1, y1):
    pts = [_ll(x0, y0), _ll(x1, y0), _ll(x1, y1), _ll(x0, y1), _ll(x0, y0)]
    return [[ln, la] for la, ln in pts]


def _polygon(x0, y0, x1, y1, props):
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Polygon",
                         "coordinates": [_ring(x0, y0, x1, y1)]}}


def _plant(pid, x, y):
    la, ln = _ll(x, y)
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [ln, la]},
            "properties": {"element_type": "plant", "plant_id": pid,
                           "common_name": f"plant {pid}"}}


def _row(i, ptype="wildflower", h=0.6, canopy=0.6):
    return {"id": i, "plant_type": ptype, "mature_height_meters": h,
            "mature_canopy_m": canopy, "common_name": f"plant {i}"}


ROWS = {1: _row(1, h=0.2), 2: _row(2, h=0.6), 3: _row(3, h=1.5),
        4: _row(4, "shrub", h=3.0, canopy=2.5), 5: _row(5, h=0),
        6: _row(6, "grass", h=0.4)}


def _project(street_side=""):
    """A 15 x 9 m front yard: a walkway at x 9.6-10.8, the house north of
    the lot, a fence on the west line, a tree already there, six plants."""
    boundary = {"type": "Feature",
                "properties": {"element_type": "property_boundary"},
                "geometry": {"type": "Polygon",
                             "coordinates": [_ring(0, 0, 15, 9)]}}
    walk = _polygon(9.6, 0, 10.8, 9, yard_kinds.drawn_props("path"))
    house = _polygon(2, 9.5, 13, 21, {
        "element_type": "canopy_footprint", "shape_type": "Building (OSM)",
        "height_m": 6.5})
    fence = {"type": "Feature", "properties": yard_kinds.drawn_props("fence"),
             "geometry": {"type": "LineString", "coordinates": [
                 [_ll(0, 0)[1], _ll(0, 0)[0]], [_ll(0, 9)[1], _ll(0, 9)[0]]]}}
    tree = {"type": "Feature",
            "geometry": {"type": "Point",
                         "coordinates": [_ll(3, 6)[1], _ll(3, 6)[0]]},
            "properties": {"element_type": "existing_tree",
                           "canopy_radius_m": 2.5}}
    plants = [_plant(1, 11.3, 4), _plant(2, 12.5, 4), _plant(3, 14, 6),
              _plant(4, 5, 3), _plant(5, 7, 2), _plant(6, 9.1, 7)]
    props = {"site_config": {"street_side": street_side}} if street_side \
        else {}
    return {"type": "FeatureCollection", "properties": props,
            "features": [boundary, walk, house, fence, tree] + plants}


def _build(project):
    return HM.build_height_map(project, get_plant=ROWS.get)


class TheBands(unittest.TestCase):

    def test_bands_are_the_grammars_own_steps(self):
        self.assertEqual(HM.band_of(_row(1, h=0.2)), "low")
        self.assertEqual(HM.band_of(_row(1, h=BC.GROUND_M)), "mid")
        self.assertEqual(HM.band_of(_row(1, h=0.89)), "mid")
        self.assertEqual(HM.band_of(_row(1, h=BC.STRUCTURE_M)), "tall")
        self.assertEqual(HM.band_of(_row(1, "grass", h=1.6)), "tall")

    def test_woody_and_water_plants_are_drawn_as_what_they_are(self):
        for t in ("tree", "shrub", "vine", "aquatic"):
            self.assertEqual(HM.band_of(_row(1, t, h=0.3)), "own", t)

    def test_no_height_recorded_is_never_guessed(self):
        self.assertEqual(HM.band_of(_row(1, h=0)), "unknown")
        self.assertEqual(HM.band_of({}), "unknown")

    def test_the_keys_words(self):
        self.assertEqual(HM.key_words("low"), "Under 40 cm")
        self.assertEqual(HM.key_words("mid"), "40 to 90 cm")
        self.assertEqual(HM.key_words("tall"), "90 cm and taller")
        self.assertEqual(HM.key_words("unknown"), "Height not recorded")
        self.assertEqual(HM.key_words("own", ["shrub"]), "Shrub")
        self.assertEqual(HM.key_words("own", ["tree", "shrub", "vine"]),
                         "Tree, shrub or vine")

    def test_heights_in_words(self):
        self.assertEqual(HM.height_words(0.6), "60 cm")
        self.assertEqual(HM.height_words(1.0), "1 m")
        self.assertEqual(HM.height_words(1.5), "1.5 m")

    def test_the_colours_darken_as_the_plants_grow(self):
        def lightness(hexa):
            r, g, b = (int(hexa[i:i + 2], 16) for i in (1, 3, 5))
            return 0.2126 * r + 0.7152 * g + 0.0722 * b
        steps = [lightness(HM.COLOURS[b]) for b in ("low", "mid", "tall")]
        self.assertEqual(steps, sorted(steps, reverse=True))


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheDrawing(unittest.TestCase):

    def setUp(self):
        self.hm = _build(_project())

    def test_every_plant_is_a_disc_as_wide_as_it_grows(self):
        self.assertEqual(len(self.hm.discs), 6)
        radii = [d[2] for d in self.hm.discs]
        self.assertEqual(radii, sorted(radii, reverse=True),
                         "biggest first, so the small are drawn over them")
        shrub = max(self.hm.discs, key=lambda d: d[2])
        self.assertEqual(shrub[3], "own")
        self.assertAlmostEqual(shrub[2], 1.25, delta=0.01)

    def test_the_key_counts_each_band(self):
        key = {b: (w, n) for b, w, n in self.hm.key}
        self.assertEqual([b for b, _w, _n in self.hm.key],
                         ["low", "mid", "tall", "own", "unknown"])
        self.assertEqual(key["low"][1], 1)
        self.assertEqual(key["mid"][1], 2, "the 40 cm grass is mid")
        self.assertEqual(key["tall"][1], 1)
        self.assertEqual(key["own"], ("Shrub", 1))
        self.assertEqual(key["unknown"][1], 1)

    def test_an_empty_band_is_still_in_the_key_but_not_an_empty_extra(self):
        project = _project()
        project["features"] = [f for f in project["features"]
                               if (f["properties"].get("plant_id")
                                   not in (4, 5))]
        bands = [b for b, _w, _n in _build(project).key]
        self.assertEqual(bands, ["low", "mid", "tall"])

    def test_what_was_drawn_is_under_the_plants(self):
        looks = sorted(look for look, _xy in self.hm.areas)
        self.assertEqual(looks, ["building", "canopy", "path"])
        self.assertEqual([look for look, _p in self.hm.lines], ["built"])
        self.assertEqual(len(self.hm.boundary), 5, "the lot, closed")

    def test_the_drawing_is_the_lot_and_a_margin(self):
        self.assertAlmostEqual(self.hm.width_m, 15 + 2 * HM.MARGIN_M,
                               delta=0.1)
        self.assertAlmostEqual(self.hm.height_m, 9 + 2 * HM.MARGIN_M,
                               delta=0.1)

    def test_where_it_is_seen_from_is_named(self):
        self.assertEqual([lab[2:] for lab in self.hm.labels], [("path", 0)])
        x, y = self.hm.labels[0][:2]
        self.assertTrue(10.6 <= x <= 11.8 and 1 <= y <= 10, (x, y))

    def test_a_placed_object_says_what_it_is(self):
        """A brush pile is a pale circle a reader takes for a plant with no
        height recorded unless it is named; a door on the house is not."""
        def obj(sid, x, y):
            la, ln = _ll(x, y)
            return {"type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [ln, la]},
                    "properties": {"element_type": "structure",
                                   "struct_id": sid}}
        project = _project()
        project["features"] += [obj("brush_pile", 4, 7),
                                obj("bee_hotel", 13, 1), obj("door", 11, 9.3)]
        hm = _build(project)
        named = sorted(lab[2] for lab in hm.labels)
        self.assertEqual(named, ["bee hotel", "brush pile", "path"])
        pile = next(lab for lab in hm.labels if lab[2] == "brush pile")
        self.assertAlmostEqual(pile[0], 4 + HM.MARGIN_M, delta=0.3)
        self.assertAlmostEqual(pile[1], 7 + HM.MARGIN_M, delta=0.3)
        self.assertEqual(
            sum(1 for look, _xy in hm.areas if look == "other"), 3,
            "all three are drawn, the door unnamed")

    def test_the_street_is_named_only_when_its_side_is_known(self):
        self.assertNotIn("street side", [lab[2] for lab in self.hm.labels])
        told = _build(_project(street_side="south"))
        street = [lab for lab in told.labels if lab[2] == "street side"]
        self.assertEqual(len(street), 1)
        lot_south = min(y for _x, y in told.boundary)
        self.assertLess(street[0][1], lot_south, "outside the lot's south")
        self.assertEqual(street[0][3], 0, "along a south edge, level")

    def test_an_east_or_west_street_is_named_along_its_edge(self):
        """The example lot's street is east of it, and a level label in the
        metre of margin ran off the drawing ("street sid")."""
        east = _build(_project(street_side="east"))
        lab = next(lab for lab in east.labels if lab[2] == "street side")
        self.assertGreater(lab[0], max(x for x, _y in east.boundary))
        self.assertEqual(lab[3], 90)
        west = _build(_project(street_side="west"))
        lab = next(lab for lab in west.labels if lab[2] == "street side")
        self.assertLess(lab[0], min(x for x, _y in west.boundary))
        self.assertEqual(lab[3], -90)

    def test_beside_the_path_its_plants_are_counted_and_the_tallest_said(self):
        # Within 1.5 m of the walkway: the 20 cm plant (0.5 m east of it) and
        # the 40 cm grass (0.5 m west); not the shrub, the unrecorded plant
        # or the 60 cm plant 1.7 m east.
        self.assertEqual(self.hm.seen, [("path", 2, 0.4)])

    def test_nothing_placed_nothing_drawn(self):
        project = _project()
        project["features"] = [f for f in project["features"]
                               if not f["properties"].get("plant_id")]
        self.assertEqual(_build(project).discs, [])
        self.assertEqual(_build({}).discs, [])

    def test_with_no_outline_the_plants_frame_the_drawing(self):
        project = _project()
        project["features"] = [f for f in project["features"]
                               if f["properties"].get("element_type")
                               != "property_boundary"]
        hm = _build(project)
        self.assertEqual(len(hm.discs), 6)
        self.assertEqual(hm.boundary, [])


def _qt_available():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        from PyQt6.QtPrintSupport import QPrinter  # noqa: F401
        return True
    except Exception:                                      # noqa: BLE001
        return False


@unittest.skipUnless(_qt_available() and _HAVE_SHAPELY,
                     "PyQt6 or shapely not installed")
class ThePage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _draw(self, hm):
        """The page's drawing on a picture, eight dots to the millimetre."""
        from PyQt6.QtGui import QColor, QImage, QPainter
        from src import pdf_height_map
        from src.pdf_sheet import Paper
        out = os.path.join(tempfile.mkdtemp(prefix="heights_"), "p.pdf")
        paper = Paper(out)
        img = QImage(1520, 2000, QImage.Format.Format_RGB32)
        img.fill(QColor("#ffffff"))
        real, paper.painter = paper.painter, QPainter(img)
        paper.painter.scale(8, 8)
        try:
            pdf_height_map.draw(paper, hm)
        finally:
            paper.painter.end()
            paper.painter = real
            paper.close()
        return img

    def test_each_band_is_drawn_in_its_colour(self):
        img = self._draw(_build(_project()))
        seen = set()
        for x in range(0, img.width(), 2):
            for y in range(0, img.height(), 2):
                seen.add(img.pixelColor(x, y).name())
        for band in ("low", "mid", "tall"):
            self.assertIn(HM.COLOURS[band], seen, band)

    def test_the_words_are_in_the_pdfs_own_inks(self):
        import ast
        import pathlib
        src = (pathlib.Path(ROOT) / "src" / "pdf_height_map.py").read_text(
            encoding="utf-8")
        literals = {n.value.lower() for n in ast.walk(ast.parse(src))
                    if isinstance(n, ast.Constant)
                    and isinstance(n.value, str) and n.value.startswith("#")
                    and len(n.value) == 7}
        # Shapes and halos, and the names of what stands in the yard, in a grey
        # that reads on paper: every other word is INK, HEAD or MUTED.
        self.assertLessEqual(literals, {"#9a9a9a", "#555555", "#4c4c4c",
                                        "#ffffff"})


@unittest.skipUnless(_qt_available() and _HAVE_SHAPELY,
                     "PyQt6 or shapely not installed")
class ThePageInTheDesignPdf(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from tests._support import temp_db
        temp_db(prefix="height_map_pdf_")
        from src.db.plants import init_db
        init_db()
        cls._app = qapp()

    def test_the_example_yards_pdf_has_the_height_page(self):
        from src.onboarding import build_example_project
        from src.pdf_height_map import TITLE
        from tests._support import printed, section
        project, _missing = build_example_project()
        flat = section(printed(project), TITLE)
        self.assertIn("darker the taller", flat)
        for words in ("Under 40 cm", "40 to 90 cm", "90 cm and taller"):
            self.assertIn(words, flat)

    def test_it_names_where_it_is_seen_from_only_where_the_drawing_does(self):
        from src import pdf_height_map as page
        from tests._support import printed, section
        from src.onboarding import build_example_project
        project, _missing = build_example_project()
        self.assertIn(page.NAMED.strip(), section(printed(project),
                                                  page.TITLE))
        project["features"] = [
            f for f in project["features"] if (f.get("geometry") or {})
            .get("type") == "Point" and (f.get("properties") or {})
            .get("element_type") == "plant"]
        said = section(printed(project), page.TITLE)
        self.assertIn("darker the taller", said)
        self.assertNotIn(page.NAMED.strip(), said)

    def test_no_plants_no_height_page(self):
        from src.pdf_height_map import TITLE
        from tests._support import printed
        said = printed({"type": "FeatureCollection", "properties": {},
                        "features": []})
        self.assertNotIn(TITLE, [s.words for s in said])


if __name__ == "__main__":
    unittest.main()
