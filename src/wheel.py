"""
wheel.py — the wheel moves the page it is over (F524, V5.20).

Turned over every list, number box and slider of the window, unpressed, it
changed 36 of 60, and 20 of those stand on pages that scroll: on the way down
*Site › Wind* the wind turned, on the way down the plants their order changed.
And over the tabs: *Overview* pressed, then the wheel to read on, and two
notches later the panel showed *Planted*. Qt does all of this by itself.

So, everywhere in the app:

* **Over a strip of tabs the wheel moves the page that is open**, and never
  opens another.
* **A drop-down list is opened and chosen from**; the wheel over it is the
  page's. That holds once it has been used too: the pointer lies on it still
  when the page is to go on down.
* **A slider, a dial or a number box on a page that scrolls** hears the wheel
  once it has been pressed, and not before (the Design tab's sliders had this
  rule since V5.03, one by one). One that stands on no such page, as the
  placement bar's boxes do, keeps it as Qt has it: nothing scrolls past.

``target_size``'s filter asks :func:`is_the_pages` (every event of the app comes
through there already) and has :func:`wait_for_a_press` look at each control
once, for Qt gives some of them the focus at the first notch.
"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractScrollArea, QAbstractSlider, QAbstractSpinBox, QApplication,
    QComboBox, QScrollBar, QTabBar, QTabWidget, QWidget,
)

#: What Qt lets the wheel change.
TURNED = (QComboBox, QAbstractSpinBox, QAbstractSlider)


def wait_for_a_press(widget: QWidget) -> None:
    """The wheel gives no focus: it is a press or the Tab key that does."""
    if widget.focusPolicy() == Qt.FocusPolicy.WheelFocus:
        widget.setFocusPolicy(Qt.FocusPolicy.StrongFocus)


def _on_a_page(widget: QWidget) -> bool:
    at = widget.parentWidget()
    while at is not None:
        if isinstance(at, QAbstractScrollArea):
            return True
        at = at.parentWidget()
    return False


def _page_under(bar: QTabBar) -> Optional[QAbstractScrollArea]:
    """The first thing that can go up and down on the page ``bar`` has open."""
    tabs = bar.parentWidget()
    page = tabs.currentWidget() if isinstance(tabs, QTabWidget) else None
    if page is None:
        return None
    for area in (page, *page.findChildren(QAbstractScrollArea)):
        if (isinstance(area, QAbstractScrollArea) and area.isVisible()
                and area.verticalScrollBar().maximum()
                > area.verticalScrollBar().minimum()):
            return area
    return None


def is_the_pages(obj, event) -> bool:
    """Whether this turn of the wheel is not for ``obj``. Left unaccepted, Qt
    offers it to what ``obj`` stands on, and so the page moves."""
    if isinstance(obj, QTabBar):
        area = _page_under(obj)
        if area is None:
            event.ignore()
        else:
            QApplication.sendEvent(area.viewport(), event)
            event.accept()
        return True
    if not isinstance(obj, TURNED) or isinstance(obj, QScrollBar):
        return False
    if not isinstance(obj, QComboBox) and (obj.hasFocus()
                                           or not _on_a_page(obj)):
        return False
    event.ignore()
    return True
