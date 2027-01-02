"""
src/scene3d_flyover_flow.py — the Flyover, in step with its own picture
(V5.13, F433; ``docs/plans/V5.13-a-use-test-and-the-rain.md``).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md (the trajectory, not the
install day: the yard grows, the seasons turn, it rains, night falls).

The storyboard is ``scene3d_stops.flyover_storyboard``: a moment and two lines
of caption to a beat. **A beat begins when its picture stands.** Until then the
caption, and the shower on ``RAIN_BEAT``, wait: the page says so
(``bridge.scene_shown``), and the beat's own time is counted from there. The
words are sent ahead of the picture (``viewer.next_caption``, F482) and the page
puts them up in the frame that shows it: asked for from here once it stood, they
came up to four seconds after it on a computer that is long over a frame.

Since V4.86 a scene is offered to the page and stands when it is ready, so a
beat's words were up a second or more ahead of its yard ("May, first blooms"
over brown April), and the June shower began over September's yard and was ended
by its own month when that came, after a second, dry for the other fifteen. A
page that never answers (its window is covered) holds a beat for ``WAIT_MS``
and no longer.

So that there is little to wait for, the beats to come are what is made ready
while one is on the screen (:func:`to_come`, asked by ``scene3d_ahead_flow``).

Glue on the window, kept out of ``scene3d_window.py`` (near its line limit),
which keeps the button, the timer and the three names its tests and the bridge
call.
"""

from __future__ import annotations

from PyQt6.QtCore import QTimer

from src import scene3d_make_flow as make_flow
from src import scene3d_rain_flow as rain_flow
from src import scene3d_stops as stops

#: How long a beat is looked at, ms (the shower's is ``stops.RAIN_HOLD_MS``).
BEAT_MS = 2200
#: The longest a beat waits for its picture, ms.
WAIT_MS = 20_000


def attach(win) -> None:
    """After ``scene3d_make_flow.attach``, whose word on the page this reads."""
    win._fly_waits = None                 # the beat whose picture is on its way
    win._fly_held = False                 # Space in the picture
    win._fly_home = None                  # the year, month and hour it was started from
    win.viewer.bridge.scene_shown.connect(lambda: _shown(win))


def turn(win, on: bool) -> None:
    """Start or stop it. It is the presentation mode (V4.18, F308): the strip
    goes, the picture has the window and the keys, and carries its own way out
    (Esc, or the letterbox's Leave)."""
    if on:
        for mode in (win._flying, win._walking):
            if mode.isChecked():
                mode.setChecked(False)
        win._fly_home = moment(win)
        win.viewer.set_cinematic(True)
        win.doors.setVisible(False)
        win.viewer.setFocus()
        # A shower after the seasons when there is roof water to show (V4.16:
        # a beat of the tour, never a button of its own).
        win._fly_frames = stops.flyover_storyboard(rain=rain_flow.has_downspouts(win))
        win._fly_idx, win._fly_held = 0, False
        if win._fly_timer is None:
            win._fly_timer = QTimer(win)
            win._fly_timer.setSingleShot(True)
            win._fly_timer.timeout.connect(lambda: _time_is_up(win))
        win._advance_flyover()            # show the first beat at once
    else:
        win._fly_waits = None
        if win._fly_timer is not None:
            win._fly_timer.stop()
        win.viewer.set_cinematic(False)
        win.viewer.show_rain(False)
        win.doors.setVisible(True)
        _go_home(win)


def moment(win) -> tuple:
    """The year, the month and the hour that the sliders say."""
    return win._year.value(), win._month.value(), win._hour.value()


def go_to(win, there) -> None:
    """The three sliders at once, for one scene and not three."""
    for slider, value in zip((win._year, win._month, win._hour), there):
        slider.blockSignals(True); slider.setValue(value); slider.blockSignals(False)
    win._update_labels()
    make_flow.slide(win)


def _go_home(win) -> None:
    """The moment it was started from. The tour goes round and round, so
    whoever watched all of it and left was in the first summer again: the garden
    they had opened in its fifth was bare earth and a few small plants, and Sun &
    Shade still counted the fifth. Held on a moment (Space), that is the one
    somebody wants to look round in, and it stays."""
    home, win._fly_home = win._fly_home, None
    if home is None:                      # another design (``doors_flow.start_over``)
        return
    give_back(win, moment(win) if win._fly_held else home)


def give_back(win, home: tuple) -> None:
    """The moment somebody was at, after the years were run through for them
    (the before and after pictures run through them too)."""
    if home != moment(win):
        go_to(win, home)
    from src import follow_design         # Sun & Shade says which year it counts
    follow_design.plants_year_moved(win._main)


def hold(win, paused: bool) -> None:
    """Space in the picture. A pause after it was switched off changes nothing."""
    if win._fly_timer is None or not win._fly_btn.isChecked():
        return
    win._fly_held = bool(paused)
    if paused:
        win._fly_timer.stop()
    else:
        win._fly_timer.start(BEAT_MS if win._fly_waits is None else WAIT_MS)


def advance(win) -> None:
    """The next beat of the storyboard, round and round: its moment is asked
    for, and the rest is :func:`begin`, now or when its picture stands."""
    if not win._fly_frames:
        return
    beat = win._fly_frames[win._fly_idx]
    win._fly_idx = (win._fly_idx + 1) % len(win._fly_frames)
    win._fly_waits = beat
    win.viewer.next_caption(beat[0], beat[1], beat[3], beat[4])
    go_to(win, beat)
    if win._maker.asked is None and not win._page_busy:
        begin(win)
    elif not win._fly_held:
        win._fly_timer.start(WAIT_MS)


def begin(win) -> None:
    """The picture of the beat that waited stands (or has had long enough): its
    words, its shower, and its time."""
    beat, win._fly_waits = win._fly_waits, None
    win.viewer.set_cinematic_caption(beat[3], beat[4])
    rain = beat == stops.RAIN_BEAT
    if rain:
        rain_flow.play(win)
    if not win._fly_held:
        win._fly_timer.start(stops.RAIN_HOLD_MS if rain else BEAT_MS)


def _shown(win) -> None:
    if win._fly_waits is not None and win._maker.asked is None and not win._page_busy:
        begin(win)


def _time_is_up(win) -> None:
    if win._fly_waits is not None:
        begin(win)
    else:
        win._advance_flyover()


def to_come(win) -> list | None:
    """The ``(year, month)`` of the next two scenes it will want, or ``None``
    when it is not playing: nobody moves a slider while it does."""
    if not win._fly_frames or not win._fly_btn.isChecked():
        return None
    n, here = len(win._fly_frames), make_flow.moment_of(win)
    nexts = [tuple(win._fly_frames[(win._fly_idx + i) % n][:2]) for i in range(n)]
    return [m for m in dict.fromkeys(nexts) if m != here][:2]
