"""The trees people plant in town, which are in no catalogue of native plants
(V5.39, F585; the flowering trees of yards V5.46, F588): who is known by what
name, what draws each, and that nothing but the drawing and the words of a tree's
form goes by them.

Design principle P9: a tree the city names is drawn as what it is, one near to it
says so, and a kind nobody here has read is still said to be a stand-in.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from tests._support import temp_db

temp_db()

from src import city_trees, existing_trees as et, fruit_trees, town_trees   # noqa: E402
from src import taxon_names, tree_habit                                     # noqa: E402

PIN = (53.5461, -113.4938)
WALKS = Path(__file__).resolve().parent.parent / "docs" / "walks"


def _tree(**props) -> dict:
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [PIN[1], PIN[0]]},
            "properties": dict({"element_type": "existing_tree",
                                "struct_id": "existing_tree", "label": "Tree",
                                "height_m": 9.0, "canopy_radius_m": 3.0}, **props)}


def _project(*trees) -> dict:
    return {"type": "FeatureCollection", "features": list(trees),
            "properties": {"site_config": {"latitude": PIN[0],
                                           "longitude": PIN[1]}}}


def _drawn(**props) -> dict:
    from src.scene_contract import build_scene
    return build_scene(_project(_tree(**props)), wind=False)["plants"][0]


class TestTheFile(unittest.TestCase):
    def test_the_data_gate_reads_it_and_finds_nothing_wrong(self):
        self.assertEqual(town_trees.faults(), [])
        from src import data_quality
        source = open(data_quality.__file__, encoding="utf-8").read()
        self.assertIn("town_trees.faults()", source)

    def test_every_name_leads_to_a_tree_that_can_be_drawn(self):
        doc = town_trees._doc()
        known = {sci: leaves for sci, _name, leaves in et.named_trees()}
        said = [(name, sci, None) for name, sci in doc["kin"].items()]
        said += [(name, sci, leaves) for name, (sci, leaves, *_how)
                 in doc["words"].items()]
        for name, sci, leaves in said:
            if sci is None:
                continue
            with self.subTest(name=name, drawn_as=sci):
                self.assertIn(sci, known)
                if leaves:
                    self.assertEqual(known[sci], leaves)
                row = et.plant_by_name(sci)
                self.assertTrue(tree_habit.form_for(
                    dict(row, mature_height_m=row.get("mature_height_meters"))))

    def test_words_that_are_a_trees_own_name_say_so(self):
        """And no other does: *Ash* may be any ash, *Paper Birch* is one."""
        names = {sci: name.lower() for sci, name, _l in et.named_trees()}
        for words, (sci, _leaves, *how) in town_trees._doc()["words"].items():
            if sci is None:
                continue
            own = words in names[sci] or names[sci] == words + " tree"
            if how:
                self.assertTrue(own or sci == "Acer negundo", words)
            elif names[sci] in (words, words + " tree"):
                self.fail(f"{words} is {sci} itself, and is not said to be")

    def test_a_record_holds_what_its_drawing_asks_for_and_no_more(self):
        """Nothing of these trees is one to plant, or to eat or use (P12)."""
        allowed = {"common_name", "scientific_name", "also_written", "called",
                   "plant_type", "deciduous_evergreen", "drawn_species",
                   "was_like", "spring_color", "turns_late", "falls_late"}
        seen = ("mature_", "spacing_", "leaf_", "fall_", "bark_", "crown_",
                "limb_", "woody_", "branching", "basal_", "bloom_", "flower",
                "fruit_", "petal_", "florets_", "stem_")
        for rec in town_trees.trees():
            for field in rec:
                self.assertTrue(field in allowed or field.startswith(seen),
                                f"{rec['common_name']}: {field}")
            self.assertRegex(rec["leaf_data_citation"],
                             r"^iNaturalist photographs (\d+, ){4,}\d+ \(read V5\.\d+\)$")

    def test_none_is_in_the_catalogue_or_among_the_fruit_trees(self):
        others = ({t[0] for t in et.catalogue_trees()}
                  | {t["scientific_name"] for t in fruit_trees.trees()})
        for rec in town_trees.trees():
            self.assertNotIn(rec["scientific_name"], others)
        from src.db import plants
        names = {p["scientific_name"] for p in plants.get_all_plants()}
        for rec in town_trees.trees():
            self.assertNotIn(taxon_names.binomial(rec["scientific_name"]),
                             names - {"Prunus virginiana"})


class TestTheNames(unittest.TestCase):
    def test_a_botanical_name_as_the_city_writes_it(self):
        for written, sci, how in (
                ("Fraxinus pennsylvanica Patmore", "Fraxinus pennsylvanica", "named"),
                ("Picea pungens Blue", "Picea pungens", "named"),
                ("Malus x adstringens Thunderchild", "Malus x adstringens", "named"),
                ("Malus baccata Spring Snow", "Malus baccata", "named"),
                ("Larix siberica", "Larix sibirica", "named"),       # its spelling
                ("Populus tremula Erecta", "Populus tremula", "named"),
                ("Fraxinus mandshurica", "Fraxinus pennsylvanica", "kin"),
                ("Picea pungens Green", "Picea glauca", "kin"),      # it is green
                ("Ulmus pumila", "Ulmus americana", "kin"),
                ("Malus x September Ruby", "Malus domestica", "kin"),  # an apple
                ("Malus", "Malus domestica", "kin"),
                ("Syringa reticulata Ivory Silk", "Syringa reticulata", "named"),
                ("Syringa pekinesis", "Syringa reticulata", "kin"),
                ("Prunus virginiana Schubert", "Prunus virginiana Schubert", "named"),
                ("Prunus virginiana", "Prunus virginiana Schubert", "named"),
                ("Acer ginnala Flame", "Acer ginnala", "named"),
                ("Acer tataricum Hot Wings", "Acer ginnala", "kin"),
                ("Acer tataricum ssp. ginnala", "Acer ginnala", "named"),
                ("Sorbus aucaparia Rossica", "Sorbus aucuparia", "named"),  # its spelling
                ("Sorbus decora", "Sorbus aucuparia", "kin"),
                ("Prunus padus commutata", "Prunus padus", "named"),
                ("Prunus maackii Goldspur", "Prunus maackii", "named"),
                ("Salix pentandra Silver Lake", "Salix pentandra", "named"),
                ("Aesculus glabra", "Aesculus glabra", "named"),
                ("Aesculus x Autumn Splendor", "Aesculus glabra", "kin"),
                ("Salix alba", "Salix amygdaloides", "kin"),
                ("Prunus serotina", "Prunus pensylvanica", "kin")):
            with self.subTest(written):
                self.assertEqual(town_trees.known_as(written), (sci, how))
        self.assertEqual(town_trees.known_as("", "Ulmus"),
                         ("Ulmus americana", "kin"))
        for nobody in ("Acer saccharinum", "Crataegus", "", None):
            self.assertIsNone(town_trees.known_as(nobody))

    def test_a_label_is_read_from_its_end(self):
        for label, sci, how in (
                ("Green Ash", "Fraxinus pennsylvanica", "named"),
                ("Ash", "Fraxinus pennsylvanica", "kin"),
                ("Colorado Spruce", "Picea pungens", "named"),
                ("the neighbour's blue spruce tree", "Picea pungens", "named"),
                ("Siberian Crabapple", "Malus baccata", "named"),
                ("Crabapple", "Malus x adstringens", "kin"),
                ("Spring Snow Crabapple", "Malus baccata", "named"),
                ("Hybrid Linden", "Tilia cordata", "kin"),
                ("Trembling Aspen", "Populus tremuloides", "named"),
                ("Japanese Tree Lilac", "Syringa reticulata", "named"),
                ("Lilac", "Syringa reticulata", "kin"),
                ("Chokecherry", "Prunus virginiana Schubert", "named"),
                ("choke cherry", "Prunus virginiana Schubert", "named"),
                ("Mayday tree", "Prunus padus", "named"),
                ("Amur Cherry", "Prunus maackii", "named"),       # and no Amur Maple
                ("Laurel Leaf Willow", "Salix pentandra", "named"),
                ("Ohio Buckeye", "Aesculus glabra", "named"),
                ("Hybrid Buckeye", "Aesculus glabra", "kin"),
                ("Horse Chestnut", "Aesculus glabra", "kin"),
                ("Amur Maple", "Acer ginnala", "named"),
                ("Tatarian Maple", "Acer ginnala", "kin"),
                ("European Mountain Ash", "Sorbus aucuparia", "named"),
                ("American Mountain Ash", "Sorbus aucuparia", "kin"),
                ("Mountain Ash", "Sorbus aucuparia", "kin")):          # and none of the ashes
            with self.subTest(label):
                self.assertEqual(town_trees.by_label(label), (sci, how))
        for none in ("Silver Maple", "Russian Olive", "Tree", "Trees",
                     "Ravine forest", "", None, {"a": 1}, "x" * 100000):
            self.assertIsNone(town_trees.by_label(none))

    def test_it_never_goes_against_the_leaves_it_is_said_to_have(self):
        self.assertIsNone(town_trees.by_label("Green Ash", "evergreen"))
        self.assertEqual(et.drawn_as({"label": "Green Ash",
                                      "tree_foliage": "evergreen"}),
                         ("Picea glauca", "stand_in"))

    def test_the_scan_keeps_the_citys_name_and_says_the_kind(self):
        trees = et.catalogue_trees()
        got = city_trees.names_for({"common": "Ash, Manchurian", "genus": "Fraxinus",
                                    "botanical": "Fraxinus mandshurica"}, trees)
        self.assertEqual(got, {"label": "Manchurian Ash", "tree_foliage": "deciduous",
                               "tree_like": "Fraxinus pennsylvanica"})
        self.assertEqual(et.drawn_words(got),
                         "In 3D it is drawn as the nearest kind the app knows, "
                         "Green Ash, at the height given here.")
        got = city_trees.names_for({"common": "Spruce, Colorado", "genus": "Picea",
                                    "botanical": "Picea pungens Blue"}, trees)
        self.assertEqual(got, {"label": "Colorado Spruce", "tree_foliage": "evergreen",
                               "tree_species": "Picea pungens"})
        self.assertEqual(et.drawn_words(got), "In 3D it is drawn as its kind, at "
                                              "the height given here.")

    def test_a_city_says_one_tree_by_its_name_and_by_its_words(self):
        """Edmonton writes *Chokecherry* for the purple one and for the plain,
        and a yard scanned before V5.39 holds those words alone."""
        trees = et.catalogue_trees()
        for botanical, common, sci in (
                ("Prunus virginiana Schubert", "Chokecherry", "Prunus virginiana Schubert"),
                ("Prunus virginiana", "Chokecherry", "Prunus virginiana Schubert"),
                ("Prunus padus commutata", "Mayday", "Prunus padus"),
                ("Prunus maackii", "Cherry, Amur", "Prunus maackii"),
                ("Salix pentandra", "Willow, Laurel Leaf", "Salix pentandra"),
                ("Aesculus glabra", "Ohio Buckeye", "Aesculus glabra"),
                ("Syringa reticulata", "Lilac, Japanese Tree", "Syringa reticulata"),
                ("Acer ginnala", "Maple, Amur", "Acer ginnala"),
                ("Sorbus aucaparia", "Mountain Ash, European", "Sorbus aucuparia"),
                ("Sorbus", "Mountain Ash", "Sorbus aucuparia"),
                ("Acer tataricum", "Maple, Tatarian", "Acer ginnala")):
            with self.subTest(botanical):
                got = city_trees.names_for({"common": common, "botanical": botanical,
                                            "genus": botanical.split()[0]}, trees)
                self.assertEqual(et.drawn_as(got)[0], sci)
                self.assertEqual(et.drawn_as({"label": got["label"],
                                              "tree_foliage": "deciduous"}),
                                 et.drawn_as(got))

    def test_a_tree_made_since_the_scan_is_known_by_its_label(self):
        """V5.39 wrote that a Mayday was nearest to a Pin Cherry, and a yard
        scanned then is a Mayday's now (V5.46). A label alone is not enough: a
        Colorado Spruce that is no blue one was said to be a White Spruce."""
        for label, like, sci in (
                ("Chokecherry", "Prunus pensylvanica", "Prunus virginiana Schubert"),
                ("Mayday", "Prunus pensylvanica", "Prunus padus"),
                ("Amur Cherry", "Prunus pensylvanica", "Prunus maackii"),
                ("Laurel Leaf Willow", "Salix amygdaloides", "Salix pentandra")):
            old = {"label": label, "tree_foliage": "deciduous", "tree_like": like}
            self.assertEqual(et.drawn_as(old), (sci, "named"))
            self.assertEqual(et.choice_of(old), sci)
        for label, like, leaves in (
                ("Colorado Spruce", "Picea glauca", "evergreen"),
                ("Black Cherry", "Prunus pensylvanica", "deciduous"),
                ("Chokecherry", "Ulmus americana", "deciduous")):
            self.assertEqual(et.drawn_as({"label": label, "tree_like": like,
                                          "tree_foliage": leaves}), (like, "kin"))
        known = {sci for sci, _name, _leaves in et.named_trees()}
        for rec in town_trees.trees():
            self.assertIn(rec.get("was_like", "Picea glauca"), known)


class TestTheAnswer(unittest.TestCase):
    """*What it is*, in a tree's form: what the list shows is what is drawn."""

    def test_a_tree_scanned_before_is_known_by_its_label(self):
        old = {"label": "Green Ash", "tree_foliage": "deciduous", "height_m": 9.0}
        self.assertEqual(et.choice_of(old), "Fraxinus pennsylvanica")
        props = dict(old)
        self.assertTrue(et.apply_choice(props, et.choice_of(old), height_m=8.0))
        self.assertEqual(props, dict(old, height_m=8.0,
                                     tree_species="Fraxinus pennsylvanica"))

    def test_only_its_height_changed_and_it_is_what_it_was(self):
        kin = {"label": "Manchurian Ash", "tree_foliage": "deciduous",
               "tree_like": "Fraxinus pennsylvanica", "height_m": 9.0}
        self.assertEqual(et.choice_of(kin), et.BROADLEAF)
        props = dict(kin)
        et.apply_choice(props, et.choice_of(kin), height_m=7.5)
        self.assertEqual(props, dict(kin, height_m=7.5))

    def test_a_name_keeps_the_citys_own_words_where_they_say_it(self):
        props = {"label": "Colorado Spruce", "tree_foliage": "evergreen"}
        et.apply_choice(props, "Picea pungens")
        self.assertEqual(props["label"], "Colorado Spruce")
        et.apply_choice(props, "Picea glauca")
        self.assertEqual((props["label"], props["tree_species"]),
                         ("White Spruce", "Picea glauca"))

    def test_an_answer_that_is_another_tree_forgets_the_name(self):
        for label, like in (("Green Ash", None), ("Manchurian Ash", "Fraxinus pennsylvanica")):
            for choice in (et.NOT_SURE, et.CONIFER):
                props = {"label": label, "tree_foliage": "deciduous"}
                if like:
                    props["tree_like"] = like
                else:
                    props["tree_species"] = "Fraxinus pennsylvanica"
                et.apply_choice(props, choice)
                self.assertEqual(props["label"], et.PLAIN_LABEL, (label, choice))
                self.assertNotIn("tree_species", props)
                self.assertNotIn("tree_like", props)
                self.assertEqual(et.choice_of(props), choice)
        named = {"label": "Silver Maple", "tree_foliage": "deciduous",
                 "tree_like": "Fraxinus pennsylvanica"}
        et.apply_choice(named, "Tilia cordata")
        self.assertEqual(named, {"label": "Littleleaf Linden", "tree_foliage": "deciduous",
                                 "tree_species": "Tilia cordata"})

    def test_every_answer_comes_back_as_it_was_given(self):
        for choice, _words in et.choices():
            props = {"label": "Tree", "height_m": 9.0}
            et.apply_choice(props, choice)
            self.assertEqual(et.choice_of(props), choice)
            again = dict(props)
            self.assertFalse(et.apply_choice(again, et.choice_of(props)), choice)


