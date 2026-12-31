"""
month_chart.py — the design's year as a chart: a column a month, made of the
colours in flower, with what is in fruit and to harvest beneath, and a month
to press (F408, V5.03; docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md.

The owner has called the month by month "far and away the most useful
information" since V3.55, when it was twelve rows of words. It is one picture
now, and the picture is also the way in: **pressing a month opens it** on the
page beneath (``picked``), and so do the arrow keys, Home and End.

``season_picture`` says what is drawn; nothing is worked out here. The same
chart leads the Overview without its two lower rows, where a press opens the
page this one belongs to.
"""

from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPen

from src import picture_style as ps
from src.pictures import Picture, bar, face
from src.season_picture import SWATCHES, month_words, words

_MIDDLE = Qt.AlignmentFlag.AlignCenter
_LEFT = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter


class MonthChart(Picture):
    """See the module notes. ``lower`` draws the fruit and harvest rows."""

    picked = pyqtSignal(int)

    TOP, LETTERS, ROW, THICK = 18, 20, 24, 24
    GUTTER = 52

    def __init__(self, parent=None, *, lower: bool = True, plot: int = 96):
        super().__init__(parent)
        self._lower, self._plot = lower, plot
        self._months: list = []
        self._now = self._chosen = self._over = 0
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumWidth(200)
        self.setFixedHeight(self.TOP + plot + self.LETTERS
                            + (2 * self.ROW + 8 if lower else 2))

    # ── What it shows ────────────────────────────────────────────────────

    def show_months(self, months: list, *, now: int = 0,
                    chosen: int = 0) -> None:
        self._months, self._now = list(months), now
        self._chosen = chosen
        self._say()
        self.update()

    def months(self) -> list:
        return list(self._months)

    def chosen(self) -> int:
        return self._chosen

    def choose(self, month: int) -> None:
        """Open ``month`` as a press would."""
        if month not in [m.month for m in self._months]:
            return
        self._chosen = month
        self._say()
        self.update()
        self.picked.emit(month)

    def _say(self) -> None:
        at = next((m for m in self._months if m.month == self._chosen), None)
        self.say(words(self._months))
        self.setAccessibleDescription(month_words(at) if at else "")

    # ── Where things are ─────────────────────────────────────────────────

    def _gutter(self) -> float:
        return self.GUTTER if self._lower else 0.0

    def _cell(self) -> float:
        return (self.width() - self._gutter()) / max(1, len(self._months))

    def _column(self, i: int) -> QRectF:
        return QRectF(self._gutter() + i * self._cell(), 0, self._cell(),
                      self.height())

    def _at(self, pos) -> int:
        """The month under ``pos``, or 0."""
        for i, month in enumerate(self._months):
            if self._column(i).contains(QPointF(pos)):
                return month.month
        return 0

    # ── Drawing ──────────────────────────────────────────────────────────

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        if not self._months:
            return
        small, strong = face(self, ps.SMALL), face(self, ps.SMALL, True)
        foot = self.TOP + self._plot
        most = max([m.flowers for m in self._months] + [1])
        heat = max([max(m.fruit, m.harvest) for m in self._months] + [1])
        for i, month in enumerate(self._months):
            col = self._column(i)
            if month.month in (self._chosen, self._over):
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(ps.CHOSEN if month.month == self._chosen
                                  else ps.HOVER))
                p.drawRoundedRect(col.adjusted(1, 0, -1, 0), 6, 6)
        p.setPen(QPen(QColor(ps.EDGE), 1))
        p.drawLine(QPointF(self._gutter(), foot + 0.5),
                   QPointF(self.width(), foot + 0.5))
        for i, month in enumerate(self._months):
            col = self._column(i)
            chosen = month.month == self._chosen
            self._zones.append((col, month_words(month)))
            top = self._stack(p, col, month, foot, most)
            p.setFont(strong if chosen else small)
            if month.flowers or month.gap:
                p.setPen(QColor(ps.STATUS["look"] if month.gap else
                                ps.INK if chosen else ps.BODY))
                p.drawText(QRectF(col.left() - 4, top - 17, col.width() + 8,
                                  15), _MIDDLE, str(month.flowers))
            self._letter(p, col, month, foot)
            if self._lower:
                y = foot + self.LETTERS + 4
                self._heat(p, col, y, month.fruit, heat, ps.FRUIT)
                self._heat(p, col, y + self.ROW, month.harvest, heat,
                           ps.HARVEST)
        if self._lower:
            p.setFont(small)
            p.setPen(QColor(ps.MUTED))
            y = foot + self.LETTERS + 4
            for words_, at in (("Flower", foot - 20), ("Fruit", y),
                               ("Harvest", y + self.ROW)):
                p.drawText(QRectF(0, at, self.GUTTER - 4, self.ROW - 4),
                           _LEFT, words_)

    def _stack(self, p, col: QRectF, month, foot: float, most: int) -> float:
        """The month's column, colour on colour; its top."""
        wide = min(self.THICK, col.width() - 6)
        left = col.center().x() - wide / 2
        if not month.flowers:
            if month.gap:
                pen = QPen(QColor(ps.STATUS["look"]), 1.5,
                           Qt.PenStyle.CustomDashLine)
                pen.setDashPattern([3, 3])
                p.setPen(pen)
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(QRectF(left + 1, foot - 14, wide - 2, 14),
                                  3, 3)
                return foot - 14
            return foot
        unit = self._plot / most
        y, last = foot, len(month.colours) - 1
        for i, (key, n) in enumerate(month.colours):
            tall = n * unit
            # A hair of the card between two colours, never more than the
            # colour itself.
            gap = min(1.5, tall / 3) if i < last else 0.0
            bar(p, QRectF(left, y - tall + gap, wide, tall - gap),
                SWATCHES[key], 4, "top" if i == last else "none")
            y -= tall
        return y

    def _letter(self, p, col: QRectF, month, foot: float) -> None:
        now = month.month == self._now
        p.setFont(face(self, ps.SMALL, now or month.month == self._chosen))
        p.setPen(QColor(ps.INK if now or month.month == self._chosen
                        else ps.MUTED))
        at = QRectF(col.left(), foot + 3, col.width(), 15)
        p.drawText(at, _MIDDLE, ps.MONTH_INITIALS[month.month - 1])
        if now:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(ps.LINK))
            p.drawEllipse(QPointF(col.center().x(), foot + 19.5), 2, 2)

    def _heat(self, p, col: QRectF, y: float, n: int, most: int,
              colour: str) -> None:
        cell = QRectF(col.left() + 2, y, col.width() - 4, self.ROW - 4)
        if not n:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(ps.WELL))
            p.drawEllipse(cell.center(), 1.5, 1.5)
            return
        bar(p, cell, ps.mix(colour, ps.CARD, 0.22 + 0.36 * n / most), 4,
            "both")
        p.setFont(face(self, ps.SMALL))
        p.setPen(QColor(ps.INK))
        p.drawText(cell, _MIDDLE, str(n))

    # ── Pointing, pressing, the arrow keys ───────────────────────────────

    def mouseMoveEvent(self, event):                     # noqa: N802 (Qt)
        over = self._at(event.position())
        if over != self._over:
            self._over = over
            self.update()

    def leaveEvent(self, event):                         # noqa: N802 (Qt)
        self._over = 0
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):                    # noqa: N802 (Qt)
        month = self._at(event.position())
        if event.button() == Qt.MouseButton.LeftButton and month:
            self.choose(month)

    def keyPressEvent(self, event):                      # noqa: N802 (Qt)
        order = [m.month for m in self._months]
        if not order:
            return super().keyPressEvent(event)
        at = order.index(self._chosen) if self._chosen in order else -1
        key = event.key()
        if key == Qt.Key.Key_Left:
            self.choose(order[(at - 1) % len(order)])
        elif key == Qt.Key.Key_Right:
            self.choose(order[(at + 1) % len(order)])
        elif key == Qt.Key.Key_Home:
            self.choose(order[0])
        elif key == Qt.Key.Key_End:
            self.choose(order[-1])
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.choose(self._chosen or self._now or order[0])
        else:
            super().keyPressEvent(event)
