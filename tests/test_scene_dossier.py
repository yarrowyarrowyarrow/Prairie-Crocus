"""
tests/test_scene_dossier.py — the click-to-inspect learning content (V2.29).

src/scene_dossier.py is a pure function over a built scene, so every
collaborator is injected here and nothing touches the real DB: the point of the
module is that the card's content is derived, testable data rather than strings
assembled in JavaScript.
"""

import json
import os
import pathlib
import re
import sys
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.scene_dossier import build_dossier, TIMELINE_YEARS   # noqa: E402
from tests._support import run_node, skip_without_node, viewer_function  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent


def _scene(*plant_ids, year=0, month=6):
    return {
        "version": 1, "year": year, "month": month,
        "plants": [{"plant_id": pid, "common_name": f"Plant {pid}",
                    "x": float(i), "y": 0.0, "height_m": 2.0, "canopy_m": 2.0}
                   for i, pid in enumerate(plant_ids)],
    }


_PLANTS = {
    1: {"id": 1, "common_name": "Saskatoon Berry",
        "scientific_name": "Amelanchier alnifolia", "plant_type": "shrub",
        "bloom_period": "May-Jun", "fruit_period": "Jul-Aug",
        "flower_color": "#ffffff", "fruit_color": "#4b2e63",
        "native_provinces": "AB,SK", "sun_requirement": "full_sun",
        "water_needs": "low", "permaculture_uses": "bird_food,pollinator",
        "toxicity_pets": "", "toxicity_humans": "", "has_thorns": 0,
        "price_low_cad": 25, "price_high_cad": 50,
        "availability_class": "garden_centre",
        "mature_height_meters": 4.0, "years_to_maturity": 5,
        "growth_curve": "steady", "notes": "A prairie keystone."},
    2: {"id": 2, "common_name": "Showy Milkweed",
        "scientific_name": "Asclepias speciosa", "plant_type": "wildflower",
        "bloom_period": "Jun-Aug", "permaculture_uses": "host_plant",
        "toxicity_pets": "high", "toxicity_humans": "low", "has_thorns": 0,
        "mature_height_meters": 1.2, "years_to_maturity": 3,
        "growth_curve": "steady"},
}

# Monarch uses milkweed only; the waxwing uses the saskatoon only; the bumble
# bee uses both — so "only source here" must name the first two and not the bee.
_EDGES = [
    {"plant_id": 1, "id": 10, "common_name": "Cedar Waxwing",
     "scientific_name": "Bombycilla cedrorum", "taxon": "bird",
     "relationship": "fruit_food", "specificity": "generalist"},
    {"plant_id": 1, "id": 11, "common_name": "Bumble Bee",
     "scientific_name": "Bombus sp.", "taxon": "bee",
     "relationship": "nectar", "specificity": "generalist"},
    {"plant_id": 2, "id": 11, "common_name": "Bumble Bee",
     "scientific_name": "Bombus sp.", "taxon": "bee",
     "relationship": "nectar", "specificity": "generalist"},
    {"plant_id": 2, "id": 12, "common_name": "Monarch",
     "scientific_name": "Danaus plexippus", "taxon": "lepidoptera",
     "relationship": "larval_host", "specificity": "specialist"},
]


def _get_plant(pid):
    return _PLANTS.get(int(pid))


def _edges(pids):
    return [dict(r) for r in _EDGES if r["plant_id"] in set(pids)]


def _attrs(fid, taxon):
    if fid == 12:
        return {"kind": "butterfly", "flight_season": "Jun-Sep",
                "overwintering_stage": "migrant",
                "conservation_status": "At Risk",
                "larval_host_note": "Milkweeds only."}
    if fid == 11:
        return {"nesting_habit": "social_ground", "tongue_length": "long",
                "flight_season": "Apr-Sep", "pollen_specialist": 0}
    return {}


def _state(plant, lat, lng, year):
    """Stand-in for scene3d.plant_3d_state — linear to maturity, then flat."""
    ytm = plant.get("years_to_maturity") or 5
    f = min(1.0, max(0.1, year / float(ytm)))
    h = float(plant.get("mature_height_meters") or 1.0)
    return {"height_m": h * f, "canopy_m": h * 0.8 * f}


