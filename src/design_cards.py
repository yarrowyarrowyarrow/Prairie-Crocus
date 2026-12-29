"""
design_cards.py — what every page of the Design tab is put together from: a
page that scrolls down, a card, a fold, a link, a small *why* (F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The rule the six pages follow is here, so that they read as one tab:

* **A card is one thing**: its title, a picture, a short line, one action. The
  title is the way in where there is more to see (*▸*); a filled button is only
  for something to do.
* **What takes a sentence to explain waits behind its** ⓘ (:class:`Why`) **or
  in a fold** (:class:`Fold`), one press away, said to a screen reader by name.
  A tooltip alone would be out of the keyboard's reach.
* **Nothing scrolls sideways, and nothing scrolls inside a page that scrolls.**
  A pair of cards stands side by side where the panel is wide enough
  (:class:`Pair`) and one under the other where it is not.
"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import (
    QEvent, QObject, QPointF, QRectF, QSize, Qt, pyqtSignal,
)
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QAbstractButton, QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QSizePolicy, QSlider, QToolButton, QVBoxLayout,
    QWidget,
)

from src import picture_style as ps
from src.pictures import face, show_with_page, width_of
from src.tips import wrapped

#: The words' styles, by what they are. Every label is clear: the app's own
#: background drew a darker block behind each line on a card.
TEXT = {
    "page": f"color: {ps.INK}; font-size: 17px; font-weight: bold;",
    "title": f"color: {ps.INK}; font-size: {ps.TITLE}px; font-weight: bold;",
    "figure": f"color: {ps.INK}; font-size: 20px; font-weight: bold;",
    "hero": f"color: {ps.INK}; font-size: {ps.HERO}px; font-weight: bold;",
    "body": f"color: {ps.BODY}; font-size: {ps.TEXT}px;",
    "strong": f"color: {ps.INK}; font-size: {ps.TEXT}px; font-weight: bold;",
    "note": f"color: {ps.MUTED}; font-size: {ps.SMALL}px;",
    "head": f"color: {ps.HEAD}; font-size: {ps.SMALL}px; font-weight: bold;",
}
_CARD = (f"QFrame#designCard {{ background: {ps.CARD}; border: 1px solid "
         f"{ps.EDGE}; border-radius: 10px; }}")
_LINK = (f"QPushButton {{ color: {ps.LINK}; background: transparent; border: "
         f"none; font-size: {ps.TEXT}px; min-height: 24px; padding: 0; "
         "text-align: left; }"
         f"QPushButton:hover {{ color: {ps.INK}; }}")
_ACTION = (f"QPushButton {{ background: {ps.EDGE}; color: {ps.INK}; border: "
           "1px solid #3d6b3d; border-radius: 6px; padding: 4px 14px; "
           f"font-size: {ps.TEXT}px; min-height: 24px; }}"
           "QPushButton:hover { border-color: #66bb6a; }")
_DO = (f"QPushButton {{ background: #2e7d32; color: #ffffff; border: none; "
       f"border-radius: 6px; padding: 5px 14px; font-size: {ps.TEXT}px; "
       "font-weight: bold; min-height: 24px; }"
       "QPushButton:hover { background: #388e3c; }")
_SLIDER = (f"QSlider {{ background: transparent; }}"
           f"QSlider::groove:horizontal {{ height: 6px; background: {ps.WELL};"
           " border-radius: 3px; }"
           f"QSlider::sub-page:horizontal {{ background: {ps.LEAF}; "
           "border-radius: 3px; }"
           f"QSlider::handle:horizontal {{ background: {ps.INK}; border: 3px "
           f"solid {ps.LEAF}; width: 12px; height: 12px; margin: -6px 0; "
           "border-radius: 9px; }"
           f"QSlider::handle:horizontal:hover {{ background: #ffffff; "
           f"border-color: {ps.HEAD}; }}")
#: One of a strip's buttons (``left`` and ``right`` round its corners).
_CHOICE = (f"QPushButton {{{{ color: {ps.BODY}; background: {ps.PANEL}; "
           f"border: 1px solid {ps.EDGE}; border-right: {{edge}}; "
           "border-top-left-radius: {left}px; "
           "border-bottom-left-radius: {left}px; "
           "border-top-right-radius: {right}px; "
           "border-bottom-right-radius: {right}px; "
           f"font-size: {ps.SMALL}px; padding: 0 2px; min-height: 26px; "
           "min-width: 20px; }}"
           f"QPushButton:hover {{{{ background: {ps.HOVER}; }}}}"
           f"QPushButton:checked {{{{ background: {ps.EDGE}; color: "
           f"{ps.INK}; font-weight: bold; }}}}")
_FOLD = (f"QToolButton {{ color: {ps.HEAD}; background: transparent; border: "
         f"none; font-size: {ps.TEXT}px; font-weight: bold; padding: 4px 0; "
         "text-align: left; }"
         f"QToolButton:hover {{ color: {ps.INK}; }}")


def text(words: str = "", kind: str = "body", wrap: bool = True) -> QLabel:
    """A line of one of :data:`TEXT`'s kinds, clear behind."""
    label = QLabel(words)
    label.setStyleSheet(f"QLabel {{ {TEXT[kind]} background: transparent; "
                        "border: none; padding: 0; }")
    label.setWordWrap(wrap)
    label.setTextFormat(Qt.TextFormat.PlainText)
    return label


