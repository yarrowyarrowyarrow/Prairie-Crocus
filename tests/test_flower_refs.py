"""
tests/test_flower_refs.py — the page the owner picks reference photographs on
(V4.35; every part of every native in one pass, V4.36;
docs/plans/V4.36-one-pass-over-every-plant.md).

``tools/flower_refs/``. The owner's picks are saved in the page's own
database under a plant's id and a part's key, and are hours of the owner's
time: so what is held here is that neither can change under them, that every
native is asked for parts that suit the kind of plant it is, and that the
page and its builder agree on the words they share. What the page looks like
was looked at once; whether it saves was seen by the owner's own first pick.
"""

import json
import os
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "flower_refs"))

import build  # noqa: E402

_PAGE = (ROOT / "tools" / "flower_refs" / "index.html").read_text(encoding="utf-8")


def _js_list(name):
    """The first string of each entry of ``const name = [[...], ...]`` in the page."""
    m = re.search(r"const %s = \[(.*?)\n\];|const %s = \[(.*?)\];" % (name, name), _PAGE, re.S)
    body = m.group(1) or m.group(2)
    return re.findall(r"\[\s*'(\w+)'", body)


def _natives():
    from src import native_here
    rows = json.loads((ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))
    wanted = native_here.native_names()
    return [r for r in rows if r["scientific_name"] in wanted]


class WhatThePicksAreSavedUnder(unittest.TestCase):

    def test_a_plants_id_is_its_scientific_name_slugged(self):
        """The saved picks are keyed on it: a change strands every one."""
        self.assertEqual(build.slug("Rosa woodsii"), "rosa_woodsii")
        self.assertEqual(build.slug("Arctostaphylos uva-ursi"), "arctostaphylos_uva_ursi")
        self.assertEqual(build.slug("Populus balsamifera"), "populus_balsamifera",
                         "the owner's first pick, 19 December 2026, is saved under this")

    def test_the_parts_only_grow(self):
        """V4.35 saved ``flower``, ``cluster`` and ``plant``. A part may be
        added; one renamed or dropped orphans what was picked for it."""
        self.assertEqual(build.PART_KEYS[:8],
                         ("flower", "side", "cluster", "fruit", "leaf", "bark", "plant", "winter"))

    def test_the_page_and_the_builder_name_the_same_parts(self):
        m = re.search(r"const PART_KEYS = \[([^\]]*)\]", _PAGE)
        self.assertEqual(tuple(re.findall(r"'(\w+)'", m.group(1))), build.PART_KEYS)

    def test_what_was_saved_before_a_part_existed_still_loads(self):
        """``fromDoc`` gives every part a list, whatever the document has."""
        self.assertIn("for (const k of PART_KEYS) pk[k] = arr(d[k]);", _PAGE)

    def test_nothing_is_written_before_the_saved_picks_have_loaded(self):
        """A write replaces the whole document."""
        save = _PAGE[_PAGE.index("async function save(id)"):_PAGE.index("// ── the list")]
        self.assertLess(save.index("await S.loaded;"), save.index(".set(docOf(id))"))
        asks = _PAGE[_PAGE.index("async function saveAsks()"):_PAGE.index("$('asks').addEventListener")]
        self.assertLess(asks.index("await S.loaded;"), asks.index(".set("))

    def test_the_keys_a_session_reads_are_the_ones_the_readme_gives(self):
        readme = (ROOT / "tools" / "flower_refs" / "README.md").read_text(encoding="utf-8")
        for key in build.PART_KEYS + ("wrong", "colours", "star", "note", "done"):
            self.assertIn(key, readme)
        for key in _js_list("ASKS"):
            self.assertIn("`%s`" % key, readme, "a question's key the README does not explain")


class ThePartsAPlantIsAskedFor(unittest.TestCase):

    def _parts(self, **row):
        groups = row.pop("groups", {"flower", "plant"})
        return [k for k, _ in build.parts_for(row, set(groups))]

    def test_a_wildflower(self):
        got = self._parts(plant_type="wildflower", flower_arch="head", fruit_period="Aug-Sep",
                          groups={"flower", "plant", "fruit"})
        self.assertEqual(got, ["flower", "side", "cluster", "fruit", "leaf", "plant"])

    def test_a_shrub_has_bark(self):
        got = self._parts(plant_type="shrub", flower_arch="solitary", groups={"flower", "plant", "winter"})
        self.assertIn("bark", got)
        self.assertEqual(got[-1], "winter")

    def test_a_grass_is_not_asked_for_one_flower(self):
        got = self._parts(plant_type="grass")
        self.assertEqual(got, ["cluster", "leaf", "plant"])

    def test_a_conifer_is_asked_for_cones_and_needles(self):
        parts = dict(build.parts_for({"plant_type": "tree"}, {"plant", "fruit"}))
        self.assertEqual(parts["fruit"], "Cones or fruit")
        self.assertNotIn("flower", parts)

    def test_nobody_is_asked_for_a_winter_picture_there_is_none_of(self):
        self.assertNotIn("winter", self._parts(plant_type="wildflower", flower_arch="head"))
        self.assertIn("winter", self._parts(plant_type="wildflower", flower_arch="head",
                                            groups={"flower", "winter"}))

    def test_every_native_gets_parts_and_all_are_known(self):
        rows = _natives()
        self.assertGreater(len(rows), 200)
        for row in rows:
            for groups in ({"plant"}, {"flower", "fruit", "plant", "winter"}):
                parts = build.parts_for(row, groups)
                with self.subTest(row["scientific_name"]):
                    self.assertGreaterEqual(len(parts), 2)
                    self.assertIn("plant", [k for k, _ in parts])
                    self.assertTrue(set(k for k, _ in parts) <= set(build.PART_KEYS))
                    self.assertTrue(all(words for _, words in parts))


