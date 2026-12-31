"""
scene3d_dock.py — the 3D view beside the map, and back (V4.04, the owner's
YD13; planned in docs/plans/V4.02-three-doors.md, built in
docs/plans/V4.04-beside-the-map.md).

Design principle P11 (the body and the site know things the screen does not:
the map answers *where*, the 3D *what it will be like*, and side by side is
the nearest a screen comes to standing in the yard with the plan in your hand)
and P5 (an edit on the map shows in 3D as it is made) — see
docs/DESIGN_PHILOSOPHY.md.

The Look door's *◫ Beside the map* moves the 3D window, its strip and its
viewer, out of its own window into the main window, to the right of the map;
*⧉* on its first row takes it back to a window of its own, and *✕* closes it.
**One view either way.** V2.44's split view built a second viewer, a band
under the map with no moment, no views and no doors; it is retired, and
*View › 3D Beside the Map* (Ctrl+Shift+3, behind the Advanced tools switch as
split view was, the owner's G3) is now this.

**The window moves; nothing is rebuilt.** The V4.04 spike moved the real
window into the map's column and back eight times: one page load in all, the
page's state kept, the bridge working both ways, the canvas taking the pane's
size, the WebGL context never lost. So the door, the moment, the camera and
the creature come along, because they never left.

It follows the design as the window does (``follow_design``, once the edits
pause): one rule for the 3D view, where split view kept a timer of its own.

The layout surgery is split view's, which held from V2.44: the map's column is
found through the map widget, never by an index, and the map goes back where
it was before the splitter is deleted, or Qt takes the map down with it.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QSplitter

from src import window_place

#: The splitter that holds the map and the 3D side by side.
PANE = "beside_the_map"


def _window(main):
    return getattr(main, "_scene3d_window", None)


def _state(main):
    win = _window(main)
    return getattr(win, "_beside", None) if win is not None else None


def is_docked(main) -> bool:
    """Whether the 3D view is beside the map now."""
    return _state(main) is not None


def dock(main):
    """Put the 3D view to the right of the map, made if need be, and return
    it. Already there, it is only shown."""
    from src.scene3d_window import open_3d_view, window_for
    win = window_for(main)
    if is_docked(main):
        win.show()
        return win
    map_widget = getattr(main, "map_widget", None)
    holder = map_widget.parentWidget() if map_widget is not None else None
    layout = holder.layout() if holder is not None else None
    if layout is None:                  # no column to share: its own window
        return open_3d_view(main)
    window_place.out_of_the_taskbar(win)
    geometry = win.saveGeometry()
    index = layout.indexOf(map_widget)
    width = map_widget.width()
    pane = QSplitter(Qt.Orientation.Horizontal, holder)
    pane.setObjectName(PANE)
    pane.setChildrenCollapsible(False)
    layout.removeWidget(map_widget)
    pane.addWidget(map_widget)
    pane.addWidget(win)                 # the window becomes the right half
    pane.setStretchFactor(0, 1)
    pane.setStretchFactor(1, 1)
    layout.insertWidget(max(0, index), pane, 1)
    half = max(1, width // 2)
    pane.setSizes([half, max(1, width - half)])
    # Shown now: a layout shows a widget added to a shown parent only once
    # the event loop turns, and the map would be gone from sight until then.
    pane.show()
    map_widget.show()
    win._beside = (pane, holder, index, geometry)
    _says(main, win, True)
    win.show()
    win.refresh()
    return win


def undock(main, *, show: bool = True) -> None:
    """⧉: back to a window of its own, as big as it was."""
    win = _window(main)
    state = _state(main)
    if state is None:
        return
    pane, holder, index, geometry = state
    layout = holder.layout()
    if layout is not None:
        layout.removeWidget(pane)
    win.setParent(None)
    win.setWindowFlags(Qt.WindowType.Window)
    # The map back in its column BEFORE the splitter goes, or Qt takes the
    # map down with its parent.
    main.map_widget.setParent(holder)
    if layout is not None:
        layout.insertWidget(max(0, index), main.map_widget, 1)
    main.map_widget.show()
    pane.deleteLater()
    win._beside = None
    _says(main, win, False)
    if geometry:
        win.restoreGeometry(geometry)
    if show:
        window_place.to_front(win)


def close(main) -> None:
    """✕: the map gets its column back and the 3D view closes; its workers
    stop in its closeEvent, as a window's do."""
    win = _window(main)
    if win is None:
        return
    undock(main, show=False)
    win.close()


def toggle(main, on: bool) -> None:
    """*View › 3D Beside the Map*: on puts it there, off closes it."""
    if on:
        dock(main)
    elif is_docked(main):
        close(main)


def _says(main, win, docked: bool) -> None:
    """Where the 3D view is, said everywhere it shows: ⧉ and ✕ on its first
    row, *◫ Beside the map* in the Look door's, the View menu's tick."""
    doors = getattr(win, "doors", None)
    if doors is not None:
        doors.set_docked(docked)
    beside = getattr(win, "_beside_btn", None)
    if beside is not None:
        beside.setVisible(not docked)
    act = getattr(main, "_act_beside", None)
    if act is not None and act.isChecked() != docked:
        blocked = act.blockSignals(True)
        act.setChecked(docked)
        act.blockSignals(blocked)
