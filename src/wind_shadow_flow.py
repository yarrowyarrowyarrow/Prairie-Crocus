"""
wind_shadow_flow.py — the Wind page's three switches on the map (V1.68, V5.13).

Free functions taking ``main`` (kept off MainWindow + the map-events controller,
which are both at their guard ceilings — wiring is done from app.py straight to
these): the ground out of the wind (``src/wind_shadow.py``), where the winter's
snow drifts to (``src/snow_microsite_flow.py``), and arrows for the wind's way.

**Each is a tick that acts at once and follows (V5.13, F438).** Until then the
page had four ticks and two buttons for three things, two of them shelter by two
rules; the shelter was drawn for a west wind until the dial was touched, whatever
the dial beside it said; and an edit that was not a dragged plant left all of it
as it was. Now:

  * the **dial** says where the wind is from, and nothing else does: it is set by
    the yard's own wind, turned by hand, and put back by an undo;
  * any edit that changes the design works the layers out again once the edits
    pause (:func:`request`, from ``follow_design``);
  * what a ticked layer is still waiting for is said on the page under it
    (:func:`say`), for as long as it is;
  * another design starts with all three off (:func:`put_away`).

**What the wind does in the yard is said first, in words** (F504): which part of
it the strong winds reach (``src/yard_wind.py``), filled when the page comes on
screen and after each edit made while it is (:func:`say_yard`, by
``src/live_refresh.py``).

State on ``main``: ``_wind_shadow_on``, ``_snow_catch_on`` (bools), and
``_wind_shadow_angle``, the wind the sheltered ground was last drawn for (what an
undo of a turned dial goes back to), None while it is off.
"""

from __future__ import annotations

from src import ground_picture

#: After the last edit, before the layers are worked out again.
DELAY_MS = 400

NOTHING_STANDS = ("Nothing here keeps the wind off yet: mark the house, or "
                  "plant a tree or a shrub.")


def install(main) -> None:
    """Wire the page's switches and dial (MainWindow is at its method ceiling)."""
    from src import snow_microsite_flow
    page, events = main.analysis_panel, main._map_events
    page.wind_requested.connect(main.map_widget.draw_wind_overlay)
    page.wind_cleared.connect(main.map_widget.clear_wind_overlay)
    page.wind_data_requested.connect(events._on_fetch_wind_requested)
    # The switch and a turned dial go through the controller, as undo steps;
    # the live turning stays a direct call.
    page.wind_shadow_toggled.connect(events._on_wind_shadow_toggled)
    page.wind_shadow_commit.connect(events._on_wind_angle_commit)
    page.wind_angle_changed_live.connect(lambda d: on_angle_live(main, d))
    page.snow_catch_toggled.connect(
        lambda on: snow_microsite_flow.enable(main, on))
    from src.live_refresh import LiveRefresh
    site = main.site_panel
    main._wind_live = LiveRefresh(
        site, site._tabs, {page._wind_page: lambda: say_yard(main)}, DELAY_MS)


def poke(main) -> None:
    """The yard or its wind is another: what the page says of it is old."""
    live = getattr(main, "_wind_live", None)
    if live is not None:
        live.poke()


def say_yard(main) -> None:
    """Which part of the yard the strong winds reach, on the page."""
    from src import yard_wind
    page = main.analysis_panel
    rose = page.wind_rose()
    page.set_wind_words(
        yard_wind.lines(main._project, rose, casters(main)) if rose else [])


def angle(main) -> float:
    """Where the wind is from, in degrees: the dial on the Wind page."""
    return float(main.analysis_panel.wind_from())


def casters(main) -> list:
    """What keeps the wind off in the design, its plants fully grown."""
    from src.wind_shadow import casters_from_project
    try:
        return casters_from_project(main._project, year=0)
    except Exception:  # noqa: BLE001 — never break the map on a bad caster
        return []


def enable(main, on: bool) -> None:
    """Toggle the sheltered ground. On: push casters + angle, show, and compute
    the merged footprint. Off: hide it."""
    main._wind_shadow_on = bool(on)
    main.analysis_panel.show_wind_shadow_on(bool(on))
    if on:
        ground_picture.choose(main, ground_picture.WIND)
        main.map_widget.set_wind_angle_live(angle(main))
        main.map_widget.set_wind_shadow_visible(True)
        recompute(main)
    else:
        main._wind_shadow_angle = None
        main.map_widget.set_wind_shadow_visible(False)
        say(main, "shelter", "")


def on_angle_live(main, deg) -> None:
    """The dial being turned: re-orient the map's quick copy at once."""
    if getattr(main, "_wind_shadow_on", False):
        main.map_widget.set_wind_angle_live(float(deg))


def on_angle_commit(main, _deg=None) -> None:
    """The dial let go, or set by the yard's own wind."""
    recompute(main)


def recompute(main) -> None:
    """The sheltered ground for the design and the dial as they are."""
    if not getattr(main, "_wind_shadow_on", False):
        return
    from src.wind_shadow import merged_shelter
    stands = casters(main)
    main._wind_shadow_angle = angle(main)
    main.map_widget.set_wind_casters(stands)
    main.map_widget.draw_merged_wind_shelter(merged_shelter(stands, angle(main)))
    say(main, "shelter", "" if stands else NOTHING_STANDS)


def follow(main) -> None:
    """Every layer that is on, for the design as it is now."""
    from src import snow_microsite_flow
    recompute(main)
    snow_microsite_flow.recompute(main)


def request(main) -> None:
    """The design changed: the page's words and the layers that are on follow
    once the edits pause."""
    poke(main)
    if not (getattr(main, "_wind_shadow_on", False)
            or getattr(main, "_snow_catch_on", False)):
        return
    timer = getattr(main, "_wind_timer", None)
    if timer is None:
        from PyQt6.QtCore import QTimer
        timer = main._wind_timer = QTimer(main)
        timer.setSingleShot(True)
        timer.setInterval(DELAY_MS)
        timer.timeout.connect(lambda: _follow_safely(main))
    timer.start()


def _follow_safely(main) -> None:
    """From a timer, so nothing may escape."""
    try:
        follow(main)
    except Exception:                                      # noqa: BLE001
        pass


def restore(main, state: dict) -> None:
    """An undo's view: the dial and the sheltered ground as they were, and the
    arrows, which the redraw before it took off the map."""
    if state.get("angle") is not None:
        main.analysis_panel.show_wind_from(state["angle"])
    enable(main, bool(state.get("on")))
    main.analysis_panel.wind_arrows_again()


def switch_off(main) -> None:
    """All three off the map and their ticks with them, and no undo step."""
    from src import snow_microsite_flow
    enable(main, False)
    snow_microsite_flow.enable(main, False)
    main.map_widget.clear_wind_shadow()
    main.map_widget.clear_snow_catch()
    main.analysis_panel.untick_wind()


def put_away(main) -> None:
    """Another design takes this one's place: all three off, and its wind is
    not the next one's."""
    switch_off(main)
    main.analysis_panel.forget_wind()
    poke(main)


def say(main, layer: str, words: str) -> None:
    """Under the page's switches: what ``layer`` is still waiting for."""
    main.analysis_panel.set_wind_need(layer, words)