#: Each animal's months (``what_it_feeds.animal_seasons``' shape) and the
#: birds whose season was read off records: the waxwing's is a draft.
_SEASONS = {10: frozenset(range(1, 13)), 11: frozenset({4, 5, 6, 7, 8, 9}),
            12: frozenset({6, 7, 8, 9})}


def _build(**kw):
    kw.setdefault("get_plant", _get_plant)
    kw.setdefault("fauna_edges", _edges)
    kw.setdefault("fauna_attrs", _attrs)
    kw.setdefault("plant_3d_state", _state)
    kw.setdefault("seasons", _SEASONS)
    kw.setdefault("checked", frozenset())
    return build_dossier(kw.pop("scene"), **kw)


class DossierShapeTest(unittest.TestCase):
    def test_empty_scene_is_empty_not_an_error(self):
        d = build_dossier({"plants": []})
        self.assertEqual(d, {"plants": {}, "fauna": {}})

    def test_is_json_serialisable(self):
        d = _build(scene=_scene(1, 2))
        json.loads(json.dumps(d))       # the whole point: it is pushed as JSON

    def test_keys_are_the_ids_the_scene_carries(self):
        d = _build(scene=_scene(1, 2))
        # Plants by id-as-string (the viewer looks up from userData.pickId);
        # fauna by common name (what a creature record carries).
        self.assertEqual(set(d["plants"]), {"1", "2"})
        self.assertIn("Monarch", d["fauna"])


