"""
tests/test_pdf_export.py

P2 — the printable planting plan. Smoke-tests that export_pdf renders a
non-trivial PDF (title + map placeholder + summary with habitat score &
cost, plant list with nursery sources, notes) without raising. Qt smoke
test; skips when PyQt6 isn't installed.

    QT_QPA_PLATFORM=offscreen python -m unittest tests.test_pdf_export -v
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp, temp_db  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _qt_available():
    try:
        import PyQt6  # noqa: F401
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        from PyQt6.QtPrintSupport import QPrinter  # noqa: F401
        return True
    except Exception:
        return False


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestPdfExport(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.mkdtemp(prefix="permadesign_pdf_test_")
        import src.db.plants as plants_mod
        plants_mod._DATA_DIR = cls._tmp
        plants_mod._DB_PATH = os.path.join(cls._tmp, "t.db")
        from src.db.plants import init_db
        init_db()
        cls._app = qapp()

    def _sample(self):
        from src.db.plants import search_plants
        rows = search_plants()
        tree = next(r for r in rows if r["plant_type"] == "tree")
        herb = next(r for r in rows if r["plant_type"] == "herb")
        placed = [
            {"plant_id": tree["id"], "common_name": tree["common_name"],
             "plant_type": "tree"},
            {"plant_id": herb["id"], "common_name": herb["common_name"],
             "plant_type": "herb"},
        ]
        structs = [{"id": "pond", "name": "Pond"}]
        project = {
            "properties": {"project_name": "Test Yard", "hardiness_zone": "3a"},
            "features": [
                {"properties": {"element_type": "custom_shape", "area_m2": 40.0}}
            ],
        }
        return project, placed, structs

    def test_export_writes_nontrivial_pdf(self):
        from src.pdf_export import export_pdf
        project, placed, structs = self._sample()
        out = os.path.join(self._tmp, "design.pdf")
        export_pdf(out, project, placed, structs, notes="Soil test pending.")
        self.assertTrue(os.path.exists(out))
        self.assertGreater(os.path.getsize(out), 2000)
        # PDF magic header
        with open(out, "rb") as f:
            self.assertEqual(f.read(5), b"%PDF-")

    def test_export_handles_empty_design(self):
        # No plants / structures / map — must not raise.
        from src.pdf_export import export_pdf
        out = os.path.join(self._tmp, "empty.pdf")
        export_pdf(out, {"properties": {}, "features": []}, [], [], notes="")
        self.assertTrue(os.path.exists(out))

    def test_a_missing_planting_map_says_why(self):
        """The planting map page used to be dropped silently when it couldn't
        be built, so a user who asked for "a printable 2-D map with legend" got
        a PDF without one and no way to tell whether the feature existed. The
        design here has plants but no property boundary — and the map is a
        scale drawing, so it needs the outline to measure from."""
        from src.pdf_export import export_pdf
        _project, placed, structs = self._sample()
        no_boundary = {"properties": {"project_name": "T"}, "features": []}
        out = os.path.join(self._tmp, "no_map.pdf")
        export_pdf(out, no_boundary, placed, structs, notes="")
        self.assertTrue(os.path.exists(out))

        empty = os.path.join(self._tmp, "no_plants.pdf")
        export_pdf(empty, no_boundary, [], [], notes="")
        # An explanation page is only worth printing when there ARE plants to
        # map; an empty design needs no excuse.
        self.assertGreater(os.path.getsize(out), os.path.getsize(empty))

    def test_presentation_still_page_renders(self):
        """The F69 still page referenced `still_pixmap` and `still_caption`
        without either being a parameter, so export_pdf raised NameError on
        EVERY call and PDF export was dead from V2.33 until V2.37. It went
        unnoticed because these tests skip without PyQt6, which the CI image
        did not have. Passing a still exercises the branch that was never
        reachable."""
        from PyQt6.QtGui import QPixmap
        from PyQt6.QtCore import Qt
        from src.pdf_export import export_pdf
        project, placed, structs = self._sample()
        still = QPixmap(240, 160)
        still.fill(Qt.GlobalColor.darkGreen)
        out = os.path.join(self._tmp, "with_still.pdf")
        export_pdf(out, project, placed, structs, notes="",
                   still_pixmap=still, still_caption="Year 5, June")
        self.assertTrue(os.path.exists(out))

        plain = os.path.join(self._tmp, "no_still.pdf")
        export_pdf(plain, project, placed, structs, notes="")
        self.assertGreater(os.path.getsize(out), os.path.getsize(plain),
                           "the still did not add a page")


def _string_literals(module_path) -> list:
    """Every string constant in a module's code, docstrings and comments left
    out: what the code can draw, not what its notes say about the past."""
    import ast
    tree = ast.parse(module_path.read_text(encoding="utf-8"))
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef,
                             ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(
                    getattr(first, "value", None), ast.Constant):
                docs.add(id(first.value))
    return [n.value for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str)
            and id(n) not in docs]


def _pdf_module():
    import pathlib
    return (pathlib.Path(__file__).resolve().parent.parent
            / "src" / "pdf_export.py")


def _contrast(fg: str, bg: str) -> float:
    """WCAG 2 contrast ratio of two #rrggbb colours."""
    def lum(h):
        h = h.lstrip("#")
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
             for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted((lum(fg), lum(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestThePrintedPageCanBeRead(unittest.TestCase):
    """V3.18, first-pass review R1: the body of every text page was drawn in
    the app's dark-theme greens on white paper, rows at 1.34:1 and headings at
    1.64:1, so a printed buy list was close to blank."""

    def test_text_on_the_page_is_at_least_4_5_to_1(self):
        from src import pdf_export as pe
        for name in ("INK", "HEAD", "MUTED"):
            self.assertGreaterEqual(_contrast(getattr(pe, name), "#ffffff"),
                                    4.5, name)

    def test_text_on_the_title_bar_is_at_least_4_5_to_1(self):
        from src import pdf_export as pe
        for name in ("BAR_TEXT", "BAR_SUBTEXT"):
            self.assertGreaterEqual(_contrast(getattr(pe, name), pe.BAR),
                                    4.5, name)

    def test_the_pale_greens_are_only_ever_bar_colours(self):
        """Each pale colour may appear once in the code, as its constant; a
        literal anywhere else is pale text on white paper again."""
        literals = [v.lower() for v in _string_literals(_pdf_module())]
        for colour in ("#a5d6a7", "#c8e6c9", "#78909c", "#90a4ae"):
            self.assertLessEqual(literals.count(colour), 1, colour)


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestThePlaceLine(unittest.TestCase):
    """V3.18, EDF-2: every PDF was subtitled "Edmonton, Alberta" wherever the
    pin was. It now says where the design's own pin is, or nothing."""

    def test_an_address_without_its_postal_code_and_country(self):
        from src.pdf_export import place_line
        sc = {"pin_label": "10123, 99 Street NW, Downtown, Edmonton, "
                           "Alberta, T5J 0H5, Canada",
              "latitude": 53.54, "longitude": -113.49}
        self.assertEqual(place_line(sc),
                         "10123, 99 Street NW, Downtown, Edmonton, Alberta")

    def test_a_pin_with_no_address_gives_its_coordinates(self):
        from src.pdf_export import place_line
        self.assertEqual(place_line({"latitude": 50.4452,
                                     "longitude": -104.6189}),
                         "50.4452, -104.6189")

    def test_a_pin_with_no_address_in_the_region_names_the_region(self):
        """V3.24 (ED-5): the region pack's name, never a borrowed one; a
        Regina pin's line (above) does not say Edmonton."""
        from src.pdf_export import place_line
        self.assertEqual(place_line({"latitude": 53.54, "longitude": -113.49}),
                         "Edmonton region, Alberta")
        self.assertNotIn("Edmonton", place_line({"latitude": 50.4452,
                                                 "longitude": -104.6189}))

    def test_no_pin_claims_no_place(self):
        from src.pdf_export import place_line
        self.assertEqual(place_line({}), "")
        self.assertEqual(place_line(None), "")

    def test_edmonton_is_no_longer_written_into_every_pdf(self):
        self.assertFalse([v for v in _string_literals(_pdf_module())
                          if "Edmonton" in v])


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestTheNotesWrap(unittest.TestCase):
    """V3.18: the notes page cut every line at the right edge and dropped
    whatever ran past the bottom of the page."""

    def _fits(self, n):
        return lambda text: len(text) <= n

    def test_a_long_line_wraps_and_keeps_every_word(self):
        from src.pdf_export import wrap_line
        line = "the quick brown fox jumps over the lazy dog " * 3
        parts = wrap_line(line, self._fits(20))
        self.assertGreater(len(parts), 3)
        self.assertTrue(all(len(p) <= 20 for p in parts), parts)
        self.assertEqual(" ".join(parts).split(), line.split())

    def test_a_wrapped_bullet_hangs_under_its_text(self):
        from src.pdf_export import wrap_line
        parts = wrap_line("  • Design → Habitat: see its score, then look",
                          self._fits(24))
        self.assertTrue(parts[0].startswith("  • Design"), parts)
        self.assertTrue(all(p.startswith("    ") for p in parts[1:]), parts)

    def test_a_blank_line_stays_a_blank_line(self):
        from src.pdf_export import wrap_line
        self.assertEqual(wrap_line("", self._fits(20)), [""])

    def test_a_word_too_long_for_any_line_is_printed_whole(self):
        from src.pdf_export import wrap_line
        self.assertEqual(wrap_line("a " + "x" * 40, self._fits(20)),
                         ["a", "x" * 40])

    def test_long_notes_take_more_pages_rather_than_stopping(self):
        import re
        from src.pdf_export import export_pdf
        tmp = tempfile.mkdtemp(prefix="permadesign_pdf_notes_")
        qapp()

        def pages(notes):
            out = os.path.join(tmp, f"n{len(notes)}.pdf")
            export_pdf(out, {"properties": {}, "features": []}, [], [],
                       notes=notes)
            with open(out, "rb") as fh:
                return len(re.findall(rb"/Type\s*/Page\b(?!s)", fh.read()))

        short = pages("One line.")
        long_ = pages("\n".join(f"Line {i} of the notes." for i in range(200)))
        self.assertGreater(long_, short)


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestTheFirstPageIsTheOverview(unittest.TestCase):
    """OV-12 (V3.27): the screen and the print say the same things."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.mkdtemp(prefix="permadesign_pdf_overview_")
        import src.db.plants as plants_mod
        plants_mod._DATA_DIR = cls._tmp
        plants_mod._DB_PATH = os.path.join(cls._tmp, "t.db")
        plants_mod.init_db()
        cls._app = qapp()

    def test_the_six_titles_and_the_plant_cost(self):
        import shutil
        import subprocess
        if not shutil.which("pdftotext"):
            self.skipTest("pdftotext not installed")
        from src.onboarding import build_example_project
        from src.pdf_export import export_pdf
        from src.project_store import ProjectStore
        from src import yard_overview_items as yi
        project, _missing = build_example_project()
        placed = list(ProjectStore(project).placed_plants)
        out = os.path.join(self._tmp, "overview.pdf")
        export_pdf(out, project, placed, [], notes="")
        text = subprocess.run(["pdftotext", "-layout", out, "-"],
                              capture_output=True, text=True,
                              encoding="utf-8").stdout
        flat = " ".join(text.split())
        for item in yi.overview(project):
            self.assertIn(item.title, flat)
        cost = next(it for it in yi.overview(project) if it.key == "cost")
        self.assertIn(cost.lines[0].split(" for ")[0], flat)
        self.assertNotIn("Habitat Value Score", flat)


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestThePrintoutSaysWhereToBuy(unittest.TestCase):
    """WD-5 (V3.30): the printout says Where to buy around Edmonton."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.mkdtemp(prefix="permadesign_pdf_buy_")
        import src.db.plants as plants_mod
        plants_mod._DATA_DIR = cls._tmp
        plants_mod._DB_PATH = os.path.join(cls._tmp, "t.db")
        plants_mod.init_db()
        cls._app = qapp()

    def test_where_to_buy_around_edmonton(self):
        import shutil
        import subprocess
        if not shutil.which("pdftotext"):
            self.skipTest("pdftotext not installed")
        from src.onboarding import build_example_project
        from src.pdf_export import export_pdf
        from src.project_store import ProjectStore
        project, _missing = build_example_project()
        placed = list(ProjectStore(project).placed_plants)
        out = os.path.join(self._tmp, "buy.pdf")
        export_pdf(out, project, placed, [], notes="")
        flat = " ".join(subprocess.run(
            ["pdftotext", "-layout", out, "-"], capture_output=True,
            text=True, encoding="utf-8").stdout.split())
        self.assertIn("Where to buy around Edmonton", flat)
        for gone in ("seed sources near your yard", "AB retail"):
            self.assertNotIn(gone, flat)


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TheStatusWordsAndTheTotal(unittest.TestCase):
    """V3.78 (F287's part): the Overview's status words in their colours on
    paper, and the planting plan page adds its lines up."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.mkdtemp(prefix="permadesign_pdf_total_")
        import src.db.plants as plants_mod
        plants_mod._DATA_DIR = cls._tmp
        plants_mod._DB_PATH = os.path.join(cls._tmp, "t.db")
        plants_mod.init_db()
        cls._app = qapp()

    def test_every_status_has_a_colour_readable_on_paper(self):
        from src import pdf_export as pe
        from src import yard_overview_items as yi
        self.assertEqual(set(pe.STATUS_INK), set(yi.STATUS_WORDS))
        for status, colour in pe.STATUS_INK.items():
            self.assertGreaterEqual(_contrast(colour, "#ffffff"), 4.5, status)

    def test_the_word_is_drawn_in_its_colour_and_the_title_in_green(self):
        from PyQt6.QtCore import QRectF, Qt
        from PyQt6.QtGui import QColor, QImage, QPainter
        from src import pdf_export as pe

        def colours(word, status):
            img = QImage(900, 60, QImage.Format.Format_RGB32)
            img.fill(QColor("#ffffff"))
            p = QPainter(img)
            p.setFont(pe._font(24, bold=True))
            pe._draw_titled_status(
                p, QRectF(0, 0, 900, 60),
                int(Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap),
                "Flowers through the season", word, pe.STATUS_INK[status])
            p.end()
            seen = set()
            for x in range(0, 900, 2):
                for y in range(0, 60, 2):
                    seen.add(QColor(img.pixel(x, y)).name())
            return seen

        for status in ("good", "look", "plan"):
            seen = colours("Worth a look", status)
            self.assertIn(pe.HEAD, seen, status)
            self.assertIn(pe.STATUS_INK[status], seen, status)

    def test_the_total_is_the_text_plans_total(self):
        from src.onboarding import build_example_project
        from src.planting_plan import build_planting_plan, render_plan_text
        from src.project_store import ProjectStore
        from src.sourcing import format_cost
        from src import pdf_planting_plan as page
        project, _missing = build_example_project()
        placed = list(ProjectStore(project).placed_plants)
        plan = build_planting_plan(placed, bed_area_m2=40.0)
        parts, total, words = page.total_lines(plan)
        grand = format_cost(plan.grand_low, plan.grand_high)
        self.assertEqual(total, f"Estimated total: {grand}")
        self.assertIn(grand, render_plan_text(plan))
        self.assertIn("Plants ", parts)
        self.assertIn("Mulch ", parts)
        self.assertNotIn("Structures", parts)
        self.assertTrue(words[0].isupper() and words.endswith("."))

    def test_the_printout_carries_the_total(self):
        import shutil
        import subprocess
        if not shutil.which("pdftotext"):
            self.skipTest("pdftotext not installed")
        from src.onboarding import build_example_project
        from src.pdf_export import export_pdf
        from src.project_store import ProjectStore
        project, _missing = build_example_project()
        placed = list(ProjectStore(project).placed_plants)
        out = os.path.join(self._tmp, "total.pdf")
        export_pdf(out, project, placed, [], notes="")
        flat = " ".join(subprocess.run(
            ["pdftotext", "-layout", out, "-"], capture_output=True,
            text=True, encoding="utf-8").stdout.split())
        self.assertIn("Estimated total: $", flat)
        self.assertIn("prices vary by nursery and year.", flat)
        # The status words are still there, now in their own colour.
        self.assertIn("Looks good", flat)


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestALongListTakesAnotherSheet(unittest.TestCase):
    """V5.05: the example park's planting plan stopped at 75 of its 106 kinds,
    with no total, no word of its poisonous plants and no order of work; its
    numbered map's key stopped at 54."""

    W, H = 750.0, 900.0

    @classmethod
    def setUpClass(cls):
        temp_db(prefix="permadesign_pdf_long_")
        from src.db.plants import get_all_plants, init_db
        init_db()
        rows = sorted(get_all_plants(), key=lambda r: r["common_name"])
        cls.placed = [{"plant_id": r["id"], "common_name": r["common_name"],
                       "lat": 53.5461 + i * 2e-5, "lng": -113.4938}
                      for i, r in enumerate(rows)]
        cls._app = qapp()

    def _sheets(self, draw):
        """What ``draw(painter, new_page)`` puts on each sheet, as
        ``[(top, words)]``."""
        sheets = [[]]

        class Paper:
            def drawText(self, *args):
                sheets[-1].append((args[0].top(), str(args[-1])))

            def __getattr__(self, _name):
                return lambda *a, **k: None

        draw(Paper(), lambda: sheets.append([]))
        return sheets

    def _plan(self, kinds):
        from src.planting_plan import build_planting_plan
        return build_planting_plan(self.placed[:kinds])

    def test_the_plan_prints_every_kind_and_what_follows_them(self):
        from src import pdf_planting_plan
        from src.pdf_planting_plan import total_lines
        plan = self._plan(120)
        sources = [("A nursery", "Edmonton", "")] * 5
        sheets = self._sheets(lambda paper, turn: pdf_planting_plan.draw(
            paper, self.W, self.H, plan, 1.0, sources=sources, new_page=turn))
        self.assertGreater(len(sheets), 1)
        self.assertEqual([sheet[0][1] for sheet in sheets],
                         ["Planting Plan"]
                         + ["Planting Plan (continued)"] * (len(sheets) - 1))
        words = [text for sheet in sheets for _top, text in sheet]
        for item in plan.items:
            self.assertEqual(words.count(item.common_name), 1,
                             item.common_name)
        after = [total_lines(plan)[1], "Phased planting (work top to bottom)",
                 "Where to buy"]
        self.assertEqual([t for t in words if t in after], after)
        poison = [t for t in words if t.startswith("Poisonous to")]
        self.assertTrue(poison)
        self.assertLess(words.index(after[0]), words.index(poison[0]))
        self.assertLess(words.index(poison[0]), words.index(after[1]))
        self.assertEqual(words.count("A nursery · Edmonton"), 5)
        # A sheet that carries a table on says whose, over its columns again.
        for sheet in sheets:
            tops = [t for t, text in sheet if text == "Species"]
            rows = [t for t, text in sheet if text in ("container",
                                                       "plug or seed")]
            if rows:
                self.assertLess(min(tops), min(rows))

    def test_nothing_runs_off_the_foot(self):
        from src import pdf_planting_plan
        for kinds in range(30, 121, 5):
            plan = self._plan(kinds)
            sheets = self._sheets(lambda paper, turn: pdf_planting_plan.draw(
                paper, self.W, self.H, plan, 1.0, new_page=turn))
            for sheet in sheets:
                self.assertLessEqual(max(t for t, _text in sheet),
                                     self.H - 20, kinds)

    def test_a_short_plan_is_one_sheet(self):
        from src import pdf_planting_plan
        plan = self._plan(20)
        self.assertEqual(len(self._sheets(
            lambda paper, turn: pdf_planting_plan.draw(
                paper, self.W, self.H, plan, 1.0, new_page=turn))), 1)

    def test_the_maps_key_names_every_number(self):
        from src.pdf_export import _draw_planting_map
        from src.planting_map import build_planting_map
        placed = self.placed[:120]
        pmap = build_planting_map(placed, {"features": [], "properties": {}},
                                  plan=self._plan(120))
        self.assertEqual(len(pmap.key), 120)
        sheets = self._sheets(lambda paper, turn: _draw_planting_map(
            paper, self.W, self.H, pmap, 1.0, new_page=turn))
        self.assertGreater(len(sheets), 1)
        self.assertEqual(sheets[1][0][1], "Planting Map (continued)")
        named = [text.split(".")[0] for sheet in sheets for _top, text in sheet
                 if "×" in text]
        self.assertEqual(named, [str(n) for n in range(1, 121)])
        for sheet in sheets:
            self.assertLessEqual(max(t for t, _text in sheet), self.H - 20)
