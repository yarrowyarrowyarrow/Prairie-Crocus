"""
scene3d_doors_flow.py — what the 3D window's doors mean (V4.03, F327;
planned in docs/plans/V4.02-three-doors.md).

Design principle P13 and P5 — see docs/DESIGN_PHILOSOPHY.md (the bee in
reach of everyone, and each way of seeing with only what it needs).

The strip (``scene3d_doors.DoorStrip``) only shows; this is the glue on the
window. :func:`build` makes the strip and puts every control the window has
in its door's row (the table in the V4.02 plan): **Look** has the three
viewpoints, Reset view, the Flyover and *Save a picture*; **Walk** has *Look
closer*, Plant, Remove, the Net and *Who's here*; **Fly** has the creature,
*Tour its year* and *Show its plants*; the ⚙ row has the exact year, month and
hour and the Detail.

:func:`enter` is the one way into a door. It stops what only the door being
left can stop (the rule the Advanced tools switch kept: nothing is left
running with no button), then starts the door's own mode: Walk walks, Fly
flies, Look gives the camera back. The moment never changes with a door.

``win._walking`` and ``win._flying`` are the two modes, checkable
``QAction``s the window's handlers listen to; the doors are their own
buttons, because the Fly door can be open while the flight is not: *Show its
plants* lifts the camera out of the flight to show the creature's plants from
above (the spotlight is drawn for the overview, 19-roster.js), and the Fly
door, *Tour its year* or *Show its plants* again drops back in.
"""

from __future__ import annotations

from src import scene3d_creature_list as creature_list
from src import scene3d_edit_flow as edit_flow
from src.scene3d_doors import FLY, LOOK, TOOL_STYLE, WALK, DoorStrip


def build(win, fine_widgets) -> DoorStrip:
    """The strip, filled from ``win``'s controls. ``fine_widgets`` are the
    ⚙ row's, in order."""
    from PyQt6.QtWidgets import QLabel, QMenu, QSizePolicy, QToolButton

    strip = DoorStrip(win, moment=win.when_bar)
    _snug(win.when_bar, QSizePolicy)
    _snug(win.view_bar, QSizePolicy)

    look = strip.row(LOOK)
    look.addWidget(win.view_bar)
    look.addWidget(win._fly_btn)
    save = QToolButton()
    save.setText("🖼 Save a picture")
    save.setAccessibleName("Save a picture")
    save.setToolTip("A presentation still at print resolution, or before, "
                    "after and in five years as one page for the PDF")
    save.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    save.setMinimumHeight(28)
    save.setStyleSheet(TOOL_STYLE)
    menu = QMenu(save)
    menu.addAction(win._still_btn)
    menu.addAction(win._ba_btn)
    save.setMenu(menu)
    win._save_btn = save
    look.addWidget(save)

    walk = strip.row(WALK)
    for widget in edit_flow.build_walk_tools(win):
        walk.addWidget(widget)
    walk.addWidget(win._id_btn)
    walk.addWidget(win._edit_hint)

    fly = strip.row(FLY)
    as_label = QLabel("As:")
    as_label.setBuddy(win._bee_combo)
    fly.addWidget(as_label)
    fly.addWidget(win._bee_combo)
    for widget in creature_list.photo_widgets(win):
        fly.addWidget(widget)
    fly.addWidget(win._tour_btn)
    fly.addWidget(win._spot_btn)

    fine = strip.fine_layout()
    for widget, stretch in fine_widgets:
        fine.addWidget(widget, stretch)
    strip.finish()

    strip.door_chosen.connect(lambda door: enter(win, door))
    win._door = LOOK
    return strip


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
    # Said first, so a handler run by what is stopped below (Show its plants
    # going off) knows the Fly door is being left, not re-entered.
    win._door = door
    if was == LOOK:
        _off(win._fly_btn)                          # the Flyover
    elif was == WALK:
        _off(win._id_btn)
        _off(win._walking)                          # puts every verb down
    elif was == FLY:
        _off(win._tour_btn)
        _off(win._spot_btn)
        _off(win._flying)
    win.doors.show_door(door)
    win.viewer.set_door(door)
    if door == WALK:
        win._walking.setChecked(True)
    elif door == FLY:
        win._flying.setChecked(True)


def back_to_look(win) -> None:
    """Esc in the picture (``Scene3DBridge.backToLook``): the Flyover
    stops, and Walk or Fly goes back to Look."""
    _off(win._fly_btn)
    enter(win, LOOK)


def _off(control) -> None:
    if control.isChecked():
        control.setChecked(False)