class PlantEntryTest(unittest.TestCase):
    def test_no_free_text_notes(self):
        """V3.38 (L8, P12): the plant page dropped the notes in V3.26, and the
        card now opens in the Learn walk too. The fixture's Saskatoon has a
        note; the card must not carry it, and the page must not draw one."""
        import pathlib
        e = _build(scene=_scene(1))["plants"]["1"]
        self.assertNotIn("notes", e)
        self.assertNotIn("A prairie keystone.", json.dumps(e))
        for chunk in ("10-inspect.js", "25-cards.js"):
            js = (pathlib.Path(__file__).resolve().parent.parent / "html"
                  / "scene3d" / chunk).read_text(encoding="utf-8")
            self.assertNotIn("e.notes", js, chunk)

    def test_it_says_what_the_plant_is_recorded_as_food_for(self):
        """V3.39: the card's first lines, by part of the plant, each animal
        once, and "recorded as food for", never "feeds" (V3.20, OV-5)."""
        e = _build(scene=_scene(1, 2))["plants"]["2"]
        self.assertEqual(e["does"], [
            "Its flowers are recorded as food for 1 bee.",
            "Its leaves are recorded as food for the caterpillars of 1 "
            "butterfly or moth.",
        ])
        both = _build(scene=_scene(1))["plants"]["1"]["does"]
        self.assertIn("Its fruit is recorded as food for 1 bird.", both)
        self.assertFalse(any("feeds" in line for line in both))

    def test_one_row_per_animal_with_every_use(self):
        edges = _EDGES + [{"plant_id": 1, "id": 11, "common_name": "Bumble Bee",
                           "scientific_name": "Bombus sp.", "taxon": "bee",
                           "relationship": "pollen",
                           "specificity": "generalist"}]
        e = _build(scene=_scene(1),
                   fauna_edges=lambda pids: [dict(r) for r in edges
                                             if r["plant_id"] in pids]
                   )["plants"]["1"]
        bees = [u for u in e["users"] if u["name"] == "Bumble Bee"]
        self.assertEqual(len(bees), 1, "one row per animal")
        self.assertEqual(bees[0]["kinds"], ["nectar", "pollen"])
        self.assertEqual(bees[0]["words"], "nectar and pollen")
        self.assertEqual(bees[0]["how"], "nectar and pollen for")
        self.assertIn("Its flowers are recorded as food for 1 bee.", e["does"])

    def test_animals_with_an_english_name_come_first(self):
        edges = [dict(_EDGES[0]), {"plant_id": 1, "id": 20,
                                   "common_name": "Andrena salictaria",
                                   "scientific_name": "Andrena salictaria",
                                   "taxon": "bee", "relationship": "pollen",
                                   "specificity": "generalist"}]
        users = _build(scene=_scene(1), fauna_edges=lambda _p: edges
                       )["plants"]["1"]["users"]
        self.assertEqual([u["name"] for u in users],
                         ["Cedar Waxwing", "Andrena salictaria"])
        self.assertEqual([u["english"] for u in users], [True, False])

    def test_identity_and_seasons(self):
        e = _build(scene=_scene(1))["plants"]["1"]
        self.assertEqual(e["name"], "Saskatoon Berry")
        self.assertEqual(e["scientific_name"], "Amelanchier alnifolia")
        self.assertEqual(e["bloom"], "May–Jun")
        self.assertEqual(e["fruit"], "Jul–Aug")
        self.assertEqual(e["fruit_color"], "#4b2e63")

    def test_users_carry_the_relationship_and_specialism(self):
        e = _build(scene=_scene(1, 2))["plants"]["2"]
        monarch = next(u for u in e["users"] if u["name"] == "Monarch")
        self.assertEqual(monarch["how"], "caterpillar host for")
        self.assertTrue(monarch["specialist"])
        bee = next(u for u in e["users"] if u["name"] == "Bumble Bee")
        self.assertFalse(bee["specialist"])

    def test_only_source_names_species_this_plant_alone_supports(self):
        d = _build(scene=_scene(1, 2))
        # The bee uses both plants, so neither is its only source.
        self.assertEqual(d["plants"]["1"]["only_source"], ["Cedar Waxwing"])
        self.assertEqual(d["plants"]["2"]["only_source"], ["Monarch"])

    def test_only_source_is_relative_to_the_design_on_screen(self):
        """Remove the other plant and the bee's support becomes exclusive —
        the whole point of computing this against the live design (P3)."""
        d = _build(scene=_scene(1))
        self.assertEqual(d["plants"]["1"]["only_source"],
                         ["Bumble Bee", "Cedar Waxwing"])

    def test_unassessed_toxicity_is_reported_as_unassessed(self):
        """'' is not 'none': the card must not imply safety nobody checked."""
        e = _build(scene=_scene(1))["plants"]["1"]
        self.assertTrue(any("not assessed" in s for s in e["safety"]))

    def test_known_toxicity_is_stated_per_audience(self):
        e = _build(scene=_scene(2))["plants"]["2"]
        self.assertIn("High toxicity to pets", e["safety"])
        self.assertIn("Low toxicity to people", e["safety"])
        self.assertFalse(any("not assessed" in s for s in e["safety"]))
        self.assertFalse(any("poisonous" in s for s in e["safety"]))

    def test_prices_are_labelled_estimates(self):
        e = _build(scene=_scene(1))["plants"]["1"]
        self.assertIn("estimate", e["sourcing"]["price"])

    def test_timeline_uses_the_growth_module(self):
        e = _build(scene=_scene(1, year=5))["plants"]["1"]
        self.assertEqual([r["year"] for r in e["timeline"]], list(TIMELINE_YEARS))
        self.assertTrue(all(r["height_m"] > 0 for r in e["timeline"]))

    def test_the_cards_are_the_same_in_every_year(self):
        """The viewer marks the year's row from the scene (V4.45, F383), so
        a window keeps one set of cards while the same plants stand: the
        card was built again at every step of the Year slider for the one
        flag it read of the year."""
        cards = [_build(scene=_scene(1, year=y)) for y in (0, 1, 5, 25)]
        for c in cards[1:]:
            self.assertEqual(c, cards[0])
        self.assertTrue(all(set(r) == {"year", "height_m", "canopy_m"}
                            for r in cards[0]["plants"]["1"]["timeline"]))

    def test_badges_come_from_the_shared_ecological_role_module(self):
        e = _build(scene=_scene(2))["plants"]["2"]
        self.assertIn("Hosts 1 caterpillar", e["badges"])
        self.assertIn("Specialist host", e["badges"])


