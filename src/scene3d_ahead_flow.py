"""
src/scene3d_ahead_flow.py — what the sliders have not reached, worked out
while the 3D window rests (V4.38, F340; the scenes themselves V4.86, F396).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md (time is a design
variable: the years ahead should be as quick to look at as this one).

**The years' shade.** The Year slider stops at 1, 2, 3, 4, 5, 7, 10, 15 and
20 years (``time_track.YEAR_TRACK``), so from the opening's fifth summer each
step right is two, three or five years of the shade simulation, about 0.05 s a
year on the example park's 2,147 plants. Once the sliders have rested for
``REST_MS``, those years are worked out (``scene_memo.work_ahead``) until every
stop has been. The simulation keeps what it works out, so the step, when it
comes, pays only for what the year itself changes.

**The scenes either side.** Then the scene of each month and year a slider
could go to next is built, the likeliest first (:func:`to_come`: the slider that
moved last, and on in the same direction), and handed to
the page, which makes what it is made of (every kind of plant at the stage that
month has it in) while nobody is asking for anything, and shows nothing
(``html/scene3d/28g-ahead.js``). The slider's step then finds it there, put
together and all where there is room for that (V4.88, ``28k-kept.js``). One at
a time: the page says when it has made one ready and what it has room for
beside it, so what it keeps is the nearest. Where the slider stops they are gone
through again from there, which for one that is ready is a look.

What there is no room for is mostly the photographs of another month's plants.
Another year of this month has the same ones, so those are gone on with when the
rest is given up (:func:`foreseen`). While the Flyover plays it is its next beats
that are made ready (V5.13), and while the years or the seasons do, their next
two (V5.43).

Both are done beside the window (``scene3d_make_flow``), after whatever a slider
asks for and what follows a picture. Until V4.86 they were done on the window's
own thread in pieces, and a design whose scene took a quarter of a second was
told of none.

Nothing is decided here that a scene built without it would decide
differently: an answer does not depend on when it was first asked. Glue on
the window, kept out of ``scene3d_window.py`` (near its line limit).
"""

from __future__ import annotations

import gc

from PyQt6.QtCore import QTimer

from src import scene3d_flyover_flow as flyover_flow
from src import scene3d_make_flow as make_flow
from src import scene3d_play_flow as play_flow
from src import scene_memo, time_track

#: How long the sliders rest before the work starts.
REST_MS = 400
#: How long one piece of the years' shade is, in seconds: how soon it gives way
#: to what a slider asks for.
PIECE_S = 0.008
#: The years worked out: every stop the Year slider has but *Fully grown*,
#: nearest the start first, which a scene already shown has done.
YEARS = tuple(sorted(y for y in time_track.YEAR_TRACK if y > 0))
#: Between the page's word that one is ready and the next, in ms.
SCENE_EVERY_MS = 60


def attach(win) -> None:
    """Give the window its two timers: the rest, and the breath between two
    scenes."""
    rest, breath = QTimer(win), QTimer(win)
    for timer, ms, what in ((rest, REST_MS, _start), (breath, SCENE_EVERY_MS, _hand_over_one)):
        timer.setSingleShot(True)
        timer.setInterval(ms)
        timer.timeout.connect(lambda what=what: what(win))
    win._ahead_timers, win._ahead_todo = (rest, breath), []
    win._ahead_given = []                 # the moments the page has been given since the slider last moved
    win._ahead_here = win._ahead_from = None      # where the sliders are, and were before that
    win._ahead_turn = 0                   # which rest this is: an answer to another one is nobody's
    win._ahead_waits = False              # for the page to have shown what it was given
    win._ahead_first = True               # the window has not rested yet
    win.viewer.bridge.scene_shown.connect(lambda: _shown(win))
    win.viewer.bridge.scene_foreseen.connect(lambda room: foreseen(win, room))


def after_push(win) -> None:
    """A scene was pushed: leave what is in hand and rest again."""
    if getattr(win, "_ahead_timers", None):
        stop(win)
        here = make_flow.moment_of(win)
        if here != win._ahead_here:
            win._ahead_here, win._ahead_from = here, win._ahead_here
        win._ahead_timers[0].start()


