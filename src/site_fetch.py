"""
site_fetch.py — what a pin's place is asked of, off the UI thread
(out of ``site_panel.py`` in V5.09, F416).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

:class:`SiteFetchWorker` asks for the ecoregion, the hardiness zone, the
height of the ground, the rain, the soil, the wind, the growing-degree days and
the winter's snow, and says each as it arrives. The Site page
(``src/site_panel.py``) owns the thread and shows them.

**A design just opened is asked about less (V5.09).** It carries the readings
it was saved with, and :func:`kept` says which of them stand. Until V5.09 every
opening asked for all of them again, and the answers marked a design nobody had
touched as changed.
"""

from __future__ import annotations

from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot

#: When a design's own reading stands, so nothing is asked for it again: when
#: an outside service gave it. What the app's own files answer (the zone, a
#: station's rain, a region's typical soil) is read afresh, which costs nothing
#: and lets a newer app know better.
_KEPT_WHEN = {
    "elevation": lambda r: True,
    "winter":    lambda r: "snow_cover_range" in r,
    "soil":      lambda r: not r.get("fallback"),
    "rainfall":  lambda r: "Open-Meteo" in str(r.get("source")),
    "hardiness": lambda r: "Open-Meteo" in str(r.get("source")),
}

#: The readings a design is saved with (``map_events._on_site_data_updated``).
READINGS = tuple(_KEPT_WHEN)

#: What is said while the answers come: Site Info's four lines first, then what
#: only its Details show. Nothing once they are in: the lines say them.
ASKING = "Finding your yard's climate and soil…"
ASKING_MORE = "Reading the wind, the warmth and the snow for Details…"


def saved(site_config: dict) -> dict:
    """The readings in a design's ``site_config``, by name. A design file is
    somebody else's JSON (V4.32), so a reading that is not one is left out. So
    is a winter read before V5.13, which says there was no snow because nobody
    had answered (``climate.ARCHIVE_MODEL``): better none than that one."""
    return {k: site_config[k] for k in READINGS
            if isinstance(site_config.get(k), dict) and site_config[k]
            and (k != "winter" or _KEPT_WHEN[k](site_config[k]))}


def kept(readings: dict) -> frozenset:
    """The names of the ``readings`` (:func:`saved`) that stand as they are."""
    return frozenset(k for k, r in readings.items() if _KEPT_WHEN[k](r))


class SiteFetchWorker(QObject):
    """Runs beside the window (``qt_safety.thread_for``); emits a signal per
    dataset as it completes."""

    progress      = pyqtSignal(str)           # status message
    rainfall      = pyqtSignal(object)        # dict | None
    soil          = pyqtSignal(object)
    elevation     = pyqtSignal(object)
    hardiness     = pyqtSignal(object)
    climate       = pyqtSignal(object)        # GDD / frost-window summary
    winter        = pyqtSignal(object)        # snow-cover + survival metrics
    ecoregion     = pyqtSignal(object)        # auto-detected AB ecoregion
    wind          = pyqtSignal(object)        # seasonal wind rose (V2.13)
    finished      = pyqtSignal(dict)          # combined result dict

    def __init__(self, lat: float, lng: float, opening=None):
        """``opening``: the readings a design just opened was saved with
        (:func:`saved`, ``{}`` when it has none). Nothing is asked for the
        ones that stand (:func:`kept`), and a saved one is never lost to a
        question nobody answered. ``None`` for a person's own pin and for
        *Refresh data*, which ask for everything."""
        super().__init__()
        self.lat, self.lng = lat, lng
        self.opening = opening
        self._cancelled = False

    @pyqtSlot()
    def run(self):
        """V1.37: run the five fast fetches *concurrently* via a thread
        pool. Total perceived latency drops from ~sum-of-latencies
        (sequential) to ~max-of-latencies (parallel) — typically
        SoilGrids and Open-Meteo elevation run in 0.5-1.5 s and
        used to stack, now they overlap. The slower climate fetch
        still runs as a tail step so the GDD row updates from "—"
        when its result arrives separately.

        Cancellation is best-effort: in-flight HTTP requests can't
        be interrupted, but no further work happens once cancel()
        is called."""
        from concurrent.futures import ThreadPoolExecutor
        from src.property_data import (
            fetch_rainfall, fetch_soil, fetch_elevation, fetch_hardiness,
            fetch_climate, fetch_winter, fetch_ecoregion,
        )
        out = {"lat": self.lat, "lng": self.lng,
               "opening": self.opening is not None}
        had = self.opening or {}
        stands = kept(had)

        fast_steps = [step for step in (
            ("ecoregion", fetch_ecoregion, self.ecoregion),
            ("hardiness", fetch_hardiness, self.hardiness),
            ("elevation", fetch_elevation, self.elevation),
            ("rainfall",  fetch_rainfall,  self.rainfall),
            ("soil",      fetch_soil,      self.soil),
        ) if step[0] not in stands]

        def _run_step(fn):
            try:
                return fn(self.lat, self.lng)
            except Exception:
                return None

        # Five concurrent HTTP / local-lookup calls. Sequential total
        # was ~5 seconds; parallel runs in whatever the slowest single
        # fetch takes (usually SoilGrids at ~1-2 s).
        self.progress.emit(ASKING)
        with ThreadPoolExecutor(max_workers=len(fast_steps)) as pool:
            future_to_step = {
                pool.submit(_run_step, fn): (key, sig)
                for key, fn, sig in fast_steps
            }
            # As each future completes, surface its result via the
            # matching signal — the panel updates incrementally instead
            # of waiting for the whole batch.
            from concurrent.futures import as_completed
            for future in as_completed(future_to_step):
                if self._cancelled:
                    break
                key, sig = future_to_step[future]
                value = future.result() or had.get(key)
                out[key] = value
                sig.emit(value)

        if not self._cancelled:
            # Prevailing wind for the Climate-context row (V2.13). Instant on
            # a wind_cache hit; one Open-Meteo archive call otherwise. The
            # rose is deliberately NOT added to `out` — it lives in the DB
            # cache, and `out` is persisted into the project JSON.
            self.progress.emit(ASKING_MORE)
            try:
                from src.wind import get_wind_summary
                wind_value = get_wind_summary(self.lat, self.lng)
            except Exception:
                wind_value = None
            self.wind.emit(wind_value)

        if not self._cancelled:
            try:
                value = fetch_climate(self.lat, self.lng)
            except Exception:
                value = None
            out["climate"] = value
            self.climate.emit(value)

        if not self._cancelled and "winter" not in stands:
            # Winter snow-cover + survival metrics (insulation half of the snow
            # story) — a second archive call, run after climate; modelled in
            # src/snow.py.
            try:
                wvalue = fetch_winter(self.lat, self.lng)
            except Exception:
                wvalue = None
            out["winter"] = wvalue
            self.winter.emit(wvalue)
        self.finished.emit(out)

    def cancel(self):
        self._cancelled = True
