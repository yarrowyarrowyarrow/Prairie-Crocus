"""
window_place.py: a window opens at a size its screen has room for, and the main
window comes back as it was left (F412, V5.05).

The main window opened at 1400 x 860 whatever the screen, on every launch. A
1080p laptop at the 150% Windows gives it is 1280 x 672 beside its taskbar: a
strip of the side panel 120 pixels wide, the whole Share tab in it, was past
the right edge, and the foot of the window below the screen. The 3D view, the
lessons and the guide were each too tall for the same screen.

``main.py`` calls :func:`install` once, on the window it is about to show; one
that a test or a tool builds keeps the size it was given. Every other window
of its own opens through :func:`fit`, and one that is asked for while it is
there already comes back through :func:`to_front`.
"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import QByteArray, QEvent, QObject, QSettings, QSize, Qt
from PyQt6.QtGui import QGuiApplication

#: The main window the first time, on a screen with room for it. On one
#: without, it fills the screen.
FIRST = QSize(1400, 860)
#: As small as it may be made, unless the screen is smaller still.
LEAST = QSize(900, 600)
#: A title bar and a frame, whose size is known only once a window is shown.
FRAME = QSize(16, 40)

KEY_PLACE = "window/place"
#: The map's width and the side panel's: "980 420".
KEY_PANEL = "window/panel"


def room(window) -> QSize:
    """How big ``window`` may be and still be whole on its screen, clear of
    the taskbar or the dock."""
    screen = window.screen() or QGuiApplication.primaryScreen()
    if screen is None:
        return FIRST
    free = screen.availableGeometry().size() - FRAME
    return free.expandedTo(QSize(320, 240))


def fit(window, width: int, height: int, *, least: bool = False) -> None:
    """Open ``window`` at ``width`` x ``height``, or as much of that as its
    screen has room for; ``least`` when it may be made no smaller."""
    size = QSize(width, height).boundedTo(room(window))
    if least:
        window.setMinimumSize(size)
    window.resize(size)


def over_panel(window) -> None:
    """Put a window that is read beside the map at the main window's right,
    over the side panel. In the middle, where Qt puts one, *What the scan
    found* lay over the very yard it asks about (V5.13)."""
    main = window.parentWidget()
    if main is None:
        return
    side = main.geometry()
    free = (main.screen() or QGuiApplication.primaryScreen()).availableGeometry()
    x = min(side.right(), free.right()) - window.width() - FRAME.width()
    window.move(max(free.left(), x), max(free.top(), side.top() + FRAME.height()))


def out_of_the_taskbar(window) -> None:
    """Undo the minimise button; one that filled the screen fills it again."""
    if window.isMinimized():
        window.setWindowState(window.windowState()
                              & ~Qt.WindowState.WindowMinimized)


def to_front(window) -> None:
    """Show ``window`` before the others, put away with its minimise button or
    not. ``show``, ``raise_`` and ``activateWindow`` leave such a one in the
    taskbar: with the 3D view there, *See it in 3D* did nothing at all, and so
    with the lessons, the guide and the rest (V5.13, F507). So nobody calls
    the last of the three but this (``tests/test_window_place.py``)."""
    out_of_the_taskbar(window)
    window.show()
    window.raise_()
    window.activateWindow()


def install(window, settings: Optional[QSettings] = None) -> None:
    """Place the main window before it is first shown: where it was left, or
    the first size, or filling a screen too small for that. And remember it
    whenever it closes."""
    settings = settings if settings is not None else QSettings()
    space = room(window)
    window.setMinimumSize(LEAST.boundedTo(space))
    kept = settings.value(KEY_PLACE)
    # False for a place kept on a screen a quarter wider or narrower: then
    # this is a first start. Qt itself brings one back from a screen that has
    # gone.
    if not (isinstance(kept, QByteArray) and window.restoreGeometry(kept)):
        fit(window, FIRST.width(), FIRST.height())
        if FIRST.boundedTo(space) != FIRST:
            window.setWindowState(Qt.WindowState.WindowMaximized)
    panel = [int(n) for n in str(settings.value(KEY_PANEL) or "").split()
             if n.isdigit()]
    if len(panel) == 2 and min(panel) > 0:
        window._splitter.setSizes(panel)
    window.installEventFilter(_Keeper(window, settings))


def remember(window, settings: QSettings) -> None:
    """Where the main window is, and how wide its panel: not the width of a
    panel put away, which opens again at every start."""
    settings.setValue(KEY_PLACE, window.saveGeometry())
    if window._side_wrapper.expanded():
        settings.setValue(KEY_PANEL, " ".join(
            str(n) for n in window._splitter.sizes()))


class _Keeper(QObject):
    """Remembers the window as it closes. One closed before it was ever shown
    (quit from the start screen) has no place to remember."""

    def __init__(self, window, settings: QSettings):
        super().__init__(window)
        self._settings = settings

    def eventFilter(self, window, event) -> bool:  # noqa: N802 (Qt's name)
        if event.type() == QEvent.Type.Close and window.isVisible():
            remember(window, self._settings)
        return False
