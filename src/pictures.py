"""
pictures.py — the Design tab's small drawn things: a bar, bars from a low to a
high, a whole in its parts and the key to it, a dial, a scale of steps (F408,
V5.03; docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

Every one is a :class:`Picture`: it **says itself** to a screen reader in the
words a sighted person reads off it, and names what is under the pointer. A
picture shows figures it is handed and works none out.

* **A range is drawn as one** (P9): :class:`RangeBars` fills solid to the low
  figure (at least this) and pale on to the high one (as much as this), from
  nought, on one scale down the whole set.
* **Thin and quiet**: marks under 24 px, rounded only at the end that carries
  the value, no grid behind them.
* A picture takes the width it is given and sets its own height, so a page is
  the same page from 320 px to 720.
"""

from __future__ import annotations

import html
from typing import NamedTuple, Optional

from PyQt6.QtCore import QEvent, QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import (
    QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen,
)
from PyQt6.QtWidgets import QSizePolicy, QToolTip, QWidget

from src import picture_style as ps
from src.tips import wrapped

_LEFT = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
_RIGHT = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
_MIDDLE = Qt.AlignmentFlag.AlignCenter


def face(widget: QWidget, px: int, bold: bool = False) -> QFont:
    """The app's typeface at ``px``."""
    font = QFont(widget.font())
    font.setPixelSize(px)
    font.setBold(bold)
    return font


def show_with_page(widget: QWidget, on: bool) -> None:
    """``setVisible``, for a widget that may not be on its page yet. One with
    no parent is a window of its own, and told to show itself it opened as
    one, for an instant, at every edit: five of them on the Overview (V5.10).
    It is shown with the page it is put on."""
    if on and widget.parentWidget() is None:
        widget.setAttribute(
            Qt.WidgetAttribute.WA_WState_ExplicitShowHide, False)
    else:
        widget.setVisible(on)


def width_of(font: QFont, words: str) -> float:
    return QFontMetricsF(font).horizontalAdvance(words)


def fitted(font: QFont, words: str, width: float) -> str:
    """``words``, or as much as fits in ``width`` and an ellipsis."""
    return QFontMetricsF(font).elidedText(
        words, Qt.TextElideMode.ElideRight, max(0.0, width))


def bar(painter: QPainter, rect: QRectF, colour, radius: float = 4.0,
        ends: str = "right") -> None:
    """A filled bar, rounded at the end that carries its value: ``right``,
    ``top``, ``both`` or ``none``."""
    if rect.width() <= 0 or rect.height() <= 0:
        return
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(colour))
    r = min(radius, rect.width() / 2, rect.height() / 2)
    if ends == "none" or r <= 0:
        painter.drawRect(rect)
        return
    if ends == "both":
        painter.drawRoundedRect(rect, r, r)
        return
    path = QPainterPath()
    if ends == "top":
        path.moveTo(rect.bottomLeft())
        path.lineTo(rect.left(), rect.top() + r)
        path.quadTo(rect.topLeft(), QPointF(rect.left() + r, rect.top()))
        path.lineTo(rect.right() - r, rect.top())
        path.quadTo(rect.topRight(), QPointF(rect.right(), rect.top() + r))
        path.lineTo(rect.bottomRight())
    else:
        path.moveTo(rect.topLeft())
        path.lineTo(rect.right() - r, rect.top())
        path.quadTo(rect.topRight(), QPointF(rect.right(), rect.top() + r))
        path.lineTo(rect.right(), rect.bottom() - r)
        path.quadTo(rect.bottomRight(),
                    QPointF(rect.right() - r, rect.bottom()))
        path.lineTo(rect.bottomLeft())
    path.closeSubpath()
    painter.drawPath(path)


def plain(words: str) -> str:
    """``words`` for the pointer to show. Qt reads a tooltip that has a tag in it
    as markup, and a picture may name a plant or a bed as a design's writer
    named it: words, never markup (V4.32, V5.11)."""
    if "<" not in words:
        return words
    return f"<p>{html.escape(words)}</p>".replace("\n", "<br>")


