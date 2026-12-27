"""
pdf_sheet.py — the paper the printed plan is written on (F415, V5.11;
docs/plans/V5.11-a-plan-to-read-outdoors.md).

Design principle P11 — see docs/DESIGN_PHILOSOPHY.md.

The printed plan is read outdoors, at arm's length, by a person with soil on
their hands. Until V5.11 its lists were 5-point type, its sentences stopped at
95 letters whatever their size, and half of most pages was white. Every page is
now written through one :class:`Paper`, which holds the rules:

* **Lengths are millimetres** from the corner of the printed area, and type is
  in points. Nothing is written smaller than :data:`LEAST_PT`: :meth:`Paper.write`
  is the one place words reach the page, and it will not.
* **Words are wrapped by how wide they are**, never by counting letters.
* **A block is not cut in half** by the foot of a page. It goes on to the next
  column, or the next sheet, whole.
* **The words written are kept** (:attr:`Paper.said`), so a test reads what is on
  the paper, how large and where, without reading a PDF.

The fonts are sized in the painter's own units, never in points: a point size is
physical, so Qt scales it by the printer's resolution a second time, and every
page of words once printed blank (V2.35, R4).
"""

from __future__ import annotations

import re
from typing import Callable, Iterable, NamedTuple, Optional

from PyQt6.QtCore import QMarginsF, QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor, QFont, QFontMetricsF, QPageLayout, QPageSize, QPainter, QPen,
    QPolygonF,
)
from PyQt6.QtPrintSupport import QPrinter

from src.branding import APP_NAME

# ── What it is printed in ───────────────────────────────────────────────────
#
# Each at least 4.5:1 on white (``tests/test_pdf_sheet.py`` measures them). The
# app's own pale greens are for its dark screen: on paper they all but vanished
# (V3.18, R1).
INK = "#1f2a22"          # what is read (14.9:1)
HEAD = "#1b5e20"         # headings (7.9:1)
MUTED = "#4a5a4f"        # what is read second (7.3:1)
RULE = "#c3d0c0"         # a thin line: never the only thing that says something
WASH = "#eef5ea"         # behind a box of words
CARE = "#fdf5df"         # behind a box that says to take care
#: The Overview's status words, in the screen's colours deepened for white
#: (V3.78, F287).
STATUS_INK = {"good": "#2e7d32", "look": "#9a4f00", "plan": "#546e7a"}

#: The smallest type on any page, in points. A book is about 10.
LEAST_PT = 9.0
MM_PER_PT = 25.4 / 72.0
#: Round the printed area (mm): what a home printer can reach, and a hole punch.
MARGIN_MM = 13.0
#: Kept at the foot of the printed area for the page's own line (mm).
FOOT_MM = 7.0
#: How many of a font's own units make a millimetre: a font is sized in whole
#: units, so a point is told to a third of a hundredth of a millimetre.
_UNITS = 100
FAMILY = "Arial"


class Type(NamedTuple):
    """How something is written."""
    points: float
    bold: bool = False
    ink: str = INK
    italic: bool = False

    @property
    def leading(self) -> float:
        """From one line to the next (mm)."""
        return self.points * MM_PER_PT * 1.32


TITLE = Type(22, True, HEAD)
SECTION = Type(17, True, HEAD)
AGAIN = Type(11, True, MUTED)
HEADING = Type(12, True, HEAD)
NAME = Type(10.5, True)
BODY = Type(10)
STRONG = Type(10, True)
SMALL = Type(9, ink=MUTED)
LATIN = Type(9, ink=MUTED, italic=True)
MARK = Type(9, True)


class Said(NamedTuple):
    """Something written on the paper: where (mm), how large (points), and in
    what ink."""
    page: int
    words: str
    x: float
    y: float
    width: float
    height: float
    points: float
    ink: str = INK


_fonts: dict = {}


def font(how: Type) -> QFont:
    """``how`` as a font, in the paper's units (:data:`_UNITS` to a mm)."""
    key = (max(LEAST_PT, how.points), how.bold, how.italic)
    if key not in _fonts:
        f = QFont(FAMILY)
        f.setPixelSize(round(key[0] * MM_PER_PT * _UNITS))
        f.setBold(how.bold)
        f.setItalic(how.italic)
        _fonts[key] = f
    return _fonts[key]


def wide(words: str, how: Type) -> float:
    """How wide ``words`` are on the paper (mm)."""
    return QFontMetricsF(font(how)).horizontalAdvance(words) / _UNITS


