"""
tests/test_pdf_sheet.py — the paper the printed plan is written on (F415,
V5.11), ``src/pdf_sheet.py``.

The printed plan's lists were 5-point type, its sentences stopped at 95 letters
whatever their size, and a long list ran off the foot of its page. The paper
holds those rules now, so they are tested here once: nothing under 9 point,
every ink dark enough, no word lost, nothing cut in half by the end of a page.
"""

import os
import re
import tempfile
import unittest

from tests._support import faults, qapp

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtPrintSupport import QPrinter              # noqa: F401
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


def contrast(one: str, other: str) -> float:
    """WCAG 2 contrast ratio of two #rrggbb colours."""
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
             for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted((lum(one), lum(other)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class OnPaper(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="pdf_sheet_")
        self.addCleanup(folder.cleanup)
        self.out = os.path.join(folder.name, "sheet.pdf")

    def paper(self, name="A yard"):
        from src.pdf_sheet import Paper
        paper = Paper(self.out, name)
        self.addCleanup(paper.close)
        return paper

    def pages(self) -> int:
        with open(self.out, "rb") as fh:
            return len(re.findall(rb"/Type\s*/Page\b(?!s)", fh.read()))


class TheInks(OnPaper):
    """V3.18 (R1): the body of every page was in the app's dark-theme greens on
    white, 1.34:1, so a printed buy list was close to blank."""

    def test_every_ink_is_dark_enough_on_what_it_is_printed_on(self):
        from src import pdf_sheet as ps
        for ink in (ps.INK, ps.HEAD, ps.MUTED):
            for behind in ("#ffffff", ps.WASH, ps.CARE):
                self.assertGreaterEqual(contrast(ink, behind), 4.5,
                                        (ink, behind))

    def test_every_status_word_has_an_ink_of_its_own(self):
        from src import pdf_sheet as ps
        from src import yard_overview_items as yi
        self.assertEqual(set(ps.STATUS_INK), set(yi.STATUS_WORDS))
        self.assertEqual(len(set(ps.STATUS_INK.values())), 3)
        for status, ink in ps.STATUS_INK.items():
            self.assertGreaterEqual(contrast(ink, "#ffffff"), 4.5, status)


class TheType(OnPaper):

    def test_nothing_is_written_smaller_than_nine_points(self):
        from src.pdf_sheet import LEAST_PT, Type, wide
        self.assertEqual(LEAST_PT, 9.0)
        paper = self.paper()
        paper.write(0, 0, "Rough Fescue", Type(5.1))
        self.assertEqual(paper.said[-1].points, 9.0)
        # And it is measured at the size it is printed, not the size asked.
        self.assertAlmostEqual(paper.said[-1].width,
                               wide("Rough Fescue", Type(9.0)))

    def test_every_type_the_pages_use_is_large_enough(self):
        from src import pdf_sheet as ps
        types = [t for t in vars(ps).values() if isinstance(t, ps.Type)]
        self.assertGreater(len(types), 7)
        for how in types:
            self.assertGreaterEqual(how.points, 9.0, how)

    def test_a_size_is_what_it_says_on_the_paper(self):
        """A point is 1/72 of an inch: 100 letters of 10-point type are as wide
        as the same letters measured in a font of 10 points."""
        from PyQt6.QtGui import QFont, QFontMetricsF
        from src.pdf_sheet import BODY, FAMILY, wide
        letters = "Prairie crocus " * 7
        f = QFont(FAMILY)
        f.setPixelSize(1000)
        self.assertAlmostEqual(
            wide(letters, BODY),
            QFontMetricsF(f).horizontalAdvance(letters) / 1000
            * 10 * 25.4 / 72, delta=1.0)


class TheWords(OnPaper):
    """V3.18: the notes page cut every line at the right edge."""

    LONG = ("Wild Bergamot, Smooth Aster and Rough Fescue fill the bed by the "
            "south fence, which bakes in July and is dry by the time the "
            "asters open.")

    def test_no_line_is_wider_than_its_column_and_no_word_is_lost(self):
        from src.pdf_sheet import BODY, wide, wrapped
        for width in (18.0, 40.0, 91.0, 190.0):
            lines = wrapped(self.LONG, BODY, width)
            self.assertEqual(" ".join(lines), self.LONG)
            for line in lines:
                self.assertLessEqual(wide(line, BODY), width, line)
        self.assertGreater(len(wrapped(self.LONG, BODY, 40.0)), 4)

    def test_a_word_wider_than_its_column_goes_on_beneath_itself(self):
        from src.pdf_sheet import SMALL, wide, wrapped
        site = "https://www." + "native-plants-of-the-prairies" * 3 + ".ca"
        lines = wrapped(f"See {site} first", SMALL, 45.0)
        self.assertEqual("".join(lines).replace(" ", ""), f"See{site}first")
        self.assertGreater(len(lines), 4)
        for line in lines:
            self.assertLessEqual(wide(line, SMALL), 45.0, line)

    def test_a_figure_keeps_its_unit(self):
        """"The path: 4 plants, to 80 / cm." read as nothing."""
        from src.pdf_sheet import BODY, wide, wrapped
        for said in ("4 plants, to 80 cm", "once grown (31 of 80 m²).",
                     "about 4.0–6.4 m³ of chip", "work, 64–133 hours a year",
                     "space 0.3 m apart"):
            figure = re.search(r"[\d.–]+ (?:cm|m²|m³|m|hours)", said)[0]
            for width in range(12, 60, 2):
                lines = wrapped(said, BODY, float(width))
                if wide(figure, BODY) < width - 2:
                    self.assertTrue(any(figure in line for line in lines),
                                    (figure, lines))

    def test_words_marked_whole_stay_on_one_line(self):
        from src.pdf_sheet import BODY, whole, wrapped
        lines = wrapped(f"Plants $1,254–$2,513   ·   {whole('Mulch $139–$478')}",
                        BODY, 60.0)
        self.assertEqual(lines[-1], "Mulch $139–$478")

    def test_no_line_starts_with_the_dot_between_two_facts(self):
        """The park's total read "· Mulch $2,710–$9,290" on its second line."""
        from src.pdf_sheet import BODY, wrapped
        said = "Plants $1,254–$2,513   ·   Structures $85–$250   ·   Mulch $139"
        for width in range(32, 110, 3):
            lines = wrapped(said, BODY, float(width))
            self.assertFalse([one for one in lines if one.startswith("·")],
                             (width, lines))
            self.assertEqual(" ".join(lines), " ".join(said.split()))

    def test_a_line_that_must_be_one_line_ends_with_a_mark(self):
        from src.pdf_sheet import NAME, fitted, wide
        self.assertEqual(fitted("Rough Fescue", NAME, 60.0), "Rough Fescue")
        short = fitted("Three Flowered Avens (Prairie Smoke, Old Man's "
                       "Whiskers)", NAME, 50.0)
        self.assertTrue(short.endswith("…"), short)
        self.assertLessEqual(wide(short, NAME), 50.0)

    def test_a_second_name_starts_a_line_of_its_own(self):
        from src.pdf_sheet import NAME, folded
        self.assertEqual(
            folded("Many-flowered Aster (Tufted White Prairie Aster)", NAME,
                   62.0),
            ["Many-flowered Aster", "(Tufted White Prairie Aster)"])


class ThePages(OnPaper):

    def _blocks(self, many, lines=3):
        from src.pdf_sheet import HEADING, Block
        return [Block().add(f"Bed {n}", HEADING).add(
            "\n".join(f"line {i} of bed {n}" for i in range(lines)))
            for n in range(1, many + 1)]

    def test_every_block_is_printed_whole_and_in_order(self):
        paper = self.paper()
        paper.section("Beds")
        paper.flow(self._blocks(70))
        paper.close()
        self.assertGreater(paper.page, 2)
        self.assertEqual(self.pages(), paper.page)
        heads = [s for s in paper.said if s.words.startswith("Bed ")]
        self.assertEqual([s.words for s in heads],
                         [f"Bed {n}" for n in range(1, 71)])
        for head in heads:
            mine = [s for s in paper.said
                    if s.words.endswith(f"of {head.words.lower()}")]
            self.assertEqual(len(mine), 3)
            for line in mine:            # under its heading, on the same sheet
                self.assertEqual((line.page, line.x), (head.page, head.x))
                self.assertGreater(line.y, head.y)
        self.assertEqual(faults(paper.said), [])

    def test_the_last_sheets_columns_are_even(self):
        paper = self.paper()
        paper.flow(self._blocks(8))
        lefts = {s.x for s in paper.said if s.words.startswith("Bed ")}
        self.assertEqual(len(lefts), 2)
        for left in lefts:
            self.assertEqual(sum(1 for s in paper.said if s.x == left
                                 and s.words.startswith("Bed ")), 4)

    def test_a_block_longer_than_a_page_is_still_all_printed(self):
        paper = self.paper()
        paper.flow(self._blocks(1, lines=200), columns=1)
        said = [s.words for s in paper.said]
        for n in range(200):
            self.assertIn(f"line {n} of bed 1", said)
        self.assertEqual(faults(paper.said), [])

    def test_a_section_that_runs_on_says_whose_it_is(self):
        paper = self.paper()
        paper.section("What to buy", "141 plants")
        paper.flow(self._blocks(60))
        tops = [next(s.words for s in paper.said if s.page == page)
                for page in range(2, paper.page + 1)]
        self.assertTrue(tops)
        self.assertEqual(set(tops), {"What to buy, continued"})
        paper.section("Your notes", sheet=True)
        self.assertEqual(paper.said[-1].words, "Your notes")

    def test_every_page_has_its_number_and_whose_yard_it_is(self):
        paper = self.paper("Our yard on 99 Street")
        for _n in range(3):
            paper.turn()
        paper.close()
        for page in range(1, 5):
            foot = [s.words for s in paper.said if s.page == page][-2:]
            self.assertEqual(foot, ["Our yard on 99 Street  ·  Prairie Crocus",
                                    str(page)])

    def test_a_part_that_stops_half_way_leaves_the_paper_as_it_was(self):
        from PyQt6.QtCore import QRectF
        paper = self.paper()
        before = paper.painter.transform()
        paper.painter.save()
        paper.painter.scale(0.1, 0.1)
        paper.painter.setClipRect(QRectF(0, 0, 1, 1))
        paper.painter.setOpacity(0.2)
        paper.steady()
        self.assertEqual(paper.painter.transform(), before)
        self.assertFalse(paper.painter.hasClipping())
        self.assertEqual(paper.painter.opacity(), 1.0)

    def test_a_folder_that_is_not_there_says_so(self):
        from src.pdf_sheet import Paper
        with self.assertRaises(RuntimeError):
            Paper(os.path.join(self.out, "nowhere", "plan.pdf"))


if __name__ == "__main__":
    unittest.main()
