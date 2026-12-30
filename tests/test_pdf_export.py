"""
tests/test_pdf_export.py — the printed plan as a whole (``src/pdf_export.py``).

Every page of it, on yards as different as a person's first drawn bed and a
hundred and twenty kinds, read as it is drawn (``tests/_support.printed``). The
plan is carried outdoors: until V5.11 its lists were 5-point type and half of
most pages was blank (F415). ``tests/test_pdf_sheet.py`` holds the paper's own
rules.

    QT_QPA_PLATFORM=offscreen python -m unittest tests.test_pdf_export -v
"""

import copy
import os
import re
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import (  # noqa: E402
    faults, parsed, printed, qapp, section, temp_db,
)

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtPrintSupport import QPrinter              # noqa: F401
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

LAT, LNG = 53.5461, -113.4938
#: The parts, in the order the work happens.
ORDER = ["Walk your yard", "Your yard, place by place", "Get the ground ready",
         "What to buy", "Where each plant goes", "Year by year",
         "Looking after it", "Heights, once grown", "Your notes"]


def _rows(many):
    from src.db.plants import get_all_plants
    return sorted(get_all_plants(), key=lambda r: r["common_name"])[:many]


def _at(east_m, north_m):
    from src.projection import Projector
    return Projector(LAT, LNG).to_latlng(east_m, north_m)


