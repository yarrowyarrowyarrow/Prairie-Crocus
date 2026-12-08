"""
tests/test_building_flow.py — the offline building pack, as *Scan this area*
reads it (V1.66; through ``scan_sources.map_items`` since V3.96).

The per-design import that read the pack went with its button in V3.96 (the
scan does both imports), so what is held here is the scan's own read of it:
the pack first when it covers the box, the map tiles otherwise. Headless: the
building DB is redirected to a temp file (never the person's
``buildings.db``). The QThread download path (``building_flow.
start_building_download``) needs Qt and is covered manually.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import building_store, scan_sources  # noqa: E402
from src import osm_features as osm  # noqa: E402
from src.building_store import BuildingStore  # noqa: E402

_BUILDING_WAY = {
    "type": "way", "tags": {"building": "house", "building:levels": "2"},
    "geometry": [{"lat": 53.5000, "lon": -113.5000},
                 {"lat": 53.5000, "lon": -113.4994},
                 {"lat": 53.5004, "lon": -113.4994},
                 {"lat": 53.5004, "lon": -113.5000},
                 {"lat": 53.5000, "lon": -113.5000}]}
_BBOX = {"south": 53.49, "north": 53.51, "west": -113.51, "east": -113.49}
_TILES = {"buildings": [{"kind": "building", "from": "the tiles"}],
          "roads": [{"kind": "road"}], "bridges": []}


def _read(bbox):
    """The scan's map read with the real pack and stand-in tiles."""
    return scan_sources.map_items(
        bbox, why=[], tiles=lambda b, why=None: _TILES,
        overpass=lambda b, why=None: None)


class TheScanReadsThePack(unittest.TestCase):

    def setUp(self):
        self._tmp = os.path.join(tempfile.mkdtemp(), "buildings.db")
        self._orig = building_store._db_path
        building_store._db_path = lambda: self._tmp

    def tearDown(self):
        building_store._db_path = self._orig

    def _fill(self):
        store = BuildingStore()
        store.add_buildings(osm.parse_elements({"elements": [_BUILDING_WAY]}))
        store.mark_complete("test", 1)

    def test_no_pack_reads_the_tiles(self):
        got = _read(_BBOX)
        self.assertEqual(got["from"], scan_sources.FROM_TILES)

    def test_a_pack_over_the_box_is_read_first_with_the_tiles_streets(self):
        self._fill()
        got = _read(_BBOX)
        self.assertEqual(got["from"], scan_sources.FROM_PACK)
        self.assertEqual([b["kind"] for b in got["buildings"]], ["building"])
        self.assertEqual(got["buildings"][0]["height_m"], 6.0)   # 2 storeys
        self.assertEqual(got["roads"], [{"kind": "road"}])

    def test_a_pack_elsewhere_reads_the_tiles(self):
        self._fill()
        far = {"south": 51.0, "north": 51.01, "west": -114.0, "east": -113.99}
        self.assertEqual(_read(far)["from"], scan_sources.FROM_TILES)


if __name__ == "__main__":
    unittest.main()
