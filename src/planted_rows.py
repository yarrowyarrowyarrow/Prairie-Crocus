"""
planted_rows.py — Design › Planted, a row for each kind: its photograph, how
many there are, who it feeds, and its own twelve months (F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

A row was two or three lines of small type: *flowers Jun–Aug · fruit Aug–Sep ·
food for 22 kinds: 9 bees, 7 butterflies and moths, …*. The owner had asked for
all of it (what eats this, and when) and then for less to read. The row's text
is still every word of that, for a screen reader and for a search; what is
drawn is the same facts as marks in fixed places, so that the list reads down
as well as across:

* **the months** stand under one line of letters at the top
  (:class:`MonthsHeader`), a flower's months in the flower's own colour and
  its fruit's beneath, this month's column lit all the way down;
* **who it feeds** is a sign for each group of animals and how many kinds;
* a community is a row of the same shape, its photograph four of its members'
  and its months theirs together.

Nothing here counts: a row is handed ``what_it_feeds``' answer for its plant.
"""

from __future__ import annotations

from datetime import datetime
from typing import Iterable, NamedTuple

from PyQt6.QtCore import QEvent, QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import (
    QListWidget, QStyle, QStyledItemDelegate, QWidget,
)

from src import flower_colour, glyphs
from src import picture_style as ps
from src.photo_tiles import Tile, draw_photo, photos
from src.pictures import bar, face, fitted, width_of
from src.season_picture import SWATCHES

ROW_ROLE = Qt.ItemDataRole.UserRole + 7

#: The groups in the order the signs stand.
GROUPS = ("lepidoptera", "bee", "bird", "other_insect", "mammal")

#: How the kinds may be put in order: ``(key, what the box says)``.
SORTS = (("most", "Most planted"), ("first", "First to flower"),
         ("feeds", "Feeds the most"), ("name", "A to Z"))


class Row(NamedTuple):
    """What a row draws."""
    name: str
    count: str                   # "×34", or a community's "×2 · 24 plants"
    tiles: tuple                 # one photograph, or up to four members'
    bloom: tuple = ()            # for each month, the colours in flower
    fruit: frozenset = frozenset()
    animals: tuple = ()          # ((group, kinds), …)
    note: str = ""               # in their place, where nothing is known of it


def colour_of(plant: dict) -> str:
    """The colour a plant's months are drawn in: its flower's first."""
    found = flower_colour.colours(plant or {})
    return SWATCHES.get(found[0] if found else "", SWATCHES[""])


def row_of(name: str, count: str, tiles: Iterable[Tile], food: dict,
           members: Iterable[tuple], note: str = "") -> Row:
    """A :class:`Row` from ``what_it_feeds``' answer ``food``. ``members`` is
    ``[(colour, months in flower)]``: one for a plant, each for a community."""
    bloom = [[] for _ in range(12)]
    for colour, months in members:
        for m in months or ():
            if colour not in bloom[m - 1]:
                bloom[m - 1].append(colour)
    counts = (food or {}).get("animals") or {}
    return Row(name, count, tuple(tiles)[:4],
               tuple(tuple(c[:3]) for c in bloom),
               frozenset((food or {}).get("fruit") or ()),
               tuple((g, counts[g]) for g in GROUPS if counts.get(g)), note)


def order(rows: list, by: str) -> list:
    """``[(plant id, count, name, food)]`` in one of :data:`SORTS`' orders. A
    plant with no flowering month recorded goes last by month (P9: not known,
    not never)."""
    def bloom(food):
        return min((food or {}).get("bloom") or [99])

    def feeds(food):
        return sum(((food or {}).get("animals") or {}).values())
    keys = {
        "most": lambda r: (-r[1], r[2].lower()),
        "first": lambda r: (bloom(r[3]), r[2].lower()),
        "feeds": lambda r: (-feeds(r[3]), r[2].lower()),
        "name": lambda r: r[2].lower(),
    }
    return sorted(rows, key=keys.get(by, keys["most"]))


# ── Where things stand in a row ─────────────────────────────────────────────

PAD, PHOTO, HIGH = 8, 44, 56


def _strip(width: float) -> tuple:
    """``(left, a month's width)`` of the months in a row ``width`` wide: a
    wider panel gives them more, and the names keep the rest."""
    cell = max(8.0, min(19.0, (width - 290) / 12))
    return width - PAD - 12 * cell, cell