class _Records:
    """A stand-in for a pack's animal counts (``fauna_fit.Records``): the
    band of each named animal, every other one too thinly recorded to tell."""
    key = "edmonton"

    def __init__(self, **bands):
        self.bands = bands

    def band(self, name):
        return self.bands.get(name, "unrecorded")


_EDMONTON = {"lat": 53.5461, "lng": -113.4938}


class TheCardOpensOnThePlantTest(unittest.TestCase):
    """F320 (V4.01), the owner's notes: "When a plant is selected I'd like the
    'more about this plant' drop down to come first. I'd like this to be
    revised to include useful information." and "AB and SK native can be
    dropped as this app is focused on Edmonton now." """

    def _entry(self, pid, origin=None, **kw):
        scene = _scene(1, 2)
        if origin:
            scene["origin"] = origin
        return _build(scene=scene, **kw)["plants"][str(pid)]

    def test_native_is_the_designs_words_not_the_catalogues_provinces(self):
        saskatoon = self._entry(1, _EDMONTON)
        milkweed = self._entry(2, _EDMONTON)
        self.assertEqual(saskatoon["native"], "native around Edmonton")
        self.assertEqual(milkweed["native"], "not native around Edmonton")
        self.assertNotIn("AB", saskatoon["native"] + milkweed["native"])

    def test_about_speaks_in_the_plant_pages_words(self):
        """One source: the card's lines are what ``plant_page_sections``
        says about the same fields, so the card and the page cannot drift."""
        from src.plant_page_sections import growing_words, size_words
        e = self._entry(1, _EDMONTON)
        self.assertIn(size_words(e), e["about"])
        self.assertEqual(e["about"][-1], growing_words(e))
        self.assertEqual(growing_words(e), "Full sun. Dry soil.")
        self.assertTrue(size_words(e).startswith(
            "Grows to 4 m tall in about 5 years."), size_words(e))
        self.assertNotIn("A prairie keystone.", json.dumps(e["about"]))

    def test_about_says_the_colour_in_words_never_the_hex(self):
        plant = dict(_PLANTS[1], flower_colours="white")
        e = self._entry(1, _EDMONTON,
                        get_plant=lambda pid: plant if pid == 1 else _get_plant(pid))
        self.assertTrue(e["about"][0].startswith("White flowers"), e["about"])
        self.assertNotIn("#", " ".join(e["about"]))

    def test_the_sentences_the_badges_and_the_list_count_the_same_animals(self):
        """Fireweed's card said its flowers fed 120 kinds over a list of 142,
        and "Hosts 6 caterpillars" over "the caterpillars of 5": the list and
        the badges counted every record, the sentences only the animals
        recorded near the yard or too thinly recorded to tell (F190)."""
        far = _Records(**{"Danaus plexippus": "elsewhere"})
        with unittest.mock.patch("src.scene_dossier.yard_records",
                                 return_value=far):
            e = self._entry(2, _EDMONTON)
        self.assertEqual([u["name"] for u in e["users"]], ["Bumble Bee"])
        self.assertEqual([u["name"] for u in e["elsewhere_users"]], ["Monarch"])
        self.assertEqual(e["place"], "Edmonton")
        self.assertEqual(e["does"],
                         ["Its flowers are recorded as food for 1 bee."])
        self.assertNotIn("Hosts 1 caterpillar", e["badges"])
        self.assertNotIn("Specialist host", e["badges"])
        # Pulling it loses no animal the card counts.
        self.assertEqual(e["only_source"], [])

    def test_a_caterpillar_badge_and_its_sentence_agree(self):
        edges = _EDGES + [{"plant_id": 2, "id": 13, "common_name": "Queen",
                           "scientific_name": "Danaus gilippus",
                           "taxon": "lepidoptera",
                           "relationship": "larval_host",
                           "specificity": "specialist"}]
        far = _Records(**{"Danaus gilippus": "stray"})
        with unittest.mock.patch("src.scene_dossier.yard_records",
                                 return_value=far):
            e = self._entry(2, _EDMONTON, fauna_edges=lambda pids: [
                dict(r) for r in edges if r["plant_id"] in pids])
        self.assertIn("Hosts 1 caterpillar", e["badges"])
        self.assertIn("Its leaves are recorded as food for the caterpillars "
                      "of 1 butterfly or moth.", e["does"])
        self.assertEqual([u["name"] for u in e["elsewhere_users"]], ["Queen"])

    def test_without_a_pack_every_animal_counts(self):
        with unittest.mock.patch("src.scene_dossier.yard_records",
                                 return_value=None):
            e = self._entry(2)
        self.assertEqual(e["elsewhere_users"], [])
        self.assertEqual(e["place"], "")
        self.assertEqual(len(e["users"]), 2)