def _broken(word: str, how: Type, width: float) -> list:
    """A word wider than its column (a web address), in pieces that fit."""
    out, cur = [], ""
    for letter in word:
        if cur and wide(cur + letter, how) > width:
            out.append(cur)
            cur = ""
        cur += letter
    return out + [cur]


#: A figure and the unit it is in.
_MEASURE = re.compile(r"(\d) (m²|m³|mm|cm|km|m|L|hours?)(?![\w²³])")


def whole(words: str) -> str:
    """``words`` marked to stay on one line, wherever a paragraph is wrapped."""
    return words.replace(" ", "\0")


def _words(line: str) -> list:
    """``line``'s words, a figure with its unit as one: "80 cm" ended a line at
    "80" and began the next with "cm.", where it reads as nothing. A dot between
    two facts stays with the first, so no line starts with one."""
    out: list = []
    for word in _MEASURE.sub("\\1\0\\2", " ".join(line.split())).split():
        if word == "·" and out:
            out[-1] += " ·"
        else:
            out.append(word.replace("\0", " "))
    return out


def wrapped(words: str, how: Type, width: float) -> list:
    """``words`` in lines no wider than ``width``. Nothing is ever cut."""
    lines: list = []
    for part in str(words or "").split("\n"):
        cur = ""
        for word in _words(part):
            longer = f"{cur} {word}" if cur else word
            if wide(longer, how) <= width:
                cur = longer
                continue
            if cur:
                lines.append(cur)
            pieces = ([word] if wide(word, how) <= width
                      else _broken(word, how, width))
            lines.extend(pieces[:-1])
            cur = pieces[-1]
        lines.append(cur)
    return lines


def fitted(words: str, how: Type, width: float) -> str:
    """``words`` on one line of ``width``, ended with "…" when they do not fit."""
    if wide(words, how) <= width:
        return words
    while words and wide(words.rstrip(" ,(") + "…", how) > width:
        words = words[:-1]
    return words.rstrip(" ,(") + "…"


def folded(words: str, how: Type, width: float, most: int = 2) -> list:
    """``words`` on up to ``most`` lines, the last ended with "…" when there is
    more. A second name in brackets starts a line of its own where it can, as it
    does in the app's lists (``list_photos.fold_parts``)."""
    if wide(words, how) <= width:
        return [words]
    head, bracket, tail = words.partition(" (")
    if bracket and most >= 2 and wide(head, how) <= width:
        rest = wrapped("(" + tail, how, width)
        lines = [head] + rest
    else:
        lines = wrapped(words, how, width)
    if len(lines) <= most:
        return lines
    return lines[:most - 1] + [fitted(" ".join(lines[most - 1:]), how, width)]


# ── What flows down a page ──────────────────────────────────────────────────

class Row(NamedTuple):
    """One line of a block: how tall it is, and what draws it at (x, y)."""
    height: float
    draw: Callable[[float, float], None]


