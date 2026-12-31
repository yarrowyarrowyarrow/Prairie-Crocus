"""
yard_rows.py — Placement › Yard, a picture of each thing beside its name, and
under a closed heading the pictures of what is in it (F414, V5.12;
docs/plans/V5.12-the-yards-things-made-real.md).

Design principle P13 — see docs/DESIGN_PHILOSOPHY.md.

The list opened as five headings over an empty panel, and some of its signs
showed another thing (a snag, a dead tree left standing, was a living spruce; a
bench an aeroplane's seat). The owner, 28 December 2026: "You can add pics to the
yard list", from the 3D once its things had been made real.

* **A picture is of the thing as your own yard draws it**, taken from the app's
  3D page by ``scripts/make_yard_pictures.py`` and shipped in
  ``html/assets/yard/<key>.jpg``. Change how a thing is drawn and take its
  picture again.
* **A kind with no picture keeps its sign** (``yard_kinds.icon_of``): *Custom*
  is whatever a person makes of it. The sign is also what the map marks a thing
  with, so the chosen kind's name under the list still has it.
* **Pressing a picture under a closed heading chooses that thing**, and opens its
  group; anywhere else on the heading opens or closes it, as it did. **A heading
  is a button and never the chosen row** (V5.13, F496): when a press made it so,
  what was chosen was put away with its settings, and in a list scrolled to its
  end everything slid from under the pointer before it was let go. The first
  press did nothing.

An item's text keeps its sign and its name; a screen reader is told the name.
"""

from __future__ import annotations

import os
from functools import lru_cache

from PyQt6.QtCore import QEvent, QPointF, QRect, QRectF, QSize, Qt
from PyQt6.QtGui import (
    QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen, QPixmap,
    QPolygonF,
)
from PyQt6.QtWidgets import (
    QAbstractItemView, QStyle, QStyledItemDelegate, QToolTip, QTreeWidget,
)

from src import picture_style as ps
from src import yard_kinds as yk
from src.community_rows import in_a_line
from src.list_photos import CHOSEN, GROUND, HOVER, PHOTO, RULE, STEP, folded
from src.resources import resource_path

#: A row's kind (``yard_kinds.BY_KEY``) or action (``yard_kinds.ACTIONS``).
KEY_ROLE = Qt.ItemDataRole.UserRole
WORDS_ROLE = Qt.ItemDataRole.AccessibleTextRole

#: Where the pictures are, and the size they are kept at: four times a row's.
FOLDER = ("html", "assets", "yard")
KEPT = QSize(4 * PHOTO.width(), 4 * PHOTO.height())


@lru_cache(maxsize=None)
def picture(key: str) -> QPixmap | None:
    """The picture of a kind or an action, or ``None`` for one with none."""
    path = resource_path(*FOLDER, f"{key}.jpg")
    if not os.path.exists(path):
        return None
    pix = QPixmap(path)
    return None if pix.isNull() else pix


