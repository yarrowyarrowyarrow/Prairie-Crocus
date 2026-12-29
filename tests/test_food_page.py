"""
tests/test_food_page.py — Design › Through the year (Food until V3.55), the
owner's "what it feeds" page (V3.08).

One animal, any animal: the Bees page answered "design for this bee", and the
owner wanted "a per species analysis but not one limited to just bees". Month
by month: Planning's Wildlife and Harvest calendars, merged "in such a way that
it is clear and distinct what is human forage and what is animal forage". And
the Planted list says, under each species, what eats it and when.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db, words_on  # noqa: E402
_TMP = temp_db("food_page.db")
import src.db.plants as _plants_mod  # noqa: E402

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestFoodPage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        _plants_mod.init_db()
        import src.permadesign_api as api
        api._DB_READY = True
        cls.rows = {r["common_name"]: r for r in api.query_plants()}
        cls.ids = [cls.rows[n]["id"] for n in
                   ("Wild Bergamot", "Showy Milkweed", "Chokecherry")]

    def _page(self, ids=None):
        from src.food_page import FoodPage
        page = FoodPage()
        self.addCleanup(page.close)
        page.set_placed_plants([{"plant_id": i} for i in
                                (self.ids if ids is None else ids)])
        page.refresh()
        return page

    def _select(self, page, taxon):
        """Pick the design's first animal of ``taxon``, as a person would."""
        combo = page._animal
        for i in range(combo.count()):
            data = combo.itemData(i)
            if data and data["taxon"] == taxon:
                combo.setCurrentIndex(i)
                combo.activated.emit(i)
                return data
        self.fail(f"no {taxon} in the list")

    def test_it_opens_on_the_animal_the_design_feeds_most(self):
        from src.what_it_feeds import animals_fed
        page = self._page()
        top = animals_fed(self.ids)[0]
        self.assertEqual(page._animal.currentData()["fid"], top["fauna_id"])
        self.assertIn("Fed by your design", page._animal.itemText(0))
        self.assertIn("Recorded as food for", page._summary_line.text())

    def test_any_animal_not_only_bees(self):
        page = self._page()
        self._select(page, "lepidoptera")
        self.assertFalse(page._plan_is_bee)
        self.assertIn("In your design:", page._plants_box.text())
        self.assertEqual(page._needs_box.heading.text(), "What else it needs")
        self.assertIn("caterpillar host", page._plants_box.text()
                      + page._needs_box.text())
        self._select(page, "bird")
        self.assertIn("In your design:", page._plants_box.text())
        self.assertNotIn("caterpillar", page._plants_box.text())

    def test_a_bee_keeps_what_the_bees_page_said(self):
        page = self._page()
        self._select(page, "bee")
        self.assertTrue(page._plan_is_bee)
        self.assertEqual(page._needs_box.heading.text(),
                         "Nesting: give it a place to live")
        self.assertEqual(page._when_box.heading.text(),
                         "Food across its flight season")
        self.assertIn("Data confidence", page._footnote.text())

    def test_a_choice_is_kept_while_the_design_changes(self):
        page = self._page()
        chosen = self._select(page, "bird")
        page.set_placed_plants([{"plant_id": i} for i in self.ids[:2]]
                               + [{"plant_id": self.ids[2]}])
        page.refresh()
        self.assertEqual(page._animal.currentData(), chosen)

    def test_the_list_reaches_beyond_the_design(self):
        """The catalogue's animals follow the design's own, so a person can
        ask about one the design does not feed yet."""
        page = self._page()
        headers = [page._animal.itemText(i) for i in range(page._animal.count())
                   if page._animal.itemData(i) is None]
        self.assertTrue(any("Bees:" in h for h in headers))
        self.assertTrue(any("Birds" in h for h in headers))

    def test_find_narrows_the_list_and_says_when_nothing_matches(self):
        page = self._page()
        page._find.setText("zzzz no such animal")
        self.assertIsNone(page._animal.currentData())
        self.assertIn("No animal matches", page._who.text())
        page._find.setText("")
        self.assertIsNotNone(page._animal.currentData())

    def test_the_year_comes_first_and_the_look_up_last(self):
        """V3.55 (F270), the owner's order: the month by month, caterpillars
        to birds, the animals that depend on a few plants, then any animal."""
        from src.food_page import SECTIONS
        page = self._page()
        year = page.year
        self.assertEqual([year.year_card.title.text(),
                          year.nest_card.title.text(),
                          year.depends_card.title.text(),
                          page._lookup_btn.text()], list(SECTIONS))
        self.assertLess(year.col.indexOf(year.year_card),
                        year.col.indexOf(year.stories))
        self.assertLess(page.col.indexOf(year),
                        page.col.indexOf(page._lookup_fold))
        # The look-up waits behind its heading (the owner: "be more concise").
        self.assertFalse(page._lookup.isVisibleTo(page))
        page._lookup_btn.click()
        self.assertTrue(page._lookup.isVisibleTo(page))

    @staticmethod
    def _names(shelf):
        """The names under a shelf's photographs, or none when it is away."""
        return [] if shelf.isHidden() else [t.name for t in shelf.grid.tiles()]

    def test_each_month_keeps_people_apart_and_last(self):
        page = self._page()
        self.assertEqual(len(page.year.chart.months()), 12)
        # Chokecherry fruits in August: a harvest for people, on a shelf of
        # its own after the flowers and the fruit, and in the chart's own row.
        page.open_month(8)
        year = page.year
        self.assertEqual(year.month_name.text(), "August")
        self.assertIn("Chokecherry", self._names(year.harvest))
        self.assertEqual(year.harvest.words.text(),
                         f"{len(self._names(year.harvest))} to harvest")
        col = year.year_card.col
        self.assertLess(col.indexOf(year.flowers), col.indexOf(year._foods))
        self.assertLess(col.indexOf(year._foods), col.indexOf(year.eating))
        self.assertLess(col.indexOf(year.eating), col.indexOf(year.look))
        august = year.chart.months()[7]
        self.assertEqual(august.harvest, len(self._names(year.harvest)))
        self.assertEqual(august.fruit, len(self._names(year.fruit)))
        self.assertEqual(august.flowers, len(self._names(year.flowers)))

    def test_this_month_is_open_and_the_rest_wait(self):
        page = self._page()
        year = page.year
        from src import through_the_year as ty
        ahead = ty.next_active(ty.year(page._placed)["months"], year.now)
        self.assertEqual(year.month(), ahead)
        self.assertEqual(year.chart.chosen(), ahead)
        # A quiet month opens the first one ahead with something in it.
        year.now = 1
        page.refresh()
        self.assertGreater(year.month(), 1)
        self.assertTrue(self._names(year.flowers))
        # This month pressed says that it is, and that it rests.
        page.open_month(1)
        self.assertEqual((year.month_name.text(), year.month_note.text()),
                         ("January", "this month"))
        # A month a person opens stays open through a redraw.
        year.now = 7
        page.open_month(8)
        page.refresh()
        self.assertEqual((year.month(), year.chart.chosen()), (8, 8))
        self.assertEqual(year.month_name.text(), "August")

    def test_a_press_on_the_chart_opens_the_month(self):
        page = self._page()
        page.year.chart.choose(6)
        self.assertEqual(page.year.month_name.text(), "June")
        page.year.chart.choose(9)
        self.assertEqual(page.year.month_name.text(), "September")

    def test_a_month_somebody_pressed_is_told_and_a_redraw_is_not(self):
        """What an open 3D view follows (F490, V5.13)."""
        page = self._page()
        told = []
        page.month_opened.connect(told.append)
        page.year.chart.choose(6)
        page.open_month(9)                    # the Overview's chart
        page.refresh()                        # the design changed
        self.assertEqual(told, [6, 9])
        page.year._year = None                # ...pressed before it is filled
        page.open_month(4)
        self.assertEqual(told, [6, 9, 4])

    def test_who_is_eating_here_names_one_species_by_its_english_name(self):
        page = self._page()
        page.open_month(7)
        eating = page.year.eating
        names = self._names(eating)
        self.assertTrue(names)
        for name in names:
            self.assertNotIn("spp", name)
            self.assertNotRegex(name, r"^An? ")
        self.assertIn("recorded", eating.words.text().lower())
        self.assertIn("recorded", eating.why.toolTip().lower())
        # Each says what it comes for, and from which plant.
        for tile in eating.grid.tiles():
            self.assertTrue(any(n in tile.note for n in
                                ("Wild Bergamot", "Showy Milkweed",
                                 "Chokecherry")), tile.note)
            self.assertGreater(len(tile.note.split()), 2, tile.note)

    def test_the_milkweed_serves_the_monarch(self):
        page = self._page()
        year = page.year
        notes = {t.name: t.note for t in year.depends.tiles()}
        self.assertEqual(notes.get("Monarch"), "Showy Milkweed")
        said = (year.nest_words.text() + year.nest_note.text()
                + year.nest_card.accessibleDescription())
        self.assertIn("chickadees", said)
        self.assertNotIn("keystone", said.lower())
        # An animal that a plant would bring is dashed and says which plant.
        for t in year.depends.tiles():
            self.assertEqual(t.faint, t.note.startswith("add "), t.name)

    def test_an_empty_design_says_so(self):
        page = self._page(ids=[])
        year = page.year
        self.assertEqual(page._summary_line.text(),
                         "Place plants to see their year, and who they feed.")
        for part in (year.chart, year.flowers, year.eating, year.stories):
            self.assertTrue(part.isHidden())
        self.assertTrue(page._credits.isHidden())

    def _busy_page(self):
        """A design with more flowers in one month than two rows hold."""
        names = ("Fireweed", "Giant Hyssop", "Wild Bergamot", "Showy Milkweed",
                 "Wild Raspberry", "Wild Vetch", "Smooth Aster", "Chokecherry",
                 "Blanketflower", "Canada Goldenrod", "Late Goldenrod",
                 "Prairie Crocus", "Wild Strawberry", "Smooth Blue Beardtongue")
        page = self._page(ids=[self.rows[n]["id"] for n in names
                               if n in self.rows])
        page.resize(340, 700)
        page.show()
        for _ in range(5):
            self._app.processEvents()
        month = max(page.year._year["months"],
                    key=lambda m: len(m["flowering"]))
        page.open_month(month["month"])
        self._app.processEvents()
        return page, month

    def test_plus_n_shows_the_whole_list_and_fewer_folds_it(self):
        """V3.55, the owner: "I want to be able to click the +# button to see
        the full list of plants"."""
        page, month = self._busy_page()
        grid = page.year.flowers.grid
        names = month["flowering"]
        few = grid.shown()
        self.assertLess(len(few), len(names))
        self.assertEqual(page.year.flowers.words.text(),
                         f"{len(names)} in flower")
        more = grid.buttons()[-1]
        self.assertEqual(more.accessibleName(),
                         f"Show {len(names) - len(few)} more")
        more.click()
        self.assertEqual(sorted(grid.shown()), sorted(names))
        fewer = grid.buttons()[-1]
        self.assertEqual(fewer.accessibleName(), "Show fewer")
        fewer.click()
        self.assertEqual(grid.shown(), few)

    def test_a_plant_name_opens_its_page(self):
        """The owner: "click the individual plant and be brought to the read
        out of that plant"."""
        page, _month = self._busy_page()
        asked = []
        page.plant_requested.connect(asked.append)
        first = page.year.flowers.grid.buttons()[0]
        first.click()
        self.assertEqual(asked, [self.rows[first.tile.name]["id"]])
        # The caterpillar plants are photographs to press as well, and under
        # an animal the plant it is there for.
        page.year.nest.buttons()[0].click()
        self.assertEqual(len(asked), 2)
        served = [t for t in page.year.depends.tiles() if t.note_key]
        self.assertTrue(served)
        self.assertTrue(all(t.note_key.startswith("plant:") for t in served))

    def test_an_animal_name_looks_it_up(self):
        page, _month = self._busy_page()
        animal = page.year.eating.grid.buttons()[0]
        fid = int(animal.tile.key.partition(":")[2])
        animal.click()
        self.assertTrue(page._lookup.isVisibleTo(page))
        self.assertEqual(page._animal.currentData()["fid"], fid)

    def test_the_page_says_little(self):
        """The owner: "The Tab is still too verbose. No one will read all
        that." (V3.55), and again with V5.03's screenshots, "overwhelming,
        especially with text". 755 words in V3.54, 205 in V5.02; a page of
        pictures is held to 130, the names under its photographs apart."""
        page = self._page()
        page.year.now = 7
        page.refresh()
        self.assertLess(words_on(page.body), 130)

    def test_the_map_shows_the_plants_that_feed_it(self):
        page = self._page()
        sent, cleared = [], []
        page.map_overlay_requested.connect(sent.append)
        page.map_overlay_cleared.connect(lambda: cleared.append(True))
        self._select(page, "lepidoptera")
        page._map_btn.setChecked(True)
        styles = sent[-1]["styles"]
        here = {str(e["plant_id"]) for e in page._plan["here"]}
        self.assertLessEqual(here, set(styles))
        page._map_btn.setChecked(False)
        self.assertTrue(cleared)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestPlantedSaysWhatEatsIt(unittest.TestCase):
    """The owner on On This Design's lists: "useful to see a list of all
    planted plants and communities and their stats, but this would be more
    useful along with the other stats of what eats this when"."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        _plants_mod.init_db()
        import src.permadesign_api as api
        api._DB_READY = True
        cls.rows = {r["common_name"]: r for r in api.query_plants()}

    def test_each_species_row_says_what_eats_it_and_when(self):
        from src.on_this_design_panel import OnThisDesignPanel
        panel = OnThisDesignPanel()
        self.addCleanup(panel.close)
        cherry = self.rows["Chokecherry"]["id"]
        panel.set_plants_counts({cherry: 3})
        name, line = panel._plants_list.item(0).text().split("\n")
        self.assertEqual(name, "Chokecherry  ×3")
        # When first, then what eats it (V3.55, the owner).
        self.assertRegex(line, r"^flowers .* · fruit .* · food for \d+ kinds?: ")

    def test_the_rows_wrap_inside_the_list(self):
        """Qt measured the wrap without the item padding, and the first build
        drew rows 12 to 30 px wider than the list: a sideways scroll bar and
        the end of each line cut off."""
        from src.on_this_design_panel import OnThisDesignPanel
        panel = OnThisDesignPanel()
        self.addCleanup(panel.close)
        panel.resize(380, 600)
        panel.show()
        names = ("Blanketflower", "Boreal Yarrow", "Canada Goldenrod",
                 "Chokecherry", "Red Osier Dogwood", "Wild Strawberry")
        panel.set_plants_counts({self.rows[n]["id"]: 1 for n in names})
        for _ in range(5):
            self._app.processEvents()
        view = panel._plants_list
        self.assertEqual(view.horizontalScrollBar().maximum(), 0)
        for i in range(view.count()):
            rect = view.visualItemRect(view.item(i))
            self.assertLessEqual(rect.width(), view.viewport().width(),
                                 view.item(i).text())
            self.assertGreater(rect.height(), view.fontMetrics().height() * 2,
                               "a row with two lines was given one")

    def test_a_community_row_counts_its_animals_once(self):
        from src.on_this_design_panel import OnThisDesignPanel
        from src.what_it_feeds import animals_fed
        panel = OnThisDesignPanel()
        self.addCleanup(panel.close)
        ids = [self.rows[n]["id"] for n in ("Wild Bergamot", "Chokecherry")]
        panel.set_design_data([
            {"plant_id": pid, "polyculture_name": "Edge",
             "polyculture_center_lat": 53.5, "polyculture_center_lng": -113.5}
            for pid in ids])
        text = panel._communities_list.item(0).text()
        first, line = text.split("\n")
        self.assertTrue(first.startswith("Edge  — 1 instance, 2 members"))
        n = sum(1 for a in animals_fed(ids) if a["food"])
        self.assertTrue(line.startswith("flowers "), line)
        self.assertIn(f" · food for {n} kind", line)


if __name__ == "__main__":
    unittest.main()
