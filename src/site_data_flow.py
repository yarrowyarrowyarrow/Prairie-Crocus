"""
site_data_flow.py — what a pin's place turned out to be, kept on the design
(out of ``controllers/map_events.py`` in V5.09, F416).

The Site page asks (``src/site_fetch.py``) and shows; :func:`arrived` writes the
answers into ``site_config``, where the plan, the plant list, the Water page and
the 3D view read them, and :func:`forget` takes them out when the pin goes or
moves. A saved design's readings are trusted when it is opened again, so they
have to be this pin's and no other's.
"""

from __future__ import annotations

from src.site_fetch import ASKING, READINGS

#: Everything a design knows of its pin's place, apart from where it is.
OF_THE_PLACE = READINGS + (
    "soil_ph", "soil_texture", "wind_prevailing_deg", "wind_mean_kmh",
    "wind_exposure", "data_fetched_at")


def forget(main, site_config: dict) -> None:
    """The pin is gone or somewhere else: so is what was known of its place,
    and the soil the plant list was ordered by (V3.01)."""
    for key in OF_THE_PLACE:
        site_config.pop(key, None)
    main.plant_panel.set_soil_ph(None)


def stop_saying(main) -> None:
    """Take ``ASKING`` off the status bar, if it is what stands there: by now a
    person may be drawing, and that line is what to click next."""
    if main._sb_mode.text() == ASKING:
        main._set_mode_label("Ready")


def arrived(main, result: dict) -> None:
    """The Site page finished asking: keep what came back on the design.

    A design just opened (``opening``) is filled in the same way and is as
    saved as it was: nobody changed it."""
    from src import follow_design, soil_flow
    from src.project import _utc_now_iso
    opening = result.get("opening") is True
    sc = main._project["properties"].setdefault("site_config", {})
    # The winter (snow cover and survival) is kept here because it has no other
    # home: the climate summary and the wind rose have the database's cache.
    for key in READINGS:
        if result.get(key) is not None:
            sc[key] = result[key]
    # The soil's pH and texture, where the plant list and the plan read them.
    soil_flow.apply_soil_site_fields(main, result.get("soil"))
    if not opening:
        sc["data_fetched_at"] = _utc_now_iso()
    # The Water page's rainfall is the site's own once fetched (OV-7).
    main.planning_panel.set_site_config(sc)
    zone = (result.get("hardiness") or {}).get("zone")
    if zone is not None:
        main._set_zone_display(zone)

    if opening:
        follow_design.request_sync(main)        # a 3D view left open
        return
    main._mark_modified()
    stop_saying(main)