@lru_cache(maxsize=256)
def _fitted(key: str, wide: int, high: int) -> QPixmap | None:
    """The middle of a picture at ``wide`` by ``high`` of the screen's own
    pixels. (Painted straight down from four times the size it is all edges.)"""
    pix = picture(key)
    if pix is None:
        return None
    scaled = pix.scaled(wide, high,
                        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                        Qt.TransformationMode.SmoothTransformation)
    return scaled.copy((scaled.width() - wide) // 2,
                       (scaled.height() - high) // 2, wide, high)


def draw_picture(p: QPainter, box: QRect, key: str) -> None:
    """A thing's picture in ``box``, or its sign where it has none."""
    ratio = p.device().devicePixelRatioF() if p.device() else 1.0
    pix = _fitted(key, round(box.width() * ratio), round(box.height() * ratio))
    shape = QPainterPath()
    shape.addRoundedRect(QRectF(box), 6.0, 6.0)
    p.save()
    if pix is not None:
        p.setClipPath(shape)
        p.drawPixmap(box, pix)
    else:
        p.fillPath(shape, QColor(ps.WELL))
        font = QFont(p.font())
        font.setPixelSize(20)
        p.setFont(font)
        p.setPen(QColor(ps.INK))
        p.drawText(box, int(Qt.AlignmentFlag.AlignCenter), yk.icon_of(key))
    p.restore()


class YardRows(QStyledItemDelegate):
    """Draws a thing's row, and a heading with what is under it."""

    PAD, GAP = 4, 12
    LINE_H, UNDER, FOOT = 26, 1, 8

    def __init__(self, tree: "YardTree"):
        super().__init__(tree)
        self._tree = tree
        self._font = QFont()
        self._font.setPixelSize(ps.TEXT)
        self._font.setBold(True)

    # ── What goes where ─────────────────────────────────────────────────────

    @staticmethod
    def _is_heading(index) -> bool:
        return not index.parent().isValid()

    def _keys(self, index) -> list:
        model = index.model()
        return [model.index(i, 0, index).data(KEY_ROLE)
                for i in range(model.rowCount(index))]

    def _strip(self, rect: QRect, index) -> tuple:
        """``(boxes, more)``: the pictures under a closed heading."""
        if self._tree.isExpanded(index):
            return [], 0
        room = self._tree.viewport().width() - self._tree.indentation() \
            - 2 * self.PAD
        return in_a_line(rect.left() + self.PAD,
                         rect.top() + self.LINE_H + self.UNDER, room,
                         len(self._keys(index)))

    def key_at(self, rect: QRect, index, pos) -> str:
        """The thing whose picture under a closed heading is at ``pos``."""
        if not self._is_heading(index):
            return ""
        boxes, more = self._strip(rect, index)
        for key, box in zip(self._keys(index),
                            boxes[:-1] if more else boxes):
            if box.contains(pos):
                return key
        return ""

    def _name_room(self) -> int:
        return max(60, self._tree.viewport().width()
                   - 2 * self._tree.indentation() - PHOTO.width()
                   - 2 * self.PAD - self.GAP)

    def _lines(self, index) -> list:
        """The name on one line or two; on three where the list is narrow or
        the lettering wide, for a row is tall enough to hold them."""
        name, metrics = index.data(WORDS_ROLE) or "", QFontMetrics(self._font)
        lines = folded(name, metrics, self._name_room())
        if len(lines) == 2 and "…" in lines[1] and name.startswith(lines[0]):
            lines[1:] = folded(name[len(lines[0]):], metrics, self._name_room())
        return lines

    def initStyleOption(self, option, index) -> None:          # noqa: N802
        """The name as it is drawn: ``tests/_cell_fit.py`` reads it."""
        super().initStyleOption(option, index)
        option.font = self._font
        option.fontMetrics = QFontMetrics(self._font)
        option.text = (index.data() or "" if self._is_heading(index)
                       else "\u2028".join(self._lines(index)))

    def sizeHint(self, option, index) -> QSize:                # noqa: N802
        if not self._is_heading(index):
            words = (len(self._lines(index))
                     * QFontMetrics(self._font).lineSpacing())
            return QSize(0, max(PHOTO.height() + 2 * self.PAD,
                                words + self.PAD))
        if self._tree.isExpanded(index) or not self._keys(index):
            return QSize(0, self.LINE_H + 2)
        return QSize(0, self.LINE_H + self.UNDER + PHOTO.height() + self.FOOT)

    # ── Painting ────────────────────────────────────────────────────────────

    def paint(self, p, option, index) -> None:                 # noqa: D102
        rect, state = option.rect, option.state
        # The whole row, the arrow's column with it: the tree has drawn an
        # arrow there already, half way down a row this tall.
        row = QRect(0, rect.top(), self._tree.viewport().width(), rect.height())
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        p.fillRect(row, QColor(
            CHOSEN if state & QStyle.StateFlag.State_Selected else
            HOVER if state & QStyle.StateFlag.State_MouseOver else GROUND))
        p.setFont(self._font)
        if self._is_heading(index):
            self._heading(p, rect, index)
        else:
            self._thing(p, rect, index)
        p.setPen(QPen(QColor(RULE), 1))
        p.drawLine(row.left(), row.bottom(), row.right(), row.bottom())
        p.restore()

    def _thing(self, p, rect: QRect, index) -> None:
        box = QRect(rect.left() + self.PAD,
                    rect.top() + (rect.height() - PHOTO.height()) // 2,
                    PHOTO.width(), PHOTO.height())
        draw_picture(p, box, index.data(KEY_ROLE) or "")
        p.setPen(QColor(ps.INK))
        p.drawText(QRect(box.right() + 1 + self.GAP, rect.top(),
                         self._name_room(), rect.height()),
                   int(Qt.AlignmentFlag.AlignVCenter
                       | Qt.AlignmentFlag.AlignLeft),
                   "\n".join(self._lines(index)))

    def _heading(self, p, rect: QRect, index) -> None:
        self._arrow(p, rect, self._tree.isExpanded(index))
        p.setPen(QColor(ps.HEAD))
        p.drawText(QRect(rect.left() + self.PAD, rect.top(),
                         rect.width() - self.PAD, self.LINE_H),
                   int(Qt.AlignmentFlag.AlignVCenter
                       | Qt.AlignmentFlag.AlignLeft), index.data() or "")
        boxes, more = self._strip(rect, index)
        for key, box in zip(self._keys(index), boxes[:-1] if more else boxes):
            draw_picture(p, box, key)
        if more:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(ps.WELL))
            p.drawRoundedRect(QRectF(boxes[-1]), 6, 6)
            p.setPen(QColor(ps.BODY))
            p.drawText(boxes[-1], int(Qt.AlignmentFlag.AlignCenter),
                       f"+{more}")

    def _arrow(self, p, rect: QRect, is_open: bool) -> None:
        """Beside the heading, pointing at it or down at what is under it."""
        x = rect.left() - self._tree.indentation() / 2 + 1
        y = rect.top() + self.LINE_H / 2
        far, near = 4.5, 2.5
        points = ([(-far, -near), (far, -near), (0, near)] if is_open
                  else [(-near, -far), (near, 0), (-near, far)])
        p.save()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(ps.HEAD))
        p.drawPolygon(QPolygonF([QPointF(x + a, y + b) for a, b in points]))
        p.restore()

    # ── Tips ────────────────────────────────────────────────────────────────

    def tooltip_at(self, rect: QRect, index, pos) -> str:
        """The thing under ``pos`` in a closed heading, or those there was no
        room for. ``""`` elsewhere, where the row's own tip speaks."""
        if not self._is_heading(index):
            return ""
        keys = self._keys(index)
        boxes, more = self._strip(rect, index)
        for i, box in enumerate(boxes):
            if box.contains(pos):
                shown = keys[i:] if more and i == len(boxes) - 1 else keys[i:i + 1]
                return "\n".join(words_of(k) for k in shown)
        return ""

    def helpEvent(self, event, view, option, index):           # noqa: N802
        if event is not None and event.type() == QEvent.Type.ToolTip:
            said = self.tooltip_at(option.rect, index, event.pos())
            if said:
                QToolTip.showText(event.globalPos(), said, view)
                return True
        return super().helpEvent(event, view, option, index)


