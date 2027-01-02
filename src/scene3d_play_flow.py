"""
src/scene3d_play_flow.py — the years and the seasons played through, in
whatever view one has (V5.43, F284;
``docs/plans/V5.43-the-years-and-the-seasons-pass.md``).

Design principle P4 (time is the most undervalued design variable) — see
docs/DESIGN_PHILOSOPHY.md.

"▶ Play the years" ends the *When* list and "▶ Play the seasons" the *Season*
list (``scene3d_named_groups``), in Look, in Walk and in Fly. Which moments a
play goes through is ``scene3d_stops.play_steps``. Only the moment is its own:
the view is the person's all the while, so they can stand at the kitchen window,
or walk, as the years go by. (The Flyover takes the camera and the window, and
*Tour its year* follows an animal.)

**A step begins when its picture stands**, as a beat of the Flyover does
(``scene3d_flyover_flow``): the page says so (``bridge.scene_shown``) and the
step's time is counted from there, so a slow computer is never outrun. It stands
with its plants' photographs on, which a slider's month is given after
(``html/scene3d/28ea-play.js``). The next two are what is made ready meanwhile
(:func:`to_come`).

**It ends where it is.** The lists say which summer that is, and nobody is sent
back: whoever stops it has seen something they want to look at. A hand on a
slider or a list, the Flyover, the tour, another design and the window's closing
stop it; going from one door to another does not.

The player in the picture (``html/scene3d/28ea-play.js``) is told what plays, how
far it is and whether it is held; the moment it names is the one that stands
there. Its two buttons, Space and Esc come back by ``bridge.play_asked``.

Glue on the window, kept out of ``scene3d_window.py`` (near its line limit).
"""

from __future__ import annotations

from PyQt6.QtCore import QTimer

from src import scene3d_flyover_flow as flyover_flow
from src import scene3d_make_flow as make_flow
from src import scene3d_stops as stops
from src.scene_season import SNOW_MONTHS

#: How long a year's growth is watched, and how long one picture takes to melt
#: into the next, in ms. Both are within the step's own time.
GROW_MS = 1300
MELT_MS = {"year": 350, "month": 550}
#: The same where a person picks another moment from a list, or a month's bar.
PICKED_MELT_MS = 350
#: How long a step is looked at, in ms: the first, while the eye comes from the
#: list to the picture; a year; a month; and a month of snow after another.
FIRST_MS, YEAR_MS, MONTH_MS, WINTER_MS = 1300, 1900, 1700, 850
#: How long it is held on again after a pause, before it goes on.
ON_MS = 400
#: How long the player offers to begin again once it is over.
END_MS = 10_000
#: The longest a step waits for its picture, in ms: a computer that draws in
#: software is ten seconds over one, and a page that is covered draws none.
WAIT_MS = 60_000


class Play:
    """One going through: of which list (``key``), the moments (``steps``), and
    the one that stands or is on its way (``at``)."""

    def __init__(self, key: str, steps: list):
        self.key, self.steps = key, steps
        self.at = 0
        self.waits = False                # its picture is on its way
        self.held = self.ended = False

    def look_ms(self) -> int:
        """How long the step that stands is looked at."""
        if self.at == 0:
            return FIRST_MS
        if self.key == "year":
            return YEAR_MS
        both = {self.steps[self.at - 1][1], self.steps[self.at][1]}
        return WINTER_MS if both <= set(SNOW_MONTHS) else MONTH_MS

    def says(self) -> dict:
        """What the player in the picture is told."""
        return {"key": self.key, "steps": [list(s) for s in self.steps],
                "at": self.at, "held": self.held, "ended": self.ended}


def attach(win) -> None:
    """After ``scene3d_make_flow.attach``, whose word on the page this reads,
    and before the lists move the sliders, which ask for the scene at once."""
    win._play = win._picked = None
    win._play_timer = QTimer(win)
    win._play_timer.setSingleShot(True)
    win._play_timer.timeout.connect(lambda: _time_is_up(win))
    win.viewer.bridge.scene_shown.connect(lambda: _shown(win))
    win.viewer.bridge.play_asked.connect(lambda what: asked(win, what))
    win.when_bar.play_requested.connect(lambda key: start(win, key))
    win.when_bar.year_changed.connect(lambda y: picked(win, year=y))
    win.when_bar.month_changed.connect(lambda m: picked(win, month=m))


