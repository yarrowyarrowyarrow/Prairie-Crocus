"""
tests/test_yard_rows.py — Placement › Yard in pictures (F414, V5.12;
docs/plans/V5.12-the-yards-things-made-real.md).

The owner, 28 December 2026: "You can add pics to the yard list". The list opened
as five headings over an empty panel, with a sign beside each name that sometimes
showed another thing. What is held here is what a person would miss: a picture of
everything they can add, of that thing and no other; what is in a heading seen
before it is opened; a press on a picture choosing it; and no name cut short.
"""

import os
import shutil
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import parsed, qapp, temp_db  # noqa: E402
_TMP = temp_db()
import src.db.plants as _plants                                # noqa: E402

from src import yard_kinds as Y                                # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "html", "assets", "yard")

try:
    from PyQt6.QtCore import QEvent, QPoint, QPointF, Qt
    from PyQt6.QtGui import QImage, QMouseEvent
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

#: What is on the list and is no one thing to picture: it is whatever a person
#: makes of it, in a colour of their own.
WITH_A_SIGN = {"custom"}
LISTED = [key for _heading, keys in Y.PALETTE for key in keys]


def setUpModule():
    _plants.init_db()


def tearDownModule():
    shutil.rmtree(_TMP, ignore_errors=True)


def _far_apart(a: "QImage", b: "QImage") -> float:
    """How far one picture is from another, of 255, over a grid of points."""
    total, n = 0, 0
    for x in range(4, a.width(), 8):
        for y in range(4, a.height(), 8):
            p, q = a.pixelColor(x, y), b.pixelColor(x, y)
            total += (abs(p.red() - q.red()) + abs(p.green() - q.green())
                      + abs(p.blue() - q.blue())) / 3
            n += 1
    return total / n


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class ThePictures(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        cls.images = {f[:-4]: QImage(os.path.join(FOLDER, f))
                      for f in sorted(os.listdir(FOLDER)) if f.endswith(".jpg")}

    def test_there_is_one_of_everything_on_the_list(self):
        self.assertEqual(set(self.images), set(LISTED) - WITH_A_SIGN,
                         "python scripts/make_yard_pictures.py takes them")
        self.assertEqual({f for f in os.listdir(FOLDER)
                          if not f.endswith(".jpg")}, set())

    def test_the_script_that_takes_them_knows_them_all(self):
        """Read and not imported: it draws with Chromium."""
        import ast
        _text, tree = parsed(
            os.path.join(ROOT, "scripts", "make_yard_pictures.py"))
        shots = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                     and ast.unparse(n.targets[0]) == "SHOTS")
        self.assertEqual({k.value for k in shots.keys}, set(self.images))

    def test_each_is_sharp_on_a_fine_screen_and_light(self):
        from src.yard_rows import KEPT
        for key, image in self.images.items():
            self.assertFalse(image.isNull(), key)
            self.assertEqual(image.size(), KEPT, key)
        weights = {key: os.path.getsize(os.path.join(FOLDER, key + ".jpg"))
                   for key in self.images}
        self.assertLess(max(weights.values()), 40_000, weights)
        self.assertLess(sum(weights.values()), 800_000)

    def test_no_two_are_of_the_same_thing(self):
        """A model that did not load leaves a picture of the lawn it stood on,
        and that has the right name and the right size."""
        keys = sorted(self.images)
        near = [(a, b, round(d, 1)) for i, a in enumerate(keys) for b in keys[i + 1:]
                if (d := _far_apart(self.images[a], self.images[b])) < 12]
        self.assertEqual(near, [])


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheRows(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def setUp(self):
        from src.yard_palette import YardPalette
        self.p = YardPalette()
        self.addCleanup(self.p.deleteLater)
        self.tree = self.p._list
        self.rows = self.tree.itemDelegate()
        self._at(420)

    def _at(self, wide: int, high: int = 900) -> None:
        self.p.resize(wide, high)
        self.p.show()
        self.addCleanup(self.p.hide)
        self._settle()

    def _settle(self) -> None:
        for _ in range(4):
            self._app.processEvents()
            self._app.sendPostedEvents()

    def _index(self, item):
        return self.tree.indexFromItem(item)

    def _strip(self, head) -> tuple:
        """``(keys, boxes, more)`` under a closed heading, where they are."""
        index = self._index(head)
        boxes, more = self.rows._strip(self.tree.visualRect(index), index)
        return self.rows._keys(index), boxes, more

    def _press(self, at: "QPoint", twice: bool = False) -> None:
        port = self.tree.viewport()
        down = (QEvent.Type.MouseButtonPress, Qt.MouseButton.LeftButton)
        up = (QEvent.Type.MouseButtonRelease, Qt.MouseButton.NoButton)
        again = (QEvent.Type.MouseButtonDblClick, Qt.MouseButton.LeftButton)
        for kind, held in (down, up) + ((again, up) if twice else ()):
            self._app.sendEvent(port, QMouseEvent(
                kind, QPointF(at), QPointF(port.mapToGlobal(at)),
                Qt.MouseButton.LeftButton, held, Qt.KeyboardModifier.NoModifier))
            self._settle()          # as between a hand's press and its letting go

    def _head(self, words: str):
        return next(h for h in self.p.groups() if h.text(0).startswith(words))

    # ── What is seen ────────────────────────────────────────────────────────

    def test_closed_a_heading_shows_what_is_in_it(self):
        for wide in (240, 300, 360, 421):
            self._at(wide)
            room = self.tree.viewport().width()
            for head, (_words, keys) in zip(self.p.groups(), Y.PALETTE):
                there, boxes, more = self._strip(head)
                self.assertEqual(there, [k for k in keys if k != "custom"])
                self.assertEqual(len(boxes) + (more - 1 if more else 0),
                                 len(there), "each is shown, or counted")
                self.assertGreaterEqual(len(boxes), 3)
                self.assertLessEqual(boxes[-1].right(), room, (wide, _words))
                row = self.tree.visualRect(self._index(head))
                self.assertGreater(row.bottom(), boxes[-1].bottom())
                self.assertFalse(any(a.intersects(b) for a, b
                                     in zip(boxes, boxes[1:])))

    def test_open_it_is_one_line_and_its_things_have_their_own(self):
        head = self._head("Water")
        shut = self.tree.visualRect(self._index(head)).height()
        self.assertGreater(shut, 60)
        self.p._on_clicked(head)
        self._settle()
        self.assertLess(self.tree.visualRect(self._index(head)).height(), 32)
        self.assertEqual(self._strip(head)[1], [])
        for i in range(head.childCount()):
            row = self.tree.visualRect(self._index(head.child(i)))
            self.assertGreaterEqual(row.height(), 44)

    def test_what_is_painted_is_the_file(self):
        """The middle of a picture, off the screen, in a heading and in a row."""
        from src.yard_rows import picture
        head = self._head("For wildlife")
        keys, boxes, _more = self._strip(head)
        shut = self.tree.viewport().grab().toImage()
        self.p._on_clicked(head)
        self._settle()
        self.tree.scrollToItem(head, self.tree.ScrollHint.PositionAtTop)
        self._settle()
        opened, by = self.tree.viewport().grab().toImage(), shut.devicePixelRatio()
        for i, key in enumerate(keys[:4]):
            kept = picture(key).toImage()
            want = self._mean(kept, kept.width() // 2, kept.height() // 2, 40)
            c = boxes[i].center()
            self.assertLess(self._off(self._mean(
                shut, round(c.x() * by), round(c.y() * by), 10), want), 16, key)
            row = self.tree.visualRect(self._index(head.child(i)))
            x = row.left() + self.rows.PAD + 33
            self.assertLess(self._off(self._mean(
                opened, round(x * by), round(row.center().y() * by), 10), want),
                16, key)

    @staticmethod
    def _mean(image, x: int, y: int, r: int) -> tuple:
        seen = [image.pixelColor(x + dx, y + dy) for dx in range(-r, r + 1, 2)
                for dy in range(-r, r + 1, 2)]
        return tuple(sum(v) / len(seen) for v in zip(
            *((c.red(), c.green(), c.blue()) for c in seen)))

    @staticmethod
    def _off(a: tuple, b: tuple) -> float:
        return max(abs(p - q) for p, q in zip(a, b))

    def test_what_has_no_picture_keeps_its_sign(self):
        from src import picture_style as ps
        from src.yard_rows import picture
        self.assertIsNone(picture("custom"))
        self.p.set_advanced_tools(True)
        self.assertTrue(self.p.choose("custom"))
        self._settle()
        item = self.tree.currentItem()
        self.tree.scrollToItem(item)
        self._settle()
        row = self.tree.visualRect(self._index(item))
        image = self.tree.viewport().grab().toImage()
        by = image.devicePixelRatio()
        corner = image.pixelColor(round((row.left() + self.rows.PAD + 8) * by),
                                  round((row.center().y() - 14) * by))
        self.assertEqual(corner.name(), ps.WELL)
        self.assertIn(Y.icon_of("custom"), item.text(0))

    def test_no_name_is_cut_short(self):
        from tests._cell_fit import cut_cells
        self.p.set_advanced_tools(True)
        self.tree.expandAll()
        for wide in (240, 280, 330, 421):
            self._at(wide)
            self.assertEqual(cut_cells(self.tree), [], wide)

    # ── What a press does ───────────────────────────────────────────────────

    def test_a_press_on_a_picture_chooses_that_thing(self):
        head = self._head("For wildlife")
        keys, boxes, _more = self._strip(head)
        self._press(boxes[2].center())
        self.assertEqual(self.p.kind().key, keys[2])
        self.assertTrue(head.isExpanded())
        self.assertEqual(self.tree.currentItem().parent(), head)

    def test_a_press_on_the_heading_opens_it_and_chooses_nothing(self):
        head = self._head("Around the yard")
        row = self.tree.visualRect(self._index(head))
        self._press(QPoint(row.left() + 40, row.top() + 12))
        self.assertTrue(head.isExpanded())
        self.assertIsNone(self.p.kind())
        row = self.tree.visualRect(self._index(head))
        self._press(QPoint(row.left() + 40, row.top() + 12))
        self.assertFalse(head.isExpanded())

    def test_a_press_on_how_many_more_opens_the_heading(self):
        self._at(240)
        head = self._head("Beds and ground")
        _keys, boxes, more = self._strip(head)
        self.assertGreater(more, 1)
        self._press(boxes[-1].center())
        self.assertTrue(head.isExpanded())
        self.assertIsNone(self.p.kind())

    def _at_the_end_with(self, key: str) -> None:
        """A thing chosen, with its settings under the list, and the list
        scrolled to its end in a laptop's window."""
        self._at(420, 620)
        self.assertTrue(self.p.choose(key))
        self._settle()
        bar = self.tree.verticalScrollBar()
        bar.setValue(bar.maximum())
        self._settle()
        self.assertGreater(bar.value(), 0)

    def test_the_first_press_counts_in_a_list_scrolled_to_its_end(self):
        """It did nothing (V5.13, F496): the press put the settings away, the
        list grew into their room and slid from under the pointer."""
        self._at_the_end_with("fence")
        head = self._head("Around the yard")
        keys, boxes, _more = self._strip(head)
        self._press(boxes[1].center())
        self.assertEqual(self.p.row_key(), keys[1])

    def test_a_look_into_another_group_keeps_what_was_chosen(self):
        self._at_the_end_with("fence")
        head = self._head("Around the yard")
        row = self.tree.visualRect(self._index(head))
        self._press(QPoint(row.left() + 40, row.top() + 12))
        self.assertTrue(head.isExpanded())
        self.assertEqual(self.p.kind().key, "fence")

    def test_two_presses_are_as_good_as_one(self):
        """On a picture the second fell on the row that had come under the
        pointer, and chose that."""
        head = self._head("For wildlife")
        keys, boxes, _more = self._strip(head)
        self._press(boxes[2].center(), twice=True)
        self.assertEqual(self.p.kind().key, keys[2])
        other = self._head("Around the yard")
        row = self.tree.visualRect(self._index(other))
        self._press(QPoint(row.left() + 40, row.top() + 12), twice=True)
        self.assertTrue(other.isExpanded())

    # ── What is said ────────────────────────────────────────────────────────

    def test_a_picture_under_a_heading_says_its_name(self):
        from src.yard_rows import words_of
        self._at(240)
        for head in self.p.groups():
            index = self._index(head)
            rect = self.tree.visualRect(index)
            keys, boxes, more = self._strip(head)
            said = [self.rows.tooltip_at(rect, index, b.center()) for b in boxes]
            self.assertEqual("\n".join(said).split("\n"),
                             [words_of(k) for k in keys],
                             "the last box says those there was no room for")
            self.assertEqual(self.rows.tooltip_at(
                rect, index, QPoint(rect.left() + 30, rect.top() + 6)), "")

    def test_a_screen_reader_is_told_what_is_in_a_heading(self):
        from src.yard_rows import words_of
        for head, (_words, keys) in zip(self.p.groups(), Y.PALETTE):
            self.assertEqual(
                head.data(0, Qt.ItemDataRole.AccessibleDescriptionRole),
                ", ".join(words_of(k) for k in keys if k != "custom"))


if __name__ == "__main__":
    unittest.main()
