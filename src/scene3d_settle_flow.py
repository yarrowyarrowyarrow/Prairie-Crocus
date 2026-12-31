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
(``Scene3DBridge.sceneShown``), the three are worked out one after another,
beside the window (``scene3d_make_flow``: each step here is its ``work``, which
touches no widget, and ``then``, which shows what it found); a slider that moves
on in the meantime starts the wait again, and they are worked out for where it
stops.

Nothing that reads them finds them a scene behind: whatever does calls
:func:`finish` first (the chosen creature, the drawer opened, the whole list),
which also brings the scene a slider has asked for and the page has not been
given yet. A window that is not on the screen has no picture to wait for, and a
still is taken now: there they come with the scene, as they always did.
"""

from __future__ import annotations

from PyQt6.QtCore import QTimer

from src import scene3d_make_flow as make_flow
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
    win._settle_turn = 0                  # which wait this is: an answer to another one is nobody's
    win._photos_wanted = False
    win.viewer.bridge.scene_shown.connect(lambda: shown(win))


def _forget(win) -> None:
    win._settle_timer.stop()
    win._settle_turn += 1
    win._maker.drop("follows")


def after_push(win, *, now: bool = False, first: bool = False) -> None:
    """A scene was handed over: what follows it, now or when it is shown."""
    _forget(win)
    win._settle_left = [_visitors, _cards, _garden, _photos, _ahead]
    if win._unseen:
        win._settle_left = []             # (it is all of the one who opens it: scene3d_early_flow)
    elif now or not win.isVisible():
        _all(win)
    else:
        win._settle_timer.start(FIRST_MS if first else CHANGE_MS)


def shown(win) -> None:
    """The page's word that the last scene is on the screen."""
    if win._settle_left and win._settle_timer.isActive():
        win._settle_timer.start(SHOWN_MS)


def finish(win) -> None:
    """All that is left of it, at once: something is about to read it."""
    make_flow.finish(win)                 # and the scene it is of
    _all(win)


def _all(win) -> None:
    left, win._settle_left = win._settle_left, []
    if left:
        _forget(win)
    for step in left:
        work, then = step(win)
        with win._maker.lock:
            answer = work() if work is not None else None
        then(answer)


def stop(win) -> None:
    """The window closed: it is pushed again when it opens."""
    _forget(win)
    win._settle_left = []


def _turn(win) -> None:
    """One piece. From a timer, so nothing may escape (an exception out of a
    Qt slot ends the process)."""
    if not win._settle_left:
        return
    step, turn = win._settle_left[0], win._settle_turn

    def done(answer) -> None:
        if turn != win._settle_turn:
            return                        # the slider moved on, or something asked for all of it
        left, win._settle_left = win._settle_left[1:], []       # (filling the list asks for its creature)
        try:
            then(answer)
        except Exception:                                  # noqa: BLE001
            _log.exception("%s, after the picture", step.__name__.strip("_"))
        if turn == win._settle_turn:
            win._settle_left = left
            if left:
                win._settle_timer.start(0)
    try:
        work, then = step(win)
    except Exception:                                      # noqa: BLE001
        _log.exception("%s, after the picture", step.__name__.strip("_"))
        work, then = None, lambda _answer: None
    if work is None:
        done(None)
    else:
        win._maker.beside(make_flow.FOLLOWS, "follows", work, done)


def _visitors(win) -> tuple:
    from src import scene3d_creature_list as creature_list
    return creature_list.filling(win, win._scene)


def _cards(win) -> tuple:
    return win._cards_for(win._scene)


def _garden(win) -> tuple:
    from src import scene3d_garden_flow as garden_flow
    return garden_flow.making(win, win._scene)


def _photos(win) -> tuple:
    """The catalogue's photographs, once each time the window opens."""
    def then(_answer) -> None:
        if win._photos_wanted:
            win._photos_wanted = False
            win._start_photo_warm()
    return None, then


def _ahead(win) -> tuple:
    from src import scene3d_ahead_flow as ahead_flow
    return None, lambda _answer: ahead_flow.after_push(win)
