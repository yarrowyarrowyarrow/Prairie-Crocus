"""
tests/test_scene3d_picker.py — the Fly door's one choice (V4.03, F282 inside
F327; src/scene3d_picker.py).

The list it chose from had 721 entries under 40 headings, and typing could
not search it. The door opens on a dozen of the design's own visitors, by the
Overview's rule, and the whole list is searched by the start of a word.
Qt-free, the catalogue and the records injected, so this runs anywhere.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import scene3d_picker as K                            # noqa: E402


def _bee(fid, name, sci):
    return (f"    {name}", {"taxon": "bee", "fid": fid, "kind": "bee",
                            "name": name, "scientific_name": sci})


def _lep(fid, name, sci, kind="butterfly"):
    return (f"    {name}", {"taxon": "lep", "fid": fid, "kind": kind,
                            "name": name, "scientific_name": sci})


ROWS = [
    ("── Agapostemon ──", None),
    _bee(1, "Agapostemon femoratus", "Agapostemon femoratus"),
    _bee(2, "A Sweat Bee", "Agapostemon texanus"),
    ("── Bombus ──", None),
    _bee(3, "Half-black Bumble Bee", "Bombus vagans"),
    _bee(4, "Tricoloured Bumble Bee", "Bombus ternarius"),
    _bee(5, "Bumble Bees (any Bombus)", "Bombus spp."),
    _bee(6, "Western Bumble Bee", "Bombus occidentalis"),
    ("── Butterflies & Moths ──", None),
    _lep(7, "Monarch", "Danaus plexippus"),
    _lep(8, "White-tailed Ptarmigan", "Lagopus leucura"),
    _lep(9, "Hunt's Sphinx", "Sphinx huntii", "moth"),
    _lep(10, "Mélissa Blue", "Plebejus melissa"),
]


def _fed(*animals):
    """``animals_fed``'s shape and order: the animal on the most plants
    first. Each is ``(fid, food)``."""
    return lambda _ids: [{"fauna_id": fid, "food": food}
                         for fid, food in animals]


class _Records:
    """``fauna_fit``'s answer for a yard: a band by scientific name."""

    def __init__(self, bands):
        self._bands = bands

    def band(self, sci):
        return self._bands.get(sci, "unrecorded")


def _names(indexes):
    return [ROWS[i][1]["name"] for i in indexes]


class TheShortList(unittest.TestCase):

    def test_the_design_s_visitors_on_the_most_of_its_kinds_first(self):
        fed = _fed((4, True), (7, True), (3, True))
        self.assertEqual(_names(K.visitors(ROWS, [10, 11], fed=fed)),
                         ["Tricoloured Bumble Bee", "Monarch",
                          "Half-black Bumble Bee"])

    def test_only_what_the_overview_may_name(self):
        """One species with an English name (WD-7): not a Latin name alone,
        not "A Sweat Bee", not "any Bombus"."""
        fed = _fed((1, True), (2, True), (5, True), (3, True))
        self.assertEqual(_names(K.visitors(ROWS, [10], fed=fed)),
                         ["Half-black Bumble Bee"])

    def test_only_food_not_shelter(self):
        fed = _fed((4, False), (3, True))
        self.assertEqual(_names(K.visitors(ROWS, [10], fed=fed)),
                         ["Half-black Bumble Bee"])

    def test_recorded_near_the_yard_inside_a_pack(self):
        """The Overview names an animal recorded near the yard; one with no
        record near it waits in the whole list, never removed from it (P9)."""
        records = _Records({"Bombus ternarius": "here",
                            "Danaus plexippus": "here",
                            "Lagopus leucura": "elsewhere"})
        fed = _fed((8, True), (4, True), (6, True), (7, True))
        self.assertEqual(_names(K.visitors(ROWS, [10], fed=fed,
                                           records=records)),
                         ["Tricoloured Bumble Bee", "Monarch"])
        self.assertEqual(_names(K.matching(ROWS, "western")),
                         ["Western Bumble Bee"],
                         "the unrecorded one is still in the whole list")

    def test_outside_every_pack_any_may_be_named(self):
        fed = _fed((8, True), (6, True))
        self.assertEqual(_names(K.visitors(ROWS, [10], fed=fed,
                                           records=None)),
                         ["White-tailed Ptarmigan", "Western Bumble Bee"])

    def test_a_dozen_at_most(self):
        many = [_bee(100 + i, f"Bee {i}", f"Bombus b{i}") for i in range(30)]
        fed = _fed(*[(100 + i, True) for i in range(30)])
        found = K.visitors(many, [10], fed=fed)
        self.assertEqual(len(found), K.SHORT)
        self.assertEqual(K.SHORT, 12)
        self.assertEqual(found, list(range(12)))

    def test_nothing_planted_or_nothing_fed_is_an_empty_list(self):
        self.assertEqual(K.visitors(ROWS, [], fed=_fed((4, True))), [])
        self.assertEqual(K.visitors(ROWS, [None], fed=_fed((4, True))), [])
        self.assertEqual(K.visitors(ROWS, [10], fed=_fed()), [])
        self.assertEqual(K.visitors([], [10], fed=_fed((4, True))), [])

    def test_a_fault_in_the_records_leaves_the_whole_list(self):
        def broken(_ids):
            raise RuntimeError("no such table")
        self.assertEqual(K.visitors(ROWS, [10], fed=broken), [])

    def test_the_default_creature_is_the_short_list_s_first(self):
        """One rule: the creature the door opens on is the first it offers."""
        from src import scene3d_creatures as C
        records = _Records({"Danaus plexippus": "here"})
        fed = _fed((4, True), (7, True))
        self.assertEqual(ROWS[C.default_row(ROWS, [10], fed=fed,
                                            records=records)][1]["name"],
                         "Monarch")


