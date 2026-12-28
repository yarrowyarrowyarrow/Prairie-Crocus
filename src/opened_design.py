"""
opened_design.py — what a design brings to the pages beside the map when it
opens (V5.09, F416), and what the last one left there (V5.13, F437).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

**Opening a design changes nothing in it.** The map draws it
(``PersistenceController.render_project_to_map``); :func:`show` fills the rest,
the same way for File → Open, the start screen, an example and a copy recovered
after a crash: the Site page's pin and readings, the soil the plant list is
ordered by, the notes and the field notes, and every page that counts plants.

Until V5.09 the map reported a design's own pin back as one a person had just
put down. The Site page wiped the saved readings and asked for all of them
again, came forward over whatever was open, and marked the design changed, so
closing asked about saving a design nobody had touched. Now the pin comes back
quietly, the readings are shown as they were saved, and only what a design was
saved without is asked for (``site_fetch.kept``).

**And nothing of the last design stays.** A new yard had kept the last one's
downspout runs on its map, with a dashed rain garden to click, until something
was drawn; its house's shade and its lee, lying over the new yard's grass; the
address typed for it; the quarter turn its garage was given, so
the next yard's house came down sideways; the bottom line of a tool put down
long before; and, in 3D, the moment and the door it was left in, so that a new
garden opened on its last October, or behind its own back fence. :func:`put_away`
clears all of it, for New (:func:`empty`) and for Open alike.
"""

from __future__ import annotations


def put_away(main) -> None:
    """What the last design leaves when another takes its place."""
    from src import (drawing_flow, ground_picture, runoff_flow, slope_page,
                     wind_shadow_flow)
    drawing_flow.put_down(main)
    runoff_flow.forget(main)
    slope_page.put_away(main)
    main._shade_overlay_active, main._last_shade_payload = False, None
    main.map_widget.clear_shade_overlay()
    main.map_widget.clear_shadow_polygons()
    wind_shadow_flow.put_away(main)
    ground_picture.forget(main)
    main.site_panel.forget_search()
    main.analysis_panel.set_shade_zone_status("")
    win = getattr(main, "_scene3d_window", None)
    if win is not None:
        from src import scene3d_doors_flow
        scene3d_doors_flow.start_over(win)


def empty(main) -> None:
    """File › New: the map and every page beside it, with nothing in them."""
    from src import site_photo_flow, status_line
    put_away(main)
    main._current_zone = None
    status_line.show_zone(main, None)
    main.map_widget.clear_all()
    # clearAll leaves the map's notes and measurements, and until V3.11 a new
    # design kept the last one's on the map.
    main.map_widget.clear_annotations()
    main.map_widget.clear_measure()
    main.map_widget.clear_site_pin()
    main.site_panel.clear_pin()
    main.plant_panel.clear_placed()
    main.plant_panel.set_zone(None)
    main.plant_panel.set_autodetected_ecoregion("")   # drop the pin's region
    main.plant_panel.set_soil_ph(None)                # and its soil (V3.01)
    main.planning_panel.set_notes("")
    main.planning_panel.set_placed_plants([])
    main.planning_panel.set_structures([])
    main.planning_panel.set_water_from({})            # nor its taps and roofs
    main.analysis_panel.set_placed_plants([])
    main.analysis_panel.set_structures([])
    # The site walk's field notes (F6), and any site photo (F24).
    main.site_panel.set_field_notes({})
    site_photo_flow.restore_site_photo(main)


def show(main) -> None:
    """Fill the pages from ``main._project``, just read and drawn."""
    props = main._project.get("properties") or {}
    # Its own hardiness zone, or none: a design with no pin and no outline
    # kept the last one's on the bottom line.
    from src import status_line
    zone = props.get("hardiness_zone")
    main._current_zone = zone if isinstance(zone, (int, str)) else None
    status_line.show_zone(main, main._current_zone)
    site(main, props.get("site_config") or {})
    main.planning_panel.set_notes(props.get("notes") or "")
    from src import field_notes, onboarding_flow
    main.site_panel.set_field_notes(field_notes.get_field_notes(main._project))
    main._sync_planning_panel()
    # Opening passes by _mark_modified, which ticks the getting-started
    # strip's steps off for every edit (F44).
    onboarding_flow.refresh(main)


def site(main, site_config: dict) -> None:
    """The design's pin and what is known of its place, or neither: a design
    with no pin kept the last one's address, soil and region on the page."""
    from src import site_data_flow
    site_data_flow.stop_saying(main)        # nobody will answer the last pin
    lat, lng = site_config.get("latitude"), site_config.get("longitude")
    if lat is None or lng is None:
        main.site_panel.clear_pin()
        main.plant_panel.set_autodetected_ecoregion("")
        main.plant_panel.set_soil_ph(None)
        return
    from src import site_fetch
    main.site_panel.show_saved(lat, lng, site_config.get("pin_label") or "",
                               site_fetch.saved(site_config))
    main.plant_panel.set_soil_ph(site_config.get("soil_ph"))
