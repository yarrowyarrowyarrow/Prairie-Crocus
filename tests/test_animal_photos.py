"""
tests/test_animal_photos.py — the animal photographs fetched from
iNaturalist and folded in a session (F270, V3.55; V4.47): which animals are
asked for, which photo is taken, and what the fold refuses. No network.
"""

import json
import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts"))

import fetch_animal_photos as fetch  # noqa: E402
import fold_animal_photos as fold  # noqa: E402


def _animal(sci, name, taxon="lepidoptera", url=""):
    return {"scientific_name": sci, "common_name": name, "taxon": taxon,
            "image_url": url, "image_attribution": "", "image_license": ""}


class WhichAnimals(unittest.TestCase):

    def test_every_single_species_without_a_photo_bees_first(self):
        """V4.47: an animal with only its Latin name is asked too (266 of the
        280 bees with no photograph have no English name), bees first, then
        the most recorded near the place; a genus row never."""
        fauna = [_animal("Danaus plexippus", "Monarch"),
                 _animal("Andrena spp.", "Mining Bees", "bee"),
                 _animal("Bombus x", "Bombus x", "bee"),
                 _animal("Papilio canadensis", "Canadian Tiger Swallowtail"),
                 _animal("Vanessa cardui", "Painted Lady", url="http://x")]
        near = {"Papilio canadensis": {"near": 500},
                "Danaus plexippus": {"near": 20}}
        self.assertEqual([f["common_name"] for f in fetch.wanted(fauna, near)],
                         ["Bombus x", "Canadian Tiger Swallowtail", "Monarch"])
        self.assertIn("Painted Lady", [f["common_name"] for f in
                                       fetch.wanted(fauna, near, force=True)])
        self.assertNotIn("Mining Bees", [f["common_name"] for f in
                                         fetch.wanted(fauna, near, force=True)])

    def test_a_miss_is_asked_again_when_its_licences_have_widened(self):
        """The V3.76 run kept its misses as bare names, bees among them asked
        under CC0 and CC BY only: each is asked again once, and a miss asked
        under every licence its kind takes today is not."""
        bee = _animal("Bombus x", "Bombus x", "bee")
        moth = _animal("Hyles lineata", "White-lined Sphinx")
        found = _animal("Danaus plexippus", "Monarch")
        old = {"photos": {"Danaus plexippus":
                          {"url": "https://s/1/medium.jpg", "stage": "adult"}},
               "none": ["Bombus x", "Hyles lineata"]}
        self.assertTrue(fetch.settled(old, found))
        self.assertFalse(fetch.settled(old, bee))
        self.assertFalse(fetch.settled(old, moth))
        fetch.record(old, moth, None)
        self.assertTrue(fetch.settled(old, moth))
        self.assertEqual(old["none_asked"]["Hyles lineata"],
                         ["cc-by", "cc-by-sa", "cc0"])
        # Asked under a narrower set than its kind takes now: asked again.
        old["none_asked"]["Bombus x"] = ["cc-by", "cc0"]
        self.assertFalse(fetch.settled(old, bee))
        # Found this time: out of the misses, into the photographs.
        fetch.record(old, bee, {"url": "https://s/2/medium.jpg",
                                "license": "cc-by-sa", "stage": "any"})
        self.assertNotIn("Bombus x", old["none"])
        self.assertNotIn("Bombus x", old["none_asked"])
        self.assertTrue(fetch.settled(old, bee))

    def test_a_gif_is_never_taken_and_one_taken_is_asked_again(self):
        """V4.47: the Sandhill Crane's photo set led with an animated GIF of
        six frames and 1 MB. A photograph is a JPEG or PNG."""
        gif = ("https://inaturalist-open-data.s3.amazonaws.com/photos/"
               "153611231/medium.gif")
        results = [{"id": 1, "photos": [{"license_code": "cc-by",
                                         "url": gif.replace("medium",
                                                            "square")}]},
                   {"id": 2, "photos": [{"license_code": "cc-by",
                                         "url": "https://s/2/square.jpeg",
                                         "attribution": "(c) B"}]}]
        row = fetch.from_observations(results, {"cc0", "cc-by", "cc-by-sa"})
        self.assertEqual(row["url"], "https://s/2/medium.jpeg")
        crane = _animal("Grus canadensis", "Sandhill Crane", "bird")
        done = {"photos": {"Grus canadensis": {"url": gif,
                                               "license": "cc-by"}},
                "none": []}
        self.assertFalse(fetch.settled(done, crane))
        fetch.record(done, crane, None)         # asked again, none found
        self.assertNotIn("Grus canadensis", done["photos"])
        self.assertIn("Grus canadensis", done["none"])
        # A still one kept is kept when a --force question finds none.
        done["photos"]["Grus canadensis"] = {"url": "https://s/3/medium.jpg"}
        done["none"].remove("Grus canadensis")
        fetch.record(done, crane, None)
        self.assertIn("Grus canadensis", done["photos"])
        self.assertNotIn("Grus canadensis", done["none"])

    def test_a_photograph_found_before_the_adult_came_first_is_asked_again(self):
        """V4.47 asked for an adult first: a row found before (no ``stage``)
        is asked again; ``wanted`` keeps out an animal whose photograph is
        already in the catalogue, so V3.76's are not."""
        fritillary = _animal("Speyeria cybele", "Great Spangled Fritillary")
        done = {"photos": {"Speyeria cybele": {
            "url": "https://s/1/medium.jpg"}}, "none": []}
        self.assertFalse(fetch.settled(done, fritillary))
        done["photos"]["Speyeria cybele"]["stage"] = "adult"
        self.assertTrue(fetch.settled(done, fritillary))
        shown = _animal("Danaus plexippus", "Monarch", url="https://s/m.jpg")
        done["photos"]["Danaus plexippus"] = {"url": "https://s/2/medium.jpg"}
        self.assertEqual(fetch.to_ask([shown], {}, done), [])

    def test_misses_are_asked_again_only_when_told(self):
        """``--misses`` (V4.47): after a change to how a name is matched,
        every miss is asked again; a plain run leaves a settled miss be."""
        moth = _animal("Hyles lineata", "White-lined Sphinx")
        crane = _animal("Grus canadensis", "Sandhill Crane", "bird")
        done = {"photos": {}, "none": ["Hyles lineata"],
                "none_asked": {"Hyles lineata": ["cc-by", "cc-by-sa", "cc0"]}}
        plain = fetch.to_ask([moth, crane], {}, done)
        self.assertEqual([f["common_name"] for f in plain], ["Sandhill Crane"])
        again = fetch.to_ask([moth, crane], {}, done, misses=True)
        self.assertEqual(sorted(f["common_name"] for f in again),
                         ["Sandhill Crane", "White-lined Sphinx"])