class Picture(QWidget):
    """Something drawn that can say itself (see the module notes)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._zones: list = []             # [(QRectF, words)]
        self.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Fixed)

    def say(self, words: str) -> None:
        """What a screen reader is given for the whole picture."""
        self.setAccessibleName(words)

    def tell(self, words: str) -> None:
        """The same words for a screen reader and for the pointer."""
        self.say(words)
        self.setToolTip(plain(words))

    def words_at(self, pos) -> str:
        for rect, words in reversed(self._zones):
            if words and rect.contains(QPointF(pos)):
                return words
        return ""

    def event(self, event):                              # noqa: D102 (Qt)
        if event.type() == QEvent.Type.ToolTip:
            words = plain(self.words_at(event.pos())) or self.toolTip()
            if words:
                QToolTip.showText(event.globalPos(), wrapped(words), self)
            else:
                QToolTip.hideText()
                event.ignore()
            return True
        return super().event(event)

    def _painter(self) -> QPainter:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        self._zones = []
        return painter


# ── One share of a whole ────────────────────────────────────────────────────

class Meter(Picture):
    """A share as a filled track, with an optional mark to reach. A share
    that is a range is solid to its low end and pale on to its high one."""

    THICK = 8

    def __init__(self, parent=None, *, colour: str = ps.LEAF):
        super().__init__(parent)
        self._colour = colour
        self._share, self._mark, self._rest = 0.0, None, ps.WELL
        self._high = 0.0
        self.setFixedHeight(self.THICK + 4)
        self.setMinimumWidth(60)

    def show_share(self, share: float, words: str, *,
                   mark: Optional[float] = None, rest: str = ps.WELL,
                   colour: str = "", high: float = 0.0) -> None:
        self._share = max(0.0, min(1.0, float(share)))
        self._high = max(self._share, min(1.0, float(high)))
        self._mark, self._rest = mark, rest
        self._colour = colour or self._colour
        self.tell(words)
        self.update()

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        r = QRectF(0, 2, self.width(), self.THICK)
        bar(p, r, self._rest, self.THICK / 2, "both")
        for share, colour in ((self._high, ps.mix(self._colour, ps.CARD, .45)),
                              (self._share, self._colour)):
            if share > 0:
                full = QRectF(r)
                full.setWidth(max(self.THICK, r.width() * share))
                bar(p, full, colour, self.THICK / 2, "both")
        if self._mark is not None:
            x = r.left() + r.width() * self._mark
            p.setPen(QPen(QColor(ps.CARD), 4))
            p.drawLine(QPointF(x, 0), QPointF(x, self.height()))
            p.setPen(QPen(QColor(ps.INK), 1.5))
            p.drawLine(QPointF(x, 0), QPointF(x, self.height()))


# ── A low and a high, down a list ───────────────────────────────────────────

class Span(NamedTuple):
    """One row: its name, the least and the most, the figure said."""
    name: str
    low: float
    high: float
    figure: str
    words: str = ""
    note: str = ""


class RangeBars(Picture):
    """Rows of :class:`Span` on one scale from nought. Name, bar and figure
    on a line where the width allows, the bar beneath the words where not."""

    ROW, TALL, THICK = 25, 40, 10
    WIDE = 390                             # px: one line a row from here

    def __init__(self, parent=None, *, colour: str = ps.LEAF,
                 pale: str = ""):
        """``pale`` is the colour from the low figure on to the high one: the
        bar's own, faint, for a range; an empty track (``ps.WELL``) where the
        high figure is the most there is to have."""
        super().__init__(parent)
        self._colour = colour
        self._pale = pale or ps.mix(colour, ps.CARD, 0.45)
        self._rows: list = []
        self._most = 1.0
        self._line: Optional[tuple] = None
        self._foot = 0
        policy = self.sizePolicy()
        policy.setVerticalPolicy(QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.setMinimumWidth(180)

    def show_rows(self, rows: list, *, most: float = 0.0,
                  line: Optional[tuple] = None, words: str = "") -> None:
        """``line`` is ``(value, words)``: a level to compare against, drawn
        dashed across every row and named at its foot."""
        self._rows = list(rows)
        top = max([r.high for r in rows] + [line[0] if line else 0.0, 0.0])
        self._most = max(most, top) or 1.0
        self._line = line
        self._foot = 18 if line else 0
        self.say(words or ". ".join(
            r.words or f"{r.name}: {r.figure}" for r in rows))
        self.updateGeometry()
        self.update()

    def rows(self) -> list:
        return list(self._rows)

    def _wide(self) -> bool:
        return self.width() >= self.WIDE

    def heightForWidth(self, width: int) -> int:         # noqa: N802 (Qt)
        each = self.ROW if width >= self.WIDE else self.TALL
        return max(1, each * len(self._rows) + self._foot)

    def sizeHint(self) -> QSize:                         # noqa: N802 (Qt)
        return QSize(260, self.heightForWidth(max(self.width(), 180)))

    def _track(self) -> QRectF:
        """Where a bar may run, for the whole set (its y is each row's)."""
        if not self._wide():
            return QRectF(0, 0, self.width(), self.THICK)
        name = face(self, ps.TEXT)
        figure = face(self, ps.TEXT, True)
        left = max([width_of(name, r.name) for r in self._rows] or [0.0])
        right = max([width_of(figure, r.figure) for r in self._rows] or [0.0])
        left = min(left, self.width() * 0.42) + 10
        return QRectF(left, 0, max(40.0, self.width() - left - right - 12),
                      self.THICK)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        wide, track = self._wide(), self._track()
        each = self.ROW if wide else self.TALL
        name, figure = face(self, ps.TEXT), face(self, ps.TEXT, True)
        pale = self._pale
        for i, row in enumerate(self._rows):
            top = i * each
            box = QRectF(0, top, self.width(), each)
            text = QRectF(0, top, self.width(), each if wide else 22)
            p.setFont(name)
            p.setPen(QColor(ps.BODY))
            room = (track.left() - 10 if wide
                    else self.width() - width_of(figure, row.figure) - 8)
            p.drawText(QRectF(0, text.top(), room, text.height()), _LEFT,
                       fitted(name, row.name, room))
            p.setFont(figure)
            p.setPen(QColor(ps.INK))
            p.drawText(text, _RIGHT, row.figure)
            y = top + ((each - self.THICK) / 2 if wide else 25)
            r = QRectF(track.left(), y, track.width(), self.THICK)
            scale = track.width() / self._most
            high = QRectF(r.left(), y, max(3.0, row.high * scale), r.height())
            low = QRectF(r.left(), y, row.low * scale, r.height())
            if row.high > 0:
                bar(p, high, pale)
                bar(p, low, self._colour, 4.0,
                    "right" if row.high <= row.low else "none")
            self._zones.append((box, row.words or f"{row.name}: {row.figure}"))
        if self._line:
            self._draw_line(p, track, each * len(self._rows))

    def _draw_line(self, p, track: QRectF, foot: float) -> None:
        value, words = self._line
        x = min(track.left() + track.width() * min(1.0, value / self._most),
                self.width() - 1.0)
        pen = QPen(QColor(ps.INK), 1.5, Qt.PenStyle.CustomDashLine)
        pen.setDashPattern([3, 3])
        p.setPen(pen)
        if self._wide():
            p.drawLine(QPointF(x, 2), QPointF(x, foot))
        else:                       # past the bars alone, not the words
            for i in range(len(self._rows)):
                top = i * self.TALL + 25 - 4
                p.drawLine(QPointF(x, top), QPointF(x, top + self.THICK + 8))
        small = face(self, ps.SMALL)
        w = width_of(small, words)
        left = min(max(0.0, x - w / 2), self.width() - w)
        p.setFont(small)
        p.setPen(QColor(ps.MUTED))
        p.drawText(QRectF(left, foot, w + 2, self._foot), _LEFT, words)


# ── A few columns ───────────────────────────────────────────────────────────

class Columns(Picture):
    """One measure over a few steps, each column under its own figure:
    ``[(name, value, the figure)]``."""

    THICK = 24

    def __init__(self, parent=None, *, colour: str = ps.LEAF,
                 plot: int = 56):
        super().__init__(parent)
        self._colour, self._plot, self._steps = colour, plot, []
        self.setFixedHeight(18 + plot + 20)
        self.setMinimumWidth(150)

    def show_columns(self, steps: list, words: str) -> None:
        self._steps = list(steps)
        self.say(words)
        self.update()

    def columns(self) -> list:
        return list(self._steps)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        if not self._steps:
            return
        each = self.width() / len(self._steps)
        most = max(v for _n, v, _f in self._steps) or 1.0
        foot = 18.0 + self._plot
        p.setPen(QPen(QColor(ps.EDGE), 1))
        p.drawLine(QPointF(0, foot + .5), QPointF(self.width(), foot + .5))
        for i, (name, value, figure) in enumerate(self._steps):
            box = QRectF(i * each, 0, each, self.height())
            tall = max(2.0, self._plot * value / most) if value > 0 else 0.0
            wide = min(self.THICK, each * 0.6)
            bar(p, QRectF(box.center().x() - wide / 2, foot - tall, wide,
                          tall), self._colour, 4.0, "top")
            p.setFont(face(self, ps.SMALL, True))
            p.setPen(QColor(ps.INK))
            p.drawText(QRectF(box.left(), foot - tall - 18, each, 16),
                       _MIDDLE, figure)
            p.setFont(face(self, ps.SMALL))
            p.setPen(QColor(ps.MUTED))
            p.drawText(QRectF(box.left(), foot + 3, each, 16), _MIDDLE, name)
            self._zones.append((box, f"{name}: {figure}"))


# ── A whole and its parts ───────────────────────────────────────────────────

class Shares(Picture):
    """A whole cut into its parts along one bar, two pixels between them.
    Its words are a :class:`Key` beneath."""

    THICK = 14

    def __init__(self, parent=None):
        super().__init__(parent)
        self._parts: list = []
        self.setFixedHeight(self.THICK)
        self.setMinimumWidth(60)

    def show_parts(self, parts: list, words: str) -> None:
        """``[(words, how many, colour)]``; a part of none is not drawn. The
        pointer over a part reads "12 well recorded", or a fourth item's own
        words."""
        self._parts = [p for p in parts if p[1] > 0]
        self.tell(words)
        self.update()

    def parts(self) -> list:
        return list(self._parts)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        whole = sum(part[1] for part in self._parts)
        if not whole:
            return
        shape = QPainterPath()
        shape.addRoundedRect(QRectF(0, 0, self.width(), self.THICK), 4, 4)
        p.setClipPath(shape)
        room = self.width() - 2.0 * (len(self._parts) - 1)
        x = 0.0
        for words, n, colour, *said in self._parts:
            w = max(3.0, room * n / whole)
            r = QRectF(x, 0, w, self.THICK)
            p.fillRect(r, QColor(colour))
            self._zones.append((r, said[0] if said else f"{n} {words}"))
            x += w + 2


class Key(Picture):
    """Small marks with their words, on as many lines as they need. An entry
    is ``(colour, words)``, a dot of that colour, or ``(True, words)`` and
    ``(False, words)``, a tick and an empty ring."""

    LINE, MARK, GAP = 19, 14, 14

    def __init__(self, parent=None):
        super().__init__(parent)
        self._entries: list = []
        policy = self.sizePolicy()
        policy.setVerticalPolicy(QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.setMinimumWidth(100)

    def show_key(self, entries: list, words: str = "") -> None:
        self._entries = list(entries)
        self.say(words or ", ".join(w for _c, w in entries))
        show_with_page(self, bool(entries))
        self.updateGeometry()
        self.update()

    def entries(self) -> list:
        return list(self._entries)

    def _lay(self, width: float) -> list:
        """``[(x, line, its width)]`` for each entry at ``width``."""
        font = face(self, ps.SMALL)
        out, x, line = [], 0.0, 0
        for _mark, words in self._entries:
            w = self.MARK + width_of(font, words)
            if x and x + w > width:
                x, line = 0.0, line + 1
            out.append((x, line, w))
            x += w + self.GAP
        return out

    def heightForWidth(self, width: int) -> int:         # noqa: N802 (Qt)
        at = self._lay(width)
        return self.LINE * (at[-1][1] + 1) if at else 0

    def sizeHint(self) -> QSize:                         # noqa: N802 (Qt)
        wide = max(self.width(), 100)
        return QSize(wide, self.heightForWidth(wide))

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        font = face(self, ps.SMALL)
        for (mark, words), (x, line, w) in zip(self._entries,
                                               self._lay(self.width())):
            y = line * self.LINE
            mid = y + self.LINE / 2
            if mark is True:
                p.setPen(QPen(QColor(ps.HEAD), 2, Qt.PenStyle.SolidLine,
                              Qt.PenCapStyle.RoundCap,
                              Qt.PenJoinStyle.RoundJoin))
                p.drawPolyline([QPointF(x + 1, mid + .5),
                                QPointF(x + 4, mid + 3.5),
                                QPointF(x + 9.5, mid - 3.5)])
            elif mark is False:
                p.setPen(QPen(QColor(ps.MUTED), 1.4))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawEllipse(QPointF(x + 5, mid), 3.6, 3.6)
            else:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(mark))
                p.drawEllipse(QPointF(x + 5, mid), 4, 4)
            p.setFont(font)
            p.setPen(QColor(ps.BODY if mark is True else ps.MUTED))
            room = min(w, self.width() - x) - self.MARK
            p.drawText(QRectF(x + self.MARK, y, room + 3, self.LINE), _LEFT,
                       fitted(font, words, room + 3))


# ── The one large figure ────────────────────────────────────────────────────

class Dial(Picture):
    """A figure out of a whole, as an open ring with the figure inside."""

    def __init__(self, parent=None, *, size: int = 124,
                 colour: str = ps.LEAF):
        super().__init__(parent)
        self._colour, self._share = colour, 0.0
        self._figure, self._under = "", ""
        # The ring is open at its foot, so nothing stands in the last tenth.
        self.setFixedSize(size, round(size * 0.9))
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def show_figure(self, share: float, figure: str, under: str,
                    words: str, colour: str = "") -> None:
        self._share = max(0.0, min(1.0, float(share)))
        self._figure, self._under = figure, under
        self._colour = colour or self._colour
        self.tell(words)
        self.update()

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        thick, size = 10.0, self.width()
        whole = QRectF(0, 0, size, size)
        r = whole.adjusted(thick / 2 + 1, thick / 2 + 1,
                           -thick / 2 - 1, -thick / 2 - 1)
        start, sweep = 225, 270            # open at the foot, like a gauge
        cap = Qt.PenCapStyle.RoundCap
        p.setPen(QPen(QColor(ps.WELL), thick, Qt.PenStyle.SolidLine, cap))
        p.drawArc(r, int(start * 16), int(-sweep * 16))
        if self._share > 0:
            p.setPen(QPen(QColor(self._colour), thick,
                          Qt.PenStyle.SolidLine, cap))
            p.drawArc(r, int(start * 16), int(-sweep * self._share * 16))
        p.setFont(face(self, int(size * 0.31), True))
        p.setPen(QColor(ps.INK))
        p.drawText(whole.adjusted(0, -6, 0, -6), _MIDDLE, self._figure)
        p.setFont(face(self, ps.SMALL))
        p.setPen(QColor(ps.MUTED))
        p.drawText(QRectF(0, size * 0.68, size, 18), _MIDDLE, self._under)


# ── A few steps, and how far up them ────────────────────────────────────────

class Steps(Picture):
    """How far up a short scale something is: filled blocks of ``of``. Drawn
    beside its word, never instead of it."""

    def __init__(self, parent=None, *, of: int = 3, colour: str = ps.LEAF):
        super().__init__(parent)
        self._of, self._at, self._colour = of, 0, colour
        self.setFixedSize(of * 16 - 3, 12)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def show_step(self, at: int, words: str, colour: str = "") -> None:
        self._at = max(0, min(self._of, int(at)))
        self._colour = colour or self._colour
        self.tell(words)
        self.update()

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        for i in range(self._of):
            bar(p, QRectF(i * 16, 2, 13, 8),
                self._colour if i < self._at else ps.WELL, 2, "both")
