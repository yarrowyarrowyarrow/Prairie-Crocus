"""
soil_flow.py — orchestration for the one-time soil-pack download (V1.67).

Free functions taking ``main`` (off MainWindow/controller, like
``building_flow``). Has ``SoilDownloadWorker`` work beside the window
(``qt_safety.thread_for``) and wires it to the site panel's soil download
button + status + cancel, mirroring the terrain/building download flows.
"""

from __future__ import annotations


def apply_soil_site_fields(main, soil) -> None:
    """Surface a fetched soil dict's pH + texture as flat ``site_config`` fields
    and constrain the plant browser to species tolerant of that pH (V1.67) — the
    step that finally makes soil affect plant matching, not just the readout."""
    sc = (main._project.setdefault("properties", {})
          .setdefault("site_config", {}))
    summary = (soil or {}).get("summary") or {}
    ph = summary.get("ph_top")
    if ph is not None:
        sc["soil_ph"] = ph
        try:
            main.plant_panel.set_soil_ph(ph)
        except Exception:  # noqa: BLE001
            pass
    if summary.get("texture_class"):
        sc["soil_texture"] = summary["texture_class"]


def start_soil_download(main) -> None:
    from src.qt_safety import thread_for
    from src.soil_downloader import SoilDownloadWorker

    main.site_panel.set_soil_download_status(
        "Downloading soil data (one-time)…", busy=True)

    worker = SoilDownloadWorker()
    thread = thread_for(worker, main)

    def _progress(done, total, text):
        main.site_panel.set_soil_download_status(text, busy=True)

    def _finished(n):
        main.site_panel.set_soil_download_status(
            "The soil map is on this computer now. Press Refresh data to "
            "use it.", busy=False)

    def _error(msg):
        main.site_panel.set_soil_download_status(msg, busy=False)

    def _done():
        try:
            main.site_panel._soil_cancel_btn.clicked.disconnect(worker.cancel)
        except Exception:  # noqa: BLE001
            pass
        # A cancelled one says neither that it finished nor that it failed.
        main.site_panel.set_soil_download_status(
            "Download stopped." if worker.cancelled else None, busy=False)

    worker.progress.connect(_progress)
    worker.finished.connect(_finished)
    worker.error.connect(_error)
    thread.finished.connect(_done)
    main.site_panel._soil_cancel_btn.clicked.connect(worker.cancel)
    thread.start()
