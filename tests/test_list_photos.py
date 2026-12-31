"""
tests/test_list_photos.py — the plant list and the community list in
photographs (F414, V5.10; docs/plans/V5.10-the-lists-in-photographs.md).

The V5.04 review, of the Placement tab: every plant and every community was a
name in one size of type, 233 of one and 52 of the other, though the app has a
photograph of every one of those plants. What is held here is what a person
would miss if it went: a photograph on every row, every plant of a community on
that community's row, a drawn flower while a photograph is on its way, each
one's credit, and that only what is on the screen is fetched (the privacy words
say the photographs' store "sees which photographs you are shown").
"""

import os
import shutil
import subprocess
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
_TMP = temp_db("list_photos.db")
import src.db.plants as _plants  # noqa: E402

try:
    from PyQt6.QtCore import QRect, QRectF, QSize, Qt
    from PyQt6.QtGui import QColor, QImage, QPainter
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

#: Placement's page in the window on a 1366 × 768 screen (measured, V5.10).
PAGE = (421, 560)


def tearDownModule():
    shutil.rmtree(_TMP, ignore_errors=True)


class _Metrics:
    """8 px a character, whatever the machine's lettering."""

    def horizontalAdvance(self, text):                     # noqa: N802
        return 8 * len(text)

    def elidedText(self, text, _mode, width):              # noqa: N802
        return (text if 8 * len(text) <= width
                else text[:max(0, width // 8 - 1)] + "…")


def _settle(app):
    """What was asked of Qt, done: what it has posted as well (V5.03)."""
    for _ in range(6):
        app.processEvents()
        app.sendPostedEvents()


def _line_round(port, box) -> str:
    """The colour of the line round the photograph at ``box``, off the screen."""
    image = port.grab().toImage()
    by = image.devicePixelRatio()
    return image.pixelColor(round(box.center().x() * by),
                            round((box.top() + 1) * by)).name()


def _drawn_again_when_one_lands(app) -> int:
    """How many photographs the list on the screen draws again, untouched,
    when one it was waiting for comes."""
    from src.photo_tiles import photos
    with mock.patch("src.list_photos.draw_photo") as drawn:
        _settle(app)
        drawn.reset_mock()
        _settle(app)
        if drawn.call_count:
            raise AssertionError("it was still being drawn")
        photos().landed.emit("https://x/1.jpg")
        _settle(app)
        return drawn.call_count


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class WhatBothListsShare(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        _plants.init_db()

    def test_a_name_is_folded_before_it_is_cut(self):
        from src.list_photos import folded
        m = _Metrics()
        self.assertEqual(folded("Yarrow", m, 200), ["Yarrow"])
        self.assertEqual(folded("White-grained Mountain Rice Grass", m, 200),
                         ["White-grained Mountain", "Rice Grass"])
        self.assertEqual(folded("Snowberry (Buckbrush)", m, 130),
                         ["Snowberry", "(Buckbrush)"])
        # Only a name two lines cannot hold is cut, and only on its second.
        first, second = folded("Purple-stemmed Tall Aster (Swamp Aster)", m, 130)
        self.assertNotIn("…", first)
        self.assertTrue(second.endswith("…"))

    def test_every_kind_in_the_catalogue_has_one_plain_word(self):
        from src.plant_facets import KIND_WORD
        conn = _plants.get_connection()
        try:
            kinds = {r[0] for r in conn.execute(
                "SELECT DISTINCT plant_type FROM plants")}
        finally:
            conn.close()
        self.assertGreater(len(kinds), 8)
        for kind in kinds:
            self.assertIn(kind, KIND_WORD)
            self.assertNotIn("/", KIND_WORD[kind], "two words for one kind")

    def _picture(self, w, h, bands, across):
        """A picture of plain bands, saved as the store would keep it."""
        image = QImage(w, h, QImage.Format.Format_RGB32)
        p = QPainter(image)
        n = len(bands)
        for i, colour in enumerate(bands):
            p.fillRect(QRect(w * i // n, 0, w // n + 1, h) if across
                       else QRect(0, h * i // n, w, h // n + 1),
                       QColor(colour))
        p.end()
        path = os.path.join(_TMP, f"{w}x{h}{'a' if across else 'd'}.png")
        image.save(path)
        return path

    def test_a_photograph_fills_its_frame_and_is_never_stretched(self):
        from src.photo_tiles import _cropped
        want = QSize(66, 44)
        for w, h in ((600, 400), (400, 600), (900, 300), (30, 20), (50, 400)):
            got = _cropped(self._picture(w, h, ["#ff0000"], True), want)
            self.assertEqual(got.size(), want, (w, h))
        self.assertTrue(_cropped(os.path.join(_TMP, "none.jpg"), want).isNull())
        # Its middle across, and a third of the way down.
        wide = _cropped(self._picture(900, 100, ["#ff0000", "#00ff00",
                                                 "#0000ff"], True), want)
        self.assertEqual(wide.toImage().pixelColor(33, 22).name(), "#00ff00")
        self.assertEqual({wide.toImage().pixelColor(x, 22).name()
                          for x in (1, 64)}, {"#00ff00"})
        tall = _cropped(self._picture(100, 900, ["#ff0000", "#00ff00",
                                                 "#0000ff"], False), want)
        self.assertEqual(tall.toImage().pixelColor(33, 22).name(), "#00ff00")

    def test_a_narrower_frame_shows_the_middle_of_the_one_kept(self):
        """A plant is read from the disk once for both lists."""
        from src.photo_tiles import Tile, draw_photo, photos
        path = self._picture(660, 440, ["#ff0000", "#00ff00", "#0000ff"], True)
        store = photos()
        store._scaled.clear()
        self.addCleanup(store._scaled.clear)
        canvas = QImage(80, 60, QImage.Format.Format_RGB32)
        canvas.fill(QColor("#000000"))
        with mock.patch("src.image_cache.get_cached_image",
                        side_effect=lambda _url: path) as read:
            p = QPainter(canvas)
            tile = Tile("plant:1", "Aspen", url="https://x/kept.png")
            self.assertTrue(draw_photo(p, QRectF(5, 5, 66, 44), tile, 2.0,
                                       QSize(66, 44)))
            self.assertTrue(draw_photo(p, QRectF(20, 5, 22, 44), tile, 2.0,
                                       QSize(66, 44)))
            p.end()
        self.assertEqual(read.call_count, 1)
        # The narrow one is all the middle band.
        self.assertEqual({canvas.pixelColor(x, 27).name()
                          for x in range(23, 39)}, {"#00ff00"})

    def test_a_list_asks_for_a_lighter_copy_and_uses_the_whole_one(self):
        """A first screen is some thirty photographs, at 116 KB each as a
        plant's page has them. One its page has fetched is not fetched again."""
        from src.photo_tiles import Photos, Tile, draw_photo, light, photos
        whole = ("https://inaturalist-open-data.s3.amazonaws.com/photos/1/"
                 "medium.jpg")
        small = whole.replace("medium", "small")
        self.assertEqual(light(whole), small)
        self.assertEqual(light("https://x/photos/1/medium.jpg"),
                         "https://x/photos/1/medium.jpg")
        self.assertEqual(light(""), "")
        store = photos()
        store._scaled.clear()
        self.addCleanup(store._scaled.clear)
        path = self._picture(60, 40, ["#00ff00"], True)
        canvas = QImage(80, 60, QImage.Format.Format_RGB32)

        def draw(here, kept=QSize(66, 44)):
            store._scaled.clear()
            asked = []
            with mock.patch("src.image_cache.get_cached_image",
                            side_effect=lambda u: path if u in here else None), \
                    mock.patch.object(Photos, "want", autospec=True,
                                      side_effect=lambda _s, u, *_:
                                      asked.append(u)):
                p = QPainter(canvas)
                drawn = draw_photo(p, QRectF(5, 5, 66, 44),
                                   Tile("plant:1", "Aspen", url=whole), 2.0,
                                   kept)
                p.end()
            return drawn, asked
        self.assertEqual(draw(()), (False, [small]))
        self.assertEqual(draw((small,)), (True, []))
        self.assertEqual(draw((whole,)), (True, []))
        self.assertEqual(draw((), None), (False, [whole]), "a page's own tile")

    def test_what_is_in_memory_is_not_looked_for_on_the_disk(self):
        """A list with the lighter copy asked the disk for the other one at
        every painting (V5.10, before it shipped)."""
        from src.photo_tiles import Tile, draw_photo, photos
        whole = ("https://inaturalist-open-data.s3.amazonaws.com/photos/2/"
                 "medium.jpg")
        store = photos()
        store._scaled.clear()
        self.addCleanup(store._scaled.clear)
        path = self._picture(60, 40, ["#0000ff"], True)
        canvas = QImage(80, 60, QImage.Format.Format_RGB32)
        with mock.patch("src.image_cache.get_cached_image",
                        side_effect=lambda u: path if "small" in u else None
                        ) as disk:
            for paintings in (1, 2):
                p = QPainter(canvas)
                self.assertTrue(draw_photo(
                    p, QRectF(5, 5, 66, 44),
                    Tile("plant:1", "Aspen", url=whole), 2.0, QSize(66, 44)))
                p.end()
                self.assertEqual(disk.call_count, 2, f"painting {paintings}")

    def test_a_name_pasted_in_with_a_line_break_is_one_name(self):
        """Two lines pasted into the builder's *Name* box: the row drew them
        both in the height of one, cut through the middle."""
        from src.list_photos import folded
        self.assertEqual(folded("Shady corner by\nthe step", _Metrics(), 300),
                         ["Shady corner by the step"])

    def test_a_list_that_has_gone_is_not_told_of_photographs(self):
        """The community builder makes a list each time it opens, and each
        left a listener behind."""
        import gc
        from PyQt6.QtCore import QEvent
        from src.photo_tiles import TileGrid, photos
        from src.community_rows import CommunityTree
        from src.plant_picker import PlantPicker

        def listening():
            # What earlier tests left goes first: Python clears it away when it
            # likes, and on V5.21's run it did between the two counts (4, 1).
            gc.collect()
            self._app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            _settle(self._app)
            return photos().receivers(photos().landed)
        before = listening()
        for made in (PlantPicker, CommunityTree, TileGrid):
            for _ in range(3):
                made().deleteLater()
        self.assertEqual(listening(), before)

    def test_the_app_is_gone_when_its_window_is(self):
        """It was waited for until each photograph on its way had come, or had
        not: nearly two minutes on a network where nothing answers."""
        program = '''
import math, sys, threading, time
from unittest import mock
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication
app = QApplication(sys.argv[:1])
from src import image_cache
from src.photo_tiles import photos
gate, on_their_way = threading.Event(), []
def stuck(url, *_):
    on_their_way.append(url)
    gate.wait(100)
    return "/here/" + url
mock.patch.object(image_cache, "resolve_image", stuck).start()
for i in range(9):
    photos().want(f"https://x/{i}.jpg")
QTimer.singleShot(300, app.quit)
app.exec()
gate.set()          # one comes just as the app is closing
time.sleep(0.3)
print("fetched", len(on_their_way), "spoken of",
      sum(v != math.inf for v in photos()._asked.values()), flush=True)
gate.clear()
image_cache.fetches.ask("one more, which never comes", "", "", print)
time.sleep(0.2)
sys.exit(0)
'''
        began = time.monotonic()
        done = subprocess.run(
            [sys.executable, "-c", program], capture_output=True, text=True,
            encoding="utf-8", timeout=60, cwd=os.path.dirname(os.path.dirname(
                os.path.abspath(__file__))))
        self.assertIn("fetched 4 spoken of 0", done.stdout, done.stderr)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertLess(time.monotonic() - began, 30)

    def test_a_row_is_carried_as_its_photograph(self):
        """The whole row, 52 or 78 px of it, hid the box it was dropped on,
        which is 37."""
        from PyQt6.QtCore import QMimeData
        from PyQt6.QtWidgets import QWidget
        from src.list_photos import carry
        view, plant = QWidget(), {"id": 1, "plant_type": "shrub"}
        self.addCleanup(view.deleteLater)
        for plants, wide in (([plant], 66), ([plant] * 3, 126),
                             ([plant] * 8, 126)):
            with mock.patch("src.list_photos.QDrag") as drag:
                carry(view, QMimeData(), plants)
            picture = drag.return_value.setPixmap.call_args[0][0]
            size = picture.deviceIndependentSize()
            self.assertEqual((size.width(), size.height()), (wide, 44))
            # Below the pointer and to its right: what it is over is seen.
            spot = drag.return_value.setHotSpot.call_args[0][0]
            self.assertTrue(spot.x() < 0 and spot.y() < 0)
            drag.return_value.exec.assert_called_once_with(
                Qt.DropAction.CopyAction)
        with mock.patch("src.list_photos.QDrag") as drag:
            carry(view, QMimeData(), [])     # a community with none yet
        drag.return_value.setPixmap.assert_not_called()
        drag.return_value.exec.assert_called_once()

    def test_two_hundred_credits_take_no_more_room_than_ten(self):
        from src.photo_tiles import PhotoCredits, Tile
        tiles = [Tile(f"plant:{i}", f"Plant {i}", url=f"https://x/{i}.jpg",
                      attribution=f"(c) Person {i}, some rights reserved "
                                  "(CC BY)", licence="cc-by")
                 for i in range(233)]
        credits = PhotoCredits(lambda: tiles, high=140)
        self.addCleanup(credits.deleteLater)
        credits.resize(387, 600)
        credits.show()
        self.assertEqual(credits.words.text(), "", "worked out unopened")
        credits.open()
        _settle(self._app)
        self.assertIn("Plant 232: © Person 232, CC BY", credits.words.text())
        self.assertLess(credits.sizeHint().height(), 200)
        self.assertGreater(credits.words.height(), 1000)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class ThePlantList(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        _plants.init_db()

    def setUp(self):
        from src.plant_filters import catalogue_scope
        from src.plant_picker import PlantPicker
        # The region's own plants, as Placement › Plants lists them.
        self.picker = PlantPicker(scope=catalogue_scope())
        self.addCleanup(self.picker.close)
        self.picker.resize(*PAGE)
        self.picker.refresh()
        self.picker.show()
        _settle(self._app)

    def test_every_row_has_a_photograph_to_draw(self):
        rows = self.picker.rows()
        self.assertGreater(len(rows), 200)
        self.assertEqual([r["common_name"] for r in rows
                          if not r.get("image_url")], [])

    def test_only_the_rows_on_the_screen_are_asked_for(self):
        """What the privacy words say of the photographs' store."""
        from src.photo_tiles import Photos, light
        view = self.picker.view
        asked = []
        with mock.patch.object(Photos, "want", autospec=True,
                               side_effect=lambda _s, url, *_: asked.append(url)):
            view.viewport().grab()
        rows = self.picker.rows()
        last = view.indexAt(view.viewport().rect().bottomLeft()).row()
        self.assertGreater(last, 4)
        self.assertEqual(set(asked), {light(r["image_url"])
                                      for r in rows[:last + 1]})

    def test_a_row_with_no_photograph_yet_holds_its_flower(self):
        """Offline, or in the second before one lands, it is not a hole."""
        from src.list_photos import GROUND, PHOTO
        from src.photo_tiles import Photos
        with mock.patch.object(Photos, "want"), \
                mock.patch.object(Photos, "pixmap", return_value=None):
            image = self.picker.view.viewport().grab().toImage()
        delegate = self.picker.delegate
        rect = self.picker.view.visualRect(
            self.picker.view.model().index(0, 0))
        photo = delegate._layout(self.picker.rows()[0], rect, 0)["photo"]
        self.assertEqual(photo.size(), PHOTO)
        ratio = image.devicePixelRatio()
        seen = {image.pixelColor(round(x * ratio), round(y * ratio)).name()
                for x in range(photo.left() + 6, photo.right() - 6, 2)
                for y in range(photo.top() + 6, photo.bottom() - 6, 2)}
        self.assertNotIn(GROUND, seen)
        self.assertGreater(len(seen), 2, "a plain box, with no flower in it")

    def test_one_that_lands_is_drawn(self):
        self.assertGreater(_drawn_again_when_one_lands(self._app), 5)

    def test_a_colour_a_person_gave_a_plant_is_round_its_photograph(self):
        """As on the map, and at once rather than at the next search."""
        from src.member_colors import plant_color
        view, row = self.picker.view, self.picker.rows()[1]
        box = self.picker.delegate._layout(
            row, view.visualRect(view.model().index(1, 0)), 0)["photo"]
        self.assertEqual(_line_round(view.viewport(), box), plant_color(row))
        self.picker.model.recolour(row["id"], "#ff00ff")
        self.assertEqual(_line_round(view.viewport(), box), "#ff00ff")

    def test_a_chip_is_never_over_the_kind(self):
        """In the community builder at its narrowest "Needs a pond" stood on
        the end of "Water plant"."""
        from src.plant_list_view import type_words
        delegate, rows = self.picker.delegate, self.picker.rows()
        seen, left_out = 0, 0
        for wide in range(200, 440, 8):
            for row in rows:
                lay = delegate._layout(row, QRect(0, 0, wide, 52), 0)
                if lay["chip"] is None:
                    self.assertEqual(lay["kind_text"], type_words(row))
                    continue
                seen += 1
                left_out += not lay["kind_text"]
                if lay["kind_text"]:
                    self.assertLess(lay["kind"].right(), lay["chip"].left())
                if lay["latin"].width():
                    self.assertLess(lay["latin"].right(), lay["chip"].left())
        self.assertGreater(seen, 100)
        self.assertGreater(left_out, 0, "none was narrow enough to try it")
        # At the width the panel opens at, both are there.
        self.assertTrue(all(delegate._layout(r, QRect(0, 0, 400, 52), 0)[
            "kind_text"] for r in rows))

    def test_a_row_is_dragged_out_with_its_plant(self):
        from src.plant_list_view import _PLANT_MIME
        self.picker.select_plant_id(self.picker.rows()[2]["id"])
        with mock.patch("src.plant_list_view.carry") as carried:
            self.picker.view.startDrag(Qt.DropAction.CopyAction)
        _view, mime, plants = carried.call_args[0]
        self.assertEqual(bytes(mime.data(_PLANT_MIME)).decode(),
                         str(self.picker.rows()[2]["id"]))
        self.assertEqual(plants, [self.picker.rows()[2]])

    def test_a_notch_of_the_wheel_is_not_three_photographs_tall(self):
        self.assertEqual(self.picker.view.verticalScrollBar().singleStep(), 40)

    def test_every_photograph_in_the_list_is_credited(self):
        credits = self.picker.credits
        self.assertFalse(credits.isHidden())
        credits.open()
        said = credits.words.text()
        rows = self.picker.rows()
        self.assertEqual([r["common_name"] for r in rows
                          if f"{r['common_name']}: " not in said], [])
        # And they are the list's now, not the one it opened with.
        self.picker.search_box.setText("yarrow")
        self.picker.refresh()
        self.assertLess(len(self.picker.rows()), len(rows))
        self.assertNotIn("Joe-Pye Weed: ", credits.words.text())


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheCommunityList(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        _plants.init_db()
        from src.polyculture_panel import PolyculturePanel
        cls.panel = PolyculturePanel()
        # As the window has it, without Advanced tools.
        cls.panel.set_details_in_page(True)
        cls.panel._builder_rows.hide()
        cls.panel._mix_community_box.hide()
        cls.panel.resize(*PAGE)
        cls.panel.show()
        _settle(cls._app)
        cls.tree = cls.panel.polyculture_tree

    @classmethod
    def tearDownClass(cls):
        cls.panel.close()

    def _items(self):
        from PyQt6.QtWidgets import QTreeWidgetItemIterator
        it = QTreeWidgetItemIterator(self.tree)
        while it.value() is not None:
            yield it.value()
            it += 1

    def test_photographs_stand_in_a_line_and_say_how_many_more(self):
        from src.community_rows import GAP, LEAST, in_a_line
        for room in (120, 206, 300, 361, 600):
            for n in range(1, 13):
                boxes, more = in_a_line(18, 26, room, n)
                self.assertGreaterEqual(boxes[0].left(), 18)
                self.assertLess(boxes[-1].right(), 18 + room, (room, n))
                for a, b in zip(boxes, boxes[1:]):
                    self.assertEqual(b.left() - a.right() - 1, GAP)
                self.assertGreaterEqual(min(b.width() for b in boxes), LEAST)
                drawn = len(boxes) - (1 if more else 0)
                self.assertEqual(drawn + more, n)
                self.assertNotEqual(more, 1, "a box to say there is one more")
        self.assertEqual(in_a_line(18, 26, 300, 0), ([], 0))

    def test_every_plant_of_every_community_is_on_its_row(self):
        """At a laptop's width. Four in a square, as Planted has them, would
        have left out half of a community of eight."""
        from src.community_rows import PLANTS_ROLE
        from src.db import polycultures
        delegate, seen = self.tree.itemDelegate(), 0
        for item in self._items():
            plants = item.data(0, PLANTS_ROLE)
            cid = item.data(0, Qt.ItemDataRole.UserRole)
            members = polycultures.get_polyculture_by_id(cid)["members"]
            self.assertEqual({p["id"] for p in plants},
                             {m["plant_id"] for m in members}, item.text(0))
            index = self.tree.indexFromItem(item)
            boxes, more = delegate._photographs(
                QRect(18, 0, 380, 78), index, plants, 1)
            self.assertEqual((len(boxes), more), (len(plants), 0),
                             item.text(0))
            seen += 1
        self.assertGreater(seen, 50)

    def test_the_plant_under_the_pointer_is_named(self):
        from src.community_rows import PLANTS_ROLE
        item = self.tree.topLevelItem(0)
        index = self.tree.indexFromItem(item)
        rect = self.tree.visualRect(index)
        delegate, plants = self.tree.itemDelegate(), item.data(0, PLANTS_ROLE)
        boxes, _more = delegate._photographs(rect, index, plants, 1)
        said = delegate.tooltip_at(rect, index, boxes[1].center())
        self.assertIn(plants[1]["common_name"], said)
        self.assertIn(plants[1]["scientific_name"], said)
        self.assertRegex(said, r"\nPhotograph .+")
        # Over the name, the row's own tip speaks: its facts.
        self.assertEqual(delegate.tooltip_at(rect, index, rect.topLeft()), "")

    def test_a_colour_a_person_gave_a_plant_is_in_every_row_it_is_in(self):
        from src.community_rows import PLANTS_ROLE
        from src.db.plants import update_marker_color
        from src.member_colors import plant_color
        from src.photo_tiles import plant_rows
        self.tree.scrollToTop()
        item = self.tree.topLevelItem(0)
        index = self.tree.indexFromItem(item)
        plant = item.data(0, PLANTS_ROLE)[0]
        box = self.tree.itemDelegate()._photographs(
            self.tree.visualRect(index), index, (plant,), 1)[0][0]
        port = self.tree.viewport()
        kinds = plant_color(plant)
        self.assertEqual(_line_round(port, box), kinds)
        self.addCleanup(self.tree.recolour, plant["id"], None)
        self.tree.recolour(plant["id"], "#ff00ff")
        self.assertEqual(_line_round(port, box), "#ff00ff")
        # And one given before the list was made.
        self.addCleanup(update_marker_color, plant["id"], None)
        update_marker_color(plant["id"], "#ff00ff")
        self.assertEqual(plant_color(plant_rows([plant["id"]])[plant["id"]]),
                         "#ff00ff")

    def test_a_row_is_dragged_out_with_its_community(self):
        from src.community_rows import COMMUNITY_MIME, PLANTS_ROLE
        item = self.tree.topLevelItem(1)
        self.tree.setCurrentItem(item)
        with mock.patch("src.community_rows.carry") as carried:
            self.tree.startDrag(Qt.DropAction.CopyAction)
        _view, mime, plants = carried.call_args[0]
        self.assertEqual(bytes(mime.data(COMMUNITY_MIME)).decode(),
                         str(item.data(0, Qt.ItemDataRole.UserRole)))
        self.assertEqual(plants, item.data(0, PLANTS_ROLE))

    def test_a_screen_reader_is_told_the_plants(self):
        from src.community_rows import PLANTS_ROLE
        for item in list(self._items())[:5]:
            self.assertEqual(
                item.data(0, Qt.ItemDataRole.AccessibleDescriptionRole),
                ", ".join(p["common_name"]
                          for p in item.data(0, PLANTS_ROLE)))

    def test_the_list_fills_its_page(self):
        """An empty band stood under it at every size of window (V5.04's
        review): a frame for the members of a community not chosen."""
        tree, foot = self.tree, self.panel.credits
        self.assertGreater(tree.height(), 380)
        gap = foot.mapTo(self.panel, foot.rect().topLeft()).y() - (
            tree.mapTo(self.panel, tree.rect().bottomLeft()).y())
        self.assertLess(gap, 16)
        self.assertLess(self.panel.height() - foot.mapTo(
            self.panel, foot.rect().bottomLeft()).y(), 24)

    def test_with_every_tool_on_the_page_does_not_scroll_as_well(self):
        """At 1920 x 1080 and 150% the page had a scroll bar of its own, for
        four pixels, beside the list's (V5.10, before it shipped)."""
        tools = (self.panel._builder_rows, self.panel._mix_community_box)

        def simple():
            for box in tools:
                box.hide()
            self.panel.resize(*PAGE)
            _settle(self._app)
        self.addCleanup(simple)
        for box in tools:
            box.show()
        self.panel.resize(390, 512)
        _settle(self._app)
        self.assertEqual(
            self.panel._column_scroll.verticalScrollBar().maximum(), 0)
        self.assertGreater(self.tree.viewport().height(), 2.5 * 78)

    def test_only_the_rows_on_the_screen_are_asked_for(self):
        from src.community_rows import PLANTS_ROLE
        from src.photo_tiles import Photos, light
        self.tree.scrollToTop()
        _settle(self._app)
        port = self.tree.viewport()
        asked = []
        with mock.patch.object(Photos, "want", autospec=True,
                               side_effect=lambda _s, url, *_: asked.append(url)):
            port.grab()
        shown = {light(p["image_url"]) for item in self._items()
                 if self.tree.visualItemRect(item).intersects(port.rect())
                 for p in item.data(0, PLANTS_ROLE)}
        self.assertGreater(len(shown), 10)
        self.assertEqual(set(asked), shown)

    def test_one_that_lands_is_drawn(self):
        self.tree.scrollToTop()
        self.assertGreater(_drawn_again_when_one_lands(self._app), 10)

    def test_every_photograph_in_the_list_is_credited(self):
        from src.community_rows import PLANTS_ROLE
        credits, search = self.panel.credits, self.panel._filters.search_box

        def names():
            return {p["common_name"] for item in self._items()
                    for p in item.data(0, PLANTS_ROLE)}
        self.assertFalse(credits.isHidden())
        credits.open()
        self.addCleanup(credits.open, False)
        everyone, said = names(), credits.words.text()
        self.assertGreater(len(everyone), 60)
        self.assertEqual([n for n in everyone if f"{n}: " not in said], [])
        # And they are the list's now, not the one it opened with.
        self.addCleanup(self.panel._refresh_polyculture_list)
        self.addCleanup(search.clear)
        search.setText("Boreal")
        self.panel._refresh_polyculture_list()
        gone = everyone - names()
        self.assertGreater(len(gone), 5)
        said = credits.words.text()
        self.assertEqual([n for n in gone if f"{n}: " in said], [])

    def test_a_community_of_no_plants_is_a_name_on_one_line(self):
        """A person's own, begun and not filled."""
        from src.community_rows import CommunityTree
        tree = CommunityTree()
        self.addCleanup(tree.close)
        tree.addTopLevelItem(tree.item(
            {"id": 1, "name": "My corner", "member_ids": []}, "My corner"))
        tree.resize(400, 200)
        tree.show()
        _settle(self._app)
        self.assertLess(tree.visualItemRect(tree.topLevelItem(0)).height(), 36)
        tree.grab()

    def test_its_page_says_whose_its_photographs_are(self):
        """They had no credit there at all until V5.10."""
        from src.community_page import CommunityPage
        from src.db import polycultures
        page = CommunityPage()
        self.addCleanup(page.close)
        self.assertTrue(page.credits.isHidden())
        community = polycultures.get_all_polycultures(top_level_only=True)[0]
        full = polycultures.get_polyculture_by_id(community["id"])
        page.show_community(full)
        self.assertFalse(page.credits.isHidden())
        page.credits.open()
        for m in full["members"]:
            self.assertIn(f"{m['common_name']}: ", page.credits.words.text())


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheBuildersList(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        _plants.init_db()

    def test_it_shows_three_plants_in_the_smallest_window(self):
        """Its rows are twice what they were. At the window's old size one
        and a bit would have shown, and its own controls lay over the grid."""
        from src.polyculture_panel import PolycultureBuilderDialog
        dialog = PolycultureBuilderDialog(None)
        self.addCleanup(dialog.deleteLater)
        least = dialog.layout().minimumSize()
        dialog.setMinimumSize(least)
        dialog.resize(least)
        dialog.show()
        _settle(self._app)
        self.assertGreaterEqual(
            dialog.picker.view.viewport().height() // 52, 3)


if __name__ == "__main__":
    unittest.main()
