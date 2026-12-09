"""
shade_words.py — what the status line says about the map's shade (V3.97).

The map's shade said "No shade to show — mark or import some trees/buildings"
whenever it drew nothing: when nothing cast, when the sun was too low, and when
it failed (the failure was swallowed). The owner, testing V3.96 in December,
read it as the scanned buildings cut off from the shade: the panel opens on
21 December at 15:00, when the sun is 3.6° up in Edmonton, under the 5° the map
then drew from, while the 3D drew the long shadows. Since V3.97 the map draws a
sun that low (``shade.INSTANT_MIN_SUN_ALT``), and this says which of the three
it is when there is still nothing, and how long a low sun's shadows really run
when there is.

Qt-free. ``shade.ShadowPolygonWorker`` calls :func:`nothing` off the UI thread
(counting the casters may read the catalogue); the map's handler shows
:func:`of` its answer.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from src.log import get_logger

_log = get_logger(__name__)

#: Under this sun the shadows run past what is drawn (``shade._MAX_SHADOW_M``)
#: for anything taller than a shed, so the status line says so.
LOW_SUN_DEG = 10.0

NO_CASTERS = ("No shade to show: nothing here casts any. Scan this area or "
              "mark the trees and buildings (Yard → Already here), or add "
              "trees to the design.")
FAILED = ("The shade could not be worked out at this moment. The app's log "
          "says why.")
#: Without shapely the raster overlay cannot say which it is.
EITHER = ("No shade to show at this moment: nothing here casts any, or the "
          "sun is too low. Scan or mark the trees and buildings, or try "
          "another time.")


def _when_words(when: datetime) -> str:
    return f"{when:%H:%M} sun time on {when.day} {when:%B}"


def sun_altitude(casters: list, when: datetime) -> Optional[float]:
    """The sun's height, degrees, over the casters' middle at ``when`` (local
    sun time), as ``shade.shadow_polygons_payload`` reckons it."""
    from src import shade
    from src.solar import sun_position
    bbox = shade._casters_extent_bbox(casters)
    if bbox is None:
        return None
    lat = (bbox["north"] + bbox["south"]) / 2.0
    lng = (bbox["east"] + bbox["west"]) / 2.0
    return sun_position(lat, lng, when + timedelta(hours=-lng / 15.0)).altitude


def nothing(project: dict, when: Optional[datetime], *,
            plants_year: Optional[int] = None) -> str:
    """Why the map drew no shade: nothing casts, the sun is down, or it
    failed. Never raises."""
    from src import shade
    try:
        casters = [c for c in shade.casters_from_project(
            project, plants_year=plants_year) if (c.get("height_m") or 0) > 0]
        if not casters:
            return NO_CASTERS
        if when is not None:
            alt = sun_altitude(casters, when)
            if alt is not None and alt < shade.INSTANT_MIN_SUN_ALT:
                return (f"No shade at {_when_words(when)}: the sun is "
                        + ("down." if alt <= 0 else f"{alt:.1f}° up, on the "
                           "horizon.")
                        + " Move the time earlier, or choose another "
                          "date.")
    except Exception:  # noqa: BLE001 — a status line never raises
        _log.exception("could not say why the map drew no shade")
    return FAILED


def of(payload: Optional[dict]) -> str:
    """The status line for a shade answer: what was drawn, or why nothing
    was (``payload["words"]``, from :func:`nothing`)."""
    if not payload:
        return EITHER
    if not payload.get("polygons"):
        return payload.get("words") or EITHER
    alt = payload.get("altitude")
    if alt is not None and alt < LOW_SUN_DEG:
        from src.shade import _MAX_SHADOW_M
        return (f"Shade updated. The sun is {alt:.1f}° up, so the shadows run "
                f"long: each is drawn to {_MAX_SHADOW_M:.0f} m at most.")
    return "Shade overlay updated."
