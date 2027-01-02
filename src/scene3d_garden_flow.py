"""
src/scene3d_garden_flow.py — *In this garden* in the 3D window (V4.06, F321;
planned in docs/plans/V4.05-the-list-and-the-month.md): the window's part.

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md (make the invisible
ecology visible: what is in flower now, and who eats it).

What the drawer says is ``src/garden_list.py`` (Qt-free); how it looks and
what lights is ``html/scene3d/28b-garden.js``. This is the glue on the window,
kept out of ``scene3d_window.py`` (near its line limit): push the month's
block with each scene, open and close the drawer from the 🌼 button in row 1
(``DoorStrip.garden_btn``, every door's, YD16), follow it when the page closes
it, and light a creature's plants for the Fly door's ✨ *Show its plants*,
which opens its card and keeps the flight going (YD17).

Since V4.08 (F322) a month clicked on a card or in the drawer's year asks for
itself (``Scene3DBridge.monthChosen``), and the window moves its own Season
slider there: the sliders are the record of the moment, which a dozen places
read, so the page never keeps a month of its own. The Season list in row 1
follows and names it, and the next push brings the drawer that month. Since
V5.13 (F490) a month pressed on the Design tab asks in the same way.
"""

from __future__ import annotations

from src import garden_list
from src import scene3d_play_flow as play_flow
from src import scene3d_settle_flow as settle_flow


def wire(win) -> None:
    """Connect the 🌼 button and the page's words back."""
    win._garden_memo = {}
    win.doors.garden_btn.toggled.connect(lambda on: on_toggled(win, on))
    win.viewer.bridge.garden_shown.connect(lambda on: on_shown(win, on))
    win.viewer.bridge.month_chosen.connect(lambda m: on_month(win, m))


def on_month(win, month: int) -> None:
    """A month was clicked in the page: the window goes there, as it does
    from the Season list (a tour goes on from it; the Flyover's next beat
    takes it back). A month that is not one is ignored."""
    try:
        month = int(month)
    except (TypeError, ValueError):
        return
    if 1 <= month <= 12:
        play_flow.picked(win, month=month)
        win._month.setValue(month)


def show_month(main, month: int) -> None:
    """A month was pressed on the Design tab's year, the stacks of flowers on
    the Overview and on Through the year: the 3D view goes there too, if it is
    open. The owner, 28 December 2026: "when the 3 panels are up for the 2d map
    and 3d view and panel and i click on the month flower stack, for the month
    in the 3d to change to that month"."""
    win = getattr(main, "_scene3d_window", None)
    if win is not None and win.isVisible() and not win.isMinimized():
        on_month(win, month)


def making(win, scene: dict) -> tuple:
    """The month's block for ``scene``, built from the plants standing in it
    (``garden_list.build``; the part that does not change with the month is
    kept in ``win._garden_memo``, and the catalogue's answers in
    ``win._reads``, V4.45), as ``(work, then)``: built beside the window
    (``scene3d_make_flow``, V4.86), and sent. Never lets a data hiccup break
    the scene: an empty block says nothing is planted."""
    memo, reads = getattr(win, "_garden_memo", None), getattr(win, "_reads", None)

    def work() -> dict:
        from src.what_it_feeds import yard_records
        origin = scene.get("origin") or {}
        return garden_list.build(
            scene, records=yard_records(origin.get("lat"), origin.get("lng")),
            memo=memo, reads=reads)
    return work, lambda block: win.viewer.set_garden(block or {})


def on_toggled(win, on: bool) -> None:
    """🌼 pressed: open or close the drawer."""
    if on:
        settle_flow.finish(win)       # the month it is for (V4.86, F396)
    win.viewer.show_garden(bool(on))


def on_shown(win, on: bool) -> None:
    """The page closed the drawer itself (its ×): the button follows,
    without sending the page its own news back."""
    btn = win.doors.garden_btn
    if btn.isChecked() != bool(on):
        btn.blockSignals(True)
        btn.setChecked(bool(on))
        btn.blockSignals(False)


def show_its_plants(win) -> None:
    """✨ *Show its plants*: the Fly door's creature's card, with every plant
    of the kinds it uses standing here lit on the ground. The flight goes on:
    the lights are seen from the air (YD17)."""
    creature = win._current_creature()
    if creature is None:
        return
    from src import scene3d_creatures as creatures
    try:
        ids = sorted({int(p) for p in creatures.plant_ids_for(creature)})
    except Exception:      # noqa: BLE001
        ids = []
    win.viewer.show_creature(creature["name"], ids)
