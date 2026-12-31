"""
tests/test_design_plants.py — a saved design keeps its plants through an
update, and on another computer (V4.79, F392).

A design stores each plant's row number, and a catalogue refresh numbers every
row afresh. Until V4.79 nothing put the two back together: after an update each
plant kept its name on the map and lost its species, and every count, score,
bloom and 3D body with it.
"""

from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from tests._support import temp_db

NAMES = ("Balsam Poplar", "Boreal Yarrow", "Wild Bergamot", "Saskatoon Berry")

#: ``{a name a release used: the name now}``.
WAS = {
    "Bee Balm (Wild Bergamot)": "Wild Bergamot",
    "Boreale Oxytropis": "Boreal Oxytropis",
    "False Dragonhead": "Ledingham's False Dragonhead",
    "Green Milkweed": "Oval-leaf Milkweed",
    "Lyalls Penstemon": "Lyall's Penstemon",
    "Marsh Hedge Nettle (Marsh Woundwort)": "Marsh Hedge Nettle",
    "Old Man's Whiskers (Prairie Smoke)": "Three Flowered Avens (Prairie Smoke, Old Man's Whiskers)",
    "Pink Spirea (Rose Meadowsweet)": "Meadowsweet",
    "Prairie Cinquefoil (Tall Cinquefoil)": "Tall Cinquefoil",
    "Prairie Smoke": "Three Flowered Avens (Prairie Smoke, Old Man's Whiskers)",
    "Rosy Pussytoes (Littleleaf Pussytoes)": "Littleleaf Pussytoes",
    "Shooting Star": "Saline Shooting Star",
    "Slender Nettle": "Stinging Nettle",
    "Sweet Broom (Alpine Sweetvetch)": "Alpine Hedysarum (Bear Root)",
    "Valerian": "Sitka Valerian",
    "White Camas": "Mountain Death Camas (White Camas)",
    "Yarrow": "Boreal Yarrow",
    "Yellow Pucoon": "Yellow Puccoon",
}


def _refresh_the_catalogue() -> None:
    """What the first launch after an update does when the schema has moved."""
    from src.db import plants as db
    conn = sqlite3.connect(db._DB_PATH)
    conn.execute("UPDATE _schema_version SET version = version - 1")
    conn.commit()
    conn.close()
    db.init_db()