class FaunaEntryTest(unittest.TestCase):
    def test_lists_only_the_plants_present_in_this_design(self):
        d = _build(scene=_scene(2))
        bee = d["fauna"]["Bumble Bee"]
        self.assertEqual([u["plant"] for u in bee["uses"]], ["Plant 2"])
        d2 = _build(scene=_scene(1, 2))
        self.assertEqual(len(d2["fauna"]["Bumble Bee"]["uses"]), 2)

    def test_relationship_reads_from_the_animals_side(self):
        d = _build(scene=_scene(2))
        self.assertEqual(d["fauna"]["Monarch"]["uses"][0]["how"], "lays eggs on")
        self.assertEqual(d["fauna"]["Monarch"]["uses"][0]["does"],
                         "lays eggs on it")

    def test_its_plants_here_are_links(self):
        d = _build(scene=_scene(1, 2))
        self.assertEqual([u["plant_id"] for u in d["fauna"]["Bumble Bee"]["uses"]],
                         [1, 2])

    def test_the_plants_it_uses_that_are_not_here_yet(self):
        """V3.39: opt-in, from ``what_it_feeds.animal_plans``, the walk's own
        plants marked as ones Plant one can offer."""
        calls = []

        def plans(fids, pids, **kw):
            calls.append((sorted(fids), sorted(pids), kw))
            return {12: {"elsewhere": [
                {"plant_id": 7, "name": "Swamp Milkweed",
                 "kinds": ["nectar", "larval_host"]},
                {"plant_id": 8, "name": "Wild Bergamot", "kinds": ["nectar"]}],
                "elsewhere_total": 5}}
        d = _build(scene=_scene(2), animal_plans=plans, plantable=(8,),
                   province="AB")
        self.assertEqual(len(calls), 1, "one call for every animal")
        self.assertEqual(calls[0][2]["prefer"], (8,))
        self.assertEqual(calls[0][2]["province"], "AB")
        away = d["fauna"]["Monarch"]["elsewhere"]
        self.assertEqual(away[0]["does"],
                         "lays eggs on it and sips nectar at it")
        self.assertEqual([p["plantable"] for p in away], [False, True])
        self.assertEqual(d["fauna"]["Monarch"]["elsewhere_total"], 5)
        self.assertEqual(d["plantable"], [8])
        self.assertNotIn("elsewhere", _build(scene=_scene(2))["fauna"]["Monarch"])

    def test_the_designs_window_names_what_would_feed_it(self):
        """V4.09 (F335): with ``plant_would`` each animal's gap months name
        the natives that would feed it then, the names once, and those
        plants are the ones Plant one may offer."""
        calls = []

        def plans(fids, pids, **kw):
            calls.append(kw)
            return {12: {"elsewhere": [], "elsewhere_total": 0,
                         "gaps": [4, 9], "would": {4: [7], 9: [7, 8]},
                         "would_names": {7: "Pussy Willow", 8: ""}}}
        d = _build(scene=dict(_scene(2), origin={"lat": 53.5461,
                                                 "lng": -113.4938}),
                   animal_plans=plans, plant_would=True)
        self.assertEqual(calls[0]["would"], 3)
        self.assertTrue(callable(calls[0]["counts_native"]),
                        "the design's own rule")
        monarch = d["fauna"]["Monarch"]
        self.assertEqual(monarch["gaps"], [4, 9])
        self.assertEqual(monarch["would"], {"4": [7], "9": [7]},
                         "a plant with no name is not named")
        self.assertEqual(d["would_names"], {"7": "Pussy Willow"})
        self.assertEqual(d["plantable"], [7])
        json.loads(json.dumps(d))

    def test_without_it_nothing_is_asked_or_sent(self):
        calls = []

        def plans(fids, pids, **kw):
            calls.append(kw)
            return {12: {"elsewhere": [], "gaps": [4],
                         "would": {4: [7]}, "would_names": {7: "Pussy Willow"}}}
        d = _build(scene=_scene(2), animal_plans=plans)
        self.assertNotIn("would", calls[0])
        self.assertNotIn("gaps", d["fauna"]["Monarch"])
        self.assertNotIn("would_names", d)
        self.assertNotIn("plantable", d)

    def test_the_reach_counts_food_once_and_not_shelter(self):
        edges = _EDGES + [{"plant_id": 1, "id": 30, "common_name": "Robin",
                           "scientific_name": "Turdus migratorius",
                           "taxon": "bird", "relationship": "nesting"}]
        d = _build(scene=_scene(1, 2),
                   fauna_edges=lambda pids: [dict(r) for r in edges
                                             if r["plant_id"] in pids])
        self.assertEqual(d["reach"], {"bird": 1, "bee": 1, "lepidoptera": 1})

    def test_bee_facts_come_from_the_narrow_attribute_table(self):
        f = _build(scene=_scene(1))["fauna"]["Bumble Bee"]
        self.assertTrue(any("ground" in s for s in f["facts"]))
        self.assertTrue(any("long tongue" in s for s in f["facts"]))
        self.assertEqual(f["season"], "Apr-Sep")

    def test_lep_facts_and_conservation_status(self):
        f = _build(scene=_scene(2))["fauna"]["Monarch"]
        self.assertEqual(f["status"], "At Risk")
        self.assertTrue(any("migrat" in s.lower() for s in f["facts"]))

    def test_a_blank_field_is_not_an_adult_that_does_not_feed(self):
        """Said only where somebody wrote it down (V5.30): of 310 butterflies and moths it was read off a field nobody filled."""
        said = lambda attrs: "does not feed as an adult" in _build(
            scene=_scene(2), fauna_attrs=lambda fid, taxon: attrs)["fauna"]["Monarch"]["facts"]
        self.assertFalse(said({"kind": "butterfly", "source": "globi", "nectar_flower_genera": None}))
        self.assertFalse(said({"kind": "butterfly"}))
        self.assertFalse(said({}))
        self.assertFalse(said({"source": "pohl_et_al_2010", "nectar_flower_genera": "Asclepias"}))
        self.assertTrue(said({"source": "pohl_et_al_2010", "nectar_flower_genera": None}))


    def test_a_card_says_a_sentence_once(self):
        """Of 998 animals of 1,140 the description and the word on its range are the same (V5.30)."""
        says = lambda **row: _build(scene=_scene(2), fauna_edges=lambda ids: [dict(_EDGES[3], **row)])["fauna"]["Monarch"]
        same = says(description="Mason bees.", range_notes="Mason bees.")
        self.assertEqual((same["description"], same["range_notes"]), ("Mason bees.", ""))
        two = says(description="Mason bees.", range_notes="In the foothills.")
        self.assertEqual((two["description"], two["range_notes"]), ("Mason bees.", "In the foothills."))