class Block:
    """Something that is kept whole: a heading with its sentences, a step, a box.

    ``add`` puts words in it; ``lay`` says how tall it is at a width. ``tint``
    makes a box of it. ``after`` is the room beneath (mm)."""

    def __init__(self, *, tint: str = "", after: float = 3.0):
        self.tint, self.after = tint, after
        self._parts: list = []

    def add(self, words: str, how: Type = BODY, *, indent: float = 0.0,
            mark: str = "", above: float = 0.0, right: str = "",
            right_how: Optional[Type] = None) -> "Block":
        """A paragraph. ``mark`` hangs to the left of its first line (a bullet
        or a number); ``right`` is written at the far end of that line."""
        self._parts.append((str(words or ""), how, indent, mark, above, right,
                            right_how or SMALL))
        return self

    def draw(self, height: float, how: Callable) -> "Block":
        """A drawing of ``height`` mm, made by ``how(paper, x, y, width)``."""
        self._parts.append((None, how, height))
        return self

    def then(self, other: "Block") -> "Block":
        """``other``'s words and drawings after this one's, kept with them."""
        self._parts += other._parts
        return self

    def rows(self, paper: "Paper", width: float) -> list:
        pad = 3.0 if self.tint else 0.0
        out: list = []
        for part in self._parts:
            if part[0] is None:
                _none, how, height = part
                out.append(Row(height, lambda x, y, how=how: how(
                    paper, x + pad, y, width - 2 * pad)))
                continue
            words, how, indent, mark, above, right, right_how = part
            room = width - 2 * pad - indent
            first = room - (wide(right, right_how) + 3 if right else 0)
            lines = wrapped(words, how, first)
            if right and len(lines) > 1:       # only the first line gives way
                lead = lines[0]
                lines = [lead] + wrapped(words[len(lead):].strip(), how, room)
            for n, line in enumerate(lines):
                out.append(Row(
                    how.leading + (above if n == 0 else 0.0),
                    self._line(paper, line, how, pad + indent, width - pad,
                               mark if n == 0 else "",
                               above if n == 0 else 0.0,
                               right if n == 0 else "", right_how)))
        return out

    @staticmethod
    def _line(paper, line, how, left, right_edge, mark, above, right,
              right_how) -> Callable:
        def draw(x: float, y: float) -> None:
            at = y + above
            if mark:
                paper.write(x + left - wide(mark, how) - 0.2 * how.points, at,
                            mark, how)
            paper.write(x + left, at, line, how)
            if right:
                # On the line's own baseline, whatever the two sizes are.
                drop = (how.points - right_how.points) * MM_PER_PT
                paper.write(x + right_edge - wide(right, right_how),
                            at + drop, right, right_how)
        return draw

    def lay(self, paper: "Paper", width: float) -> tuple:
        """``(height, draw(x, y))`` of the block at ``width``."""
        rows = self.rows(paper, width)
        pad = 2.6 if self.tint else 0.0
        height = sum(r.height for r in rows) + 2 * pad

        def draw(x: float, y: float) -> None:
            if self.tint:
                paper.box(QRectF(x, y, width, height), self.tint, radius=1.6)
            at = y + pad
            for row in rows:
                row.draw(x, at)
                at += row.height
        return height, draw


# ── The paper ───────────────────────────────────────────────────────────────

