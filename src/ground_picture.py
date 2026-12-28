"""
ground_picture.py — one coloured picture of the ground at a time (V5.13, F460).

The slope, the shade at an hour, the planting zones and the ground out of the
wind each colour the whole yard, each from a page of the Site tab, and each had
stayed on the map until its own Clear was found. Walking a real yard through the
tab's pages one after another left four of them lying on one another, and a
legend half as tall as the map to say what the mixture was.

Now **the map shows the one asked for last**:

  * the others are put aside and not cleared: a tick stays ticked, and what
    follows the design goes on following it;
  * opening a page brings its own picture back, so what a page says is on is on
    the map while the page is open;
  * a Clear leaves the ground bare. An older picture does not come up in its
    place: nobody asked for it.

The runs of the downspouts, the sun's path, a photo of the site and all that is
the design's own are no part of this: they are lines and things, and read over
any of these colours.

The map holds the layers (``html/map/06c-one-picture.js``). Which one is in front
is kept here, on ``main``, because an undo gives it back with the rest of the
view (``PersistenceController._capture_view_state``).

State on ``main``: ``_ground_picture`` (a name, or "" before one is asked for,
when all there is shows), ``_ground_recent`` (names, the last asked for first)
and ``_zones`` (the planting zones as they were read, and whether a person has
hidden them), None before they are.

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.
"""

from __future__ import annotations

from PyQt6.QtCore import QEvent, QObject

SLOPE, SHADE, ZONES, WIND = "slope", "shade", "zones", "wind"


def shown(main) -> str:
    """The picture in front, or "" where none was asked for."""
    return getattr(main, "_ground_picture", "") or ""


def there(main, name: str) -> bool:
    """Whether that picture has been made and nobody has put it out."""
    if name == SLOPE:
        return any((f.get("properties") or {}).get("element_type") in
                   ("auto_contour", "slope_overlay", "water_overlay")
                   for f in main._project.get("features") or [])
    if name == SHADE:
        return bool(getattr(main, "_shade_overlay_active", False))
    if name == ZONES:
        return bool((getattr(main, "_zones", None) or {}).get("on"))
    return bool(getattr(main, "_wind_shadow_on", False)
                or getattr(main, "_snow_catch_on", False)
                or main.analysis_panel.wind_arrows_on())


def choose(main, name: str) -> None:
    """``name`` in front, the others put aside."""
    main._ground_picture = name
    main._ground_recent = [name] + [
        n for n in getattr(main, "_ground_recent", None) or [] if n != name]
    _show(main)


def page_opened(main, names: tuple) -> None:
    """A page has come on screen: the picture it made is the one to see. A page
    that has made none changes nothing."""
    made = [n for n in names if there(main, n)]
    if made:
        recent = getattr(main, "_ground_recent", None) or []
        choose(main, min(made, key=lambda n: recent.index(n)
                         if n in recent else len(recent)))


def forget(main) -> None:
    """Another design takes this one's place: none of its pictures."""
    main._ground_picture, main._ground_recent, main._zones = "", [], None
    main.map_widget.clear_shade_zones()
    _show(main)


# ── The planting zones, which only the map had kept ──────────────────────────

def show_zones(main, cells: list, d_lat: float, d_lng: float) -> None:
    """The zones as they were just read, in front."""
    main._zones = {"cells": cells, "size": (d_lat, d_lng), "on": True}
    main.map_widget.draw_shade_zones(cells, d_lat, d_lng)
    choose(main, ZONES)


def _zones_ticked(main, on: bool) -> None:
    """*Show on map*, by hand. (The map widget was told by the page.)"""
    if getattr(main, "_zones", None):
        main._zones = dict(main._zones, on=bool(on))
    if on:
        choose(main, ZONES)


# ── An undo's view ───────────────────────────────────────────────────────────

def state(main) -> dict:
    """What an undo has to give back."""
    return {"front": shown(main), "zones": getattr(main, "_zones", None)}


def restore(main, kept: dict) -> None:
    """The redraw before this wiped the zones, and drew the rest in an order of
    its own. The page on screen comes first, whatever was in front then."""
    main._zones = zones = (kept or {}).get("zones")
    if zones:
        main.map_widget.draw_shade_zones(zones["cells"], *zones["size"])
        if not zones["on"]:
            main.map_widget.set_shade_zones_visible(False)
    main._ground_picture = (kept or {}).get("front") or ""
    _show(main)
    for page, names in _pages(main):
        if page.isVisible():
            page_opened(main, names)


# ── The pages ────────────────────────────────────────────────────────────────

def _pages(main) -> tuple:
    panel = main.analysis_panel
    return ((main.site_panel.slope_page, (SLOPE,)),
            (panel._sun_page, (SHADE, ZONES)),
            (panel._wind_page, (WIND,)))


class _Opened(QObject):
    """Says when one of the pages comes on screen, by its own tab or its
    panel's."""

    def __init__(self, main):
        super().__init__(main)
        self._main = main
        self._pages = _pages(main)
        for page, _names in self._pages:
            page.installEventFilter(self)

    def eventFilter(self, page, event):  # noqa: N802 (Qt's name)
        if event.type() == QEvent.Type.Show and not event.spontaneous():
            for its, names in self._pages:
                if its is page:
                    page_opened(self._main, names)
        return False


def install(main) -> None:
    """Follow the pages and what is asked for on them. A slope map and the
    zones come to the front when they are ready (``slope_page.show``,
    :func:`show_zones`), the wind's when a tick goes on (``enable``)."""
    main._ground_pages = _Opened(main)
    panel = main.analysis_panel
    panel.shade_requested.connect(lambda asked: _shade_asked(main, asked))
    panel.shade_zones_visible_changed.connect(lambda on: _zones_ticked(main, on))
    panel.wind_requested.connect(lambda _arrows: _arrows_asked(main))


def _shade_asked(main, asked: dict) -> None:
    """*Show shade*, or the clock moved while there is shade to follow it."""
    if there(main, SHADE) or not (asked or {}).get("only_if_active"):
        choose(main, SHADE)


def _arrows_asked(main) -> None:
    """The arrows are drawn again for a new wind too, and that is no reason to
    take away what a person is looking at."""
    if main.analysis_panel._wind_page.isVisible():
        choose(main, WIND)


def _show(main) -> None:
    main.map_widget.show_ground_picture(shown(main))
    main.analysis_panel.tick_zones(shown(main) in ("", ZONES)
                                   and there(main, ZONES))