def stop(win) -> None:
    """The window closed: nothing more until it pushes again."""
    for timer in getattr(win, "_ahead_timers", ()):
        timer.stop()
    win._ahead_todo, win._ahead_waits = [], False
    win._ahead_turn += 1
    win._maker.drop("ahead")


def _shown(win) -> None:
    if win._ahead_waits:
        win._ahead_timers[0].start()


def _start(win) -> None:
    """Not before the page has shown the scene that stands: as it sets one down
    it forgets what it was given to make ready, and would never say so. (The
    lists wait 2.5 s for it, ``scene3d_settle_flow``, and a park takes longer.)"""
    win._ahead_waits = win._page_busy
    if win._page_busy:
        return
    if win._ahead_first:
        # What the app has by now (its catalogue, the design, the country's
        # outlines: two hundred thousand lists and dicts) it has for as long as
        # it runs. Now and then Python looks through all there is for what
        # nobody needs, and nothing moves meanwhile: 0.06 to 0.45 s here, more
        # often the more is made (V4.95). It need not look at these again.
        win._ahead_first = False
        gc.freeze()
    maker, here = win._maker, make_flow.moment_of(win)
    beats = flyover_flow.to_come(win)     # (while the Flyover or a list plays, nobody moves a slider)
    if beats is None:
        beats = play_flow.to_come(win)
    win._ahead_todo, win._ahead_given = to_come(*here, win._ahead_from) if beats is None else beats, [here]
    if here in maker.kept:
        maker.kept.move_to_end(here)      # (what is made from here on goes after it, and what was there before goes first)
    _shade(win)


def _shade(win) -> None:
    """The years' shade, and then the first scene."""
    maker, memo, turn = win._maker, win._memo, win._ahead_turn

    def work() -> bool:
        while scene_memo.work_ahead(memo, YEARS, PIECE_S):
            if maker.hurried(make_flow.AHEAD):
                return True
        return False

    def then(more) -> None:
        if turn == win._ahead_turn:
            (_shade if more else _hand_over_one)(win)
    maker.beside(make_flow.AHEAD, "ahead", work, then)


def foreseen(win, room: int) -> None:
    """The page's word: the last one handed over is ready, and what it has
    ``room`` for beside it: 2, whatever is next; 1, another year of this month;
    0, nothing."""
    month = make_flow.moment_of(win)[1]
    win._ahead_todo = [m for m in win._ahead_todo if room > 1 or (room and m[1] == month)]
    if win._ahead_todo:
        win._ahead_timers[1].start()


# ── the scenes either side ──────────────────────────────────────────────────

def to_come(year: int, month: int, was=None) -> list:
    """The ``(year, month)`` a slider could go to from here, the likeliest
    first: the month either side, the year either side, and so outward. One
    slider moves at a time. Where it came from (``was``, the moment before)
    says which it is likelier to be, and which way it is going (V4.88)."""
    track = time_track.YEAR_TRACK
    at = track.index(year) if year in track else 0
    was = was or (year, month)
    years_first = was[0] != year
    back = -1 if (month - was[1]) % 12 > 6 else 1             # (December to November is back, and to January on)
    younger = -1 if was[0] > year else 1
    out = []
    for far in range(1, 1 + max(6, len(track))):
        months = [(year, (month - 1 + d * back) % 12 + 1) for d in (far, -far)] if far <= 6 else []
        years = [(track[i], month) for i in (at + far * younger, at - far * younger)
                 if 0 <= i < len(track)]
        near = years + months if years_first else months + years
        out += [m for m in dict.fromkeys(near) if m not in out]
    return out


def _hand_over_one(win) -> None:
    """Build the next scene to come and give it to the page, whose word brings
    the one after it (:func:`foreseen`)."""
    if not win._ahead_todo or not win._maker.has_design():
        return
    if not win._maker.room_beside(win._ahead_given):
        win._ahead_todo = []              # one more would push out the nearest
        return
    maker, turn, moment = win._maker, win._ahead_turn, win._ahead_todo.pop(0)

    def then(made) -> None:
        if made is None or turn != win._ahead_turn or made.design != maker.design:
            return
        maker.keep(made)
        maker.known(made)
        win._ahead_given.append(moment)
        win.viewer.foresee_scene(made.said, made)
    night = bool((make_flow.brief(win) or {}).get("is_night"))
    maker.beside(make_flow.AHEAD, "ahead", maker.order(win, moment, night=night), then)