class RowPainter(QStyledItemDelegate):
    """Draws a :class:`Row` in place of its item's text."""

    def __init__(self, view: QListWidget):
        super().__init__(view)
        self._view = view
        photos().landed.connect(self._landed)

    def _landed(self, _url: str) -> None:
        self._view.viewport().update()

    def sizeHint(self, option, index) -> QSize:          # noqa: N802 (Qt)
        return QSize(min(200, self._view.viewport().width()), HIGH)

    def paint(self, p, option, index) -> None:           # noqa: D102 (Qt)
        row = index.data(ROW_ROLE)
        if row is None:
            return super().paint(p, option, index)
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        box = QRectF(option.rect)
        state = option.state
        if state & QStyle.StateFlag.State_Selected:
            p.fillRect(box, QColor(ps.CHOSEN))
        elif state & QStyle.StateFlag.State_MouseOver:
            p.fillRect(box, QColor(ps.HOVER))
        p.translate(box.topLeft())
        w = box.width()
        self._photo(p, row)
        left = PAD + PHOTO + 10
        strip, cell = _strip(w)
        self._months(p, row, strip, cell)
        room = strip - left - 10
        self._said(p, row, left, room)
        p.setPen(QColor(ps.CARD))
        p.drawLine(QPointF(0, HIGH - 0.5), QPointF(w, HIGH - 0.5))
        if state & QStyle.StateFlag.State_HasFocus:
            p.setPen(QColor(ps.HEAD))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRect(QRectF(0.5, 0.5, w - 1, HIGH - 2))
        p.restore()

    def _photo(self, p, row: Row) -> None:
        top = (HIGH - PHOTO) / 2
        if len(row.tiles) <= 1:
            for tile in row.tiles:
                draw_photo(p, QRectF(PAD, top, PHOTO, PHOTO), tile, 7)
            return
        half = PHOTO / 2 - 1
        for i, tile in enumerate(row.tiles):
            draw_photo(p, QRectF(PAD + (i % 2) * (half + 2),
                                 top + (i // 2) * (half + 2), half, half),
                       tile, 4)

    def _said(self, p, row: Row, left: float, room: float) -> None:
        name = face(self._view, ps.TEXT, True)
        words = row.name
        if width_of(name, words) > room and " (" in words:
            words = words.split(" (")[0]
        p.setFont(name)
        p.setPen(QColor(ps.INK))
        p.drawText(QRectF(left, 8, room, 20), Qt.AlignmentFlag.AlignLeft
                   | Qt.AlignmentFlag.AlignVCenter, fitted(name, words, room))
        small = face(self._view, ps.SMALL)
        p.setFont(small)
        p.setPen(QColor(ps.HEAD))
        line = QRectF(left, 29, room, 18)
        side = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        p.drawText(line, side, fitted(small, row.count, room))
        x = left + width_of(small, row.count) + 12
        if row.note:
            p.setPen(QColor(ps.BODY))
            p.drawText(QRectF(x, 29, left + room - x, 18), side,
                       fitted(small, row.note, left + room - x))
        for group, n in row.animals:
            said = str(n)
            wide = 19 + width_of(small, said)
            if x + wide > left + room:
                break
            glyphs.animal(p, QRectF(x, 30, 16, 16), group, ps.MUTED, ps.CARD)
            p.setFont(small)
            p.setPen(QColor(ps.BODY))
            p.drawText(QRectF(x + 19, 29, 40, 18), side, said)
            x += wide + 8

    def _months(self, p, row: Row, left: float, cell: float) -> None:
        now = datetime.now().month
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(ps.CHOSEN))
        p.drawRect(QRectF(left + (now - 1) * cell, 0, cell, HIGH))
        top = 15
        track = ps.mix(ps.WELL, ps.CARD, 0.65)
        bar(p, QRectF(left, top, 12 * cell, 15), track, 3, "both")
        for i, colours in enumerate(row.bloom):
            x = left + i * cell + 0.75
            tall = 15 / max(1, len(colours))
            for j, colour in enumerate(colours):
                bar(p, QRectF(x, top + j * tall, cell - 1.5, tall), colour,
                    2.5, "both" if len(colours) == 1 else "none")
        for m in row.fruit:
            bar(p, QRectF(left + (m - 1) * cell + 0.75, top + 19,
                          cell - 1.5, 6), ps.FRUIT, 2.5, "both")


class MonthsHeader(QWidget):
    """The twelve letters over the rows' months, in line with them whatever
    the list's width and scroll bar."""

    def __init__(self, view: QListWidget, words: str = "", parent=None):
        super().__init__(parent)
        self._view, self._words = view, words
        self.setFixedHeight(20)
        self.setAccessibleName(f"The months, January to December: {words}")
        view.viewport().installEventFilter(self)

    def eventFilter(self, obj, event) -> bool:           # noqa: N802 (Qt)
        try:
            if event.type() == QEvent.Type.Resize:
                self.update()
        except RuntimeError:             # deleted with its panel
            pass
        return False

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        view = self._view.viewport()
        at = view.mapTo(self._view, QPointF(0, 0).toPoint()).x()
        strip, cell = _strip(view.width())
        now = datetime.now().month
        small = face(self, ps.SMALL)
        p.setFont(small)
        p.setPen(QColor(ps.MUTED))
        room = at + strip - 10
        if width_of(small, self._words) <= room:
            p.drawText(QRectF(0, 0, room, 16), Qt.AlignmentFlag.AlignRight
                       | Qt.AlignmentFlag.AlignVCenter, self._words)
        for m in range(1, 13):
            x = at + strip + (m - 1) * cell
            p.setFont(face(self, ps.SMALL, m == now))
            p.setPen(QColor(ps.INK if m == now else ps.MUTED))
            p.drawText(QRectF(x - 4, 0, cell + 8, 16),
                       Qt.AlignmentFlag.AlignCenter,
                       ps.MONTH_INITIALS[m - 1])
            if m == now:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(ps.LINK))
                p.drawEllipse(QPointF(x + cell / 2, 17.5), 1.8, 1.8)