class TheSignOfAnInsect(unittest.TestCase):
    """Without a photograph an animal wears a sign, and until V5.30 every wasp, fly and ant wore a ladybird."""

    def test_the_card_says_what_kind_it_is(self):
        edges = [dict(_EDGES[0], id=20 + i, common_name=name, scientific_name=name, taxon="other_insect", relationship="nectar", description=says)
                 for i, (name, says) in enumerate((("Volucella bombylans", "Hoverflies, nest inquilines."), ("Ammophila procera", "Thread-waisted wasps.")))]
        fauna = _build(scene=_scene(1), fauna_edges=lambda ids: edges)["fauna"]
        self.assertEqual({n: e["insect"] for n, e in fauna.items()}, {"Volucella bombylans": "hoverfly", "Ammophila procera": "wasp"})
        self.assertNotIn("insect", _build(scene=_scene(1, 2))["fauna"]["Bumble Bee"])

    @skip_without_node
    def test_and_the_page_gives_it_its_own(self):
        """A wasp, a true bug and a dragonfly have no sign: none is better than another animal's."""
        from src.fauna_body_plan import GROUPS
        cards = (_ROOT / "html" / "scene3d" / "25-cards.js").read_text(encoding="utf-8")
        tables = "".join(re.search(rf"^const {n} = .*?;\n", cards, re.S | re.M).group(0) for n in ("_GROUP_SIGN", "_INSECT_SIGN"))
        got = run_node("const DOSSIER = { fauna: {" + "".join(f"'{g}': {{ insect: '{g}' }}, " for g in GROUPS) + "} };" + tables
                       + viewer_function("animalSign", "25-cards.js") + f"const out = {{}}; for (const g of {json.dumps(GROUPS)}) out[g] = animalSign(g, 'other_insect');"
                       "console.log(JSON.stringify([out, animalSign('x', 'bee'), animalSign('nobody', 'other_insect'), animalSign('x', 'another')]))")
        self.assertEqual({g for g, sign in got[0].items() if sign == "🪰"}, {"hoverfly", "bee_fly", "fly"})
        self.assertEqual({g for g, sign in got[0].items() if sign == "🐞"}, {"beetle", "lady_beetle"})
        self.assertEqual((got[0]["ant"], got[0]["grasshopper"]), ("🐜", "🦗"))
        self.assertEqual({g for g, sign in got[0].items() if not sign}, {"odonata", "lacewing", "social_wasp", "wasp", "sawfly", "bug", "thrips"})
        self.assertEqual(got[1:], ["🐝", "", ""])