def say(label: QLabel, lines: list, stands_out: tuple = ()) -> None:
    """Sentences on ``label``, one under another with a little room between
    them; one of ``stands_out`` in the colour of what asks for something."""
    from html import escape
    label.setTextFormat(Qt.TextFormat.RichText)
    label.setText("".join(
        "<div{}><span{}>{}</span></div>".format(
            ' style="margin-top:5px"' if i else "",
            ' style="color:#ffcc80"' if line in stands_out else "",
            escape(line)) for i, line in enumerate(lines)))
    label.setAccessibleName(" ".join(lines))


def _plain(words: str) -> str:
    """Words for a button: an ampersand in them is an ampersand, not the mark
    of a shortcut ("Jul & Oct" had read "Jul _Oct")."""
    return words.replace("&", "&&")


def clear(widget: Optional[QWidget] = None) -> QWidget:
    """A widget that only holds others, with nothing drawn behind them."""
    # Not ``widget or …``: an empty stack of pages counts as false.
    widget = QWidget() if widget is None else widget
    widget.setObjectName("clear")
    widget.setStyleSheet("QWidget#clear { background: transparent; }")
    return widget


def slider(name: str, low: int, high: int) -> QSlider:
    """A slider across the card, called ``name`` aloud."""
    bar = QSlider(Qt.Orientation.Horizontal)
    bar.setRange(low, high)
    bar.setAccessibleName(name)
    bar.setStyleSheet(_SLIDER)
    bar.setMinimumHeight(26)
    let_wheel_through(bar)
    return bar


class _Link(QPushButton):
    """A line of words to press, on two lines where the panel is narrow (a
    plain button is never narrower than its words)."""

    LEAST = 140

    def __init__(self, words: str):
        super().__init__(_plain(words))
        self._words = words
        policy = self.sizePolicy()
        policy.setHorizontalPolicy(QSizePolicy.Policy.Preferred)
        policy.setVerticalPolicy(QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)

    def setText(self, words: str) -> None:               # noqa: N802 (Qt)
        self._words = words
        super().setText(_plain(words))
        self._fold(self.width())

    def _lines(self, width: float) -> list:
        """The words as they fall at ``width``: two lines at the most."""
        measure = self.fontMetrics()
        if measure.horizontalAdvance(self._words) <= width:
            return [self._words]
        first, rest = "", self._words.split(" ")
        while len(rest) > 1 and measure.horizontalAdvance(
                f"{first} {rest[0]}".strip()) <= width:
            first = f"{first} {rest.pop(0)}".strip()
        return [first, " ".join(rest)] if first else [self._words]

    def _fold(self, width: int) -> None:
        said = _plain("\n".join(self._lines(width)))
        if said != self.text():
            super().setText(said)

    def heightForWidth(self, width: int) -> int:         # noqa: N802 (Qt)
        return max(24, 4 + self.fontMetrics().height()
                   * len(self._lines(width)))

    def sizeHint(self) -> QSize:                         # noqa: N802 (Qt)
        self.ensurePolished()
        wide = self.fontMetrics().horizontalAdvance(self._words) + 2
        return QSize(wide, self.heightForWidth(max(self.width(), self.LEAST)))

    def minimumSizeHint(self) -> QSize:                  # noqa: N802 (Qt)
        hint = self.sizeHint()
        return QSize(min(hint.width(), self.LEAST), 24)

    def resizeEvent(self, event):                        # noqa: N802 (Qt)
        super().resizeEvent(event)
        self._fold(event.size().width())


