"""
tests/test_pdf_colours.py — the PDF's drawings of the beds in colour, with a
key (V3.85, F287).

The tester (V3.69, item 19): "there ought to be an option to have each species
show a different colour with a legend, or even have the type colour for the
plants show." The PDF filled every plant the same pale green. These hold the
colours (by type, a person's own colour winning, as on the map; by species, the
most numerous nine and the rest grey, said), that every number stays readable
on its fill, and that the exported page follows the map legend's choice.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import printed, qapp, section, temp_db  # noqa: E402
from src import member_colors  # noqa: E402
from src import planting_map as pm  # noqa: E402

ROWS = {
    1: {"id": 1, "common_name": "Aster", "plant_type": "wildflower"},
    2: {"id": 2, "common_name": "Rose", "plant_type": "shrub"},
    3: {"id": 3, "common_name": "Sedge", "plant_type": "sedge",
        "marker_color": "#ff8800"},
}


def _key(*ids):
    return [pm.MapKeyEntry(number=i, plant_id=i, common_name=ROWS[i]
                           ["common_name"], scientific_name="",
                           plant_type=ROWS[i]["plant_type"], qty=1,
                           spacing_m=0.3) for i in ids]


def _spots(counts):
    out = []
    for pid, n in counts.items():
        out += [pm.MapPlacement(number=pid, plant_id=pid, common_name="",
                                x_m=float(k), y_m=0.0) for k in range(n)]
    return out


class ByType(unittest.TestCase):
    def test_each_kind_in_its_type_colour_and_a_persons_own_wins(self):
        colours, key, note = pm.colours_for(_key(1, 2, 3), _spots({1: 2}),
                                            ROWS.get, "type")
        self.assertEqual(colours[1], member_colors.TYPE_COLORS["wildflower"])
        self.assertEqual(colours[2], member_colors.TYPE_COLORS["shrub"])
        self.assertEqual(colours[3], "#ff8800")
        self.assertEqual(dict(key), {
            "Wildflowers": member_colors.TYPE_COLORS["wildflower"],
            "Shrubs": member_colors.TYPE_COLORS["shrub"]})
        self.assertIn("colour of its own", note)


class BySpecies(unittest.TestCase):
    def test_the_most_numerous_have_a_colour_and_the_rest_grey(self):
        rows = {i: {"id": i, "common_name": f"K{i}",
                    "plant_type": "wildflower"} for i in range(1, 13)}
        key = [pm.MapKeyEntry(number=i, plant_id=i, common_name=f"K{i}",
                              scientific_name="", plant_type="wildflower",
                              qty=1, spacing_m=0.3) for i in range(1, 13)]
        counts = {i: (20 - i) for i in range(1, 13)}       # 1 is the most
        colours, type_key, note = pm.colours_for(key, _spots(counts),
                                                 rows.get, "species")
        self.assertEqual(type_key, [])
        coloured = [i for i in range(1, 13) if colours[i] != pm.OTHER_GREY]
        self.assertEqual(coloured, list(range(1, 10)))
        self.assertEqual(len({colours[i] for i in coloured}), 9)
        self.assertIn("other 3 are grey", note)

    def test_a_small_design_has_no_note(self):
        _c, _k, note = pm.colours_for(_key(1, 2), _spots({1: 1, 2: 1}),
                                      ROWS.get, "species")
        self.assertEqual(note, "")


try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheNumbersStayReadable(unittest.TestCase):
    def test_a_number_reads_on_every_fill(self):
        """Its plant is drawn pale (V5.11), so the number is always ink: until
        then the fill was the colour itself and the number black or white,
        whichever read better, which on some was 3:1."""
        from src import pdf_places
        from src.pdf_sheet import INK

        def contrast(a, b):
            def lum(h):
                h = h.lstrip("#")
                cs = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
                cs = [c / 12.92 if c <= 0.03928 else ((c + .055) / 1.055) ** 2.4
                      for c in cs]
                return .2126 * cs[0] + .7152 * cs[1] + .0722 * cs[2]
            la, lb = sorted((lum(a), lum(b)), reverse=True)
            return (la + .05) / (lb + .05)
        fills = (list(member_colors.TYPE_COLORS.values())
                 + list(pm.SPECIES_PALETTE) + [pm.OTHER_GREY]
                 + ["#000000", "#1a237e", "not a colour"])
        for fill in fills:
            self.assertGreaterEqual(
                contrast(pdf_places.pale(fill).name(), INK), 4.5, fill)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheExportedPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        temp_db(prefix="pdf_colours_")
        from src.db.plants import init_db
        init_db()
        from src.onboarding import build_example_project
        from src.project_store import ProjectStore
        cls.project, _missing = build_example_project()
        cls.placed = ProjectStore(cls.project).placed_plants

    def _beds(self, mode):
        from unittest import mock
        from src import pdf_export
        with mock.patch.object(pdf_export, "_legend_plants",
                               return_value=mode):
            return section(printed(self.project, self.placed),
                           "Where each plant goes")

    def test_by_type_the_kinds_are_keyed(self):
        text = self._beds("type")
        self.assertIn("Wildflowers", text)
        self.assertIn("Shrubs", text)

    def test_by_species_it_says_which_have_a_colour(self):
        text = self._beds("species")
        self.assertIn("most numerous kinds have a colour each", text)
        self.assertNotIn("Wildflowers", text)

    def test_the_map_builds_its_colours_for_both(self):
        for mode in ("type", "species"):
            m = pm.build_planting_map(self.placed, self.project,
                                      colour_by=mode)
            self.assertEqual(m.colour_by, mode)
            self.assertTrue(all(p.color for p in m.placements))
            self.assertTrue(all(e.color for e in m.key))


if __name__ == "__main__":
    unittest.main()
