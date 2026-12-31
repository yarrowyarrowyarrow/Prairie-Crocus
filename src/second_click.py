"""
second_click.py — a double-click's second half belongs to what its first half
pressed (F525, V5.20).

Many people double-click everything. Where the first click closes what it
pressed (a plant's page over the map, a dialog, a list that drops down), the
second comes down on whatever was behind, and Qt hands it on: "if another
widget that overlaps this widget disappears in response to press or release
events, then this widget will only receive the double click event. It is up to
the developer to ensure that the application interprets these events correctly"
(its page on ``QWidget.mouseDoubleClickEvent``). Tried in the app's own window:
a double-click on *Place Shrubby Cinquefoil on the map*, a button on the page
that lies over the map, planted one by itself beyond the lot line. It goes the
other way too: a double-click on a plant opens its page under the pointer, and
the second half pressed whatever the page had there.

So the second half reaches the thing that had the first, or one that stands
where it stood and is the same: a card is often built anew at a click, and who
steps through the months by pressing fast presses its new button. Anything else
never hears of it, nor of the release that follows. A press is never kept from
anything; only a double-click is.

``target_size``'s filter asks :func:`stray` (every event of the app comes
through there already); nothing else needs to know of it.
"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import QEvent, QPoint
from PyQt6.QtWidgets import QAbstractButton, QLabel, QWidget

try:
    from PyQt6 import sip
except ImportError:                                         # pragma: no cover
    import sip                                              # type: ignore

_PRESS = QEvent.Type.MouseButtonPress
_RELEASE = QEvent.Type.MouseButtonRelease
_DOUBLE = QEvent.Type.MouseButtonDblClick
#: The events :func:`stray` wants to see.
KINDS = (_PRESS, _RELEASE, _DOUBLE)

#: Two presses farther apart are no double-click (Qt's own limit is 5 pixels,
#: 10 for a finger).
_NEAR_PX = 10

#: What had the last press: its address, its kind, its words, and where.
_first: Optional[tuple[int, str, str, QPoint]] = None
#: Whether the button that is down is one nobody was told of.
_kept = False


def _who(widget: QWidget) -> tuple[int, str, str]:
    """An address and not the wrapper: Python may drop a wrapper and make
    another while the widget itself stays."""
    words = widget.accessibleName()
    if not words and isinstance(widget, (QAbstractButton, QLabel)):
        words = widget.text()
    return sip.unwrapinstance(widget), widget.metaObject().className(), words


def stray(obj, event) -> bool:
    """Whether to keep this event of the mouse from ``obj``."""
    global _first, _kept
    if not isinstance(obj, QWidget):
        return False                    # the window's own, before its widgets
    kind = event.type()
    if kind == _RELEASE:
        kept, _kept = _kept, False
        return kept
    if obj.childAt(event.position().toPoint()) is not None:
        return False                    # on its way up, from a child to a parent
    _kept = False
    spot = event.globalPosition().toPoint()
    if kind == _PRESS:
        _first = (*_who(obj), spot)
        return False
    if _first is None or (spot - _first[3]).manhattanLength() > _NEAR_PX:
        return False
    here = _who(obj)
    _kept = here[0] != _first[0] and here[1:] != _first[1:3]
    return _kept