class Paper:
    """A PDF being written, a page at a time. ``y`` is how far down the page the
    writing has got; ``width`` and ``height`` are what there is to write on, with
    the foot of the page left out."""

    #: How wide a letter page is between :data:`MARGIN_MM` (mm), for whoever
    #: lays something out before there is a paper; :attr:`width` is measured.
    ACROSS = 215.9 - 2 * MARGIN_MM

    def __init__(self, path: str, name: str = ""):
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setOutputFileName(path)
        printer.setPageSize(QPageSize(QPageSize.PageSizeId.Letter))
        printer.setPageMargins(
            QMarginsF(MARGIN_MM, MARGIN_MM, MARGIN_MM, MARGIN_MM),
            QPageLayout.Unit.Millimeter)
        printer.setDocName(name or APP_NAME)
        printer.setCreator(APP_NAME)
        painter = QPainter()
        if not painter.begin(printer):
            raise RuntimeError(f"Could not open {path} for writing")
        self.printer, self.painter, self.name = printer, painter, name
        area = printer.pageRect(QPrinter.Unit.Millimeter)
        self.width = area.width()
        self.height = area.height() - FOOT_MM
        self._dots = printer.resolution() / 25.4
        self.steady()
        self.page, self.y = 1, 0.0
        self.said: list = []
        #: What could not be drawn, in words for whoever printed it.
        self.lacking: list = []
        self._again = ""

    def steady(self) -> None:
        """The painter as every part expects it: a millimetre to a unit, the
        whole page, nothing see-through. Also what puts it right after a part
        that stopped half way through its drawing."""
        p = self.painter
        p.resetTransform()
        p.scale(self._dots, self._dots)
        p.setClipping(False)
        p.setOpacity(1.0)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

    def without(self, what: str) -> None:
        """Call from the ``except`` block of a part that could not be drawn: the
        plan goes on without it, the log has why, and :attr:`lacking` says so to
        the person, who would otherwise find out at the nursery."""
        from src.log import get_logger
        get_logger(__name__).warning("The printed plan was made without %s",
                                     what, exc_info=True)
        self.lacking.append(what)
        self.steady()

    # ── Turning over ─────────────────────────────────────────────────────

    def turn(self) -> None:
        """Another sheet. One in the middle of a section says whose it is."""
        self._foot()
        self.printer.newPage()
        self.page += 1
        self.y = 0.0
        if self._again:
            self.write(0, 0, f"{self._again}, continued", AGAIN)
            self.y = AGAIN.leading + 2.5

    def _foot(self) -> None:
        at = self.height + FOOT_MM - SMALL.leading
        number = str(self.page)
        room = self.width - wide(number, SMALL) - 6
        said = f"{self.name}  ·  {APP_NAME}" if self.name else APP_NAME
        self.write(0, at, fitted(said, SMALL, room), SMALL)
        self.write(self.width - wide(number, SMALL), at, number, SMALL)

    def close(self) -> None:
        """The last page's foot, and the file."""
        if self.painter.isActive():
            self._foot()
            self.painter.end()

    def left(self) -> float:
        """The room there is below (mm)."""
        return self.height - self.y

    def need(self, height: float) -> None:
        """``height`` mm more on this page, or the next one."""
        if height > self.left() and self.y > 0:
            self.turn()

    def section(self, title: str, note: str = "", *, sheet: bool = False,
                need: float = 60.0) -> None:
        """Start a part of the document: its title over a thin line, and a few
        words at the right. ``sheet`` starts it on a sheet of its own, for what
        is carried away by itself; any other starts here where ``need`` mm are
        left."""
        self._again = ""
        if self.y > 0:
            if sheet or self.left() < need + 9:
                self.turn()
            else:
                self.y += 9
        self._again = title
        self.write(0, self.y, title, SECTION)
        room = self.width - wide(title, SECTION) - 8
        if note and wide(note, SMALL) <= room:
            self.write(self.width - wide(note, SMALL), self.y + 3.0, note, SMALL)
            note = ""
        self.y += SECTION.leading + 0.6
        self.line(0, self.y, self.width, self.y)
        self.y += 3.4
        if note:
            self.para(note, SMALL)
            self.y += 1.4

    # ── Words ────────────────────────────────────────────────────────────

    def write(self, x: float, y: float, words: str, how: Type = BODY, *,
              halo: str = "", turn: float = 0.0) -> None:
        """``words`` with the top of their line at ``(x, y)``. The one place
        words reach the paper: never under :data:`LEAST_PT`, and kept in
        :attr:`said`. ``halo`` is a colour round the letters, for words over a
        drawing; ``turn`` turns them about their middle, in degrees."""
        if not words:
            return
        f = font(how)
        points = max(LEAST_PT, how.points)
        w, h = wide(words, how), how.leading
        p = self.painter
        p.save()
        p.setFont(f)
        p.translate(x, y)
        if turn:
            p.translate(w / 2, h / 2)
            p.rotate(turn)
            p.translate(-w / 2, -h / 2)
        p.scale(1.0 / _UNITS, 1.0 / _UNITS)
        base = QPointF(0, (h - points * MM_PER_PT) / 2 * _UNITS
                       + 0.905 * points * MM_PER_PT * _UNITS)
        if halo:
            p.setPen(QColor(halo))
            by = 0.045 * points * MM_PER_PT * _UNITS
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1),
                           (-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)):
                p.drawText(base + QPointF(dx * by, dy * by), words)
        p.setPen(QColor(how.ink))
        p.drawText(base, words)
        p.restore()
        if turn % 180 in (90, -90):
            x, y, w, h = x + (w - h) / 2, y + (h - w) / 2, h, w
        self.said.append(Said(self.page, words, x, y, w, h, points, how.ink))

    def middle(self, x: float, y: float, words: str, how: Type = BODY,
               **more) -> None:
        """``words`` centred on ``(x, y)``."""
        self.write(x - wide(words, how) / 2, y - how.leading / 2, words, how,
                   **more)

    def para(self, words: str, how: Type = BODY, *,
             width: float = 0.0) -> None:
        """A paragraph down the page, on to the next where it must."""
        for line in wrapped(words, how, width or self.width):
            self.need(how.leading)
            self.write(0, self.y, line, how)
            self.y += how.leading

    # ── Shapes ───────────────────────────────────────────────────────────

    def line(self, x1: float, y1: float, x2: float, y2: float,
             ink: str = RULE, wide_mm: float = 0.3) -> None:
        self.painter.setPen(QPen(QColor(ink), wide_mm))
        self.painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

    def box(self, rect: QRectF, fill: str = "", edge: str = "",
            wide_mm: float = 0.3, radius: float = 0.0) -> None:
        p = self.painter
        p.setPen(QPen(QColor(edge), wide_mm) if edge else Qt.PenStyle.NoPen)
        p.setBrush(QColor(fill) if fill else Qt.BrushStyle.NoBrush)
        if radius:
            p.drawRoundedRect(rect, radius, radius)
        else:
            p.drawRect(rect)

    # ── Columns ──────────────────────────────────────────────────────────

    def measure(self, blocks: Iterable[Block], columns: int = 2,
                gutter: float = 8.0, width: float = 0.0) -> float:
        """How tall ``blocks`` are down ``columns`` even columns (mm)."""
        width = ((width or self.width) - gutter * (columns - 1)) / columns
        todo = [(b.lay(self, width)[0], b.after, None) for b in blocks]
        if not todo:
            return 0.0
        tall = self._evenest(todo, sum(h + a for h, a, _d in todo), columns)
        n, deepest = 0, 0.0
        for count in self._columns(todo, tall, columns):
            part = todo[n:n + count]
            n += count
            if part:
                deepest = max(deepest, sum(h + a for h, a, _d in part)
                              - part[-1][1])
        return deepest

    def flow(self, blocks: Iterable[Block], columns: int = 2,
             gutter: float = 8.0, x: float = 0.0, width: float = 0.0) -> None:
        """``blocks`` down ``columns`` columns, in order, each kept whole. Where
        the page has room for the rest of them the columns are made as even as
        they can be; otherwise they are filled and go on to the next sheet.
        ``x`` and ``width`` are the part of the page they go down."""
        width = ((width or self.width) - gutter * (columns - 1)) / columns
        todo: list = []
        for block in blocks:
            height, draw = block.lay(self, width)
            if height > self.height - 12:             # longer than any page
                todo += [(r.height, 0.0, r.draw)
                         for r in block.rows(self, width)]
                todo[-1] = (todo[-1][0], block.after, todo[-1][2])
            else:
                todo.append((height, block.after, draw))
        while todo:
            room = self.left()
            if self._columns(todo, room, 1)[0] == 0:
                if self.y <= 0 or self.y <= AGAIN.leading + 2.6:
                    room = self.height             # draw it and be done
                else:
                    self.turn()
                    continue
            fits = sum(self._columns(todo, room, columns)) >= len(todo)
            tall = self._evenest(todo, room, columns) if fits else room
            deepest = 0.0
            for n, count in enumerate(self._columns(todo, tall, columns)):
                at = self.y
                for height, after, draw in todo[:count]:
                    draw(x + n * (width + gutter), at)
                    deepest = max(deepest, at + height - self.y)
                    at += height + after
                todo = todo[count:]
            if todo:
                self.turn()
            else:
                self.y += deepest

    @staticmethod
    def _columns(todo: list, tall: float, columns: int) -> list:
        """How many of ``todo`` go in each column of ``tall`` mm."""
        out, i = [], 0
        for _n in range(columns):
            used, count = 0.0, 0
            while i < len(todo) and used + todo[i][0] <= tall + 1e-6:
                used += todo[i][0] + todo[i][1]
                i, count = i + 1, count + 1
            out.append(count)
        return out

    def _evenest(self, todo: list, room: float, columns: int) -> float:
        """The least height at which every one of ``todo`` still has a place."""
        low, high = 0.0, room
        for _step in range(18):
            mid = (low + high) / 2
            if sum(self._columns(todo, mid, columns)) >= len(todo):
                high = mid
            else:
                low = mid
        return high