class ThePageAndTheBuilderAgree(unittest.TestCase):

    def test_every_kind_of_photograph_has_its_heading_and_its_likely_parts(self):
        for group, _most in build.GROUPS:
            with self.subTest(group):
                self.assertRegex(_PAGE, r"GROUP_WORDS = \{[^}]*\b%s:" % group)
                self.assertRegex(_PAGE, r"GROUP_PARTS = \{[^}]*\b%s:" % group)

    def test_every_part_can_be_reached_from_some_photograph_or_more(self):
        """A part no group offers is still behind "More"; and the large view
        offers them all."""
        self.assertIn("roleButtons(p, ph, again, true)", _PAGE)
        self.assertIn("text: 'More'", _PAGE)

    def test_what_an_earlier_reading_chose_is_a_part_here(self):
        self.assertTrue(set(build.REVIEW_PART.values()) <= set(build.PART_KEYS))

    def test_every_recorded_character_shown_has_its_words(self):
        m = re.search(r"const RECORD_WORDS = \{(.*?)\};", _PAGE, re.S)
        words = set(re.findall(r"(\w+):", m.group(1)))
        for _part, fields in build.RECORDED:
            for field in fields:
                self.assertIn(field, words, f"{field} is shown as its column's name")

    def test_a_colour_and_a_fault_are_of_a_part_that_exists(self):
        for name in ("COLOURS", "WRONG", "WRONG_GRAM"):
            m = re.search(r"const %s = \[(.*?)\];" % name, _PAGE, re.S)
            for part in re.findall(r"'(\w*)'\]", m.group(1)):
                self.assertIn(part, build.PART_KEYS + ("",), name)

    def test_the_page_names_no_person_and_loads_nothing_from_another_site(self):
        """An artifact's page cannot load a picture from elsewhere, and its
        search text is read by every viewer."""
        self.assertNotIn("<img", _PAGE)
        self.assertNotIn("inaturalist-open-data", _PAGE)
        self.assertIn('<meta name="claude:search"', _PAGE)


class TheMostLikelyPlantedFirst(unittest.TestCase):
    """F390 (V4.46): the owner, "I want to focus on the species most likely to
    be planted in Edmonton". ``likely.py`` groups the natives by three signals;
    the page opens on the most likely group and can show the rest."""

    @classmethod
    def setUpClass(cls):
        import likely
        cls.likely = likely
        cls.shares = likely.load_shares()

    def test_every_native_has_a_measured_share_and_nothing_else_does(self):
        names = {r["scientific_name"] for r in _natives()}
        self.assertEqual(set(self.shares), names)
        for sci, share in self.shares.items():
            self.assertTrue(0.0 <= share <= 1.0, sci)

    def test_a_group_is_the_number_of_signals(self):
        row = {"scientific_name": "Aster nowhere", "availability_class": "garden_centre"}
        self.assertEqual(self.likely.signals(row, 0.5)["tier"], "most")
        self.assertEqual(self.likely.signals(row, 0.0)["tier"], "some")
        row["availability_class"] = "rare"
        self.assertEqual(self.likely.signals(row, 0.0)["tier"], "rare")
        self.assertEqual(self.likely.why(self.likely.signals(row, 0.0)), [])

    def test_the_groups_the_page_knows_are_the_ones_it_is_given(self):
        page = re.search(r"const TIER = \{([^}]*)\}", _PAGE).group(1)
        self.assertEqual(set(re.findall(r"(\w+):", page)),
                         {key for _, key, _ in self.likely.TIERS})

    def test_the_page_opens_on_the_most_likely_and_can_show_every_native(self):
        self.assertIn("focus: 'most'", _PAGE)
        self.assertIn("order: 'planted'", _PAGE)
        for value in ("most", "some", "all"):
            self.assertIn('<option value="%s">' % value, _PAGE)

    def test_the_most_likely_are_plants_people_meet(self):
        """Smooth Aster is in nearly every plan, sold by the native nurseries
        and carried by garden centres; Ivy-leaved Duckweed is none of them."""
        got = self.likely.groups(self.shares)
        self.assertEqual(got["Symphyotrichum laeve"]["tier"], "most")
        self.assertEqual(got["Lemna trisulca"]["tier"], "rare")


if __name__ == "__main__":
    unittest.main()
