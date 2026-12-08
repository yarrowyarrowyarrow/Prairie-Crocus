"""
tree_detect_flow.py — orchestration for tree detection (V2.26).

What *Scan this area* asks of the canopy-height map where no LiDAR measured
the trees (``features_scan_flow``): the worker that reads it off the UI thread,
and ``import_tree_result``, which applies the result on the main thread
(boundary/margin clipping, dedupe against mapped and hand-marked trees, an
honest status line). Its own button, *Import Tree Outlines*, went in V3.96:
the scan does it.

**Two detection paths, height first.** The primary method reads the free Meta/WRI
1 m canopy-height map (``src/tree_detect_chm.py``, read by ``canopy_tiff`` in
plain Python since V3.81) and runs the industry-standard variable-window
local-maxima on real heights — robust and location-independent. When that's
unavailable (offline, or no coverage) it falls back to the RGB-from-basemap
heuristic (``src/tree_detect.py``), which needs the satellite-alignment
correction and building anchors the height path doesn't, and the status line
says why it fell back.

The JPEG tile decoder lives here (not in the Qt-free core) because decoding
needs a codec: ``QImage`` ships with the app and is documented thread-safe off
the GUI thread (unlike ``QPixmap``), so the RGB worker decodes as it fetches.
"""

from __future__ import annotations

from src import tree_detect
from src import tree_detect_chm

try:
    from PyQt6.QtCore import QObject, pyqtSignal
    _HAVE_QT = True
except ImportError:  # pragma: no cover
    _HAVE_QT = False


def _qimage_decode(data: bytes):
    """Decode an imagery tile (JPEG/PNG bytes) to ``(w, h, rgb888_bytes)`` via
    QImage, or ``None`` when it doesn't parse. Rows are repacked when QImage
    pads scanlines (bytesPerLine > w*3)."""
    from PyQt6.QtGui import QImage
    img = QImage.fromData(data)
    if img.isNull():
        return None
    img = img.convertToFormat(QImage.Format.Format_RGB888)
    w, h = img.width(), img.height()
    if w <= 0 or h <= 0:
        return None
    bpl = img.bytesPerLine()
    ptr = img.constBits()
    ptr.setsize(bpl * h)
    raw = bytes(ptr)
    if bpl == w * 3:
        return (w, h, raw)
    packed = bytearray(w * h * 3)
    for y in range(h):
        packed[y * w * 3:(y + 1) * w * 3] = raw[y * bpl:y * bpl + w * 3]
    return (w, h, bytes(packed))


def _building_anchors(project: dict) -> list:
    """Already-known buildings (imported/drawn/marked) with heights — the
    photogrammetric scale references for shadow→height calibration. Drawn
    tree canopies (caster_kind == 'tree') are excluded: a tree can't anchor
    the sun for other trees."""
    out = []
    for f in (project.get("features") or []):
        p = f.get("properties") or {}
        geom = f.get("geometry") or {}
        et = p.get("element_type")
        if et == "existing_building" and p.get("height_m"):
            c = geom.get("coordinates") or []
            if len(c) >= 2:
                out.append({"lat": c[1], "lng": c[0],
                            "height_m": p["height_m"],
                            "radius_m": p.get("canopy_radius_m")})
        elif (et == "canopy_footprint" and p.get("caster_kind") != "tree"
                and p.get("height_m")):
            ring = (geom.get("coordinates") or [None])[0]
            lat, lng = p.get("lat"), p.get("lng")
            if (lat is None or lng is None) and ring:
                from src.osm_features import ring_centroid
                cc = ring_centroid(ring)
                if cc:
                    lat, lng = cc
            if lat is not None and lng is not None:
                out.append({"lat": lat, "lng": lng,
                            "height_m": p["height_m"],
                            "radius_m": p.get("canopy_radius_m"),
                            "ring": ring})
    return out


def import_tree_result(main, payload, *, boundary, margin, area_note) -> dict:
    """Add a tree worker's result to the design: the canopy-height map's, or
    the satellite photo's with the satellite-alignment correction. Shared with
    *Scan this area* (``src/features_scan_flow.py``, V3.10)."""
    mode = (payload or {}).get("mode")
    res = (payload or {}).get("res")
    if mode == "chm":
        return tree_detect_chm.import_chm_result(
            res, main._project, boundary=boundary, margin_m=margin,
            area_note=area_note)
    # RGB fallback: needs the satellite-alignment correction (its positions are
    # read off the displayed basemap, not true coords).
    east, north = main.site_panel.satellite_offset()
    out = tree_detect.import_detected_trees(
        res, main._project, boundary=boundary, margin_m=margin,
        offset_east_m=east, offset_north_m=north, area_note=area_note)
    why = fallback_words((payload or {}).get("chm_unread", ""))
    if res is None:
        out["message"] = (
            f"Couldn't get tree data: {why}, and the satellite photo could "
            "not be read either. Nothing was imported; add trees by hand on "
            "the Yard tab's Already here.")
    else:
        out["message"] = (f"{why[0].upper()}{why[1:]}, so the trees were read "
                          "off the satellite photo instead (less reliable: "
                          "check each one). " + out["message"])
    return out


def fallback_words(reason: str) -> str:
    """Why the scan read the photo and not the canopy-height map, in words
    (V3.81: it said "couldn't reach" whatever had happened, and before V3.81
    it was always that no installed copy could read the map at all)."""
    from src import canopy_tiff
    return canopy_tiff.reason_words(reason)


if _HAVE_QT:
    class _TreeDetectWorker(QObject):
        # {"mode": "chm"|"rgb", "res": detector result | None}
        done = pyqtSignal(object)

        def __init__(self, bbox, buildings=None, min_height_m=None):
            super().__init__()
            self._bbox = bbox
            self._buildings = buildings or []
            self._min_height_m = min_height_m

        def run(self):
            # Height first: measured, location-independent, no per-photo tuning.
            kw = ({} if self._min_height_m is None
                  else {"min_height_m": self._min_height_m})
            try:
                res, why = tree_detect_chm.detect_trees_chm_why(self._bbox,
                                                                **kw)
            except Exception:  # noqa: BLE001 — never crash the worker thread
                res, why = None, "unreadable"
            if res is not None:
                # The height map has no colour, so tag conifer/broadleaf from
                # the satellite photo at each tree (best-effort; leaves foliage
                # unknown on any failure). Crosses height ⊗ colour (P7).
                try:
                    tree_detect.classify_foliage_at_points(
                        res.get("trees") or [], self._bbox,
                        _decode=_qimage_decode)
                except Exception:  # noqa: BLE001
                    pass
                self.done.emit({"mode": "chm", "res": res})
                return
            # Fallback: the RGB-from-basemap heuristic (no rasterio / offline /
            # no canopy-height coverage here).
            try:
                res = tree_detect.detect_trees(self._bbox,
                                               buildings=self._buildings,
                                               _decode=_qimage_decode)
            except Exception:  # noqa: BLE001
                res = None
            self.done.emit({"mode": "rgb", "res": res, "chm_unread": why})
