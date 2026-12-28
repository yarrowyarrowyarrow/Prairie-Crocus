"""
src/snow_microsite_flow.py — map-side wiring for the snow-catch overlay (Step 3).

The Qt-free maths lives in :mod:`src.snow_microsite` (and the reused
:mod:`src.wind_shadow`); this is the thin glue that gathers the inputs from
``main`` and draws the layer. Kept as free functions taking ``main`` (never new
MainWindow methods — it is at the architecture-guard method ceiling), mirroring
:mod:`src.wind_shadow_flow`, which wires it and calls :func:`recompute` after an
edit.

Snow-catch = wind shelter for the prevailing **winter** wind, read from the rose
the Wind page shows: the yard's own, or, with no internet, its region's. (Until
V5.13 it asked the cache alone, so with the region's wind on the page it drew
nothing, and said why in the bottom line for five seconds.)

Design principle P3 / P7 / P11 — see docs/DESIGN_PHILOSOPHY.md.
"""

from __future__ import annotations

from src import ground_picture

NO_WIND = ("Snow catch needs your yard's wind: put its pin on the map, or press "
           "Refresh wind data.")


def enable(main, on: bool) -> None:
    """Toggle the snow-catch overlay. On: compute + draw + show; off: hide."""
    main._snow_catch_on = bool(on)
    if not on:
        main.map_widget.set_snow_catch_visible(False)
        _say(main, "")
        return
    ground_picture.choose(main, ground_picture.WIND)
    recompute(main)
    main.map_widget.set_snow_catch_visible(True)


def recompute(main) -> None:
    """Recompute + redraw the snow-catch zones (no-op when the overlay is off).
    Needs a wind rose (winter prevailing direction) and something that shelters;
    the page says which is missing."""
    if not getattr(main, "_snow_catch_on", False):
        return
    from src import snow_microsite, wind_shadow_flow
    deg = snow_microsite.winter_prevailing_deg(main.analysis_panel.wind_rose())
    stands = wind_shadow_flow.casters(main) if deg is not None else []
    main.map_widget.draw_snow_catch(
        snow_microsite.snow_catch_payload(stands, deg or 0.0))
    _say(main, NO_WIND if deg is None else
         "" if stands else wind_shadow_flow.NOTHING_STANDS)


def _say(main, words: str) -> None:
    from src import wind_shadow_flow
    wind_shadow_flow.say(main, "snow", words)