class ThroughAnUpdate(unittest.TestCase):
    def setUp(self):
        temp_db()
        from src.permadesign_api import Project, query_plants
        self.by_name = {r["common_name"]: r for r in query_plants()}
        proj = Project.create("yard", site_config={"latitude": 53.5, "longitude": -113.5})
        for i, name in enumerate(NAMES):
            proj.place_plant(self.by_name[name]["id"], 53.5, -113.5 + i * 1e-4)
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = str(Path(self._tmp.name) / "yard.perma.geojson")
        proj.save(self.path)

    def _file(self) -> dict:
        return json.loads(Path(self.path).read_text(encoding="utf-8"))

    def test_every_plant_is_still_itself(self):
        from src.db.plants import get_plant
        from src.permadesign_api import Project, run_analysis
        before = run_analysis(Project.load(self.path))["habitat_score"]
        old = [f["properties"]["plant_id"] for f in self._file()["features"]
               if f["properties"].get("element_type") == "plant"]
        _refresh_the_catalogue()
        self.assertEqual([get_plant(i) for i in old], [None] * len(NAMES),
                         "the refresh no longer renumbers: this test proves nothing")
        proj = Project.load(self.path)
        self.assertEqual([p["common_name"] for p in proj.placed_plants], list(NAMES))
        self.assertEqual([get_plant(p["plant_id"])["common_name"] for p in proj.placed_plants], list(NAMES))
        after = run_analysis(proj)["habitat_score"]
        self.assertGreater(after["total"], 0)
        self.assertEqual((after["total"], after["n_species"]), (before["total"], before["n_species"]))

    def test_another_computers_number_is_not_another_plant(self):
        from src import design_plants
        from src.db.plants import get_plant
        from src.project import load_project
        data = self._file()
        plants = [f["properties"] for f in data["features"] if f["properties"].get("element_type") == "plant"]
        plants[0]["plant_id"], plants[1]["plant_id"] = plants[1]["plant_id"], plants[0]["plant_id"]
        plants[2]["common_name"] = "A Plant of a Later Edition"
        Path(self.path).write_text(json.dumps(data), encoding="utf-8")
        with self.assertLogs(design_plants._log, "WARNING") as log:
            got = [f["properties"] for f in load_project(self.path)["features"]
                   if f["properties"].get("element_type") == "plant"]
        self.assertEqual([get_plant(p["plant_id"])["common_name"] for p in got[:2]], list(NAMES[:2]))
        self.assertEqual((got[2]["common_name"], got[2]["plant_id"]), ("A Plant of a Later Edition", 0))
        self.assertIsNone(get_plant(0))
        self.assertIn("A Plant of a Later Edition", log.output[0])

    def test_a_plant_renamed_or_merged_since_is_found(self):
        """Every name any release gave a plant the catalogue still has, and
        the name it has now; from the lists of twenty-six releases."""
        from src import design_plants
        from src.db.plants import get_plant
        old = {f["properties"]["common_name"]: f["properties"] for f in (
            {"properties": {"element_type": "plant", "plant_id": 1, "common_name": name}} for name in WAS)}
        self.assertEqual(design_plants.repoint({"features": [{"properties": p} for p in old.values()]}), [])
        for was, now in WAS.items():
            with self.subTest(was=was):
                self.assertEqual(old[was]["common_name"], now)
                self.assertEqual(get_plant(old[was]["plant_id"])["common_name"], now)

    def test_every_name_recorded_as_changed_leads_somewhere(self):
        from src import design_plants
        species = {design_plants._key(design_plants.binomial(r["scientific_name"]))
                   for r in self.by_name.values()}
        former = design_plants._former_names()
        self.assertGreaterEqual(len(former), len(WAS))
        self.assertEqual({k: v for k, v in former.items() if v not in species}, {})

    def test_a_plant_taken_out_is_not_swapped_for_another(self):
        """The record of a removal names another to plant instead. A person who
        planted the first did not plant the second."""
        from src import design_plants
        data = {"features": [{"properties": {"element_type": "plant", "plant_id": 1,
                                             "common_name": "Black-eyed Susan"}}]}
        with self.assertLogs(design_plants._log, "WARNING"):
            self.assertEqual(design_plants.repoint(data), ["Black-eyed Susan"])
        self.assertEqual(data["features"][0]["properties"],
                         {"element_type": "plant", "plant_id": 0, "common_name": "Black-eyed Susan"})

    def test_what_is_not_a_plant_or_has_no_name_is_left(self):
        from src import design_plants
        data = {"features": [{"properties": {"element_type": "bed", "plant_id": 9}},
                             {"properties": {"element_type": "plant", "plant_id": 9}},
                             {"properties": None}]}
        want = json.loads(json.dumps(data))
        self.assertEqual(design_plants.repoint(data), [])
        self.assertEqual(data, want)

    def test_two_kinds_taken_out_are_two_kinds(self):
        """Both are number 0 in the design, and what went by number listed
        "Goodland Apple ×5" for three cherries and two apples (V5.11)."""
        from src.order_file import build_order_lines
        from src.planting_map import build_planting_map
        from src.planting_plan import build_planting_plan
        placed = [{"plant_id": 0, "common_name": name, "lat": 53.5 + n * 1e-5, "lng": -113.5}
                  for n, name in enumerate(["Evans Cherry"] * 3 + ["Goodland Apple"] * 2)]
        want = [("Evans Cherry", 3), ("Goodland Apple", 2)]
        plan = build_planting_plan(placed)
        self.assertEqual([(i.common_name, i.qty) for i in plan.items], want)
        for given in (plan, None):
            pmap = build_planting_map(placed, plan=given)
            self.assertEqual([(e.common_name, e.qty) for e in pmap.key], want)
            self.assertEqual([p.number for p in pmap.placements], [1, 1, 1, 2, 2])
        self.assertEqual([(o.common_name, o.qty) for o in build_order_lines(placed)], want)
        self.assertEqual({p["plant_id"] for p in placed}, {0}, "the design itself is as it was")


class WithNoCatalogue(unittest.TestCase):
    def test_a_file_read_by_itself_is_left_as_it_is(self):
        from unittest import mock
        from src import design_plants
        data = {"features": [{"properties": {"element_type": "plant", "plant_id": 7, "common_name": "Boreal Yarrow"}}]}
        with mock.patch.object(design_plants, "_catalogue", return_value={}):
            self.assertEqual(design_plants.repoint(data), [])
        self.assertEqual(data["features"][0]["properties"]["plant_id"], 7)


class ARenameLeavesATrail(unittest.TestCase):
    def test_a_second_rename_keeps_the_first_name(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest import mock
        from scripts import rename_common_name as script
        rows = [{"scientific_name": "Aster novus", "common_name": "One"}]
        with mock.patch.object(script, "_load", lambda f: rows if f == "plants" else []), \
                mock.patch.object(script, "_save", lambda f, d: None), redirect_stdout(StringIO()):
            for old, new in (("One", "Two"), ("Two", "Three")):
                script.apply({"clash": [], "plant_file": "plants", "scientific": "Aster novus",
                              "old": old, "new": new}, "a reason")
        self.assertEqual((rows[0]["common_name"], rows[0]["common_renamed_from"]), ("Three", ["One", "Two"]))


if __name__ == "__main__":
    unittest.main()
