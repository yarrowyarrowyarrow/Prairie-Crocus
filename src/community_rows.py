"""
community_rows.py — Placement › Communities, a row for each: its name, and
under it a photograph of every plant in it (F414, V5.10;
docs/plans/V5.10-the-lists-in-photographs.md).

Design principle P10 — see docs/DESIGN_PHILOSOPHY.md.

Fifty-two names in one size of type, three of them "Boreal …" on one screen,
and what each was only after a click. A community is the plants that live
together, so that is what its row shows:

* **every one of them**, once each, in the community's own order, side by side
  in one line. Four in a square, as Design › Planted has them, would leave out
  half of a community of eight. A row with no room for all says how many more
  ("+2") rather than draw them too narrow to know;
* **nothing beside the name.** The facts that stood there until V3.60 were, the
  owner said, "not very useful/necessary for selecting them": they are in the
  row's tip and on its page. Hovering over a photograph names that plant;
* **no name is cut** (QF-10, R21: at 1366 px the list once cut them all to
  twelve letters). One too long for its line is folded onto a second.

:class:`CommunityTree` is the list, and an item keeps its whole name as its
text, which is what a screen reader, the menu and Place read.
"""

from __future__ import annotations

from typing import Iterable

from PyQt6.QtCore import (
    QByteArray, QEvent, QMimeData, QPointF, QRect, QRectF, QSize, Qt,
    pyqtSlot,
)
from PyQt6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import (
    QAbstractItemView, QStyle, QStyledItemDelegate, QToolTip, QTreeWidget,
    QTreeWidgetItem, QTreeWidgetItemIterator,
)

from src import picture_style as ps
from src.list_photos import (
    CHOSEN, GROUND, HOVER, PHOTO, RULE, STEP, carry, folded, framed,
    photo_words,
)
from src.photo_tiles import photos, plant_rows, plant_tile
from src.plant_list_view import type_words

#: Drag a community from the list onto the mix (V1.87, as a plant is).
COMMUNITY_MIME = "application/x-sap-community-id"

#: An item's plants: the catalogue rows its photographs are drawn from.
PLANTS_ROLE = Qt.ItemDataRole.UserRole + 1

#: Qt's line separator, which a fold is written with. An escape, because the
#: character itself cannot be seen in an editor.
LINE = "\u2028"

#: The narrowest a photograph may be and still be known for its plant.
LEAST = 36
GAP = 3