class TestTheScene(unittest.TestCase):
    def test_each_is_drawn_as_its_kind_at_the_size_it_was_measured(self):
        for rec in town_trees.trees():
            with self.subTest(rec["common_name"]):
                p = _drawn(tree_species=rec["scientific_name"], label="Here")
                self.assertEqual((p["common_name"], p["height_m"], p["canopy_m"]),
                                 ("Here", 9.0, 6.0))
                self.assertEqual(p["drawn_as"], "named")
                self.assertEqual(p["drawn"]["body"], tree_habit.BODY)
                self.assertTrue(p["existing"])
                self.assertEqual(p["color"], rec["leaf_color"])
        json.dumps(p)

    def test_one_that_is_near_to_it_and_one_that_only_its_label_names(self):
        kin = _drawn(tree_like="Fraxinus pennsylvanica", label="Black Ash",
                     tree_foliage="deciduous")
        self.assertEqual((kin["species"], kin["drawn_as"], kin["common_name"]),
                         ("fraxinus pennsylvanica", "kin", "Black Ash"))
        named = _drawn(label="Green Ash", tree_foliage="deciduous")
        self.assertEqual((named["species"], named["drawn_as"]),
                         ("fraxinus pennsylvanica", "named"))
        plain = _drawn(label="Silver Maple", tree_foliage="deciduous")
        self.assertEqual(plain["drawn_as"], "stand_in")

    def test_the_purple_chokecherry_is_not_the_wild_one(self):
        """One species in two looks: the shrub a person plants keeps the
        catalogue's, and the tree of the boulevards has its own (V5.46)."""
        from src.db import plants
        from src.scene_contract import _species_of
        tree = _drawn(label="Chokecherry", tree_foliage="deciduous")
        self.assertEqual((tree["species"], tree["drawn_as"]), ("prunus schubert", "named"))
        self.assertEqual(tree["spring_color"],
                         town_trees.record("Prunus virginiana Schubert")["spring_color"])
        wild = next(p for p in plants.get_all_plants()
                    if p["scientific_name"] == "Prunus virginiana")
        self.assertEqual(_species_of(wild), "prunus virginiana")
        self.assertNotEqual(tree["color"], wild["leaf_color"])

    def test_only_a_tree_that_is_no_green_in_summer_comes_out_in_another(self):
        for rec in town_trees.trees():
            with self.subTest(rec["common_name"]):
                p = _drawn(tree_species=rec["scientific_name"], label="Here")
                self.assertEqual(p.get("spring_color"), rec.get("spring_color"))
                red, green = (int(rec["leaf_color"][i:i + 2], 16) for i in (1, 3))
                if rec.get("spring_color"):
                    self.assertGreater(red, green)

    def test_each_turns_when_its_photographs_do(self):
        """On 21 September in Edmonton an ash is half gold, and a larch, a linden
        and a crabapple are green yet. A month on the ash is bare and those
        three are gold (V5.46, V5.50: until then every tree turned on one day)."""
        from datetime import datetime
        from src.scene_contract import build_scene
        def look(rec, month):
            yard = _project(_tree(tree_species=rec["scientific_name"], label="Here"))
            return build_scene(yard, wind=False, when=datetime(2025, month, 21, 13))["plants"][0]
        fall = {9: {}, 10: {}}
        for rec in town_trees.trees():
            for month, seen in fall.items():
                p = look(rec, month)
                self.assertEqual((p.get("turns_late"), p.get("falls_late")),
                                 (rec.get("turns_late"), rec.get("falls_late")), rec["common_name"])
                season = p.get("season") or {"look": "evergreen"}
                seen[rec["common_name"]] = season.get("t", season["look"])
        september, october = fall[9], fall[10]
        late = ("Siberian Larch", "Littleleaf Linden", "Swedish Columnar Aspen", "European Mountain Ash",
                "Crabapple (pink flowers)", "Crabapple (white flowers)")
        for name in late + ("Japanese Tree Lilac", "Mayday", "Laurel-leaf Willow"):
            self.assertEqual(september[name], "green", name)
        for name in ("Green Ash", "Amur Maple", "Amur Cherry", "Ohio Buckeye"):
            self.assertTrue(0.3 < september[name] < 0.7, (name, september[name]))
        self.assertLess(september["Schubert Chokecherry"], 0.2)          # purple still
        for name in late:
            self.assertEqual(october[name], 1.0, name)                   # all turned, and none down
        for name in ("Green Ash", "Japanese Tree Lilac", "Amur Maple", "Mayday"):
            self.assertEqual(october[name], "bare", name)

    def test_each_that_sheds_its_leaves_says_when_it_turns(self):
        """So that somebody looks at a new one's photographs by the day."""
        for rec in town_trees.trees():
            self.assertEqual("turns_late" in rec, "fall_color" in rec, rec["common_name"])

    def test_the_gate_asks_for_whole_days(self):
        from unittest import mock
        rec = town_trees.record("Sorbus aucuparia")
        for wrong in (0, 43, 2.5, "20", True):
            with self.subTest(wrong), mock.patch.object(
                    town_trees, "trees", return_value=(dict(rec, turns_late=wrong),)):
                self.assertEqual([f for f in town_trees.faults() if "turns_late" in f],
                                 ["town_trees.json: European Mountain Ash: turns_late is no "
                                  "whole number of days from 1 to 42"])

    def test_the_owners_yard_holds_one_of_each(self):
        """``docs/walks/the-trees-of-the-street.perma.geojson``: ``python
        tools/ground_walk.py`` writes it."""
        from src.project import load_project
        from src.scene_contract import _species_of, build_scene
        yard = load_project(str(WALKS / "the-trees-of-the-street.perma.geojson"))
        drawn = {p["species"] for p in build_scene(yard, wind=False)["plants"]}
        for tree in town_trees.trees():
            with self.subTest(tree["common_name"]):
                self.assertIn(_species_of(tree), drawn, "run python tools/ground_walk.py")

    def test_a_hybrids_x_is_no_epithet_and_a_record_may_name_its_look(self):
        from src.scene_contract import _species_of
        for name, key in (("Malus x adstringens", "malus adstringens"),
                          ("Malus × adstringens 'Thunderchild'", "malus adstringens"),
                          ("Picea pungens", "picea pungens"), ("Ulmus", ""), ("", "")):
            self.assertEqual(_species_of({"scientific_name": name}), key)
        self.assertEqual(_species_of({"scientific_name": "Prunus virginiana Schubert",
                                      "drawn_species": "Prunus schubert"}),
                         "prunus schubert")


