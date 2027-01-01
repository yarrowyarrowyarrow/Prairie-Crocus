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
sun's arc over it, drawn again by the new yard's first Undo; the year its
growth was left at, so that the new yard's plants were drawn at three summers;
the address typed for it; the quarter turn its garage was given, so
the next yard's house came down sideways; the bottom line of a tool put down
long before; the page of a plant, saying "10 in this design" of the one before;
and, in 3D, the moment and the door it was left in, so that a new garden opened
on its last October, or behind its own back fence. :func:`put_away` clears all of
it, for New (:func:`empty`) and for Open alike.

**And the map goes to the yard, outlined or not** (:func:`look_at`). An opening
went to the yard's outline and to nothing else, and a yard begins as a pin and a
bed: opened the next day, it was out of sight, on a map that stood wherever it
had stood last (V5.13).
"""

from __future__ import annotations

from typing import Optional

#: What a person puts in a yard; the houses and the trees of a scan are the
#: street's.
_THEIRS = ("plant", "custom_shape", "hedgerow", "structure")
#: Metres shown round what is drawn, the least height framed, and what a pin
#: alone is seen in, about what *Find* shows it in.
_ROUND_M, _LEAST_M, _PIN_ALONE_M = 6.0, 30.0, 120.0


def _corners(coords):
    """Every ``(lat, lng)`` in a geometry's coordinates, however deep."""
    if coords and isinstance(coords[0], (int, float)):
        yield float(coords[1]), float(coords[0])
        return
    for inner in coords or ():
        yield from _corners(inner)


def where(project: dict) -> Optional[tuple]:
    """What to look at in a design with no outline: ``(south, west, north,
    east)`` round what its person drew and planted, with the pin when that is
    beside it; the pin alone; or ``None``, with neither."""
    from src.habitat_score import site_pin
    from src.projection import Projector, metres_per_deg
    from src.scene_views import PIN_FAR_M
    spots = [at for f in project.get("features") or []
             if (f.get("properties") or {}).get("element_type") in _THEIRS
             for at in _corners((f.get("geometry") or {}).get("coordinates"))]
    pin = site_pin(project)
    least = _LEAST_M if spots else _PIN_ALONE_M
    if pin[0] is not None and (not spots or Projector(*pin).distance_m(
            *pin, *spots[0]) <= PIN_FAR_M):
        spots.append(tuple(pin))
    if not spots:
        return None
    lats, lngs = [at[0] for at in spots], [at[1] for at in spots]
    south, north, west, east = min(lats), max(lats), min(lngs), max(lngs)
    up, along = metres_per_deg((south + north) / 2)
    tall = max(0.0, least - (north - south) * up) / 2
    pad_lat = max(_ROUND_M, tall) / up
    return (south - pad_lat, west - _ROUND_M / along,
            north + pad_lat, east + _ROUND_M / along)


def look_at(main) -> None:
    """The map brought to a design with no outline, as an outline brings it."""
    box = where(main._project)
    if box:
        main.map_widget.fit_bounds(*box)


def no_arc(main) -> None:
    """The sun's arc off the map, and out of what an undo draws again; its
    words off the page, and off the bottom line unless a tool's are there."""
    main._active_sun_state = None
    main.map_widget.clear_sun_path()
    main.analysis_panel.set_sun_info("")
    if main._sb_mode.text().startswith("Sun path:"):
        main._set_mode_label("Ready")


def put_away(main) -> None:
    """What the last design leaves when another takes its place."""
    from src import (bed_preview_flow, drawing_flow, features_scan_flow,
                     ground_picture, runoff_flow, slope_page, species_flyout,
                     wind_shadow_flow)
    drawing_flow.put_down(main)
    bed_preview_flow.put_away(main)
    features_scan_flow.put_away(main)
    main._generation.forget()
    species_flyout.put_away(main)
    runoff_flow.forget(main)
    slope_page.put_away(main)
    main._shade_overlay_active, main._last_shade_payload = False, None
    main.map_widget.clear_shade_overlay()
    main.map_widget.clear_shadow_polygons()
    no_arc(main)
    wind_shadow_flow.put_away(main)
    main.planning_panel.start_over()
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
    main.site_panel.info_page.verticalScrollBar().setValue(0)   # its address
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
