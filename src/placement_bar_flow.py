"""
placement_bar_flow.py — who shows the placement bar, and when it goes (V2.98).

Free functions taking ``main``: ``app.py`` calls :func:`install` once, and the
connections it makes are lambdas into this module, so the bar costs MainWindow
no methods (their budget is guarded; see ``tests/test_architecture_guard.py``).

The bar has two sources and one rule. **It shows while the map is placing, and
says what.** A panel announces that it armed the map (``armed_changed`` /
``armedChanged``, carrying what, how and how many); the bar shows that panel's
controls under the sentence, and the *other* panel stands down, so two panels can
no longer both claim the map. **It goes the moment the map stops placing**, which
until V2.98 Python could not know about when the map stopped on its own: Esc in
the map, a finished fill. The map now reports every mode it enters
(``MapBridge.mode_changed``), and :func:`on_map_mode` follows it out of placing.

That report is what makes Esc mean the same thing on both sides. Before it, Esc
left Python's ``_current_mode`` at ``'polyculture'``, and ``_on_polyculture_click``
places on any map click in that mode: measured in the running app, one click on
empty map after Esc planted the whole community outside the yard.
"""

from __future__ import annotations

from src.placement_arming import describe

#: The map modes in which a click places plants (or corners of an area to fill).
PLACING_MODES = ("plant", "polyculture", "fill")


def install(main) -> None:
    """Build the bar over the map and wire both panels and the map to it."""
    from src.placement_bar import PlacementBar
    holder = main.map_widget.parentWidget()
    bar = PlacementBar(holder, anchor=main.map_widget)
    main.placement_bar = bar
    bar.add_page("plants", main.plant_panel.placement_controls(),
                 accessory=main.plant_panel.placement_accessory())
    bar.add_page("communities", main.polyculture_panel.placement_controls())
    from src import community_turn          # Turn 45° on the page (V3.59)
    community_turn.install(main)
    bar.done_requested.connect(main._cancel_draw)
    bar.undo_requested.connect(lambda: main._do_undo())
    main.plant_panel.placed_counts_changed.connect(
        lambda: on_design_changed(main))
    main.plant_panel.armed_changed.connect(
        lambda info: on_armed(main, "plants", info))
    main.polyculture_panel.armedChanged.connect(
        lambda info: on_armed(main, "communities", info))
    main.map_widget.bridge.mode_changed.connect(
        lambda mode, seq: _yard_follows(main, mode, seq))
    main.map_widget.bridge.mode_changed.connect(
        lambda mode, seq: on_map_mode(main, mode, seq))


def _panels(main) -> dict:
    return {"plants": getattr(main, "plant_panel", None),
            "communities": getattr(main, "polyculture_panel", None)}


def on_armed(main, source: str, info: dict) -> None:
    """A panel armed the map, or stood down."""
    bar = getattr(main, "placement_bar", None)
    if bar is None:
        return
    if info.get("armed"):
        for other, panel in _panels(main).items():
            if other != source and panel is not None:
                try:
                    panel.set_armed(False)
                except (AttributeError, RuntimeError):
                    pass
        headline, instruction = describe(
            source, info.get("kind", "single"), info.get("what", ""),
            qty=int(info.get("qty") or 1), mix=int(info.get("mix") or 0))
        if not bar.source:                             # F198's baseline
            main._landing_known = _placed_ids(main)
            bar.show_note("")
        bar.show_page(source, headline, instruction)
    elif bar.source == source:
        bar.hide_bar()


def on_map_mode(main, mode: str, seq: int) -> None:
    """The map entered ``mode``. Follow it out of a tool; nothing else.

    ``seq`` is the stamp of the last mode change Python had sent when the map
    made this one. Python and the map can cross: Esc pressed a moment after you
    picked a new plant reaches Python *after* Python armed the new plant, and
    acting on it would stand the fresh placement down. So a report older than
    Python's latest change is ignored; the map will report again once it has
    caught up.

    Entering a placing mode needs nothing here: Python sent it, and the panel
    that armed it has already said so.
    """
    try:
        if int(seq) < int(main.map_widget.mode_seq):
            return
    except (AttributeError, TypeError, ValueError):
        return
    if mode in PLACING_MODES:
        return
    had_a_tool = getattr(main, "_current_mode", "none") != "none"
    stand_down(main)
    if mode == "none" and had_a_tool:
        # The map put its tool down on its own (Esc in the map, a finished
        # fill): say so everywhere Python keeps it. Every tool since V5.13:
        # a bench, a bed or a fence given up with Esc left "Placing: …, Esc to
        # cancel" on the bottom line, and the next click placed nothing.
        main._current_mode = "none"
        try:
            if not getattr(main, "_site_pin_mode", False):   # it has its own line
                main._set_mode_label("Ready")
            main.toolbar.reset_draw_buttons()
        except (AttributeError, RuntimeError):
            pass


def _yard_follows(main, mode: str, seq: int) -> None:
    """The Yard list hears the map's current mode (V3.78, F294), so choosing
    there switches what is placed only while the map is still placing what it
    armed. A report older than Python's latest change is dropped, as above."""
    try:
        if int(seq) < int(main.map_widget.mode_seq):
            return
        main.yard_palette.map_mode(mode)
    except (AttributeError, RuntimeError, TypeError, ValueError):
        pass


def _placed_ids(main) -> set:
    return {p.get("feature_id") or id(p)
            for p in getattr(main, "_placed_plants", []) or []}


def on_design_changed(main) -> None:
    """Plants were added or taken away. While placing, say where the new ones
    landed (F198, src/landing_check.py); a removal, an undo among them, clears
    the note, which was about plants that may no longer be there."""
    bar = getattr(main, "placement_bar", None)
    if bar is None or not bar.source:          # not placing
        return
    from src import landing_check
    plants = list(getattr(main, "_placed_plants", []) or [])
    known = getattr(main, "_landing_known", set())
    new = [p for p in plants if (p.get("feature_id") or id(p)) not in known]
    old = [p for p in plants if (p.get("feature_id") or id(p)) in known]
    main._landing_known = _placed_ids(main)
    if not new:
        bar.show_note("")
        return
    landing = landing_check.check(
        new, old, landing_check.boundary_rings(main._project),
        lambda pid: main._plant_info(pid)[0] / 2.0)
    words = landing_check.note(landing)
    # A juniper and a saskatoon or hawthorn now in one yard (F169, V3.79):
    # said once the placement brings the pair together, never refused.
    rust = landing_check.rust_words(new, old)
    # A plant that would drown in a rain garden's floor, or dry out in one
    # (F281, V3.86): said, never refused.
    rain = landing_check.rain_garden_words(
        new, (main._project or {}).get("features"))
    bar.show_note(" ".join(w for w in (words, rust, rain) if w))


def stand_down(main) -> None:
    """Placing is over: the bar goes, neither panel claims the map, and the
    stashes that describe an in-flight placement are dropped.

    ``_pending_fill`` is left alone on purpose: a finished fill leaves placing
    *before* it hands over its polygon, and the polygon still needs the spec.
    """
    for panel in _panels(main).values():
        if panel is None:
            continue
        try:
            panel.set_armed(False)
        except (AttributeError, RuntimeError):
            pass
    try:
        main.plant_panel.clear_pending_polyculture()
    except (AttributeError, RuntimeError):
        pass
    main._pending_community_pattern = None
    main._pending_community_pattern_mix = None
    bar = getattr(main, "placement_bar", None)
    if bar is not None:
        try:
            bar.hide_bar()
        except RuntimeError:
            pass