class TestNothingElseGoesByIt(unittest.TestCase):
    """What a tree is called draws it, and changes no figure a person reads."""

    def test_its_shade_is_its_size_and_its_leaves(self):
        from src.shade import casters_from_project
        before = casters_from_project(_project(_tree(label="Green Ash",
                                                     tree_foliage="deciduous")))
        for props in ({"tree_species": "Fraxinus pennsylvanica"},
                      {"tree_like": "Ulmus americana"}):
            after = casters_from_project(_project(_tree(
                label="Green Ash", tree_foliage="deciduous", **props)))
            self.assertEqual(before, after)

    def test_no_page_says_another_thing_of_the_yard(self):
        """The score, the Overview, what the yard feeds and its hours are what
        they are for a tree nobody has named."""
        from src import permadesign_api as api
        from src.scene_contract import build_scene, standing_plants

        def said(**props):
            yard = api.Project.create("Yard", boundary=[
                (PIN[0] - 2e-4, PIN[1] - 2e-4), (PIN[0] - 2e-4, PIN[1] + 2e-4),
                (PIN[0] + 2e-4, PIN[1] + 2e-4), (PIN[0] + 2e-4, PIN[1] - 2e-4)])
            yard.place_plant(api.query_plants(query="yarrow")[0]["id"],
                             PIN[0] + 1e-4, PIN[1])
            yard.as_dict()["features"].append(
                _tree(tree_foliage="deciduous", **props))
            scene = build_scene(yard.as_dict(), wind=False)
            return [json.dumps(made, default=str, sort_keys=True) for made in (
                api.run_analysis(yard), api.yard_overview(yard),
                api.relationship_web(yard), api.reference_fidelity(yard))] + [
                    sum(1 for p in standing_plants(scene) if p.get("existing"))]

        plain = said(label="Somebody's tree")
        for rec in town_trees.trees():
            if rec["deciduous_evergreen"] == "deciduous":
                self.assertEqual(said(tree_species=rec["scientific_name"],
                                      label="Somebody's tree"), plain)

    def test_nobody_is_offered_one_to_plant(self):
        from src.db import plants
        for rec in town_trees.trees():
            found = plants.search_plants(query=rec["common_name"])
            self.assertEqual([p for p in found if p["scientific_name"]
                              == rec["scientific_name"]], [])


if __name__ == "__main__":
    unittest.main()
