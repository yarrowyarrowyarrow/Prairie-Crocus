"""
graphics_flow.py — the window's side of how the 3D view is drawn (V3.84, F267).

``src/graphics_mode.py`` is the choice and its switches; this connects it to
the windows. The 3D page learns which way it is being drawn from its address
(:func:`query`), so its error screen can offer the next step, and asks for
another by setting its title (``prairie-crocus:graphics:card:…``), because
when WebGL fails the page's bridge never comes up and a title always reaches
Python (:func:`on_page_title`). The page also reports, by title, the renderer
it got and a detail level it lowered to keep moving (``html/scene3d/
28-adapt.js``): the first is kept for the About box, the second sent to the
window's Detail list so it shows what is drawn.

A new way to draw needs a fresh start of the web engine, so a choice asks to
restart, after the usual question about unsaved changes, and starts the app
again (:func:`restart`).
"""

from __future__ import annotations

import subprocess
import sys
from urllib.parse import quote, unquote

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication, QMessageBox

from src import graphics_mode as gm

#: The page's other title messages.
RENDERER_PREFIX = "prairie-crocus:renderer:"
DETAIL_PREFIX = "prairie-crocus:detail:"


def _os() -> str:
    if sys.platform.startswith("win"):
        return "win"
    return "mac" if sys.platform == "darwin" else "linux"


def query(settings=None) -> str:
    """The page's address query: the mode it runs with, the system, and the
    mode the last launch undid, said once."""
    s = settings if settings is not None else QSettings()
    out = f"?graphics={gm.mode_of(s)}&os={_os()}"
    undone = gm.take_reverted(s)
    if undone:
        out += f"&undone={undone}"
    return out


def main_window():
    """The app's main window, the one that knows how to close safely."""
    for w in QApplication.topLevelWidgets():
        if hasattr(w, "_update_flow") and hasattr(w, "_project"):
            return w
    return None


def restart() -> bool:
    """Close the app (its unsaved-changes question first) and start it
    again. Returns ``False`` when the person cancelled the close."""
    main = main_window()
    if main is not None and not main.close():
        return False
    argv = ([sys.executable] + sys.argv[1:] if getattr(sys, "frozen", False)
            else [sys.executable] + sys.argv)
    QApplication.closeAllWindows()
    subprocess.Popen(argv)
    QApplication.quit()
    return True


def _ask(parent, mode: str) -> bool:
    """Ask before the restart. Tests replace it."""
    box = QMessageBox(parent)
    box.setWindowTitle(gm.WORDS[mode])
    box.setText(gm.restart_words(mode))
    box.setStandardButtons(QMessageBox.StandardButton.Yes
                           | QMessageBox.StandardButton.No)
    return box.exec() == QMessageBox.StandardButton.Yes


def choose(parent, mode: str, settings=None, *, ask=None, again=None) -> str:
    """The person asked for ``mode``: keep it, and restart if they say so.
    Returns ``"restarting"``, ``"later"`` (kept for the next start) or
    ``"same"``."""
    s = settings if settings is not None else QSettings()
    if not gm.choose(s, mode):
        return "same"
    if (ask or _ask)(parent, mode) and (again or restart)():
        return "restarting"
    return "later"


def on_page_title(widget, title: str, settings=None) -> None:
    """A 3D page's title changed: act on what it asks or reports. Never
    raises (a slot)."""
    try:
        mode = gm.from_title(title)
        if mode is not None:
            choose(widget.window() if hasattr(widget, "window") else None,
                   mode, settings)
            return
        s = settings if settings is not None else QSettings()
        if title.startswith(RENDERER_PREFIX):
            s.setValue(gm.RENDERER_KEY,
                       unquote(title[len(RENDERER_PREFIX):]).split("\n")[0])
        elif title.startswith(DETAIL_PREFIX):
            level = int(title[len(DETAIL_PREFIX):].split(":", 1)[0])
            signal = getattr(widget, "detail_lowered", None)
            if signal is not None:
                signal.emit(level)
    except Exception:                                      # noqa: BLE001
        pass


def follow_detail(viewer, combo) -> None:
    """``combo`` (a window's Detail list) shows a level ``viewer`` lowered
    itself to, without counting it as the person's choice."""
    def shown(level: int) -> None:
        if combo is None or not 0 <= level < combo.count():
            return
        combo.blockSignals(True)
        combo.setCurrentIndex(level)
        combo.blockSignals(False)
    signal = getattr(viewer, "detail_lowered", None)
    if signal is not None:
        signal.connect(shown)


def renderer_words(settings=None) -> str:
    """What drew the 3D view last, for the About box; ``""`` before it has
    been opened."""
    s = settings if settings is not None else QSettings()
    got = str(s.value(gm.RENDERER_KEY, "") or "")
    return got


def title_for(mode: str, n: int = 0) -> str:
    """The title a page sets to ask for ``mode`` (the tests' and the page's
    one spelling)."""
    return f"{gm.TITLE_PREFIX}{mode}:{n}"


def renderer_title(name: str) -> str:
    return RENDERER_PREFIX + quote(name)
