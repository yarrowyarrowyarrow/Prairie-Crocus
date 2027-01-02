"""
scene3d_doors_flow.py — what the 3D window's doors mean (V4.03, F327;
planned in docs/plans/V4.02-three-doors.md).

Design principle P13 and P5 — see docs/DESIGN_PHILOSOPHY.md (the bee in
reach of everyone, and each way of seeing with only what it needs).

The strip (``scene3d_doors.DoorStrip``) only shows; this is the glue on the
window. :func:`build` makes the strip and puts every control the window has
in its door's row (the table in the V4.02 plan): **Look** has the three
viewpoints, Reset view, *◫ Beside the map* (V4.04, ``scene3d_dock``), the
Flyover (which ends on a shower since V4.16, ``scene3d_rain_flow``) and
*Save a picture*;
**Walk** has *Look closer*, Plant, Remove, the Net and the 📓 *Field journal*
(V4.13, ``scene3d_journal_flow``); **Fly** has the creature, which of its
flowers are lit (V5.27, ``scene3d_lights_flow``), *Tour its year* and *Show
its plants*; the ⚙ row has the exact year, month and hour, the Detail and the
insects; and 🌼 *In this garden* is row 1's, every door's (V4.06,
``scene3d_garden_flow``). In a narrow strip a door keeps its first tools and
puts the rest under », in this order, so the order is the priority.

:func:`enter` is the one way into a door. It stops what only the door being
left can stop (the rule the Advanced tools switch kept: nothing is left
running with no button), then starts the door's own mode: Walk walks, Fly
flies, Look gives the camera back. The moment never changes with a door.

``win._walking`` and ``win._flying`` are the two modes, checkable
``QAction``s the window's handlers listen to; the doors are their own
buttons, because the Fly door can be open while the flight is not (until
V4.06 *Show its plants* lifted the camera out of it; it lights the plants on
the ground now, seen from the air), and the Fly door or *Tour its year* drops
back in.
"""

from __future__ import annotations

from src import scene3d_creature_list as creature_list
from src import scene3d_edit_flow as edit_flow
from src import scene3d_journal_flow as journal_flow
from src import scene3d_lights_flow as lights_flow
from src import scene3d_play_flow as play_flow
from src.scene3d_doors import (DROP, FLY, KEEP, LOOK, TOOL_STYLE, WALK,
                               DoorStrip)

BESIDE = ("◫ Beside the map",
          "Put the 3D view to the right of the map, with its doors: an edit "
          "on the map shows here as it is made, and ⧉ brings the window back")


#: How wide the window opens where its words need no more: a laptop's.
OPENS = 960


def open_width(win) -> int:
    """How wide a window of its own opens: :data:`OPENS`, or what the first
    row's words need in this computer's letters. A few px short of that it
    opened folded, each door a bare sign, on a screen with room to spare
    (V5.20, in the wide letters many a Linux has)."""
    ends = win.layout().contentsMargins()
    return max(OPENS, win.doors.whole_width() + ends.left() + ends.right())