def link(words: str, name: str = "", tip: str = "") -> QPushButton:
    """Words that open something, *See it in 3D ▸*."""
    button = _Link(f"{words} ▸")
    button.setStyleSheet(_LINK)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setAccessibleName(name or words)
    if tip:
        button.setToolTip(tip)
    return button


class _Action(QPushButton):
    """A button whose words end in "…" on a card narrower than they are: *Swap
    Desert Shooting Star* had been cut off at both its ends (V5.13)."""

    LEAST, SIDES = 96, 30                     # its padding, and a pixel each

    def __init__(self, words: str):
        super().__init__(_plain(words))
        self._words = words

    def minimumSizeHint(self) -> QSize:                  # noqa: N802 (Qt)
        hint = super().minimumSizeHint()
        return QSize(min(hint.width(), self.LEAST), hint.height())

    def sizeHint(self) -> QSize:                         # noqa: N802 (Qt)
        self.ensurePolished()
        return QSize(self.SIDES + 4 + self.fontMetrics().horizontalAdvance(
            self._words), super().sizeHint().height())

    def resizeEvent(self, event):                        # noqa: N802 (Qt)
        super().resizeEvent(event)
        said = self.fontMetrics().elidedText(
            self._words, Qt.TextElideMode.ElideRight,
            event.size().width() - self.SIDES).replace(" \u2026", "\u2026")
        if _plain(said) != self.text():
            self.setText(_plain(said))
            self.setToolTip("" if said == self._words else self._words)


def action(words: str, do: bool = False) -> QPushButton:
    """A button; ``do`` for the thing most worth doing."""
    button = _Action(words)
    button.setStyleSheet(_DO if do else _ACTION)
    button.setAccessibleName(words)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    return button


class _Mark(QWidget):
    """A small drawing at the head of a line."""

    def __init__(self, draw, size: int = 20, parent=None):
        super().__init__(parent)
        self._draw = draw
        self.setFixedSize(size, size)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self._draw(p, QRectF(self.rect()).adjusted(1, 1, -1, -1))


def marked(draw, words: str, kind: str = "body") -> QWidget:
    """A line of words with a small drawing at its head (``draw(painter,
    rect)``, a ``glyphs`` sign): a bird, a drop, an eye."""
    row = clear()
    line = QHBoxLayout(row)
    line.setContentsMargins(0, 0, 0, 0)
    line.setSpacing(7)
    line.addWidget(_Mark(draw), 0, Qt.AlignmentFlag.AlignTop)
    label = text(words, kind)
    label.setMinimumHeight(20)
    line.addWidget(label, 1)
    row.words = label
    return row


class Why(QAbstractButton):
    """A small ⓘ that says why, or how, when it is pressed or pointed at."""

    def __init__(self, about: str, words: str = "", parent=None):
        super().__init__(parent)
        self.setFixedSize(24, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName(f"About {about}")
        self.set_words(words)
        self.clicked.connect(self._say)

    def set_words(self, words: str) -> None:
        self.setToolTip(words)
        self.setAccessibleDescription(words)
        show_with_page(self, bool(words))

    def _say(self) -> None:
        from PyQt6.QtWidgets import QToolTip
        QToolTip.showText(self.mapToGlobal(self.rect().bottomLeft()),
                          wrapped(self.toolTip()), self)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        ink = QColor(ps.INK if self.underMouse() or self.hasFocus()
                     else ps.MUTED)
        p.setPen(QPen(ink, 1.3))
        p.drawEllipse(QPointF(12, 12), 7.5, 7.5)
        p.setFont(face(self, ps.SMALL, True))
        p.drawText(QRectF(0, 0, 24, 24), Qt.AlignmentFlag.AlignCenter, "i")

    def enterEvent(self, event):                         # noqa: N802 (Qt)
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):                         # noqa: N802 (Qt)
        self.update()
        super().leaveEvent(event)