# Answers iNaturalist gave on 21 December 2026, cut to what is read: a
# plant's ancestry starts Life (48460), Plantae (47126); an animal's Life,
# Animalia (1).
_PLANT = [48460, 47126]
_BIRD = [48460, 1, 2, 355675, 3]
_LAGOPUS = [
    {"id": 51875, "name": "Trifolium pratense", "matched_term":
     "Lagopus pratensis", "ancestor_ids": _PLANT, "is_active": True},
    {"id": 53178, "name": "Plantago lanceolata", "matched_term":
     "Lagopus lanceolatus", "ancestor_ids": _PLANT, "is_active": True},
    {"id": 5200, "name": "Buteo lagopus", "matched_term": "Buteo lagopus",
     "ancestor_ids": _BIRD, "is_active": True},
    {"id": 949, "name": "Lagopus muta", "matched_term": "Lagopus muta",
     "ancestor_ids": _BIRD, "is_active": True},
    {"id": 931, "name": "Lagopus lagopus", "matched_term": "Lagopus lagopus",
     "ancestor_ids": _BIRD, "is_active": True},
]


class WhichPhotograph(unittest.TestCase):
    """An adult's photograph first (V4.47): the Great Spangled Fritillary's
    first open photograph in its own set was a caterpillar."""

    _ACCEPT = {"cc0", "cc-by", "cc-by-sa"}

    @staticmethod
    def _obs(oid, licence="cc-by"):
        return [{"id": oid, "photos": [{"license_code": licence,
                                        "url": f"https://s/{oid}/square.jpg",
                                        "attribution": "(c) A"}]}]

    def test_an_adult_first_and_nothing_more_is_asked(self):
        asked = []

        def never(what):
            def _():
                asked.append(what)
                return None
            return _
        row = fetch.choose(7, lambda: self._obs(1), never("set"),
                           never("observations"), self._ACCEPT)
        self.assertEqual((row["url"], row["stage"]),
                         ("https://s/1/medium.jpg", "adult"))
        self.assertEqual(asked, [])

    def test_the_species_set_then_any_observation_when_no_adult_may_ship(self):
        larva = {"default_photo": {"id": 9, "license_code": "cc-by",
                                   "medium_url": "https://s/9/medium.jpg",
                                   "attribution": "(c) B"}}
        row = fetch.choose(7, lambda: self._obs(1, "cc-by-nc"), lambda: larva,
                           lambda: self._obs(2), self._ACCEPT)
        self.assertEqual((row["url"], row["stage"], row["page"]),
                         ("https://s/9/medium.jpg", "any",
                          "https://www.inaturalist.org/taxa/7"))
        row = fetch.choose(7, lambda: [], lambda: {}, lambda: self._obs(2),
                           self._ACCEPT)
        self.assertEqual((row["url"], row["stage"]),
                         ("https://s/2/medium.jpg", "any"))
        self.assertIsNone(fetch.choose(7, lambda: [], lambda: {}, lambda: [],
                                       self._ACCEPT))

    def test_the_adult_is_asked_by_its_annotation(self):
        self.assertEqual(fetch.ADULT, {"term_id": 1, "term_value_id": 2})