class ResilienceTest(unittest.TestCase):
    def test_an_edge_query_failure_still_yields_plant_entries(self):
        """The card is a read nicety — a data hiccup must never cost the user
        the identity of what they clicked."""
        def boom(_pids):
            raise RuntimeError("db down")
        d = _build(scene=_scene(1), fauna_edges=boom)
        self.assertEqual(d["plants"]["1"]["name"], "Saskatoon Berry")
        self.assertEqual(d["plants"]["1"]["users"], [])
        self.assertEqual(d["fauna"], {})

    def test_unknown_plant_id_is_skipped_not_fatal(self):
        d = _build(scene=_scene(1, 999))
        self.assertEqual(set(d["plants"]), {"1"})

    def test_one_query_per_design_not_one_per_plant(self):
        calls = []

        def counting(pids):
            calls.append(list(pids))
            return _edges(pids)
        _build(scene=_scene(1, 2), fauna_edges=counting)
        self.assertEqual(len(calls), 1, "edges must be fetched once for the design")


class PhotoTest(unittest.TestCase):
    """The first UI-side guard on a rule the data layer already enforces
    (src/data_quality.py): a photo may only be shown WITH its credit."""

    def _with_photo(self, **fields):
        plant = dict(_PLANTS[1], **fields)
        return build_dossier(
            _scene(1), get_plant=lambda pid: plant if pid == 1 else None,
            fauna_edges=lambda _p: [], fauna_attrs=lambda _t, _i: {},
            plant_3d_state=_state)["plants"]["1"]

    def test_every_entry_that_carries_a_photo_carries_its_credit(self):
        from src import image_cache
        real = image_cache.get_cached_image
        image_cache.get_cached_image = lambda url: "/tmp/fake.jpg" if url else None
        photo = {"image_url": "https://example.test/p.jpg",
                 "image_attribution": "© A Photographer",
                 "image_license": "CC BY-NC 4.0"}
        plants = {pid: dict(row, **photo) for pid, row in _PLANTS.items()}
        try:
            d = _build(scene=_scene(1, 2),
                       get_plant=lambda pid: plants.get(pid),
                       fauna_attrs=lambda taxon, fid: _attrs(taxon, fid))
            seen = 0
            for section in ("plants", "fauna"):
                for key, entry in d[section].items():
                    shot = entry.get("photo")
                    if shot is None:
                        continue
                    seen += 1
                    self.assertTrue(shot.get("key"), f"{section}.{key}: no key")
                    self.assertTrue(
                        shot.get("credit"),
                        f"{section}.{key}: a photo without a credit — showing an "
                        f"open-licensed image obliges us to name its source")
            self.assertGreater(seen, 0, "no entry carried a photo — the check "
                                        "above would pass vacuously")
        finally:
            image_cache.get_cached_image = real

    def test_a_photo_we_cannot_attribute_is_not_shown_at_all(self):
        from src import image_cache
        real = image_cache.get_cached_image
        image_cache.get_cached_image = lambda url: "/tmp/fake.jpg" if url else None
        try:
            entry = self._with_photo(image_url="https://example.test/a.jpg",
                                     image_attribution="", image_license="")
            self.assertNotIn("photo", entry)
        finally:
            image_cache.get_cached_image = real

    def test_an_uncached_photo_is_absent_rather_than_fetched(self):
        """_photo runs while building a push, so it must never block."""
        from src import image_cache
        real = image_cache.get_cached_image
        image_cache.get_cached_image = lambda _url: None
        try:
            entry = self._with_photo(image_url="https://example.test/a.jpg",
                                     image_attribution="© Someone",
                                     image_license="CC BY 4.0")
            self.assertNotIn("photo", entry)
        finally:
            image_cache.get_cached_image = real

    def test_the_url_never_reaches_the_viewer(self):
        """Only an opaque cache key travels; the loopback /__image route
        resolves it inside the cache dir and nowhere else."""
        from src import image_cache
        real = image_cache.get_cached_image
        url = "https://inaturalist-open-data.s3.amazonaws.com/photos/1/medium.jpg"
        image_cache.get_cached_image = lambda _u: "/tmp/fake.jpg"
        try:
            entry = self._with_photo(image_url=url,
                                     image_attribution="© Someone",
                                     image_license="CC BY 4.0")
            blob = json.dumps(entry)
            self.assertNotIn("http", blob)
            self.assertEqual(entry["photo"]["key"], image_cache.cache_key(url))
        finally:
            image_cache.get_cached_image = real


