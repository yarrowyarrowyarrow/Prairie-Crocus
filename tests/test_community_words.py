"""
tests/test_community_words.py — what a ready-made community says of itself
(V5.09, F418).

The simple app's community page is a community's name, its description and its
plants, so the description is read by every new user. Until V5.09 thirteen
communities named a plant they do not hold (a haskap, an elderberry, a maple):
the plants had been changed for ones native here and the words had not. Others
named a page that is gone (*the Human Forage tab*), and one ended with a note
to a programmer.
"""

import json
import re
import unittest
from pathlib import Path

from src import vocabulary
from src.db.polycultures import _WORDS, EXAMPLE_POLYCULTURES, plan_words
from src.poison_words import CHECK_FIRST
from tests.test_vocabulary import _pattern

_DATA = Path(__file__).resolve().parent.parent / "data"

#: What a text calls a plant the community holds by another name.
ALSO_CALLED = {"penstemon": "beardtongue", "wolf willow": "silverberry"}

#: Plants a text may name that the community does not hold, and why.
NOT_ITS_OWN = {
    "Boreal Shade Community": {"poplar", "birch", "aspen"},  # above it
    "Boreal Woodland Floor": {"aspen"},               # above it
    "Coulee Hawthorn Thicket": {"aspen", "juniper"},  # an edge; keep it away
    "Parkland Berry Thicket": {"aspen"},              # "aspen parkland"
    "Prairie Pollinator Garden": {"aspen"},           # "aspen parkland"
}

#: Last words of a plant's name that a text uses as ordinary English.
_PLAIN = {"everlasting", "flower", "grass", "plant", "root", "weed"}


def _communities() -> list:
    return [c for top in EXAMPLE_POLYCULTURES
            for c in [top] + list(top.get("variations") or [])]


def _said(community: dict) -> dict:
    """``{field: text}``: the description, and the two lines of the card."""
    words = _WORDS[community["name"]]
    return {"description": community["description"],
            **{k: words[k] for k in ("good_for", "how") if k in words}}


def _plants() -> set:
    """The word each plant this app has ever known is called by: the
    catalogue's, the garden and food plants', and those taken out of it."""
    names = []
    for file in ("plants_master.json", "garden_plants.json",
                 "food_plants_pack.json", "excluded_taxa.json"):
        blob = json.loads((_DATA / file).read_text(encoding="utf-8"))
        rows = blob if isinstance(blob, list) else [
            r for v in blob.values() if isinstance(v, list) for r in v]
        names += [r["common_name"] for r in rows
                  if isinstance(r, dict) and r.get("common_name")]
    words = {"haskap", "elderberry", "maple", "lupine", "clover", "bluestem",
             "waterweed", "paintbrush", "bilberry", "susan"}
    for name in names:
        for part in re.split(r"[(),/]", name.lower()):
            if part.split():
                words.add(part.split()[-1].strip("'’"))
    return {w for w in words if len(w) > 3} - _PLAIN


def _names(word: str, text: str) -> bool:
    return bool(re.search(rf"\b{re.escape(word)}(?:s|es)?\b", text))


class WhatACommunitySays(unittest.TestCase):

    def test_it_names_only_the_plants_it_holds(self):
        words, wrong, read = _plants(), [], 0
        for c in _communities():
            holds = " ".join(m[0] for m in c["members"]).lower()
            holds += " " + " ".join(
                said for said, real in ALSO_CALLED.items() if real in holds)
            for field, text in _said(c).items():
                for word in words:
                    if not _names(word, text.lower()):
                        continue
                    read += 1
                    if (word not in holds
                            and word not in NOT_ITS_OWN.get(c["name"], ())):
                        wrong.append((c["name"], field, word))
        self.assertGreater(read, 60, "the plants were not read")
        self.assertEqual(sorted(wrong), [])

    def test_its_description_speaks_the_simple_apps_words(self):
        words = vocabulary.NEVER + vocabulary.ADVANCED_ONLY
        self.assertEqual(
            [(c["name"], w) for c in _communities() for w in words
             if _pattern(w).search(c["description"])], [])

    def test_no_text_is_a_note_to_a_programmer(self):
        """"Use offset_y as distance along the hedge line", "Most members are
        bird_food-tagged"."""
        self.assertEqual(
            [(c["name"], field) for c in _communities()
             for field, text in _said(c).items() if "_" in text], [])

    def test_it_can_be_read_at_a_glance(self):
        """V5.28 (F566): a community's four texts were 110 words on average,
        and said the same thing two or three times."""
        for c in _communities():
            with self.subTest(c["name"]):
                self.assertLessEqual(len(c["description"].split()), 45)
                for text in list(_said(c).values())[1:]:
                    self.assertLessEqual(len(text.split()), 25)

    def test_the_planner_still_reads_what_it_went_by(self):
        """``plan_words`` keep Plan My Yard's choices what they were before
        the texts were shortened."""
        self.assertGreater(
            sum(1 for c in _communities() if plan_words(c["name"])), 5)

    def test_the_one_to_eat_from_says_to_check_first(self):
        (garden,) = [c for c in _communities()
                     if c["name"] == "Native Edible Garden"]
        self.assertTrue(garden["description"].endswith(CHECK_FIRST))


if __name__ == "__main__":
    unittest.main()
