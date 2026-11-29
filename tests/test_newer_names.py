"""
tests/test_newer_names.py — the newer scientific name beside the familiar one
(V3.79; the owner's answer to the V3.77 decisions: keep the familiar names and
show the newer as a synonym on the plant page).
"""

import os
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

_TMP = tempfile.mkdtemp(prefix="permadesign_newer_names_")
import src.db.plants as _plants_mod  # noqa: E402
_plants_mod._DATA_DIR = _TMP
_plants_mod._DB_PATH = os.path.join(_TMP, "newer.db")

from src import newer_names as N  # noqa: E402
from src.data_quality import KNOWN_NOMENCLATURE  # noqa: E402


class TheTableIsTheGatesList(unittest.TestCase):

    def test_every_allowed_name_is_shown_or_says_why_not(self):
        self.assertEqual(set(N.NEWER) | set(N.NOT_SHOWN),
                         set(KNOWN_NOMENCLATURE))
        self.assertFalse(set(N.NEWER) & set(N.NOT_SHOWN))
        self.assertEqual(len(N.NEWER), 16)

    def test_each_newer_name_is_the_one_the_gate_records(self):
        """The gate's reason says "VASCAN: <name>" (or an abbreviated genus,
        "S. lanceolatum subsp. hesperium"): the same name, not retyped."""
        for familiar, newer in N.NEWER.items():
            reason = KNOWN_NOMENCLATURE[familiar]
            genus, rest = newer.split(" ", 1)
            self.assertTrue(newer in reason or f"{genus[0]}. {rest}" in reason,
                            (familiar, newer, reason))

    def test_the_words(self):
        self.assertEqual(N.words("Galium boreale"),
                         "Newer name: Trichogalium boreale")
        self.assertEqual(N.words("Spiraea betulifolia"), "")
        self.assertEqual(N.words("Monarda fistulosa"), "")


class ThePlantPageShowsIt(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        _plants_mod.init_db()
        conn = _plants_mod.get_connection()
        cls.pid = conn.execute("SELECT id FROM plants WHERE scientific_name = "
                               "'Galium boreale'").fetchone()[0]
        cls.other = conn.execute("SELECT id FROM plants WHERE scientific_name "
                                 "= 'Monarda fistulosa'").fetchone()[0]
        conn.close()

    def test_the_entry_carries_it(self):
        from src.plant_directory import species_entry
        self.assertEqual(species_entry(self.pid)["newer_name"],
                         "Trichogalium boreale")
        self.assertEqual(species_entry(self.other)["newer_name"], "")

    def test_the_website_says_it(self):
        """The species page's header; the maps under it need a whole site's
        model, so they are stood in for."""
        from unittest import mock
        from src import static_site_species as S
        from src.plant_directory import species_entry
        with mock.patch.object(S, "occurrence_map", lambda *a: ""), \
                mock.patch.object(S, "range_section", lambda *a: ""), \
                mock.patch.object(S, "_facts_table", lambda *a: ""), \
                mock.patch.object(S, "_wildlife_section", lambda *a: ""):
            html = S.render_species(species_entry(self.pid), {}, {})
        self.assertIn('<p class="sci">Newer name: Trichogalium boreale</p>',
                      html)

    def test_the_desktop_page_says_it(self):
        try:
            from PyQt6.QtWidgets import QApplication
        except ImportError:                                # pragma: no cover
            self.skipTest("PyQt6 not installed in this env")
        self._app = QApplication.instance() or QApplication(["sp-newer"])
        from src.species_page import SpeciesPage
        page = SpeciesPage()
        self.addCleanup(page.deleteLater)
        page.show_plant({"id": self.pid})
        self.assertIn("Newer name: Trichogalium boreale", page._sci.text())
        page.show_plant({"id": self.other})
        self.assertNotIn("Newer name", page._sci.text())


if __name__ == "__main__":
    unittest.main()