def in_a_line(left: int, top: int, room: int, n: int) -> tuple:
    """``(boxes, more)``: where ``n`` photographs go side by side in ``room``
    px, as wide as the plant list's or an even share of the line. Where that
    share is under :data:`LEAST`, the last box is for how many ``more``."""
    shown = min(n, max(1, (room + GAP) // (LEAST + GAP)))
    if not shown:
        return [], 0
    wide = min(PHOTO.width(), (room - GAP * (shown - 1)) // shown)
    return ([QRect(left + i * (wide + GAP), top, wide, PHOTO.height())
             for i in range(shown)], n - shown + 1 if shown < n else 0)


class CommunityRows(QStyledItemDelegate):
    """Draws a community's row, and the arrow that opens its variations."""

    TOP, LINE_H, UNDER, FOOT = 5, 18, 3, 8
    LEFT, RIGHT = 2, 8

    def __init__(self, tree: "CommunityTree"):
        super().__init__(tree)
        self._tree = tree
        self._name_font = QFont()
        self._name_font.setPixelSize(ps.TEXT)
        self._name_font.setBold(True)
        self._small_font = QFont()
        self._small_font.setPixelSize(ps.SMALL)
        photos().landed.connect(self._landed)

    @pyqtSlot(str)
    def _landed(self, _url: str) -> None:
        self._tree.viewport().update()

    # ── What goes where ─────────────────────────────────────────────────────

    def _room(self, index) -> int:
        """What a row's name and photographs have, whatever its indent."""
        depth, parent = 1, index.parent()
        while parent.isValid():
            depth, parent = depth + 1, parent.parent()
        return max(LEAST, self._tree.viewport().width() - self.LEFT
                   - self.RIGHT - depth * self._tree.indentation())

    def _photographs(self, rect: QRect, index, plants, lines: int) -> tuple:
        top = rect.top() + self.TOP + lines * self.LINE_H + self.UNDER
        return in_a_line(rect.left() + self.LEFT, top, self._room(index),
                         len(plants))

    def initStyleOption(self, option, index) -> None:          # noqa: N802
        """The name as it is drawn, folded: ``tests/_cell_fit.py`` reads it."""
        super().initStyleOption(option, index)
        if index.data(PLANTS_ROLE) is not None:
            option.font = self._name_font
            option.fontMetrics = QFontMetrics(self._name_font)
        option.text = LINE.join(folded(index.data() or "", option.fontMetrics,
                                       self._room(index)))

    def _lines(self, index) -> list:
        return folded(index.data() or "", QFontMetrics(self._name_font),
                      self._room(index))

    def sizeHint(self, option, index) -> QSize:                # noqa: N802
        plants = index.data(PLANTS_ROLE)
        if plants is None:                        # a heading over communities
            return super().sizeHint(option, index)
        return QSize(0, self.TOP + len(self._lines(index)) * self.LINE_H
                     + (self.UNDER + PHOTO.height() if plants else 0)
                     + self.FOOT)

    # ── Painting ────────────────────────────────────────────────────────────

    def paint(self, p, option, index) -> None:                 # noqa: D102
        plants = index.data(PLANTS_ROLE)
        if plants is None:
            return super().paint(p, option, index)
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
        p.setPen(QPen(QColor(RULE), 1))
        p.drawLine(row.left(), row.bottom(), row.right(), row.bottom())
        if state & QStyle.StateFlag.State_Children:
            self._arrow(p, rect, bool(state & QStyle.StateFlag.State_Open))
        lines = self._lines(index)
        p.setFont(self._name_font)
        p.setPen(QColor(ps.INK))
        for i, words in enumerate(lines):
            p.drawText(QRect(rect.left() + self.LEFT,
                             rect.top() + self.TOP + i * self.LINE_H,
                             self._room(index), self.LINE_H),
                       int(Qt.AlignmentFlag.AlignVCenter
                           | Qt.AlignmentFlag.AlignLeft), words)
        boxes, more = self._photographs(rect, index, plants, len(lines))
        for box, plant in zip(boxes[:-1] if more else boxes, plants):
            framed(p, QRectF(box), plant)
        if more:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(ps.WELL))
            p.drawRoundedRect(QRectF(boxes[-1]), 6, 6)
            p.setFont(self._small_font)
            p.setPen(QColor(ps.BODY))
            p.drawText(boxes[-1], int(Qt.AlignmentFlag.AlignCenter), f"+{more}")
        p.restore()

    def _arrow(self, p, rect: QRect, is_open: bool) -> None:
        """Beside the name, pointing at it or down at the variations."""
        x = rect.left() - self._tree.indentation() / 2
        y = rect.top() + self.TOP + self.LINE_H / 2
        far, near = 4.5, 2.5
        points = ([(-far, -near), (far, -near), (0, near)] if is_open
                  else [(-near, -far), (near, 0), (-near, far)])
        p.save()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(ps.BODY))
        p.drawPolygon(QPolygonF([QPointF(x + a, y + b) for a, b in points]))
        p.restore()

    # ── Tips ────────────────────────────────────────────────────────────────

    def tooltip_at(self, rect: QRect, index, pos) -> str:
        """The plant under ``pos``: its names, its kind and whose the
        photograph is. ``""`` elsewhere, where the row's own tip speaks."""
        plants = index.data(PLANTS_ROLE)
        if not plants:
            return ""
        boxes, more = self._photographs(rect, index, plants,
                                        len(self._lines(index)))
        for i, box in enumerate(boxes):
            if not box.contains(pos):
                continue
            if more and i == len(boxes) - 1:
                return "\n".join(q.get("common_name") or ""
                                 for q in plants[i:])
            plant = plants[i]
            return "\n".join(w for w in (
                f"{plant.get('common_name', '')} "
                f"({plant.get('scientific_name') or '—'})",
                type_words(plant), photo_words(plant)) if w)
        return ""

    def helpEvent(self, event, view, option, index):           # noqa: N802
        if event is not None and event.type() == QEvent.Type.ToolTip:
            said = self.tooltip_at(option.rect, index, event.pos())
            if said:
                QToolTip.showText(event.globalPos(), said, view)
                return True
        return super().helpEvent(event, view, option, index)


class CommunityTree(QTreeWidget):
    """The library: a row for each community, its variations under its arrow.
    A row can be dragged, and carries the community's id."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAccessibleName("Plant communities")
        self.setHeaderHidden(True)
        self.setIndentation(16)
        self.setMouseTracking(True)
        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.verticalScrollBar().setSingleStep(STEP)
        self.setDragEnabled(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self.setItemDelegate(CommunityRows(self))
        # A plant's catalogue row does not change while the app runs, but for
        # its colour (``recolour``), and the list is filled again at every
        # letter typed in the search.
        self._row_of: dict = {}

    def know(self, entries: Iterable[dict]) -> None:
        """Read the plants of these communities (``get_library_index``'s
        entries) in one query, before :meth:`item` is asked for each."""
        need = {p for e in entries for p in e["member_ids"]
                if p not in self._row_of}
        if need:
            self._row_of.update(plant_rows(need))

    def item(self, entry: dict, tip: str) -> QTreeWidgetItem:
        """The row for one community."""
        plants = tuple(self._row_of[p] for p in dict.fromkeys(
            entry["member_ids"]) if p in self._row_of)
        item = QTreeWidgetItem([entry["name"]])
        item.setData(0, Qt.ItemDataRole.UserRole, entry["id"])
        item.setData(0, PLANTS_ROLE, plants)
        item.setToolTip(0, tip)
        item.setData(0, Qt.ItemDataRole.AccessibleDescriptionRole, ", ".join(
            q.get("common_name") or "" for q in plants))
        return item

    def recolour(self, plant_id: int, colour: str) -> None:
        """A person has given a plant a colour of its own: it is round the
        plant's photograph in every row, as it is in the plant list."""
        if plant_id in self._row_of:
            self._row_of[plant_id]["marker_color"] = colour
            self.viewport().update()

    def tiles(self) -> list:
        """The photographs in the list now, for *Photo credits*."""
        found, it = {}, QTreeWidgetItemIterator(self)
        while it.value() is not None:
            for plant in it.value().data(0, PLANTS_ROLE) or ():
                found.setdefault(plant["id"], plant)
            it += 1
        return [plant_tile(q) for q in found.values()]

    def resizeEvent(self, event) -> None:                      # noqa: N802
        """A name that was one line may be two, and the row is then taller."""
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self.scheduleDelayedItemsLayout()

    # ── Dragging (V1.87) ────────────────────────────────────────────────────

    def startDrag(self, _actions) -> None:                     # noqa: N802
        items = self.selectedItems()
        if items:
            carry(self, self.mimeData(items),
                  items[0].data(0, PLANTS_ROLE) or ())

    def mimeTypes(self):                                       # noqa: N802
        return [COMMUNITY_MIME]

    def supportedDragActions(self):                            # noqa: N802
        return Qt.DropAction.CopyAction

    def mimeData(self, items):                                 # noqa: N802
        md = QMimeData()
        for it in items:
            pid = it.data(0, Qt.ItemDataRole.UserRole)
            if pid:
                md.setData(COMMUNITY_MIME, QByteArray(str(int(pid)).encode()))
                break
        return md