class WhichSpecies(unittest.TestCase):
    """Which of iNaturalist's answers to a name is the animal (V4.47)."""

    def test_the_name_itself_however_far_down(self):
        """The Willow Ptarmigan came seventh; until V4.47 the fetch read
        five, and kept it as a miss."""
        self.assertEqual(fetch.species_for(_LAGOPUS, "Lagopus lagopus")["id"],
                         931)
        self.assertGreaterEqual(fetch.SEARCH, 7)

    def test_a_synonym_it_holds_for_one_species(self):
        crane = [{"id": 508048, "name": "Antigone canadensis",
                  "matched_term": "Grus canadensis", "ancestor_ids": _BIRD,
                  "is_active": True}]
        self.assertEqual(fetch.species_for(crane, "Grus canadensis")["name"],
                         "Antigone canadensis")

    def test_never_a_plant_and_never_a_name_two_species_hold(self):
        """A plant of the same name is not the animal; a synonym two
        species hold (a split) is neither's; an inactive name is not
        taken."""
        plant = [{"id": 1, "name": "Lagopus lagopus", "ancestor_ids": _PLANT,
                  "is_active": True}]
        self.assertIsNone(fetch.species_for(plant, "Lagopus lagopus"))
        split = [{"id": 2, "name": "Aus bus", "matched_term": "Aus cus",
                  "ancestor_ids": _BIRD},
                 {"id": 3, "name": "Aus dus", "matched_term": "Aus cus",
                  "ancestor_ids": _BIRD}]
        self.assertIsNone(fetch.species_for(split, "Aus cus"))
        gone = [{"id": 4, "name": "Aus cus", "ancestor_ids": _BIRD,
                 "is_active": False}]
        self.assertIsNone(fetch.species_for(gone, "Aus cus"))
        self.assertIsNone(fetch.species_for([], "Aus cus"))

    def test_an_observation_photo_that_may_ship_at_medium_size(self):
        results = [{"id": 1, "photos": [{"license_code": "cc-by-nc",
                                         "url": "https://s/1/square.jpg"}]},
                   {"id": 2, "photos": [{"license_code": "cc-by-sa",
                                         "url": "https://s/2/square.jpg",
                                         "attribution": "(c) A"}]}]
        row = fetch.from_observations(results, {"cc0", "cc-by", "cc-by-sa"})
        self.assertEqual(row["url"], "https://s/2/medium.jpg")
        self.assertEqual(row["license"], "cc-by-sa")
        self.assertTrue(row["page"].endswith("/observations/2"))
        # A narrower set refuses it (a bee's, until V3.79).
        self.assertIsNone(fetch.from_observations(results, {"cc0", "cc-by"}))