def build(win, fine) -> DoorStrip:
    """The strip, filled from ``win``'s controls. ``fine`` is the ⚙ row's
    settings, ``(label, control, value or None, stretch)`` each."""
    from PyQt6.QtWidgets import (QLabel, QMenu, QPushButton, QSizePolicy,
                                 QToolButton)

    strip = DoorStrip(win, moment=win.when_bar)
    _snug(win.when_bar, QSizePolicy)

    for btn in win.view_bar.viewpoint_buttons():
        strip.add(LOOK, btn)
    win.view_bar.setVisible(False)          # its buttons are in the row
    beside = QPushButton(BESIDE[0])
    beside.setAccessibleName("Beside the map")
    beside.setToolTip(BESIDE[1])
    beside.clicked.connect(lambda _c=False: _beside(win))
    win._beside_btn = beside
    strip.add(LOOK, beside)
    strip.add(LOOK, win._fly_btn)
    save = QToolButton()
    save.setText("🖼 Save a picture")
    save.setAccessibleName("Save a picture")
    save.setToolTip("What you see here, at print size; or before, after and "
                    "in five years as one page of the printed plan")
    save.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    save.setMinimumHeight(28)
    save.setStyleSheet(TOOL_STYLE)
    menu = QMenu(save)
    menu.addAction(win._still_btn)
    menu.addAction(win._ba_btn)
    save.setMenu(menu)
    win._save_btn = save
    strip.add(LOOK, save)

    for widget in edit_flow.build_walk_tools(win):
        strip.add(WALK, widget)
    strip.add(WALK, journal_flow.button(win))
    strip.add(WALK, win._edit_hint, DROP)

    as_label = QLabel("As:")
    as_label.setBuddy(win._bee_combo)
    strip.add(FLY, as_label, KEEP)
    strip.add(FLY, win._bee_combo, KEEP)
    for widget in creature_list.photo_widgets(win):
        strip.add(FLY, widget, DROP)
    strip.add(FLY, lights_flow.button(win))
    strip.add(FLY, win._tour_btn)
    strip.add(FLY, win._spot_btn)

    for label, control, value, stretch in fine:
        strip.add_fine(label, control, value, stretch)
    strip.finish()

    strip.door_chosen.connect(lambda door: enter(win, door))
    strip.window_asked.connect(lambda: _dock().undock(win._main))
    strip.close_asked.connect(lambda: _dock().close(win._main))
    win._door = LOOK
    return strip


def _dock():
    from src import scene3d_dock
    return scene3d_dock


def _beside(win) -> None:
    """◫ Beside the map: the window moves into the main window (V4.04)."""
    _dock().dock(win._main)


def _snug(bar, QSizePolicy) -> None:
    """A toolbar placed in a row takes its own width, no margin round it."""
    bar.layout().setContentsMargins(0, 0, 0, 0)
    bar.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred)


def enter(win, door: str) -> None:
    """Open ``door``: leave the one open, stopping what only it can stop,
    then start this one's mode. The open door again is a choice too: the Fly
    door, lifted to its plants, goes back into the flight."""
    was = getattr(win, "_door", LOOK)
    if door == was:
        if door == FLY and not win._flying.isChecked():
            win._flying.setChecked(True)
        win.doors.show_door(door)
        return
    # Said first, so a handler run by what is stopped below (the flight
    # going off) knows the Fly door is being left, not re-entered.
    win._door = door
    if was == LOOK:
        _off(win._fly_btn)                          # the Flyover
    elif was == WALK:
        _off(win._walking)                          # puts every verb down
        journal_flow.close(win)
    elif was == FLY:
        _off(win._tour_btn)
        _off(win._flying)
    win.doors.show_door(door)
    win.viewer.set_door(door)
    if door == WALK:
        win._walking.setChecked(True)
    elif door == FLY:
        win._flying.setChecked(True)


def back_to_look(win) -> None:
    """Esc in the picture (``Scene3DBridge.backToLook``): the Flyover
    stops, and Walk or Fly goes back to Look. Whatever calls it is about to
    have the window for itself, so nothing plays on (V5.43)."""
    play_flow.stop(win)
    _off(win._fly_btn)
    enter(win, LOOK)


def start_over(win) -> None:
    """Another design takes the last one's place (``opened_design.put_away``):
    the window is as it opens, in Look and at the opening moment (D5: the fifth
    summer, July, mid-afternoon). Until V5.13 only the camera was put back, and
    only where Look was open: a design made after an autumn afternoon in the
    last one opened in the autumn, or with the walker behind its back fence."""
    from src import scene3d_stops as stops
    win._fly_home = None                     # the last design's moment, were its Flyover on
    back_to_look(win)
    for slider, what in ((win._year, "year"), (win._month, "month"),
                         (win._hour, "hour")):
        was = slider.blockSignals(True)      # its scene is asked for by who shows it
        slider.setValue(stops.OPENING[what])
        slider.blockSignals(was)
    win._pushed_year = None                  # nothing grows from the last one's year
    win._shown_origin = None                 # the same place again opens afresh too
    win._update_labels()
    from src import follow_design            # Sun & Shade says which year it counts
    follow_design.plants_year_moved(win._main)


def _off(control) -> None:
    if control.isChecked():
        control.setChecked(False)
