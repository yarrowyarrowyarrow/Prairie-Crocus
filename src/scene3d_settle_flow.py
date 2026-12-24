"""
src/scene3d_settle_flow.py — what follows the picture in the 3D window (V4.86,
F396).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md (time is a design
variable: a year has to be as quick to look at as it is to think of).

A scene brings three things with it that are not in the picture: the Fly
door's list of who visits, the cards behind a click, and *In this garden*. They
change only with the kinds of plants that stand, and then they cost the most of
anything the app does for a scene: 0.7 to 0.9 s on a garden of 129 plants, in
which the slider stood still and the new year, ready in the page, waited to be
shown. So the picture goes first. When the page says it is on the screen
(``Scene3DBridge.sceneShown``), the three are worked out, one a turn of the
event loop; a slider that moves on in the meantime starts the wait again, and
they are worked out for where it stops.

Nothing that reads them finds them a scene behind: whatever does calls
:func:`finish` first (the chosen creature, the drawer opened, the whole list).
A window that is not on the screen has no picture to wait for, and a still is
taken now: there they come with the scene, as they always did.
"""

from __future__ import annotations

from PyQt6.QtCore import QTimer

from src.log import get_logger

_log = get_logger("scene3d_settle_flow")

#: After the page's word, for the picture to reach the screen.
SHOWN_MS = 60
#: A page that says nothing is not waited for longer than this, in ms: after a
#: change, and at the first scene of a design, when the page may be loading.
CHANGE_MS, FIRST_MS = 2500, 12000


def attach(win) -> None:
    """Give the window its timer."""
    timer = QTimer(win)
    timer.setSingleShot(True)
    timer.timeout.connect(lambda: _turn(win))
    win._settle_timer, win._settle_left = timer, []
    win._photos_wanted = False
    win.viewer.bridge.scene_shown.connect(lambda: shown(win))


def after_push(win, *, now: bool = False, first: bool = False) -> None:
    """A scene was handed over: what follows it, now or when it is shown."""
    win._settle_left = [_visitors, _cards, _garden, _photos, _ahead]
    if now or not win.isVisible():
        finish(win)
    else:
        win._settle_timer.start(FIRST_MS if first else CHANGE_MS)


def shown(win) -> None:
    """The page's word that the last scene is on the screen."""
    if win._settle_left and win._settle_timer.isActive():
        win._settle_timer.start(SHOWN_MS)


def finish(win) -> None:
    """All that is left of it, at once: something is about to read it."""
    win._settle_timer.stop()
    left, win._settle_left = getattr(win, "_settle_left", []), []
    for step in left:
        step(win)


def stop(win) -> None:
    """The window closed: it is pushed again when it opens."""
    win._settle_timer.stop()
    win._settle_left = []


def _turn(win) -> None:
    """One piece. From a timer, so nothing may escape (an exception out of a
    Qt slot ends the process)."""
    if not win._settle_left:
        return
    step, *left = win._settle_left
    win._settle_left = []         # (filling the list asks for its creature)
    try:
        step(win)
    except Exception:                                      # noqa: BLE001
        _log.exception("%s, after the picture", step.__name__.strip("_"))
    win._settle_left = left
    if left:
        win._settle_timer.start(0)


def _visitors(win) -> None:
    from src import scene3d_creature_list as creature_list
    creature_list.fill_for(win, win._scene)


def _cards(win) -> None:
    win._send_cards(win._scene)


def _garden(win) -> None:
    from src import scene3d_garden_flow as garden_flow
    garden_flow.push(win, win._scene)


def _photos(win) -> None:
    """The catalogue's photographs, once each time the window opens."""
    if win._photos_wanted:
        win._photos_wanted = False
        win._start_photo_warm()


def _ahead(win) -> None:
    from src import scene3d_ahead_flow as ahead_flow
    ahead_flow.after_push(win)
