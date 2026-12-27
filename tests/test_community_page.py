"""
tests/test_community_page.py — a community's page beside the list (F206, V3.09).

The owner wanted communities shown as plants are: in the frame beside the list,
with small photographs of the members, the description, and each member's page
a click away. The page is ``src/community_page.py``; the frame is
``src/species_flyout.py``; the list opens it (``polyculture_panel``).
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
_TMP = temp_db("community_page.db")
import src.db.plants as _plants_mod  # noqa: E402

try:
    from PyQt6.QtWidgets import QApplication, QToolButton, QWidget  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestCommunityPage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        _plants_mod.init_db()
        from src.db import polycultures
        rows = polycultures.get_all_polycultures(top_level_only=True)
        cls.community = next(polycultures.get_polyculture_by_id(r["id"])
                             for r in rows if r.get("id") is not None)

    def _species(self):
        return {int(m["plant_id"]) for m in self.community["members"]}

    def test_it_shows_the_name_the_facts_the_plants_and_the_description(self):
        from src.community_page import CommunityPage
        page = CommunityPage()
        self.addCleanup(page.close)
        page.show_community(self.community)
        self.assertEqual(page._name.text(), self.community["name"])
        self.assertRegex(page._facts.text(), r"^\d+ plants?")
        self.assertEqual(set(page._tiles), self._species())
        self.assertTrue(page._about.text())
        for pid, tile in page._tiles.items():
            # A photograph or, until one is cached, its flower: never an
            # empty box.
            self.assertFalse(tile.icon().isNull(), pid)
            self.assertTrue(tile.accessibleName())

    def test_the_pattern_card_waits_for_advanced_tools(self):
        """V3.21, RM-8: in the simple app the page is the name, what it is
        for, its plants and Place; the pattern card comes with Advanced on."""
        import html
        from src.community_page import CommunityPage, _description_html
        page = CommunityPage()
        self.addCleanup(page.close)
        page.show_community(self.community)
        plain = html.escape(self.community.get("description") or "")
        self.assertEqual(page._about.text(), plain.replace("\n", "<br>"))
        page.set_advanced_tools(True)
        card = page._about.text()
        self.assertEqual(card, _description_html(self.community, card=True))
        self.assertNotEqual(card, plain)
        page.set_advanced_tools(False)
        self.assertEqual(page._about.text(), plain.replace("\n", "<br>"))

    def test_a_member_opens_its_page_and_esc_closes(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtTest import QTest
        from src.community_page import CommunityPage
        page = CommunityPage()
        self.addCleanup(page.close)
        page.show_community(self.community)
        asked, closed = [], []
        page.member_requested.connect(asked.append)
        page.close_requested.connect(lambda: closed.append(True))
        pid, tile = next(iter(page._tiles.items()))
        tile.click()
        self.assertEqual(asked, [{"id": pid}])
        QTest.keyClick(page, Qt.Key.Key_Escape)
        self.assertEqual(closed, [True])

    def test_place_names_this_community(self):
        from src.community_page import CommunityPage
        page = CommunityPage()
        self.addCleanup(page.close)
        page.show_community(self.community)
        placed = []
        page.place_requested.connect(placed.append)
        page._place.click()
        self.assertEqual(placed, [self.community["id"]])

    def test_a_photograph_keeps_its_types_colour_as_a_frame(self):
        # The owner, V3.11: the colours "disappear with the plants that have
        # pictures. Maybe a simple thin border can remain".
        from unittest import mock
        from PyQt6.QtGui import QColor, QImage
        from src.community_page import TILE, CommunityPage
        from src.list_photos import FRAME
        from src.member_colors import plant_color
        from src.photo_tiles import photos
        photos()._scaled.clear()
        self.addCleanup(photos()._scaled.clear)
        photo = os.path.join(_TMP, "blue.png")
        img = QImage(240, 160, QImage.Format.Format_RGB32)
        img.fill(QColor("#0000ff"))
        img.save(photo)
        plant = {"id": 7, "plant_type": "Tree", "image_url": "http://x/7.jpg"}
        page = CommunityPage(plant_fn=lambda _pid: plant)
        self.addCleanup(page.close)
        with mock.patch("src.image_cache.get_cached_image",
                        return_value=photo):
            page.show_community({"name": "One", "members": [
                {"plant_id": 7, "common_name": "Aspen"}]})
            pix = page._tile_pixmap(7)
        out = pix.toImage()
        self.assertEqual((out.width(), out.height()),
                         (TILE.width(), TILE.height()))
        frame = QColor(plant_color(plant)).name()
        self.assertEqual(out.pixelColor(TILE.width() // 2, 0).name(), frame)
        self.assertEqual(out.pixelColor(TILE.width() - 1,
                                        TILE.height() // 2).name(), frame)
        self.assertEqual(out.pixelColor(FRAME + 4, FRAME + 4).name(), "#0000ff")
        self.assertEqual(out.pixelColor(TILE.width() // 2,
                                        TILE.height() // 2).name(), "#0000ff")

    def test_a_photograph_that_lands_is_drawn(self):
        """Its page opens beside a list that has just asked for the same
        photographs; until V5.10 it asked again for its own, and stood in
        blocks of colour while they came."""
        from unittest import mock
        from src.community_page import CommunityPage
        from src.photo_tiles import light, photos
        page = CommunityPage()
        self.addCleanup(page.close)
        page.show_community(self.community)
        pid = next(iter(page._tiles))
        url = light(page._row_of[pid]["image_url"])
        with mock.patch.object(page, "_tile_pixmap",
                               wraps=page._tile_pixmap) as drawn:
            photos().landed.emit("https://x/another.jpg")
            self.assertEqual(drawn.call_count, 0)
            photos().landed.emit(url)
            drawn.assert_called_once_with(pid)

    def test_a_name_wraps_to_two_lines_before_it_is_cut(self):
        from src.list_photos import two_lines

        class _Metrics:                     # 8 px a character, for certainty
            def horizontalAdvance(self, text):
                return 8 * len(text)

            def elidedText(self, text, _mode, width):
                if 8 * len(text) <= width:
                    return text
                return text[:width // 8 - 1] + "…"

        m = _Metrics()
        self.assertEqual(two_lines("Yarrow", m, 96), "Yarrow")
        self.assertEqual(two_lines("Northern Bedstraw", m, 96),
                         "Northern\nBedstraw")
        self.assertEqual(two_lines("Western Spotted Coralroot", m, 96),
                         "Western\nSpotted Cor…")
        self.assertEqual(two_lines("Chokecherryblossoms", m, 96),
                         "Chokecherry…")

    def test_the_frame_drops_into_a_plant_and_back(self):
        from src.community_flyout import CommunityFlyout as SpeciesFlyout
        holder = QWidget()
        self.addCleanup(holder.close)
        anchor = QWidget(holder)
        holder.resize(1000, 700)
        anchor.resize(1000, 700)
        holder.show()
        fly = SpeciesFlyout(holder, anchor)
        fly.show_community(self.community)
        self.assertTrue(fly.community.isVisible())
        self.assertFalse(fly.page.isVisible())
        self.assertTrue(fly.showing_community())
        pid = next(iter(self._species()))
        fly._open_member({"id": pid})
        self.assertTrue(fly.page.isVisible())
        self.assertFalse(fly.community.isVisible())
        self.assertTrue(fly._back.isVisible())
        self.assertIn(self.community["name"], fly._back.text())
        self.assertEqual(fly.page.shown_id(), pid)
        fly.back_to_community()
        self.assertTrue(fly.community.isVisible())
        self.assertFalse(fly._back.isVisible())
        # A plant opened from the plant list has no way back to a community.
        fly.show_plant({"id": pid})
        self.assertFalse(fly._back.isVisible())
        self.assertFalse(fly.showing_community())


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestTheListOpensIt(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        _plants_mod.init_db()

    def _first_community(self, panel):
        tree = panel.polyculture_tree
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QTreeWidgetItemIterator
        it = QTreeWidgetItemIterator(tree)
        while it.value() is not None:
            item = it.value()
            if item.data(0, Qt.ItemDataRole.UserRole) is not None:
                return item
            it += 1
        self.fail("no community in the list")

    def test_choosing_opens_the_page_even_while_placing(self):
        """V3.60: the owner clicked communities after placing one and saw no
        page; a click only re-aimed the placing. A click is looking now."""
        from src.polyculture_panel import PolyculturePanel
        panel = PolyculturePanel()
        self.addCleanup(panel.close)
        item = self._first_community(panel)
        index = panel.polyculture_tree.indexFromItem(item)
        asked = []
        panel.page_requested.connect(asked.append)
        panel._on_list_choose(index)
        self.assertEqual(len(asked), 1)
        panel._armed = True
        panel._on_list_choose(index)
        self.assertEqual(len(asked), 2, "no page while placing")

    def test_with_the_page_beside_it_the_list_keeps_its_height(self):
        # V3.11: the card under the list repeated the page and squeezed the
        # list to a few rows. With the page, only the name and Place stay.
        from src.polyculture_panel import _TREE_EXPANDED_MAX, PolyculturePanel
        panel = PolyculturePanel()
        self.addCleanup(panel.close)
        panel.set_details_in_page(True)
        item = self._first_community(panel)
        panel.polyculture_tree.setCurrentItem(item)
        self.assertEqual(panel.polyculture_tree.maximumHeight(),
                         _TREE_EXPANDED_MAX)
        self.assertFalse(panel._community_header_row.isHidden())
        self.assertTrue(panel._place_btn.subject)
        self.assertTrue(panel.detail_text.isHidden())
        self.assertTrue(panel._members_label.isHidden())
        # Without the page (the panel on its own) the card is still drawn.
        alone = PolyculturePanel()
        self.addCleanup(alone.close)
        alone.polyculture_tree.setCurrentItem(self._first_community(alone))
        self.assertLess(alone.polyculture_tree.maximumHeight(),
                        _TREE_EXPANDED_MAX)
        self.assertFalse(alone._members_label.isHidden())


if __name__ == "__main__":
    unittest.main()
