"""
src/scene3d_tour_flow.py — Tour the year in the 3D window (V4.01, F319): the
window's part of the tour.

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md (make the invisible
ecology visible: which of a creature's flowers are out, month by month, and
the months when none is).

What the tour visits and says is in ``src/scene3d_tour.py`` (Qt-free) and
``html/scene3d/06b-tour.js``. This is the glue on the window, moved out of
``scene3d_window.py`` to keep that file under its line limit: start and stop
the tour, send the viewer the creature's plan, and move the month slider on
when the viewer asks (``Scene3DBridge.tourNext``), or after :data:`STALL_MS`
when it never does. Changing the slider re-pushes the scene, which the viewer
keeps in step; the camera stays put in fly mode.
"""

from __future__ import annotations

from src import scene3d_tour

#: Tour the year moves on a month the viewer has not finished in this long:
#: the viewer paces the tour, and this only stops a stall.
STALL_MS = 90_000


def push_plan(win, nectar_ids, flight) -> None:
    """Send the viewer the creature's tour months and what would flower in
    each (``scene3d_tour.plan``), and keep the months for the slider. A plan
    that cannot be worked out still tours the flight months."""
    try:
        plan = scene3d_tour.plan(nectar_ids, flight,
                                 getattr(win, "_scene", None) or {},
                                 win._site_config())
    except Exception:      # noqa: BLE001
        plan = {"months": scene3d_tour.months(flight), "would": {},
                "recorded": scene3d_tour.recorded(flight)}
    win._tour_months = plan["months"]
    win.viewer.set_tour_plan(plan)


def on_tour(win, on: bool) -> None:
    """Start or stop the tour: fly mode on, the month one the creature flies
    in, and the viewer told to tour. The viewer paces it; the timer here only
    moves on a month the viewer never finishes."""
    if not on:
        if win._tour_timer is not None:
            win._tour_timer.stop()
        win.viewer.set_bee_tour(False)
        return
    from PyQt6.QtCore import QTimer                          # noqa: PLC0415
    if not win._flying.isChecked():
        # Flies, and pushes the targets; from *Show its plants* it drops back
        # into the flight (V4.03).
        win._flying.setChecked(True)
    tour = scene3d_tour.months(win._tour_months)
    win._month.setValue(scene3d_tour.first_month(tour, win._month.value()))
    win.viewer.set_bee_tour(True)
    if win._tour_timer is None:
        win._tour_timer = QTimer(win)
        win._tour_timer.setSingleShot(True)
        win._tour_timer.timeout.connect(lambda: advance(win))
    win._tour_timer.start(STALL_MS)


def on_next(win) -> None:
    """The viewer has visited each kind in flower this month, or found none:
    on to the next month, while the tour is on."""
    if win._tour_btn.isChecked():
        advance(win)


def advance(win) -> None:
    """The month slider to the creature's next flight month, cycling, or
    through all twelve when its flight season is undocumented."""
    tour = scene3d_tour.months(win._tour_months)
    win._month.setValue(scene3d_tour.next_month(tour, win._month.value()))
    if win._tour_timer is not None and win._tour_btn.isChecked():
        win._tour_timer.start(STALL_MS)
