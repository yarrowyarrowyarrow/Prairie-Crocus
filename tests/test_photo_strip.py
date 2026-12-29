"""
tests/test_photo_strip.py — a plant's photographs on its page (V3.35, F251):
the first large, the rest as thumbnails, each with its own credit.
"""

import os
import shutil
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import qapp, temp_db, windows_opened  # noqa: E402
_TMP = temp_db()
import src.db.plants as _plants  # noqa: E402

try:
    from PyQt6.QtGui import QColor, QImage
    from PyQt6.QtWidgets import QPushButton, QToolButton
    _HAVE_QT = True
except Exception:                                          # noqa: BLE001
    _HAVE_QT = False

OPEN = "https://inaturalist-open-data.s3.amazonaws.com/photos"


def tearDownModule():
    shutil.rmtree(_TMP, ignore_errors=True)


def _app():
    return qapp()


def _image(name: str, colour: str, size=(80, 60)) -> str:
    """A local photograph: the cache returns a local path as it is."""
    path = os.path.join(_TMP, name)
    img = QImage(*size, QImage.Format.Format_RGB32)
    img.fill(QColor(colour))
    img.save(path)
    return path


def _photos():
    return [
        {"url": _image("a.png", "#c04040"), "slot": "flower",
         "attribution": "(c) Ann, some rights reserved (CC BY)",
         "license": "cc-by"},
        {"url": _image("b.png", "#40c040"), "slot": "habit",
         "attribution": "(c) Bo, some rights reserved (CC BY-SA)",
         "license": "cc-by-sa"},
        {"url": _image("c.png", "#4040c0"), "slot": "fruit",
         "attribution": "no rights reserved, uploaded by Cy", "license": "cc0"},
    ]


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheStrip(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = _app()

    def _strip(self, photos, **kw):
        from src.photo_strip import PhotoStrip
        strip = PhotoStrip(photos, "Woods' Rose", **kw)
        self.addCleanup(strip.deleteLater)
        return strip

    def test_the_first_large_the_rest_as_named_thumbnails(self):
        strip = self._strip(_photos())
        thumbs = strip.findChildren(QToolButton)
        self.assertEqual(len(thumbs), 3)
        self.assertEqual(thumbs[1].accessibleName(),
                         "Photo 2 of 3: the whole plant. (c) Bo, some rights "
                         "reserved (CC BY-SA)")
        self.assertTrue(thumbs[0].isChecked())
        self.assertFalse(strip._big.pixmap().isNull())
        self.assertIn("Ann", strip._credit.text())
        for thumb in thumbs:
            self.assertGreaterEqual(min(thumb.width(), thumb.height()), 24)

    def test_choosing_one_shows_it_with_its_own_credit(self):
        chosen = []
        strip = self._strip(_photos(), on_select=chosen.append)
        strip.findChildren(QToolButton)[2].click()
        self.assertEqual(chosen, [2])
        self.assertEqual(strip.selected(), 2)
        self.assertIn("Cy", strip._credit.text())
        self.assertNotIn("Ann", strip._credit.text())
        self.assertIn("in fruit", strip._big.accessibleName().replace(
            "fruit or seed", "in fruit"))

    def test_one_photo_has_no_thumbnails_and_none_says_so(self):
        self.assertEqual(self._strip(_photos()[:1]).findChildren(QToolButton), [])
        empty = self._strip([])
        self.assertEqual(empty._big.text(), "No photo yet.")
        self.assertFalse(empty._credit.isVisibleTo(empty))

    def test_a_credit_links_to_the_photo_on_inaturalist(self):
        photo = {"url": f"{OPEN}/123/medium.jpg", "slot": "flower",
                 "attribution": "(c) Di, some rights reserved (CC BY)",
                 "license": "cc-by"}
        strip = self._strip([photo])
        self.assertIn('href="https://www.inaturalist.org/photos/123"',
                      strip._credit.text())
        self.assertIn("not downloaded yet", strip._big.text())


    def test_a_lists_lighter_copy_stands_in_until_its_own_comes(self):
        """A page is opened from a row that has the photograph, and said beside
        it that it was not downloaded yet (V5.10, before it shipped)."""
        whole = f"{OPEN}/123/medium.jpg"
        photo = {"url": whole, "slot": "flower", "license": "cc-by",
                 "attribution": "(c) Di, some rights reserved (CC BY)"}
        small, large = _image("small.png", "#40c040"), _image("l.png", "#c04040")
        here = {whole.replace("medium", "small"): small}
        with mock.patch("src.image_cache.get_cached_image",
                        side_effect=here.get), \
                mock.patch("src.image_cache.fetches.ask") as asked:
            strip = self._strip([photo])
            self.assertEqual(strip._big.pixmap().toImage().pixelColor(
                20, 20).name(), "#40c040")
            self.assertEqual(asked.call_args.args[0], whole)
            here[whole] = large
            strip.photo_ready.emit(whole)
            self.assertEqual(strip._big.pixmap().toImage().pixelColor(
                20, 20).name(), "#c04040")


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class ThePage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = _app()
        _plants.init_db()

    def _page(self, photos):
        """Saskatoon Berry's page, with these photographs, and its row."""
        from src.plant_directory import species_entry
        from src.species_page import SpeciesPage
        row = next(r for r in _plants.search_plants(query="saskatoon")
                   if r["common_name"] == "Saskatoon Berry")
        page = SpeciesPage(entry_fn=lambda pid: dict(species_entry(pid),
                                                     photos=photos))
        self.addCleanup(page.deleteLater)
        page.resize(400, 700)
        page.show_plant(row)
        return page, row

    def test_the_page_shows_the_strip_and_keeps_the_choice(self):
        from src.photo_strip import PhotoStrip
        page, _row = self._page(_photos())
        page.findChildren(PhotoStrip)[0].findChildren(QToolButton)[1].click()
        page.findChild(QPushButton, "speciesPageFold_animals").click()
        strips = page.findChildren(PhotoStrip)       # the page, drawn again
        self.assertEqual([s.selected() for s in strips], [1],
                         "the photo chosen is still the one shown")

    def test_the_page_beside_the_3d_is_whole(self):
        """F489 (V5.13): 300 px wide there, with a photograph of 320 on it, it
        was cut off at its right edge, line by line, and so was its button."""
        from PyQt6.QtWidgets import QLabel, QScrollArea
        from src.photo_strip import PhotoStrip
        photos = [dict(_photos()[0], url=_image(f"wide{i}.png", "#c04040",
                                                (500, 375))) for i in range(6)]
        page, _row = self._page(photos)
        page.show()
        for wide in (298, 420, 298):
            page.resize(wide, 700)
            self._settle()
            room = page.findChild(QScrollArea).viewport().width()
            strip = page.findChild(PhotoStrip)
            self.assertLessEqual(strip.width(), room)
            shown = strip._big.pixmap().width()
            self.assertEqual(shown, min(320, strip.width()))
            thumbs = strip.findChildren(QToolButton)
            self.assertLessEqual(thumbs[-1].geometry().right(), strip.width())
            self.assertGreaterEqual(thumbs[0].width(), 24)
            for label in page.findChildren(QLabel):
                if label.isVisible() and label.text():
                    right = label.mapTo(page, label.rect().topRight()).x()
                    self.assertLessEqual(right, wide, label.text()[:60])

    def _settle(self):
        for _ in range(6):
            self._app.processEvents()
            self._app.sendPostedEvents()

    def test_a_page_filled_twice_in_one_go_opens_no_window(self):
        """What a page is given Qt shows a moment later, and it did so though
        the page had been filled again by then: the first filling's lines each
        opened as a window, and the keyboard went with them (V5.10)."""
        page, row = self._page(_photos())
        page.show()
        self._settle()
        fold = page.findChild(QPushButton, "speciesPageFold_animals")
        with windows_opened(self._app) as seen:
            for _ in range(3):
                page.show_plant(row)
            self._settle()
        self.assertEqual(seen, [])
        # The page is whole: a new fold, on it, to be seen.
        now = page.findChild(QPushButton, "speciesPageFold_animals")
        self.assertIsNot(now, fold)
        self.assertTrue(now.isVisible())

    def test_a_photograph_that_lands_leaves_the_page_as_it_was(self):
        """It drew the whole page again, under a reader who had gone on to a
        fold by then: their place on it was lost."""
        from src.photo_strip import PhotoStrip
        photo = dict(_photos()[0], url="https://x/landing.jpg")
        with mock.patch("src.image_cache.fetches.ask") as asked:
            page, _row = self._page([photo])
        self.assertEqual([c.args[0] for c in asked.call_args_list],
                         [photo["url"]], "asked for once")
        page.show()
        self._settle()
        strip = page.findChild(PhotoStrip)
        fold = page.findChild(QPushButton, "speciesPageFold_animals")
        fold.setFocus()
        self._settle()
        self.assertIn("not downloaded yet", strip._big.text())
        with mock.patch("src.image_cache.get_cached_image",
                        return_value=_image("landed.png", "#c04040")):
            asked.call_args.args[-1]("/here")        # what the fetch tells it
            self._settle()
        self.assertFalse(strip._big.pixmap().isNull())
        self.assertIs(page.findChild(PhotoStrip), strip)
        self.assertIs(page.focusWidget(), fold)


if __name__ == "__main__":
    unittest.main()
