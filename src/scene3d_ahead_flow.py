"""
src/scene3d_ahead_flow.py — the years the Year slider has not reached, worked
out while the 3D window rests (V4.38, F340).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md (time is a design
variable: the years ahead should be as quick to look at as this one).

The Year slider stops at 1, 2, 3, 4, 5, 7, 10, 15 and 20 years
(``time_track.YEAR_TRACK``), so from the opening's fifth summer each step
right is two, three or five years of the shade simulation, about 0.05 s a
year on the example park's 2,147 plants. Once the sliders have rested for
``REST_MS``, a timer works those years out a piece of ``PIECE_S`` at a time
(``scene_memo.work_ahead``), giving the window back between pieces so a
camera being turned is not held up, and stops when it has worked out every
stop or when a scene is pushed. The simulation keeps what it works out, so
the step, when it comes, pays only for what the year itself changes.

Nothing is decided here that a scene built without it would decide
differently: an answer does not depend on when it was first asked. Glue on
the window, kept out of ``scene3d_window.py`` (near its line limit).
"""

from __future__ import annotations

from PyQt6.QtCore import QTimer

from src import scene_memo, time_track

#: How long the sliders rest before the work starts.
REST_MS = 400
#: How long one piece of it may hold the window, in seconds.
PIECE_S = 0.008
#: The years worked out: every stop the Year slider has but *Fully grown*,
#: nearest the start first, which a scene already shown has done.
YEARS = tuple(sorted(y for y in time_track.YEAR_TRACK if y > 0))


def attach(win) -> None:
    """Give the window its two timers: the rest, then the pieces."""
    rest = QTimer(win)
    rest.setSingleShot(True)
    rest.setInterval(REST_MS)
    work = QTimer(win)
    work.setInterval(0)
    rest.timeout.connect(work.start)
    work.timeout.connect(lambda: _piece(win))
    win._ahead_timers = (rest, work)


def after_push(win) -> None:
    """A scene was pushed: stop any piece in hand and rest again."""
    timers = getattr(win, "_ahead_timers", None)
    if timers:
        timers[1].stop()
        timers[0].start()


def stop(win) -> None:
    """The window closed: no more pieces until it pushes again."""
    for timer in getattr(win, "_ahead_timers", ()):
        timer.stop()


def _piece(win) -> None:
    """One piece. From a timer, so nothing may escape (an exception out of a
    Qt slot ends the process)."""
    try:
        more = scene_memo.work_ahead(win._memo, YEARS, PIECE_S)
    except Exception:                                      # noqa: BLE001
        more = False
    if not more:
        win._ahead_timers[1].stop()