class TheFold(unittest.TestCase):

    _URL = "https://inaturalist-open-data.s3.amazonaws.com/photos/1/medium.jpg"

    def test_one_bad_row_refuses_the_file(self):
        fauna = [_animal("Danaus plexippus", "Monarch"),
                 _animal("Bombus terricola", "Yellow-banded Bumble Bee", "bee")]
        good = {"Danaus plexippus": {"url": self._URL, "license": "cc-by",
                                     "attribution": "(c) A"}}
        self.assertEqual(fold.problems(good, fauna), [])
        for bad in (
                {"Nope nope": {"url": self._URL, "license": "cc0"}},
                {"Bombus terricola": {"url": self._URL, "license": "cc-by-nc",
                                      "attribution": "(c) A"}},
                {"Danaus plexippus": {"url": self._URL, "license": "cc-by"}},
                {"Danaus plexippus": {"url": "https://example.com/a.jpg",
                                      "license": "cc0"}},
                {"Danaus plexippus": {"url": self._URL[:-3] + "gif",
                                      "license": "cc0"}}):
            self.assertTrue(fold.problems(bad, fauna), bad)

    def test_a_bee_may_take_share_alike_since_v379(self):
        """The owner's answer to the V3.77 decisions: CC BY-SA for bees, as
        for other animals."""
        fauna = [_animal("Bombus terricola", "Yellow-banded Bumble Bee", "bee")]
        sa = {"Bombus terricola": {"url": self._URL, "license": "cc-by-sa",
                                   "attribution": "(c) A"}}
        self.assertEqual(fold.problems(sa, fauna), [])
        from src.data_quality import _BEE_IMAGE_LICENSES
        self.assertIn("cc-by-sa", _BEE_IMAGE_LICENSES)
        self.assertNotIn("cc-by-nc", _BEE_IMAGE_LICENSES)

    def test_it_fills_only_what_has_no_photo_unless_told(self):
        fauna = [_animal("Danaus plexippus", "Monarch"),
                 _animal("Vanessa cardui", "Painted Lady", url="http://old")]
        photos = {n: {"url": self._URL, "license": "cc0", "attribution": ""}
                  for n in ("Danaus plexippus", "Vanessa cardui")}
        self.assertEqual(fold.fold(photos, fauna), 1)
        self.assertEqual(fauna[0]["image_url"], self._URL)
        self.assertEqual(fauna[1]["image_url"], "http://old")
        self.assertEqual(fold.fold(photos, fauna, force=True), 1)
        self.assertEqual(fauna[1]["image_url"], self._URL)
        self.assertEqual(fold.fold(photos, fauna, force=True), 0)


class ChosenByEye(unittest.TestCase):
    """V5.51 (F593): the rule had found five photographs of something else
    than the animal: an owl's feather in a hand, a vole in an egret's bill, a
    dead shrew on its back, a downy fledgling, a warbler of the tropics. What
    the owner chose in their place stays."""

    def test_a_chosen_photograph_is_never_asked_for_again(self):
        owl = _animal("Bubo virginianus", "Great Horned Owl", "bird",
                      url="https://s/1/medium.jpg")
        monarch = _animal("Danaus plexippus", "Monarch",
                          url="https://s/2/medium.jpg")
        done = {"photos": {
            "Bubo virginianus": {"url": "https://s/1/medium.jpg",
                                 "stage": "chosen"},
            "Danaus plexippus": {"url": "https://s/2/medium.jpg",
                                 "stage": "adult"}}, "none": []}
        for how in ({"force": True}, {"force": True, "misses": True}):
            self.assertEqual([f["common_name"] for f in fetch.to_ask(
                [owl, monarch], {}, done, **how)], ["Monarch"])
        owl["image_url"] = ""           # nor were it off the catalogue's row
        self.assertEqual(fetch.to_ask([owl], {}, done), [])

    def test_the_fetched_file_folds_and_the_catalogue_shows_the_chosen(self):
        """One row of an animal no longer in the catalogue, left behind in
        V5.24, had the whole file refused until V5.51."""
        with open(fold.IN, encoding="utf-8") as fh:
            photos = json.load(fh)["photos"]
        with open(fold.FAUNA, encoding="utf-8") as fh:
            fauna = json.load(fh)
        self.assertEqual(fold.problems(photos, fauna), [])
        shown = {f["scientific_name"]: f for f in fauna}
        chosen = {n: r for n, r in photos.items()
                  if r.get("stage") == "chosen"}
        self.assertGreaterEqual(len(chosen), 5)
        for name, row in chosen.items():
            f = shown[name]
            self.assertEqual(
                (f["image_url"], f["image_attribution"], f["image_license"]),
                (row["url"], row["attribution"], row["license"]), name)


if __name__ == "__main__":
    unittest.main()
