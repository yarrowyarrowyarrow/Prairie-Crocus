"""
address_flow.py — a yard found by its address, or by a click on the map
(F453, V5.13).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

The search box's worker was in the Site panel and the look-up of the address
under a clicked pin in the window; both asked OpenStreetMap and nobody else.
Both now ask the region pack's own list first (``src.address_book``), and
nothing is sent for an address it has.

**A pin goes where somebody's yard is, never where it is not** (P9). A street
or a neighbourhood used to get one all the same, in the middle of the road,
and the design its name: the map goes there now, the next click is the yard,
and the yard keeps the address that was typed (:func:`ask_for_a_click`).
"""

from __future__ import annotations

import time

from PyQt6.QtCore import QObject, QThread, pyqtSignal, pyqtSlot

from src import address_book


class GeocodeWorker(QObject):
    """Runs a single address search off the UI thread."""

    results = pyqtSignal(list)        # address_book's rows; [] = no match
    failed  = pyqtSignal(str)         # the search could not be made

    #: Nominatim's usage policy allows one request a second, so the second
    #: search, across both provinces, waits out the rest of that second.
    WIDEN_AFTER_S = 1.0

    def __init__(self, query: str,
                 near: "tuple[float, float] | None" = None):
        super().__init__()
        self._query = query
        self._near  = near
        self._cancelled = False

    def cancel(self):
        """A newer search replaced this one: ask nothing more."""
        self._cancelled = True

    @pyqtSlot()
    def run(self):
        """The pack's list, then OpenStreetMap for what is not in it.

        ``geocode_address`` answers ``None`` when it could not ask, and with
        nothing of our own to offer that is a failure here, not an empty list
        (V3.19, QF-3, R6). What went wrong goes to the log; the panel's words
        say what to do."""
        hits = None
        try:
            hits = self._search()
        except Exception as exc:  # noqa: BLE001 — a search never takes the panel down
            from src.log import get_logger
            get_logger(__name__).warning("address search failed: %s", exc)
        if hits is None:
            self.failed.emit("unreachable")
        else:
            self.results.emit(list(hits))

    def _search(self):
        from src.property_data import geocode_address
        own = address_book.find(self._query, near=self._near)
        if any(hit["match"] != address_book.NEAR for hit in own):
            return own                      # known here: nobody is asked
        started = time.monotonic()
        hits = geocode_address(self._query, near=self._near)
        if hits == [] and self._near is not None and not own:
            hits = self._across_both_provinces(geocode_address, started)
        return address_book.settle(self._query, own, hits, near=self._near)

    def _across_both_provinces(self, geocode, started: float):
        """Nothing near the map's view: ask once more across Alberta and
        Saskatchewan (V3.19, QF-3 review). The view only biases the search,
        and the map opens on Edmonton, so "Calgary" or a Saskatoon address
        found nothing within 50 km and was then told no such address exists
        in either province. One more request, only on a miss, and none for a
        search the next one has already replaced."""
        time.sleep(max(0.0, self.WIDEN_AFTER_S - (time.monotonic() - started)))
        if self._cancelled:
            return []
        return geocode(self._query)


class _LookUpWorker(QObject):
    results = pyqtSignal(float, float, str)  # lat, lng, label ("" on fail)

    def __init__(self, lat: float, lng: float):
        super().__init__()
        self._lat = lat
        self._lng = lng

    @pyqtSlot()
    def run(self):
        try:
            label = address_of(self._lat, self._lng)
        except Exception:  # noqa: BLE001 — a pin with no name is still a pin
            label = ""
        self.results.emit(self._lat, self._lng, label)


def address_of(lat, lng) -> str:
    """The address at a point: the pack's own, else OpenStreetMap's (which is
    asked only then), else ``""``."""
    from src.property_data import reverse_geocode
    return (address_book.at(lat, lng)
            or address_book.short(reverse_geocode(lat, lng) or ""))


# ── the click that says which yard ───────────────────────────────────────────

def _let_go(main) -> None:
    """The map's click is no longer this module's."""
    main._site_pin_mode = False
    main.map_widget.set_site_pin_drop_mode(False)
    try:
        main.map_widget.bridge.map_clicked.disconnect(main._on_site_pin_click)
    except (AttributeError, TypeError, RuntimeError):
        pass


def ask_for_it(main, address: str = "") -> None:
    """The next click on the map is the yard. ``address`` is what it is then
    called: the one that was typed, or ``""`` to look it up."""
    _let_go(main)                            # one connection, however it began
    main._site_pin_mode = True
    main._pin_address = address
    main._set_mode_label("Click your yard on the map")
    main.map_widget.set_site_pin_drop_mode(True)        # a crosshair
    main.map_widget.bridge.map_clicked.connect(main._on_site_pin_click)


def ask_for_a_click(main, lat: float, lng: float, zoom: int,
                    address: str = "") -> None:
    """The search knows the street and not the house: go there and ask. The
    view is the street's (``address_book.view_of``) however near the map was."""
    main.map_widget.set_view(lat, lng, zoom)
    ask_for_it(main, address)


def given_up(main) -> None:
    """Esc, or Cancel, with the click still to come."""
    if getattr(main, "_site_pin_mode", False):
        _let_go(main)
        main._pin_address = ""
        main.site_panel.click_given_up()


def clicked(main, lat: float, lng: float) -> None:
    """The click: the pin goes there, and the map to it."""
    if not getattr(main, "_site_pin_mode", False):
        return
    from src.controllers.map_events import PIN_ZOOM
    _let_go(main)
    address, main._pin_address = getattr(main, "_pin_address", ""), ""
    # The pin lands at once with what is known, and takes its address when
    # that is looked up.
    main.map_widget.place_site_pin(lat, lng, address)
    # The map stayed at city scale, seven zoom levels from the yard the next
    # step draws round (V3.19, QF-2, R7).
    main.map_widget.zoom_to_site_pin(lat, lng, PIN_ZOOM)
    if not address:
        main._start_pin_reverse_geocode(lat, lng)


def look_up(main, lat: float, lng: float) -> None:
    """Find the address of a pin put down by hand, off the UI thread, and
    give it to the pin (``_on_pin_reverse_geocode_done``)."""
    from src.site_panel import _safe_is_running
    before, thread = (getattr(main, "_revgeo_worker", None),
                      getattr(main, "_revgeo_thread", None))
    main._revgeo_worker = main._revgeo_thread = None
    if before is not None:
        try:
            before.results.disconnect()
        except (TypeError, RuntimeError):
            pass
    # isRunning() on a QThread whose C++ side is gone raises, which used to
    # crash the app on a second pin soon after the first.
    if _safe_is_running(thread):
        try:
            thread.quit()
        except RuntimeError:
            pass
    thread = QThread(main)
    worker = _LookUpWorker(lat, lng)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.results.connect(main._on_pin_reverse_geocode_done)
    # Torn down by its own signals (the pattern of site_panel._start_fetch).
    worker.results.connect(thread.quit)
    worker.results.connect(worker.deleteLater)
    thread.finished.connect(thread.deleteLater)
    main._revgeo_worker = worker
    main._revgeo_thread = thread
    thread.start()
