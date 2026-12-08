"""
building_flow.py — orchestration for the offline building pack (V1.66).

Free functions taking ``main``, kept off ``MapEventRouter`` so the controller
stays under its line ceiling (as ``site_photo_flow`` and ``wind_flow`` are).
:func:`start_building_download` is the one-time bulk region download, wiring
``BuildingDownloadWorker`` on a QThread exactly like the terrain download
(progress / finished / error / cancel). *Scan this area* reads the pack it
fills first (``scan_sources.map_items``); the per-design import that read it
too went with its button in V3.96.
"""

from __future__ import annotations

# The bbox-padding helper moved to osm_features.pad_bbox (V2.13) — it's now
# load-bearing for the per-import query too, not just the region download.
from src.osm_features import pad_bbox as _pad_bbox  # noqa: F401 (re-export)


def start_building_download(main) -> None:
    """Kick off the one-time bulk building-footprint download for the property's
    region into the offline ``BuildingStore`` (mirrors the Edmonton terrain
    download flow). State lives on ``main``: ``_bldg_dl_thread`` / ``_bldg_dl_worker``."""
    from PyQt6.QtCore import QThread
    from src.building_downloader import BuildingDownloadWorker
    from src.osm_features import bbox_from_boundary_or_pin

    sc = dict(main._project.get("properties", {}).get("site_config", {}) or {})
    boundary = main._map_events._project_boundary_latlng()
    base = bbox_from_boundary_or_pin(boundary, sc, radius_m=2500.0)
    if base is None:
        main.site_panel.set_osm_status("Find your yard or outline it first.")
        main.site_panel.reset_buildings_download()
        return
    region = _pad_bbox(base, 2000.0)

    thread = QThread(main)
    worker = BuildingDownloadWorker(region, (sc.get("pin_label") or "").strip())
    worker.moveToThread(thread)
    main._bldg_dl_thread = thread
    main._bldg_dl_worker = worker

    def _progress(total_new, done, text):
        main.site_panel.set_buildings_download_progress(total_new, done, text)

    def _finished(total):
        main.site_panel.reset_buildings_download()
        main.site_panel.set_osm_status(
            f"Building pack ready — {total:,} footprint(s) cached offline. "
            "Scan this area places them from it.")
        main.statusBar().showMessage(
            f"Building download complete — {total:,} footprints cached offline.",
            8000)

    def _error(message):
        main.site_panel.reset_buildings_download()
        main.site_panel.set_osm_status(message)

    def _thread_done():
        try:
            main.site_panel._bldg_cancel_btn.clicked.disconnect(worker.cancel)
        except Exception:  # noqa: BLE001 — already disconnected
            pass
        # A cancel never fires finished(), so reset the button state here too.
        main.site_panel.reset_buildings_download()
        worker.deleteLater()
        thread.deleteLater()
        main._bldg_dl_worker = None
        main._bldg_dl_thread = None

    thread.started.connect(worker.run)
    worker.progress.connect(_progress)
    worker.finished.connect(_finished)
    worker.error.connect(_error)
    worker.finished.connect(thread.quit)
    worker.error.connect(thread.quit)
    thread.finished.connect(_thread_done)
    main.site_panel._bldg_cancel_btn.clicked.connect(worker.cancel)
    thread.start()