# ── What every drawing to scale has ─────────────────────────────────────────

def scale_and_north(paper: Paper, right: float, y: float, k: float) -> float:
    """A bar of whole metres and the way north, ending at ``right``. Returns
    where they start."""
    metres = next((n for n in (1, 2, 5, 10, 20, 50) if n * k >= 13), 100)
    long, words = metres * k, f"{metres} m"
    mid = y + SMALL.leading / 2
    x = right - 4
    p = paper.painter
    p.setPen(QPen(QColor(INK), 0.35))
    p.drawLine(QPointF(x, mid + 2.2), QPointF(x, mid - 1.0))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(INK))
    p.drawPolygon(QPolygonF([QPointF(x, mid - 2.4), QPointF(x - 1.1, mid + 0.2),
                             QPointF(x + 1.1, mid + 0.2)]))
    paper.write(x - 1.6 - wide("N", SMALL), y, "N", SMALL)
    x -= 8 + wide("N", SMALL)
    paper.write(x - wide(words, SMALL), y, words, SMALL)
    x -= wide(words, SMALL) + 2
    p.setPen(QPen(QColor(INK), 0.35))
    p.drawLine(QPointF(x - long, mid), QPointF(x, mid))
    for end in (x - long, x):
        p.drawLine(QPointF(end, mid - 1.1), QPointF(end, mid + 1.1))
    return x - long
