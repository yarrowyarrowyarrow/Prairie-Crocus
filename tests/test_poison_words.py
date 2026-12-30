"""
tests/test_poison_words.py: what a design holds that is rated poisonous, in
*About this plan*, the printed plan and its text (F410, V5.05); and a part to
eat, never named without *check first*, nor on a plant rated highly poisonous
to people (F425, V5.09).
"""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402

temp_db()

from src import poison_words  # noqa: E402
from src.db.plants import search_plants  # noqa: E402

ROWS = {
    1: {"common_name": "Milkweed", "toxicity_humans": "high",
        "toxicity_pets": "high"},
    2: {"common_name": "Chokecherry", "toxicity_humans": "low",
        "toxicity_pets": "high"},
    3: {"common_name": "Crocus", "toxicity_humans": "low",
        "toxicity_pets": "low"},
    4: {"common_name": "Yarrow", "toxicity_humans": "",
        "toxicity_pets": "low"},
    5: {"common_name": "Bergamot", "toxicity_humans": "",
        "toxicity_pets": ""},
    6: {"common_name": "Baneberry", "toxicity_humans": "high",
        "toxicity_pets": "high"},
}


class TestTheWords(unittest.TestCase):

    def test_one_line_names_what_is_rated_high(self):
        self.assertEqual(poison_words.line([5, 2, 2, 3], ROWS.get),
                         "Poisonous to pets if eaten: Chokecherry.")
        self.assertEqual(
            poison_words.line([1, 2, 6], ROWS.get),
            "Poisonous to people and pets if eaten: Baneberry and Milkweed. "
            "Poisonous to pets if eaten: Chokecherry.")

    def test_nothing_rated_nothing_said(self):
        self.assertEqual(poison_words.line([3, 4, 5], ROWS.get), "")
        self.assertEqual(poison_words.lines([5], ROWS.get), [])
        self.assertEqual(poison_words.lines([], ROWS.get), [])

    def test_print_names_the_low_ones_and_says_the_rest_are_not_checked(self):
        self.assertEqual(poison_words.lines([2, 3, 4, 5], ROWS.get), [
            "Poisonous to pets if eaten: Chokecherry.",
            "Low poison risk: Crocus (people and pets); Chokecherry (people); "
            "Yarrow (pets). The rest are not checked for poison."])
        self.assertEqual(poison_words.lines([1, 5], ROWS.get), [
            "Poisonous to people and pets if eaten: Milkweed. The rest are "
            "not checked for poison."])
        self.assertEqual(poison_words.lines([3], ROWS.get),
                         ["Low poison risk: Crocus (people and pets)."])

    def test_the_words_are_the_plant_pages(self):
        """One wording: the page of the same plant says the same."""
        from src import plant_priority
        row = next(r for r in search_plants(query="Chokecherry")
                   if r["common_name"] == "Chokecherry")
        cautions = plant_priority.assess(row).cautions
        self.assertIn("Poisonous to pets if eaten", cautions)
        self.assertTrue(poison_words.line([row["id"]]).startswith(
            "Poisonous to pets if eaten"))


