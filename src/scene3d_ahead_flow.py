"""
src/scene3d_ahead_flow.py — what the sliders have not reached, worked out
while the 3D window rests (V4.38, F340; the scenes themselves V4.86, F396).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md (time is a design
variable: the years ahead should be as quick to look at as this one).

**The years' shade.** The Year slider stops at 1, 2, 3, 4, 5, 7, 10, 15 and
20 years (``time_track.YEAR_TRACK``), so from the opening's fifth summer each
step right is two, three or five years of the shade simulation, about 0.05 s a
year on the example park's 2,147 plants. Once the sliders have rested for
``REST_MS``, a timer works those years out a piece of ``PIECE_S`` at a time
(``scene_memo.work_ahead``), giving the window back between pieces so a
camera being turned is not held up, and stops when it has worked out every
stop or when a scene is pushed. The simulation keeps what it works out, so
the step, when it comes, pays only for what the year itself changes.

**The scenes either side.** Then the scene of each month and year a slider
could go to next is built, the nearest first (:func:`to_come`), and handed to
the page, which makes what it is made of (every kind of plant at the stage that
month has it in) while nobody is asking for anything, and shows nothing
(``html/scene3d/28g-ahead.js``). The slider's step then finds it there. Each is
handed over once for a design, and all of them again when the design changes.

Nothing is decided here that a scene built without it would decide
differently: an answer does not depend on when it was first asked. Glue on
the window, kept out of ``scene3d_window.py`` (near its line limit).
"""

from __future__ import annotations

import time

from PyQt6.QtCore import QTimer

from src import scene_memo, time_track

#: How long the sliders rest before the work starts.
REST_MS = 400
#: How long one piece of it may hold the window, in seconds.
PIECE_S = 0.008
#: The years worked out: every stop the Year slider has but *Fully grown*,
#: nearest the start first, which a scene already shown has done.
YEARS = tuple(sorted(y for y in time_track.YEAR_TRACK if y > 0))
#: Between one scene handed over and the next, in ms.
SCENE_EVERY_MS = 120
#: A scene is built in one piece: where one takes longer than this, in
#: seconds, the window is left alone and the page is told of no more.
SCENE_S = 0.08


def attach(win) -> None:
    """Give the window its two timers: the rest, then the pieces."""
    rest = QTimer(win)
    rest.setSingleShot(True)
    rest.setInterval(REST_MS)
    work = QTimer(win)
    work.setInterval(0)
    rest.timeout.connect(lambda: _start(win))
    work.timeout.connect(lambda: _piece(win))
    win._ahead_timers = (rest, work)
    win._ahead_todo, win._ahead_given = None, (None, set())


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


def _start(win) -> None:
    win._ahead_todo = None                      # which scenes, when it is time
    win._ahead_timers[1].start(0)


def _piece(win) -> None:
    """One piece. From a timer, so nothing may escape (an exception out of a
    Qt slot ends the process)."""
    try:
        more = (scene_memo.work_ahead(win._memo, YEARS, PIECE_S)
                or _hand_over_one(win))
    except Exception:                                      # noqa: BLE001
        more = False
    if not more:
        win._ahead_timers[1].stop()


# ── the scenes either side ──────────────────────────────────────────────────

def to_come(year: int, month: int) -> list:
    """The ``(year, month)`` a slider could go to from here, the likeliest
    first: the month either side, the year either side, and so outward. One
    slider moves at a time."""
    track = time_track.YEAR_TRACK
    at = track.index(year) if year in track else 0
    out = []
    for far in range(1, 1 + max(6, len(track))):
        near = []
        if far <= 6:
            near += [(year, (month - 1 + d) % 12 + 1) for d in (far, -far)]
        near += [(track[i], month) for i in (at + far, at - far)
                 if 0 <= i < len(track)]
        out += [m for m in dict.fromkeys(near) if m not in out]
    return out


def _of_design(win) -> tuple:
    """What a scene handed over stays true for: the plants and where they
    stand, the ground, and whether it is night."""
    scene = win._scene
    return (repr(scene.get("origin")), id(win._elevation),
            bool(scene.get("is_night")),
            tuple((p.get("plant_id"), p.get("x"), p.get("y"))
                  for p in scene.get("plants") or ()))


def _hand_over_one(win) -> bool:
    """Build the next scene to come and give it to the page; ``True`` while
    there may be another."""
    key, given = win._ahead_given
    if win._ahead_todo is None:
        now = _of_design(win)
        if now != key:
            given = set()
            win._ahead_given = (now, given)
            win.viewer.foresee_scene({})        # any of the last design's: let go
        here = (int(win._year.value()), int(win._month.value()))
        given.add(here)                         # it stands
        win._ahead_todo = [m for m in to_come(*here) if m not in given]
        win._ahead_timers[1].setInterval(SCENE_EVERY_MS)
    if not win._ahead_todo:
        return False
    year, month = win._ahead_todo.pop(0)
    from src.scene_contract import build_scene
    began = time.perf_counter()
    scene = build_scene(win._main._project, year=year,
                        elevation=win._elevation,
                        when=win._when().replace(month=month), memo=win._memo)
    win.viewer.foresee_scene(scene)
    given.add((year, month))
    return time.perf_counter() - began < SCENE_S and bool(win._ahead_todo)