def one_bed(kinds=12, each=5):
    """A yard as the five steps leave it: one bed outlined on the map, planted,
    and nothing drawn round it."""
    rows = _rows(kinds)
    ring = [_at(*q) for q in ((0, 0), (9, 1), (10, 6), (1, 7), (0, 0))]
    placed = []
    for n in range(kinds * each):
        lat, lng = _at(1.2 + (n % 10) * 0.8, 1.6 + (n // 10) * 0.7)
        row = rows[n // each]
        placed.append({"plant_id": row["id"], "common_name":
                       row["common_name"], "lat": lat, "lng": lng})
    return {"type": "FeatureCollection", "properties": {
        "project_name": "Our first bed"}, "features": [{
            "type": "Feature", "geometry": {"type": "Polygon", "coordinates": [
                [[lng, lat] for lat, lng in ring]]},
            "properties": {"element_type": "custom_shape", "kind": "bed",
                           "shape_type": "polygon", "label": "Bed",
                           "area_m2": 56.0}}]}, placed


def example():
    from src.onboarding import build_example_project
    from src.project_store import ProjectStore
    project, _missing = build_example_project()
    return project, list(ProjectStore(project).placed_plants)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class Printed(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        folder = temp_db(prefix="permadesign_pdf_test_")
        cls.addClassCleanup(shutil.rmtree, folder, ignore_errors=True)
        from src.db.plants import init_db
        init_db()
        cls._app = qapp()


class OnEveryPage(Printed):
    """Nothing under 9 point, nothing off the edge of a page, no words over
    other words: the old list ran off its foot at the 75th kind, a long name was
    cut through a letter, and its type was 5 to 7.5 point."""

    def test_the_example_yard(self):
        project, placed = example()
        self.assertEqual(faults(printed(project, placed, notes="Two\nlines.")),
                         [])

    def test_a_first_bed_with_nothing_drawn_round_it(self):
        self.assertEqual(faults(printed(*one_bed())), [])

    def test_a_hundred_and_twenty_kinds(self):
        self.assertEqual(faults(printed(*one_bed(120, 1))), [])

    def test_a_yard_with_nothing_in_it(self):
        self.assertEqual(faults(printed({"properties": {}, "features": []},
                                        [])), [])

    def test_the_example_park(self):
        """2,347 plants of 106 kinds in thirty-odd beds, some lying at an angle:
        everything the drawings can meet, met at once."""
        from src import onboarding
        from src.project_store import ProjectStore
        project, _missing = onboarding.build_example_project(
            example=onboarding.example_for("ravine_park"))
        placed = list(ProjectStore(project).placed_plants)
        said = printed(project, placed)
        self.assertEqual(faults(said), [])
        # Every plant is in one bed's list, and in one only.
        beds = [s.words for s in said if s.page in _pages_of(
            said, "Where each plant goes")]
        self.assertEqual(sum(int(w[1:].replace(",", "")) for w in beds
                             if re.fullmatch(r"×[\d,]+", w)), len(placed))


def _pages_of(said, title) -> set:
    from src.pdf_sheet import SECTION
    first = next(s.page for s in said if s.words == title)
    last = min((s.page for s in said if s.points == SECTION.points
                and s.page > first), default=max(s.page for s in said) + 1)
    return set(range(first, max(last, first + 1)))


class WhatIsInIt(Printed):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.project, cls.placed = example()
        cls.said = printed(cls.project, cls.placed,
                           notes="Ask next door about the fence.")

    def _titles(self, said):
        from src.pdf_sheet import SECTION
        return [s.words for s in said if s.points == SECTION.points]

    def test_its_parts_come_in_the_order_the_work_does(self):
        self.assertEqual(self._titles(self.said), ORDER)

    def test_what_is_carried_away_starts_a_sheet_of_its_own(self):
        """The walk goes outside first, the list goes to the nursery, and the
        drawings go to the beds."""
        for title in ("Walk your yard", "What to buy",
                      "Where each plant goes"):
            at = next(s for s in self.said if s.words == title)
            self.assertEqual(at.y, 0.0, title)

    def test_every_kind_is_on_the_list_once_with_its_number(self):
        from src.planting_plan import build_planting_plan
        plan = build_planting_plan(self.placed)
        listed = section(self.said, "What to buy")
        pages = _pages_of(self.said, "What to buy")
        numbers = Counter(s.words for s in self.said if s.page in pages
                          and re.fullmatch(r"\d+", s.words) and s.y < 246)
        self.assertEqual(numbers, Counter(
            str(n) for n in range(1, len(plan.items) + 1)))
        for item in plan.items:
            self.assertEqual(listed.count(item.scientific_name), 1,
                             item.scientific_name)
            self.assertIn(f"×{item.qty}", listed)

    def test_the_numbers_are_the_same_on_the_beds_as_on_the_list(self):
        from src.planting_plan import build_planting_plan
        beds = section(self.said, "Where each plant goes")
        for n, item in enumerate(build_planting_plan(self.placed).items, 1):
            name = item.common_name.split(" (")[0]
            self.assertRegex(beds, rf"\b{n} {re.escape(name)}\b")

    def test_a_long_list_carries_on_with_its_total_after_it(self):
        """V5.05: the example park's planting plan stopped at 75 of its 106
        kinds, with no total, no word of its poisonous plants and nothing after
        them."""
        project, placed = one_bed(120, 1)
        said = printed(project, placed)
        listed = section(said, "What to buy")
        for row in _rows(120):
            self.assertIn(row["common_name"].split(" (")[0], listed)
        after = [listed.index(words) for words in (
            "Estimated total: $", "Poisonous plants", "Poisonous to")]
        self.assertEqual(after, sorted(after))
        self.assertGreater(after[0], max(
            listed.index(r["common_name"].split(" (")[0]) for r in _rows(120)))
        self.assertIn("What to buy, continued", listed)

    def test_a_bed_with_no_outline_round_it_has_its_edge_to_measure_from(self):
        """The five steps leave a design with one bed and no property outline,
        and its numbered map had no edge at all to put a tape to."""
        from src.planting_map import build_planting_map
        from src.planting_places import places
        project, placed = one_bed()
        said = printed(project, placed)
        beds = section(said, "Where each plant goes")
        self.assertIn("Bed 60 plants of 12 kinds",
                      re.sub(r"\d+ m², ", "", beds))
        for metre in range(0, 9):
            self.assertRegex(beds, rf"\b{metre}\b")
        place, = places(project, build_planting_map(placed, project), placed)
        self.assertEqual(len(place.rings), 1)

    def test_a_design_with_nothing_planted_leaves_out_what_needs_plants(self):
        said = printed({"properties": {}, "features": []}, [])
        self.assertEqual(self._titles(said),
                         ["Walk your yard", "Get the ground ready"])
        self.assertNotIn("$0", section(said))

    def test_a_part_that_cannot_be_drawn_is_left_out_alone_and_said(self):
        """One fault in one page took the whole print with it from V2.33 to
        V2.37."""
        from src.pdf_export import export_pdf
        out = os.path.join(tempfile.mkdtemp(prefix="pdf_without_"), "p.pdf")
        self.addCleanup(shutil.rmtree, os.path.dirname(out),
                        ignore_errors=True)

        def half_way(paper, *_a, **_k):
            paper.painter.scale(9, 9)
            raise ValueError("a bed nobody could draw")
        with mock.patch("src.pdf_places.draw", side_effect=half_way), \
                self.assertLogs("sitepattern.src.pdf_sheet", "WARNING") as log:
            paper = export_pdf(out, self.project, self.placed)
        self.assertIn("without the drawings of the beds", log.output[0])
        self.assertEqual(paper.lacking, ["the drawings of the beds"])
        self.assertEqual(self._titles(paper.said),
                         [t for t in ORDER if t not in (
                             "Where each plant goes", "Your notes")])
        self.assertEqual(faults(paper.said), [])

    def test_it_is_a_pdf_of_as_many_pages_as_it_says(self):
        from src.pdf_export import export_pdf
        out = os.path.join(tempfile.mkdtemp(prefix="pdf_pages_"), "p.pdf")
        self.addCleanup(shutil.rmtree, os.path.dirname(out),
                        ignore_errors=True)
        paper = export_pdf(out, self.project, self.placed)
        with open(out, "rb") as fh:
            data = fh.read()
        self.assertEqual(data[:5], b"%PDF-")
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b(?!s)", data)),
                         paper.page)

    def test_printing_changes_nothing_in_the_design(self):
        before = copy.deepcopy(self.project)
        printed(self.project, self.placed)
        self.assertEqual(self.project, before)


class TheFirstPage(Printed):
    """OV-12 (V3.27): the screen and the print say the same things."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.project, cls.placed = example()
        cls.said = printed(cls.project, cls.placed)
        cls.first = [s for s in cls.said if s.page == 1]
        cls.words = " ".join(s.words for s in cls.first)

    def test_the_six_items_with_their_status_in_its_own_ink(self):
        from src import yard_overview_items as yi
        from src.pdf_sheet import HEAD, STATUS_INK
        for item in yi.overview(self.project):
            title = next(s for s in self.first if s.words == item.title)
            self.assertEqual(title.ink, HEAD)
            if not item.status:
                continue
            word = next(s for s in self.first
                        if s.words == yi.STATUS_WORDS[item.status]
                        and abs(s.y - title.y) < 2 and s.x > title.x)
            self.assertEqual(word.ink, STATUS_INK[item.status], item.title)

    def test_no_score(self):
        """O1: the first page says how the yard is doing, never out of what."""
        self.assertNotRegex(self.words, r"(?i)\bscore\b|/ ?100")

    def test_what_it_costs_is_the_overviews_own_figure(self):
        from src import yard_overview_items as yi
        from src.yard_overview_items import _dollars
        cost = next(i for i in yi.overview(self.project) if i.key == "cost")
        name, low, high = cost.figure["money"][0]
        self.assertEqual(name, "Plants")
        self.assertIn(_dollars(low, high), self.words)

    def test_the_yard_is_drawn_on_it_and_not_the_screen(self):
        """It was a picture of the map with its + and − buttons on it."""
        from PyQt6.QtGui import QPixmap
        from src import pdf_cover
        screen = QPixmap(640, 360)
        self.assertIn(pdf_cover.CAPTION[:30], self.words)
        with mock.patch.object(pdf_cover, "_screen") as shown:
            printed(self.project, self.placed, map_pixmap=screen)
            shown.assert_not_called()
            printed({"properties": {}, "features": []}, [], map_pixmap=screen)
            shown.assert_called_once()

    def test_the_overview_already_worked_out_is_not_worked_out_again(self):
        from src import yard_overview_items as yi
        seen = yi.overview(self.project)
        with mock.patch.object(yi, "overview",
                               side_effect=AssertionError("asked again")):
            said = printed(self.project, self.placed, seen=seen)
        self.assertEqual([s.words for s in said if s.page == 1],
                         [s.words for s in self.first])


class FromALandscapeYard(Printed):
    """V5.22 (F534). The owner: "so I can use this app to estimate the cost of
    gravel paths". What is bought by the load is on the shopping list, by the
    cubic metre as it is measured and by the cubic yard as it is sold."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from src import loose_ground
        from tests.test_loose_ground import area, everything, outline, yard
        cls.lg, cls.project = loose_ground, everything()
        cls.said = printed(cls.project)
        cls.ground = loose_ground.of(cls.project)
        at = loose_ground.prices(cls.project["properties"]["site_config"])
        cls.cost = loose_ground.cost(cls.ground.cubic, at)
        cls.chips = loose_ground.chips_cost(cls.ground.cubic, at)
        cls.alone = printed(yard(outline(), area("path", 1, 1, 10, 1.2,
                                                 surface="gravel")))

    def test_nothing_is_wrong_on_the_paper(self):
        self.assertEqual(faults(self.said), [])
        self.assertEqual(faults(self.alone), [])

    def test_the_shopping_list_holds_every_row_and_its_price(self):
        from src.sourcing import format_cost
        words = section(self.said, "What to buy")
        self.assertIn("From a landscape yard", words)
        self.assertIn(self.lg.what_for(self.ground), words)
        for row, dollars in self.lg.to_buy(self.cost, self.chips):
            self.assertIn(row, words)
            self.assertIn(format_cost(*dollars), words)
        self.assertIn(self.lg.NOT_COUNTED, words)
        self.assertIn(f"Gravel {format_cost(self.cost.low, self.cost.high)}",
                      words)                          # in the total's own line
        self.assertIn("at Edmonton landscape yards; prices vary by nursery, "
                      "yard and year.", words)

    def test_the_ground_page_lays_it(self):
        words = section(self.said, "Get the ground ready")
        for step in ("Lay the gravel path", "Lay the wood-chip path",
                     "Spread the gravel after planting"):
            self.assertIn(step, words)
        self.assertLess(words.index("Lay the gravel path"),
                        words.index("Spread the gravel after planting"))

    def test_the_first_page_says_whose_prices_they_are(self):
        self.assertRegex(section(self.said),
                         r"Prices are an estimate: plants at [\w ]+ nurseries, "
                         r"wood chips and gravel at Edmonton landscape yards\.")

    def test_a_path_alone(self):
        """No plants yet: what to buy, what it costs, and no nursery."""
        first, buy = section(self.alone), section(self.alone, "What to buy")
        self.assertIn("Prices are an estimate: gravel at Edmonton landscape "
                      "yards.", first)
        self.assertIn("Gravel: 0.6–0.7 m³ (0.8–0.9 cubic yards)", buy)
        self.assertNotIn("Where to buy", buy)
        self.assertNotIn("nurser", buy)
        self.assertNotIn("plants", buy)

    def test_a_yard_with_no_gravel_lists_its_wood_chips(self):
        """V5.25 (F555): the mulch was in the total and in no row, so nobody
        could see what it was, or that they need not buy it."""
        from tests.test_loose_ground import area, outline, plant, yard
        said = " ".join(s.words for s in printed(yard(
            outline(), area("bed", 1, 1, 5, 4), plant("Blanketflower", 2, 2))))
        self.assertNotIn("ravel", said)
        for words in ("From a landscape yard", "Wood chips, often free: "
                      "1.0–1.6 m³ (1.3–2.1 cubic yards)", "$55–$147",
                      "Bringing the wood chips, 1 load: nothing if you fetch "
                      "them", "$120–$150"):
            self.assertIn(words, said)
        self.assertRegex(said, r"Prices are an estimate: plants at [\w ]+ "
                         r"nurseries, wood chips at Edmonton landscape yards\.")

    def test_plants_and_nothing_else_go_to_no_landscape_yard(self):
        from tests.test_loose_ground import plant, yard
        said = " ".join(s.words for s in printed(yard(
            plant("Blanketflower", 2, 2))))
        for gone in ("andscape yard", "ravel", "ood chips"):
            self.assertNotIn(gone, said)
        self.assertRegex(
            said, r"Prices are an estimate: plants at [\w ]+ nurseries\.")


class TheShoppingList(Printed):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.project, cls.placed = example()
        cls.words = section(printed(cls.project, cls.placed), "What to buy")

    def test_where_to_buy_around_edmonton(self):
        """WD-5 (V3.30)."""
        self.assertIn("Where to buy around Edmonton", self.words)
        for gone in ("seed sources near your yard", "AB retail"):
            self.assertNotIn(gone, self.words)

    def test_the_total_is_the_text_plans_total(self):
        """V3.78 (F287's part): the page never added its lines up."""
        from src import pdf_planting_plan as page
        from src.planting_plan import build_planting_plan, render_plan_text
        from src.sourcing import format_cost
        plan = build_planting_plan(self.placed, bed_area_m2=40.0)
        parts, total, words = page.total_lines(plan)
        grand = format_cost(plan.grand_low, plan.grand_high)
        self.assertEqual(total, f"Estimated total: {grand}")
        self.assertIn(grand, render_plan_text(plan))
        self.assertIn("Plants ", parts)
        self.assertIn("Mulch ", parts)
        self.assertNotIn("Structures", parts)
        self.assertTrue(words[0].isupper() and words.endswith("."))

    def test_what_costs_nothing_is_no_part_of_the_total(self):
        """V5.13: a yard whose only structures are the doors already in its
        house was told "Structures $0–$0"."""
        from src import pdf_planting_plan as page
        from src.planting_plan import build_planting_plan, render_plan_text
        for free, paid in (([{"id": "door", "name": "Door"}], False),
                           ([{"id": "bee_hotel", "name": "Bee hotel"}], True)):
            for placed in (self.placed, []):
                with self.subTest(free[0]["name"], plants=len(placed)):
                    plan = build_planting_plan(placed, structures=free)
                    self.assertEqual(len(plan.structures_detail), 1)
                    self.assertEqual("Structures" in page.total_lines(plan)[0],
                                     paid)
                    self.assertEqual("Structures: " in render_plan_text(plan),
                                     paid)
                    words = [part[0] for part in page._total(plan, None)._parts]
                    self.assertNotIn("", words)

    def test_the_page_carries_the_total_and_what_a_price_is(self):
        self.assertRegex(self.words, r"Estimated total: \$[\d,]+–\$[\d,]+")
        self.assertIn("prices vary by nursery, yard and year.", self.words)

    def test_each_plant_says_how_far_apart_and_when(self):
        """What a person needs at the bed and at the till: the group says when,
        and a kind that goes in earlier or later says so itself."""
        self.assertIn("m apart", self.words)
        self.assertRegex(self.words, r"Plant in [a-z ]*(spring|May)")

    def test_the_nurseries_are_never_parted(self):
        from src import pdf_planting_plan
        from src.pdf_sheet import Paper
        shops = [(f"Nursery {n}", "Edmonton", "https://www.example.ca")
                 for n in range(7)]
        out = os.path.join(tempfile.mkdtemp(prefix="pdf_shops_"), "p.pdf")
        self.addCleanup(shutil.rmtree, os.path.dirname(out),
                        ignore_errors=True)
        paper = Paper(out)
        paper.y = paper.height - 30.0
        pdf_planting_plan._sources(paper, shops, "Where to buy")
        paper.close()
        self.assertEqual({s.page for s in paper.said
                          if s.words.startswith(("Nursery", "Where to buy"))},
                         {2})


class ThePhotographs(Printed):
    """P13: a person at a nursery knows a plant when they see it."""

    def setUp(self):
        from src import image_cache
        self.folder = tempfile.mkdtemp(prefix="pdf_photos_")
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        from PyQt6.QtGui import QColor, QPixmap
        self.picture = os.path.join(self.folder, "flower.png")
        pix = QPixmap(240, 160)
        pix.fill(QColor("#c04060"))
        pix.save(self.picture)
        self.project, self.placed = one_bed(3, 2)
        self.cached = mock.patch.object(
            image_cache, "get_cached_image", side_effect=self._cached)
        self.there: set = set()
        # Printing asks the internet for nothing: whoever prints fetched first.
        for name in ("fetch_and_cache_image", "resolve_image"):
            refuse = mock.patch.object(image_cache, name, side_effect=
                                       AssertionError("asked the internet"))
            refuse.start()
            self.addCleanup(refuse.stop)
        self.cached.start()
        self.addCleanup(self.cached.stop)

    def _cached(self, url):
        return self.picture if url in self.there else None

    def test_one_on_this_computer_is_printed_with_whose_it_is(self):
        from src import photo_tiles as pt
        rows = pt.plant_rows({p["plant_id"] for p in self.placed})
        tile = next(t for t in map(pt.plant_tile, rows.values()) if t.url)
        self.there = {pt.light(tile.url)}
        said = printed(self.project, self.placed)
        credits = section(said, "Photographs")
        who = pt.credit(tile).removeprefix("© ").rpartition(", ")[0]
        self.assertIn(who, credits)
        self.assertRegex(credits, r"\((1|2|3)\)")
        self.assertEqual(len(re.findall(r"\(\d+\)", credits)), 1, credits)

    def test_without_one_the_plants_flower_stands_in(self):
        said = printed(self.project, self.placed)
        self.assertEqual(section(said, "Photographs"), "")
        self.assertIn(self.placed[0]["common_name"].split(" (")[0],
                      section(said, "What to buy"))

    def test_the_credits_say_each_licence_once(self):
        from src import pdf_photos
        rows = [{"photo_attribution": who, "photo_license": licence}
                for who, licence in (("Ann", "CC BY"), ("Bo", "CC0"),
                                     ("Ann", "CC BY"), ("Cy", "CC BY"))]
        with mock.patch("src.photo_tiles.plant_tile", side_effect=dict), \
                mock.patch("src.photo_tiles.credit", side_effect=lambda t:
                           f"© {t['photo_attribution']}, "
                           f"{t['photo_license']}"):
            said = pdf_photos.credits(zip((12, 3, 7, 1), rows))
        self.assertEqual(said.replace("\0", " "),
                         "CC BY: Cy (1), Ann (7, 12)  ·  CC0: Bo (3)")
        self.assertIn("\0BY:", said, "a licence cut at the foot of a page")


class ThePicturesFromThe3DWindow(Printed):

    def setUp(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtGui import QPixmap
        self.still = QPixmap(960, 540)
        self.still.fill(Qt.GlobalColor.darkGreen)
        self.project, self.placed = one_bed(4, 3)

    def test_a_still_has_a_page_with_its_caption(self):
        """The still was drawn from two names nobody passed, so every export
        failed from V2.33 until V2.37 (F69)."""
        said = printed(self.project, self.placed, still_pixmap=self.still,
                       still_caption="Year 5, June")
        self.assertIn("Year 5, June", section(said, "What it will look like"))
        self.assertEqual(faults(said), [])
        self.assertEqual(section(printed(self.project, self.placed),
                                 "What it will look like"), "")

    def test_before_and_after_side_by_side_with_their_captions(self):
        """F76: three pictures in a row, none over the next and none off the
        page, which nobody sees until it is printed."""
        for many in (2, 3):
            panels = [(f"Panel {n}", self.still,
                       "What the bed looks like by then, in a sentence long "
                       "enough to need more than one line") for n in
                      range(many)]
            said = printed(self.project, self.placed, before_after=panels,
                           before_after_caption="The same corner of the yard.")
            self.assertEqual(faults(said), [], many)
            tops = {(s.page, round(s.y, 2)) for s in said
                    if s.words.startswith("Panel ")}
            self.assertEqual(len(tops), 1, many)

    def test_one_picture_compares_nothing(self):
        said = printed(self.project, self.placed,
                       before_after=[("Now", self.still, "")])
        self.assertNotIn("Now", " ".join(s.words for s in said))


class ThePlaceLine(unittest.TestCase):
    """V3.18, EDF-2: every PDF was subtitled "Edmonton, Alberta" wherever the
    pin was. It now says where the design's own pin is, or nothing."""

    @classmethod
    def setUpClass(cls):
        if not _HAVE_QT:
            raise unittest.SkipTest("PyQt6 not installed in this env")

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


class NothingIsTypedIntoIt(unittest.TestCase):
    """What the pages are drawn with: no place's name (EDF-2), and none of the
    app's pale greens, which are for its dark screen (V3.18, R1)."""

    PAGES = ("pdf_export", "pdf_sheet", "pdf_cover", "pdf_places",
             "pdf_planting_plan", "pdf_plan_drawing", "pdf_height_map",
             "pdf_work", "pdf_photos", "planting_places", "print_flow")

    def _literals(self, name) -> list:
        """Every string constant in a module's code, docstrings left out."""
        import ast
        tree = parsed(f"src/{name}.py")[1]
        docs = {id(n.body[0].value) for n in ast.walk(tree)
                if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef))
                and n.body and isinstance(n.body[0], ast.Expr)}
        return [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)
                and isinstance(n.value, str) and id(n) not in docs]

    def test_no_place_and_no_pale_green(self):
        for name in self.PAGES:
            for said in self._literals(name):
                self.assertNotIn("Edmonton", said, name)
                self.assertNotIn(said.lower(), ("#a5d6a7", "#c8e6c9",
                                                "#78909c", "#90a4ae"), name)

    def test_every_font_is_the_papers(self):
        """The PDF once sized its type in points from a figure in the printer's
        dots. At 1,200 dots to the inch a "9 point" line was 112 point, about
        2,100 dots tall in a box 175 high, so Qt clipped it and every page of
        words came out blank while its rules and boxes drew fine (V2.35, R4).
        Every page's type is the paper's, which sets it in dots."""
        for name in self.PAGES:
            text = parsed(f"src/{name}.py")[0]
            self.assertNotIn("setPointSize", text, name)
            if name != "pdf_sheet":
                self.assertNotIn("QFont(", text, name)
                self.assertNotIn("drawText(", text, name)
        self.assertIn("setPixelSize", parsed("src/pdf_sheet.py")[0])


class YourNotes(Printed):
    """V3.18: the notes page cut every line at the right edge and dropped
    whatever ran past the bottom of the page."""

    def _notes(self, words):
        return printed({"properties": {}, "features": []}, [], notes=words)

    def test_every_word_of_a_long_note_is_printed(self):
        words = "the quick brown fox jumps over the lazy dog " * 40
        self.assertIn(words.strip(), section(self._notes(words),
                                             "Your notes"))

    def test_a_bullet_hangs_under_its_text(self):
        said = self._notes("Plants\n• " + "wild bergamot by the gate " * 12)
        mine = [s for s in said if "bergamot" in s.words]
        self.assertGreater(len(mine), 1)
        self.assertEqual(len({s.x for s in mine}), 1)
        dot = next(s for s in said if s.words == "•")
        self.assertLess(dot.x + dot.width, mine[0].x)

    def test_long_notes_take_more_pages_rather_than_stopping(self):
        words = "\n".join(f"Line {i} of the notes." for i in range(300))
        said = self._notes(words)
        noted = section(said, "Your notes")
        for i in range(300):
            self.assertIn(f"Line {i} of the notes.", noted)
        self.assertEqual(faults(said), [])

    def test_no_notes_no_heading(self):
        self.assertEqual(section(self._notes("  \n \n"), "Your notes"), "")


if __name__ == "__main__":
    unittest.main()