class TypingSearchesTheWholeList(unittest.TestCase):

    def test_the_start_of_a_word_in_either_name(self):
        self.assertEqual(_names(K.matching(ROWS, "tricol")),
                         ["Tricoloured Bumble Bee"])
        self.assertEqual(_names(K.matching(ROWS, "bombus tern")),
                         ["Tricoloured Bumble Bee"])
        self.assertNotIn("Western Bumble Bee", _names(K.matching(ROWS,
                                                                "tern")))

    def test_every_word_typed_counts_and_case_and_accents_do_not(self):
        self.assertEqual(_names(K.matching(ROWS, "BUMBLE half")),
                         ["Half-black Bumble Bee"])
        self.assertEqual(_names(K.matching(ROWS, "melissa")),
                         ["Mélissa Blue"])
        self.assertEqual(_names(K.matching(ROWS, "hunt")), ["Hunt's Sphinx"])

    def test_nothing_typed_is_every_creature_and_never_a_heading(self):
        every = K.matching(ROWS, "  ")
        self.assertEqual(len(every), len([r for r in ROWS if r[1]]))
        self.assertTrue(all(ROWS[i][1] is not None for i in every))
        self.assertEqual(K.matching(ROWS, "zzz"), [])


class ThePhotograph(unittest.TestCase):

    def test_a_cached_photograph_with_its_credit(self):
        row = {"image_url": "https://x/1.jpg",
               "image_attribution": "(c) Someone, some rights reserved",
               "image_license": "cc-by"}
        got = K.photo(4, get=lambda _f: row,
                      cached=lambda url: "/cache/1.jpg" if url else None)
        self.assertEqual(got, {"path": "/cache/1.jpg",
                               "attribution": row["image_attribution"],
                               "licence": "cc-by"})

    def test_none_cached_is_none_shown_and_never_a_fetch(self):
        asked = []
        got = K.photo(4, get=lambda _f: {"image_url": "https://x/1.jpg"},
                      cached=lambda url: asked.append(url))
        self.assertEqual(got, {})
        self.assertEqual(asked, ["https://x/1.jpg"],
                         "only the cache is asked")
        self.assertEqual(K.photo(4, get=lambda _f: None,
                                 cached=lambda _u: None), {})

    def test_a_fault_is_no_photograph(self):
        def broken(_fid):
            raise RuntimeError("no such table")
        self.assertEqual(K.photo(4, get=broken, cached=lambda _u: "x"), {})


if __name__ == "__main__":
    unittest.main()