def start(win, key: str) -> None:
    """Play a list through, from its first moment."""
    for other in (win._fly_btn, win._tour_btn):
        if other.isChecked():
            other.setChecked(False)
    year, month, _hour = flyover_flow.moment(win)
    win._play = Play(key, stops.play_steps(key, year, month))
    win.viewer.setFocus()                 # Space and Esc are the picture's
    _go(win)


def stop(win) -> None:
    """Over, where it is."""
    if getattr(win, "_play", None) is None:
        return
    win._play = None
    win._play_timer.stop()
    _say(win)
    _year_moved(win)


def asked(win, what: str) -> None:
    """A button of the player's, or its key: ``"stop"``; or ``"hold"``, which
    holds it, goes on with it, and once it is over begins again."""
    play = win._play
    if play is None:
        return
    if what == "stop":
        stop(win)
    elif play.ended:
        start(win, play.key)
    else:
        hold(win, not play.held)


def rest(win) -> None:
    """Held, if it plays: something is about to be done with the moment that
    stands (a picture of it saved, a plant put in or pulled), and it is not to
    slip away meanwhile."""
    play = getattr(win, "_play", None)
    if play and not (play.held or play.ended):
        hold(win, True)


def hold(win, on: bool) -> None:
    """Held at the step it is at, or on again."""
    play = win._play
    play.held = bool(on)
    if on:
        win._play_timer.stop()
        _year_moved(win)
    else:
        win._play_timer.start(WAIT_MS if play.waits else ON_MS)
    _say(win)


def _say(win) -> None:
    win.viewer.set_play(win._play.says() if win._play else None)


def _year_moved(win) -> None:
    """Sun & Shade counts the trees of the year the 3D stands in, and the
    play's steps are not told of one by one."""
    from src import follow_design
    follow_design.plants_year_moved(win._main)


def _go(win) -> None:
    """To the step it is at: its moment is asked for, and the rest is
    :func:`_begin`, now or when its picture stands."""
    play = win._play
    play.waits = True
    _say(win)
    flyover_flow.go_to(win, (*play.steps[play.at], win._hour.value()))
    if win._maker.asked is None and not win._page_busy:
        _begin(win)
    elif not play.held:
        win._play_timer.start(WAIT_MS)


def _begin(win) -> None:
    """The picture of the step that waited stands (or has had long enough)."""
    play = win._play
    play.waits = False
    if not play.held:
        win._play_timer.start(play.look_ms())


def _shown(win) -> None:
    play = win._play
    if play and play.waits and win._maker.asked is None and not win._page_busy:
        _begin(win)


def _time_is_up(win) -> None:
    play = win._play
    if play is None:
        return
    if play.waits:
        _begin(win)
    elif play.ended:
        stop(win)
    elif play.at + 1 < len(play.steps):
        play.at += 1
        _go(win)
    else:
        play.ended = True
        win._play_timer.start(END_MS)
        _say(win)
        _year_moved(win)


def to_come(win) -> list | None:
    """The ``(year, month)`` of the next two scenes it will want, or ``None``
    where it is not playing, or wants no more."""
    play = getattr(win, "_play", None)
    if play is None:
        return None
    here = make_flow.moment_of(win)
    return [m for m in dict.fromkeys(play.steps[play.at + 1:])
            if m != here][:2] or None


# ── how a change is shown ───────────────────────────────────────────────────

def picked(win, *, year: int | None = None, month: int | None = None) -> None:
    """A person chose another moment by its name, from a list or a month's
    bar: the one that stands melts into it. (A slider's do not: who drags one
    is at the next before the last has gone.)"""
    here = make_flow.moment_of(win)
    win._picked = (here[0] if year is None else int(year),
                   here[1] if month is None else int(month))


def how_shown(win, there: tuple, grows: bool, *, now: bool = False) -> dict:
    """What the page is told of how the scene of ``there``, handed over now,
    comes in (``scene3d_make_flow.show``): ``soft``, the ms in which the picture
    that stands melts into it (``28eb-melt.js``; never with ``now``, a still's);
    and, where the year moved (``grows``), ``ease_growth``, the plants' growth
    from one size to the other (``05b-grow.js``): ``True`` for its own time, or
    so many ms."""
    play, chosen = getattr(win, "_play", None), getattr(win, "_picked", None) == there
    win._picked = None
    if play is not None and play.waits and not now:
        how = {"soft": MELT_MS[play.key]}
        if grows and play.at:             # (back to the first summer: nothing grows)
            how["ease_growth"] = GROW_MS
        return how
    how = {"ease_growth": True} if grows else {}
    if chosen and not now:
        how["soft"] = PICKED_MELT_MS
    return how
