"""
tips.py — a tip is shown as a few short lines, never as one across the screen
(F441, V5.13).

Qt draws a plain tip on one line however long it is. Some fifty of this app's
are longer than seventy letters and the longest is three hundred: pressed, the
ⓘ on *Food for wildlife* drew a line from the card to the middle of the map,
over the figure it explains, and *A dry week*'s was wider than a laptop. (The
owner had said it of Site Info's in V2.58, whose tips have been broken by hand
since, ``glossary.tooltip_html``.)

So the words stay as they are written, in sixty modules, and are broken here at
the moment they are shown: :func:`say`, from the one filter every event of the
app already goes through (``target_size``), and :func:`wrapped` for a widget
that shows its own (an ⓘ when it is pressed, a picture whose words depend on
the place). Their colours are ``ui_style.TIP``.
"""

from __future__ import annotations

import textwrap
from types import FunctionType

from src.glossary import WRAP_COLS


def wrapped(words: str) -> str:
    """``words`` in lines of no more than :data:`WRAP_COLS`. What is broken
    into lines already keeps them, and markup is left alone: Qt wraps that."""
    from PyQt6.QtCore import Qt
    if not words or len(words) <= WRAP_COLS or Qt.mightBeRichText(words):
        return words
    return "\n".join(
        "\n".join(textwrap.wrap(line, WRAP_COLS)) if line.strip() else ""
        for line in words.split("\n"))


def say(widget, event) -> bool:
    """Show ``widget``'s own tip for a tooltip ``event``. ``False`` leaves it
    to Qt: a widget with none, whose parent may have one, and one that answers
    for itself."""
    from PyQt6.QtCore import QRect
    from PyQt6.QtWidgets import QToolTip, QWidget
    if not isinstance(widget, QWidget) or isinstance(
            getattr(type(widget), "event", None), FunctionType):
        return False
    words = widget.toolTip()
    lines = wrapped(words)
    if lines == words:
        return False                       # nothing, or nothing to break
    QToolTip.showText(event.globalPos(), lines, widget, QRect(),
                      widget.toolTipDuration())
    return True