class Status(QWidget):
    """A status in its word, with a small mark of its own beside it: a tick, a
    dot, a ring."""

    def __init__(self, status: str = "", words: str = "", parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.show_status(status, words)

    def show_status(self, status: str, words: str) -> None:
        self._status, self._words = status, words
        self.setAccessibleName(words)
        show_with_page(self, bool(words))
        self.updateGeometry()
        self.update()

    def sizeHint(self) -> QSize:                         # noqa: N802 (Qt)
        return QSize(int(width_of(face(self, ps.SMALL, True), self._words))
                     + 26, 22)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        ink = QColor(ps.STATUS.get(self._status, ps.MUTED))
        if self._status == "look":
            edge = QColor(ink)
            edge.setAlpha(120)
            p.setPen(QPen(edge, 1))
            p.setBrush(QColor(ps.mix(ps.STATUS["look"], ps.CARD, 0.12)))
            p.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, 21), 10, 10)
        if self._status == "good":
            p.setPen(QPen(ink, 2, Qt.PenStyle.SolidLine,
                          Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawPolyline([QPointF(6, 11.5), QPointF(9.5, 15),
                            QPointF(16, 7.5)])
        elif self._status == "look":
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(ink)
            p.drawEllipse(QPointF(11, 11), 3.5, 3.5)
        else:
            p.setPen(QPen(ink, 1.6))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(11, 11), 3.5, 3.5)
        p.setFont(face(self, ps.SMALL, True))
        p.setPen(ink)
        p.drawText(QRectF(20, 0, self.width() - 20, 22),
                   Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                   self._words)


class Card(QFrame):
    """A title, and what is under it (:attr:`col`). See the module notes."""

    def __init__(self, title: str = "", *, status: str = "",
                 status_word: str = "", why: str = "", stacked: bool = False,
                 parent=None):
        """``stacked`` puts the status under the title: a card half the
        panel's width has no room for both on a line."""
        super().__init__(parent)
        self.setObjectName("designCard")
        self.setStyleSheet(_CARD)
        self.setAccessibleName(", ".join(w for w in (title, status_word) if w))
        self.col = QVBoxLayout(self)
        self.col.setContentsMargins(12, 9, 12, 11)
        self.col.setSpacing(7)
        self.head = QHBoxLayout()
        self.head.setSpacing(6)
        self.title: Optional[QLabel] = None
        self.way_in: Optional[QPushButton] = None
        self.why: Optional[Why] = None
        self.status: Optional[Status] = None
        self._stacked = stacked
        self._under = False                  # the status is under the title
        if title:
            self.title = text(title, "title")
            self.title.setMinimumHeight(24)      # level with one that opens
            self.head.addWidget(self.title, 1)
            if why:
                self.why = Why(title.lower(), why)
                self.head.addWidget(self.why, 0, Qt.AlignmentFlag.AlignTop)
            self.col.addLayout(self.head)
            if status_word:
                self.stands(status, status_word)
            if status_word and stacked:
                self.col.setSpacing(4)

    def stands(self, status: str, words: str) -> None:
        """Say how it stands in its head: beside the title, or under it where
        there is no room for both; ``""`` says nothing."""
        self.setAccessibleName(", ".join(
            w for w in (self.title.text(), words) if w))
        if self.status is None:
            if not words:
                return
            self.status = Status(status, words)
            self._place_status(self._stacked)
        else:
            self.status.show_status(status, words)
            self._fit_head(self.width())

    def _place_status(self, under: bool) -> None:
        self._under = under
        if under:
            self.head.removeWidget(self.status)
            self.col.insertWidget(1, self.status)
        else:
            self.col.removeWidget(self.status)
            self.head.addWidget(self.status, 0, Qt.AlignmentFlag.AlignTop)

    def _head_wide(self) -> int:
        """What the title and the ⓘ take, without the status."""
        if self.way_in is not None:
            wide = self.way_in.sizeHint().width()
        else:
            wide = self.title.fontMetrics().horizontalAdvance(
                self.title.text())
        return wide + (30 if self.why is not None else 0)

    def _fit_head(self, width: int) -> None:
        if self.status is None or self._stacked:
            return
        margins = self.col.contentsMargins()
        room = width - margins.left() - margins.right()
        under = (self._head_wide() + self.head.spacing()
                 + self.status.sizeHint().width()) > room
        if under != self._under:
            self._place_status(under)

    def resizeEvent(self, event):                        # noqa: N802 (Qt)
        super().resizeEvent(event)
        self._fit_head(event.size().width())

    def minimumSizeHint(self) -> QSize:                  # noqa: N802 (Qt)
        """As narrow as it can be made: with the status under the title."""
        hint = super().minimumSizeHint()
        if self.status is None or self._under or self.status.isHidden():
            return hint
        margins = self.col.contentsMargins()
        rows = [self.col.itemAt(i).minimumSize().width()
                for i in range(1, self.col.count())]
        head = (self.head.minimumSize().width() - self.head.spacing()
                - self.status.sizeHint().width())
        return QSize(max(rows + [head]) + margins.left() + margins.right(),
                     hint.height())

    def opens(self, name: str, tip: str = "") -> QPushButton:
        """Make the title the way in to more, and return it: the title, a ▸,
        named for what it opens."""
        words = self.title.text()
        self.title.hide()
        button = QPushButton(f"{_plain(words)}  ▸")
        button.setStyleSheet(
            f"QPushButton {{ {TEXT['title']} background: transparent; border: "
            "none; padding: 0; min-height: 24px; text-align: left; }"
            f"QPushButton:hover {{ color: {ps.LINK}; }}")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setAccessibleName(name)
        button.setToolTip(tip or name)
        button.setSizePolicy(QSizePolicy.Policy.Preferred,
                             QSizePolicy.Policy.Fixed)
        self.head.insertWidget(0, button, 1, Qt.AlignmentFlag.AlignLeft)
        self.way_in = button
        return button

    def add(self, widget: QWidget) -> QWidget:
        self.col.addWidget(widget)
        return widget

    def row(self, *widgets, spacing: int = 8) -> QHBoxLayout:
        """A line of widgets; ``None`` is a stretch."""
        line = QHBoxLayout()
        line.setSpacing(spacing)
        for w in widgets:
            if w is None:
                line.addStretch(1)
            else:
                line.addWidget(w)
        self.col.addLayout(line)
        return line


def nothing(words: str) -> Card:
    """What a page shows with nothing to draw yet, and what to do about it.
    Its ``words`` can be changed."""
    card = Card()
    card.setAccessibleName(words)
    card.words = card.add(text(words))
    return card


class Choice(QWidget):
    """One of a few, side by side in one strip."""

    #: The one a person pressed, by its place in the strip.
    chosen = pyqtSignal(int)

    def __init__(self, choices: list, name: str, parent=None):
        """``choices`` is ``[(words, what it is called aloud)]``."""
        super().__init__(parent)
        clear(self)
        self.setAccessibleName(name)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self.buttons: list = []
        last = len(choices) - 1
        for i, (words, aloud) in enumerate(choices):
            button = QPushButton(_plain(words))
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setAccessibleName(aloud or words)
            button.setToolTip(aloud)
            button.setStyleSheet(_CHOICE.format(
                left=6 if i == 0 else 0, right=6 if i == last else 0,
                edge="none" if i < last else f"1px solid {ps.EDGE}"))
            button.setSizePolicy(QSizePolicy.Policy.Expanding,
                                 QSizePolicy.Policy.Fixed)
            button.clicked.connect(
                lambda _on=False, at=i: self.chosen.emit(at))
            self._group.addButton(button, i)
            row.addWidget(button, len(words) + 4)
            self.buttons.append(button)

    def choose(self, i: int) -> None:
        """Show ``i`` as the chosen one; nobody is told."""
        if 0 <= i < len(self.buttons):
            self.buttons[i].setChecked(True)

    def at(self) -> int:
        return self._group.checkedId()


class Fold(QWidget):
    """A line that opens what is under it."""

    toggled = pyqtSignal(bool)

    def __init__(self, words: str, body: Optional[QWidget] = None,
                 parent=None):
        super().__init__(parent)
        clear(self)
        col = QVBoxLayout(self)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(4)
        self.button = QToolButton()
        self.button.setText(words)
        self.button.setAccessibleName(words)
        self.button.setCheckable(True)
        self.button.setAutoRaise(True)
        self.button.setStyleSheet(_FOLD)
        self.button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.button.setArrowType(Qt.ArrowType.RightArrow)
        col.addWidget(self.button)
        self.body = body or clear()
        self.body.setVisible(False)
        col.addWidget(self.body)
        self.button.toggled.connect(self._turn)

    def _turn(self, on: bool) -> None:
        self.body.setVisible(on)
        self.button.setArrowType(Qt.ArrowType.DownArrow if on
                                 else Qt.ArrowType.RightArrow)
        self.toggled.emit(on)

    def open(self, on: bool = True) -> None:
        self.button.setChecked(on)

    def is_open(self) -> bool:
        return self.button.isChecked()


class Pair(QWidget):
    """Widgets side by side from ``wide`` px, one under the other below it."""

    def __init__(self, *widgets, wide: int = 420, gap: int = 8,
                 shares: tuple = (), parent=None):
        super().__init__(parent)
        clear(self)
        self._widgets, self._wide = list(widgets), wide
        self._shares = shares or (1,) * len(self._widgets)
        self._across: Optional[bool] = None
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setSpacing(gap)
        for w in self._widgets:
            w.setParent(self)
        self._set(False)

    def _set(self, across: bool) -> None:
        if across == self._across:
            return
        self._across = across
        for w in self._widgets:
            self._grid.removeWidget(w)
        for i, w in enumerate(self._widgets):
            self._grid.addWidget(w, 0 if across else i, i if across else 0)
        for i, share in enumerate(self._shares):
            self._grid.setColumnStretch(i, share if across else int(i == 0))

    def across(self) -> bool:
        return bool(self._across)

    def minimumSizeHint(self) -> QSize:                  # noqa: N802 (Qt)
        # The narrowest it can be is one column's: two abreast must never
        # keep the panel from being made narrower.
        wide = max((w.minimumSizeHint().width() for w in self._widgets),
                   default=0)
        return QSize(wide, super().minimumSizeHint().height())

    def resizeEvent(self, event):                        # noqa: N802 (Qt)
        super().resizeEvent(event)
        wide = event.size().width()
        self._set(wide >= self._wide)
        # The columns keep their shares whatever is in them.
        n = len(self._widgets)
        room = wide - self._grid.horizontalSpacing() * (n - 1)
        for i, share in enumerate(self._shares):
            self._grid.setColumnMinimumWidth(
                i, int(room * share / sum(self._shares))
                if self._across else 0)


class Page(QScrollArea):
    """A page of cards: down, never sideways."""

    def __init__(self, name: str = "", parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        if name:
            self.setAccessibleName(name)
        self.body = QWidget()
        self.col = QVBoxLayout(self.body)
        self.col.setContentsMargins(8, 8, 8, 10)
        self.col.setSpacing(8)
        self.setWidget(self.body)

    def add(self, widget: QWidget) -> QWidget:
        self.col.addWidget(widget)
        return widget


class _Wheel(QObject):
    """Lets the wheel scroll the page over a control nobody has pressed."""

    def eventFilter(self, obj, event) -> bool:           # noqa: N802 (Qt)
        try:
            if event.type() == QEvent.Type.Wheel and not obj.hasFocus():
                event.ignore()
                return True
        except RuntimeError:            # deleted with its page
            pass
        return False


def let_wheel_through(widget: QWidget) -> None:
    """The wheel over a slider or a box in a page scrolls the page, until the
    slider has been pressed: it had turned the year on the way past."""
    widget.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    widget.installEventFilter(_Wheel(widget))