class TestACherrysOtherParts(unittest.TestCase):
    """F553 (V5.25): a cherry is a low risk to people and its fruit is eaten,
    and its leaves, twigs and stones have killed. Whatever names its fruit or
    its low risk names those."""

    SAID = "The leaves, twigs and stones are poisonous"

    def setUp(self):
        self.cherries = [r for r in search_plants(query="Prunus")
                         if r["scientific_name"].startswith("Prunus ")]

    def test_every_cherry_here_has_its_parts_and_its_source(self):
        self.assertEqual({r["scientific_name"] for r in self.cherries},
                         set(poison_words.POISONOUS_PARTS))
        for row in self.cherries:
            self.assertEqual(poison_words.poisonous_parts(row), self.SAID)
            self.assertEqual((row["toxicity_pets"], row["toxicity_humans"]),
                             ("high", "low"), row["common_name"])
            self.assertIn("https://", row["safety_source"])

    def test_beside_the_fruit(self):
        for row in self.cherries:
            self.assertEqual(
                poison_words.edible_words(row),
                f"fruit. {self.SAID}. {poison_words.CHECK_FIRST}")
        self.assertEqual(poison_words.edible_words({"edible_parts": "fruit"}),
                         f"fruit. {poison_words.CHECK_FIRST}")
        # No part to eat, nothing said beside it.
        self.assertEqual(poison_words.edible_words(
            {"scientific_name": "Prunus virginiana"}), "")

    def test_on_the_3d_card_and_the_website(self):
        from src.plant_directory import species_entry
        for row in self.cherries:
            self.assertIn(self.SAID, species_entry(row["id"])["safety"])
        other = search_plants(query="Saskatoon Berry")[0]
        self.assertNotIn(self.SAID, species_entry(other["id"])["safety"])

    def test_in_print_the_two_share_a_sentence(self):
        said = poison_words.lines([r["id"] for r in self.cherries])
        self.assertEqual(said[0], "Poisonous to pets if eaten: Chokecherry "
                                  "and Pin Cherry.")
        self.assertEqual(said[1], "Low poison risk: Chokecherry and Pin "
                         "Cherry (people). The leaves, twigs and stones of "
                         "Chokecherry and Pin Cherry are poisonous.")


class TestAPartToEat(unittest.TestCase):
    """Until V5.09, 96 of the 233 plants a person is offered said "Not checked
    for poison" and listed parts to eat, with nothing to say check first."""

    @classmethod
    def setUpClass(cls):
        from src.db.plants import get_all_plants
        cls.rows = get_all_plants()
        cls.listed = [r for r in cls.rows if r.get("edible_parts")]
        cls.high = [r for r in cls.listed if r["toxicity_humans"] == "high"]

    def test_the_words(self):
        said = poison_words.edible_words
        self.assertEqual(
            said({"edible_parts": "fruit,young_shoots; seeds (roasted)"}),
            "fruit, young shoots, seeds (roasted). Check a plant with a book "
            "or a person before you eat it.")
        self.assertEqual(said({"edible_parts": "fruit",
                               "toxicity_humans": "low",
                               "toxicity_pets": "high"}),
                         "fruit. " + poison_words.CHECK_FIRST)
        for row in ({"edible_parts": "shoots", "toxicity_humans": "high"},
                    {"edible_parts": ""}, {"edible_parts": None}, {}, None):
            self.assertEqual(said(row), "")
            self.assertEqual(poison_words.edible_parts(row), [])

    def test_the_records_are_as_they_were(self):
        """What a page may say changed, and no record did."""
        self.assertEqual(sorted(r["common_name"] for r in self.high),
                         ["Oval-leaf Milkweed", "Showy Milkweed"])
        self.assertGreater(len(self.listed), 150)

    def test_every_plant_page(self):
        from src import plant_page_sections as pps
        from src.plant_directory import species_entry
        named = 0
        for row in self.rows:
            page = dict(pps.simple(species_entry(row["id"]), row,
                                   place="edmonton"))
            good = page.get("Good to know", "")
            with self.subTest(plant=row["common_name"]):
                self.assertEqual("Edible parts: " in good,
                                 good.endswith(poison_words.CHECK_FIRST))
                self.assertNotIn("_", good)
                if row["toxicity_humans"] == "high":
                    self.assertNotIn("Edible parts", good)
                    self.assertNotIn("Harvest in", page["Growing it"])
            named += "Edible parts: " in good
        self.assertEqual(named, len(self.listed) - len(self.high))

    def test_the_website(self):
        from src.site_facet_values import _edible
        from src.static_site_species import _extras_section
        self.assertIn("<h3>Edible parts</h3><p>Fruit, leaves. "
                      + poison_words.CHECK_FIRST + "</p>",
                      _extras_section({"edible_parts": "fruit,leaves"}))
        self.assertNotIn("Edible", _extras_section({"edible_parts": ""}))
        self.assertEqual([_edible(r) for r in self.high], [[], []])
        self.assertEqual(_edible({"edible_parts": "fruit"}), ["edible"])

    def test_no_poisonous_plant_is_ever_to_harvest(self):
        from src import month_tasks, phenology, what_it_feeds
        berry = next(r for r in self.rows
                     if r["common_name"] == "Saskatoon Berry")
        ids = [r["id"] for r in self.high] + [berry["id"]]
        year = what_it_feeds.month_by_month(ids)["months"]
        self.assertEqual({n for m in year for n, _p in m["people"]},
                         {"Saskatoon Berry"})
        jobs = {n for m in range(1, 13)
                for words, names in month_tasks.jobs_for(ids, m)
                if words == "harvest" for n in names}
        self.assertEqual(jobs, {"Saskatoon Berry"})
        dash = phenology.build_phenology([{"plant_id": i} for i in ids])
        self.assertEqual({t["name"] for m in dash["months"]
                          for t in m["tasks"] if t["status"] == "harvest"},
                         {"Saskatoon Berry"})

    def test_nothing_reads_the_record_another_way(self):
        """A page that read the column itself could forget the warning."""
        src = os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "src")
        reads = re.compile(r"""\.get\(["']edible_parts["']\)|"""
                           r"""\[["']edible_parts["']\](?!\s*=)""")
        found = set()
        for folder, _dirs, files in os.walk(src):
            for name in files:
                path = os.path.join(folder, name)
                if name.endswith(".py"):
                    with open(path, encoding="utf-8") as fh:
                        if reads.search(fh.read()):
                            found.add(os.path.relpath(path, src)
                                      .replace(os.sep, "/"))
        self.assertEqual(found, {
            "poison_words.py",
            "plant_page_sections.py",     # whether to say *Harvest in*
            "phenology.py",               # what it filled from the rule
        })