def words_of(key: str) -> str:
    """A kind's or an action's name."""
    return yk.ACTIONS[key][0] if key in yk.ACTIONS else yk.BY_KEY[key].words


class YardTree(QTreeWidget):
    """The Yard list: five headings, and under each what a person can add."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAccessibleName("Things in a yard")
        self.setHeaderHidden(True)
        self.setRootIsDecorated(True)
        self.setIndentation(16)
        self.setMouseTracking(True)
        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.verticalScrollBar().setSingleStep(STEP)
        self.setItemDelegate(YardRows(self))
        self._pressed = None
        self._down = None                      # the heading being pressed
        self._was_heading = False              # was the last press on one?
        # A heading is one line when it is open and has its pictures when not.
        self.expanded.connect(lambda _i: self.scheduleDelayedItemsLayout())
        self.collapsed.connect(lambda _i: self.scheduleDelayedItemsLayout())

    def _heading_at(self, at):
        item = self.itemAt(at)
        return item if item is not None and item.parent() is None else None

    def mousePressEvent(self, event) -> None:                  # noqa: N802
        """On a heading the tree hears nothing yet: see the top of the file."""
        self._down = (self._heading_at(event.position().toPoint())
                      if event.button() == Qt.MouseButton.LeftButton else None)
        self._was_heading = self._down is not None
        if self._down is None:
            super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:                # noqa: N802
        """A press let go where it began, and where that was, for whoever
        hears ``itemClicked``."""
        at, head, self._down = event.position().toPoint(), self._down, None
        if self._was_heading and head is None:
            return
        self._pressed = at
        if head is None:
            super().mouseReleaseEvent(event)
        elif self._heading_at(at) is head:
            self.itemClicked.emit(head, 0)
        self._pressed = None

    def mouseDoubleClickEvent(self, event) -> None:            # noqa: N802
        """The second press of two on a heading is not another: its group is
        open by then, and what lies under the pointer is something else."""
        if not self._was_heading:
            super().mouseDoubleClickEvent(event)

    def pressed_key(self, item) -> str:
        """The thing whose picture has just been pressed in ``item``, a closed
        heading; ``""`` for the rest of it, or from the keyboard."""
        if self._pressed is None:
            return ""
        index = self.indexFromItem(item)
        return self.itemDelegate().key_at(self.visualRect(index), index,
                                          self._pressed)

    def resizeEvent(self, event) -> None:                      # noqa: N802
        """A name that was one line may be two."""
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self.scheduleDelayedItemsLayout()