class TheMonthsTest(unittest.TestCase):
    """V4.08 (F322): each card carries its rows of months
    (``src/card_months.py``), which the page draws as buttons that open a
    month; their words and rules are ``tests/test_card_months.py``'s."""

    def test_a_plant_carries_its_flower_and_fruit_months(self):
        e = _build(scene=_scene(1))["plants"]["1"]
        self.assertEqual([(r["row"], r["months"]) for r in e["year"]],
                         [("bloom", [5, 6]), ("fruit", [7, 8])])
        self.assertEqual([r["color"] for r in e["year"]], ["#ffffff", "#4b2e63"])

    def test_an_animal_carries_its_own_season(self):
        f = _build(scene=_scene(1, 2))["fauna"]
        self.assertEqual(f["Bumble Bee"]["year"], [
            {"row": "flying", "words": "flying · Apr–Sep",
             "months": [4, 5, 6, 7, 8, 9], "color": "#9ad0e8"}])
        self.assertEqual(f["Monarch"]["year"][0]["words"], "flying · Jun–Sep")
        self.assertEqual(f["Cedar Waxwing"]["year"][0]["words"],
                         "here all year · a draft, not checked yet")

    def test_a_bird_read_off_records_is_not_a_draft(self):
        f = _build(scene=_scene(1), checked=frozenset({10}))["fauna"]
        self.assertEqual(f["Cedar Waxwing"]["year"][0]["words"], "here all year")

    def test_no_season_recorded_draws_no_row(self):
        f = _build(scene=_scene(1, 2), seasons={})["fauna"]
        self.assertEqual({n: e["year"] for n, e in f.items()}, {n: [] for n in f})


if __name__ == "__main__":
    unittest.main()
