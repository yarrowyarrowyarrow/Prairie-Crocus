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

    def test_a_plant_renamed_since_is_found(self):
        from src import design_plants
        from src.db.plants import get_plant
        rows = json.loads((Path(__file__).resolve().parents[1] / "data" / "plants_master.json")
                          .read_text(encoding="utf-8"))
        renamed = {r["common_renamed_from"]: r["common_name"] for r in rows if r.get("common_renamed_from")}
        self.assertTrue(renamed, "no plant says what it was called before")
        data = {"features": [{"properties": {"element_type": "plant", "plant_id": 1, "common_name": old}}
                             for old in renamed]}
        self.assertEqual(design_plants.repoint(data), [])
        for f, now in zip(data["features"], renamed.values()):
            self.assertEqual(f["properties"]["common_name"], now)
            self.assertEqual(get_plant(f["properties"]["plant_id"])["common_name"], now)

    def test_what_is_not_a_plant_or_has_no_name_is_left(self):
        from src import design_plants
        data = {"features": [{"properties": {"element_type": "bed", "plant_id": 9}},
                             {"properties": {"element_type": "plant", "plant_id": 9}},
                             {"properties": None}]}
        want = json.loads(json.dumps(data))
        self.assertEqual(design_plants.repoint(data), [])
        self.assertEqual(data, want)


class WithNoCatalogue(unittest.TestCase):
    def test_a_file_read_by_itself_is_left_as_it_is(self):
        from unittest import mock
        from src import design_plants
        data = {"features": [{"properties": {"element_type": "plant", "plant_id": 7, "common_name": "Boreal Yarrow"}}]}
        with mock.patch.object(design_plants, "_catalogue", return_value={}):
            self.assertEqual(design_plants.repoint(data), [])
        self.assertEqual(data["features"][0]["properties"]["plant_id"], 7)


if __name__ == "__main__":
    unittest.main()