class TestWhereTheyAre(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from src.permadesign_api import Project
        cls.project = Project.create("Yard", site_config={
            "latitude": 53.5461, "longitude": -113.4938})
        for i, name in enumerate(("Chokecherry", "Wild Bergamot",
                                  "Prairie Crocus")):
            row = next(r for r in search_plants(query=name)
                       if r["common_name"] == name)
            cls.project.place_plant(row["id"], 53.5461 + i * 1e-5, -113.4938)

    def test_about_this_plan(self):
        """And within its limit of lines, whatever else the plan did."""
        from src import plan_notes
        did = [{"code": "shade_swap", "what": "the garage",
                "names": ["Wild Bergamot"]},
               {"code": "rain_garden_planted", "names": ["Prairie Crocus"]}]
        said = plan_notes.summary(self.project.as_dict(), did, where="yard",
                                  setting="front")["lines"]
        self.assertEqual(len(said), plan_notes.MAX_LINES)
        self.assertIn("Poisonous to pets if eaten: Chokecherry.", said)

    def test_the_text_plan(self):
        from src.planting_plan import build_planting_plan, render_plan_text
        text = render_plan_text(build_planting_plan(
            self.project.placed_plants))
        self.assertIn("\nPoisonous to pets if eaten: Chokecherry.\n", text)
        self.assertIn("Low poison risk: Prairie Crocus (people and pets); "
                      "Chokecherry (people). The leaves, twigs and stones of "
                      "Chokecherry are poisonous. The rest are not checked "
                      "for poison.", text)
        self.assertNotIn("oison", render_plan_text(build_planting_plan(
            self.project.placed_plants[1:2])))

    def test_the_printed_plan(self):
        try:
            import PyQt6.QtPrintSupport                    # noqa: F401
        except ImportError:                                # pragma: no cover
            self.skipTest("PyQt6 not installed in this env")
        from tests._support import printed, qapp, section
        app = qapp()                       # kept, or the painter aborts
        said = section(printed(self.project.as_dict(),
                               self.project.placed_plants), "What to buy")
        self.assertIn("Poisonous plants", said)
        self.assertIn("Poisonous to pets if eaten: Chokecherry.", said)
        self.assertIn("The rest are not checked for poison.", said)
        del app


if __name__ == "__main__":
    unittest.main()
