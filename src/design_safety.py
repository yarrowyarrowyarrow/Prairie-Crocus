"""
src/design_safety.py — a design file is checked before anything is drawn (V4.32).

A ``.perma.geojson`` is JSON somebody else may have written. Until V4.32 the
app trusted it as its own: a coordinate that was a string was pasted into the
map's script and ran there, and a contour's "colour" went into the page as
markup. The map was a ``file://`` page that could read local files, so a
design sent by a stranger could read the person's own (proved on the real
window, ``docs/plans/V4.32-a-design-file-is-not-trusted.md``). Since V4.40
(F353) the map is served by the app's loopback server and reaches only its
own ``html/`` tree, but script that runs in it still acts as the person.

``check(data)`` is called by ``project.load_project``, the one door every
design comes in by (File → Open, the saves list, Continue, the API, the MCP
server). It refuses what cannot be a design and quietens what is merely odd:

* **Refused** (``UnsafeDesign``, a ``ValueError``): a geometry coordinate, or
  the site pin's latitude or longitude, that is not a finite number. Nothing
  honest writes one, and no repair is a guess worth making about where a
  person's plants are.
* **Dropped**: a ``color``/``colour`` property that is not ``#hex`` or a plain
  word (the feature falls back to its default colour), and a site photo whose
  image is not a picture embedded in the file (the photo is not drawn).

The page's own escaping (``escH`` in ``html/map/03-plants.js``) and
``map_js._num`` are the second and third lines; this is the first, and the
only one that runs before the design is remembered as "the last design".
Qt-free. ``tests/test_hostile_design.py`` holds it.
"""
from __future__ import annotations

import math
import re
from typing import Any

from src.log import get_logger

_log = get_logger(__name__)

#: ``#rgb`` to ``#rrggbbaa``, or a CSS colour word. Nothing with a quote, a
#: bracket, a space or a semicolon: a colour goes into a ``style`` attribute.
_COLOUR = re.compile(r"^(#[0-9a-fA-F]{3,8}|[a-zA-Z]{3,20})$")

#: Keys the pin's place is read from in ``properties.site_config``.
_PIN_KEYS = ("latitude", "longitude")


class UnsafeDesign(ValueError):
    """The file holds something no design holds; it is not opened."""


def is_number(v: Any) -> bool:
    """A finite int or float. ``True`` is an int to Python and is not one here."""
    return (isinstance(v, (int, float)) and not isinstance(v, bool)
            and math.isfinite(v))


def is_colour(v: Any) -> bool:
    return isinstance(v, str) and bool(_COLOUR.match(v))


def _check_coordinates(coords: Any, where: str) -> None:
    """Every leaf of a GeoJSON ``coordinates`` value is a finite number."""
    if isinstance(coords, (list, tuple)):
        for c in coords:
            _check_coordinates(c, where)
    elif not is_number(coords):
        raise UnsafeDesign(f"{where}: a coordinate is not a number")


def _quieten_colours(props: dict, where: str) -> None:
    """Drop a colour that is not one, at any depth of a feature's properties."""
    for key in list(props):
        val = props[key]
        if isinstance(val, dict):
            _quieten_colours(val, where)
        elif (isinstance(val, str)
              and key.lower().endswith(("color", "colour"))
              and val and not is_colour(val)):
            _log.warning("%s: dropped %s, which is not a colour", where, key)
            del props[key]


def check(data: Any) -> Any:
    """Refuse or quieten ``data`` in place (see the module docstring), and
    return it. Raises :class:`UnsafeDesign`."""
    if not isinstance(data, dict):
        raise UnsafeDesign("the file is not a design")
    features = data.get("features")
    if features is None:
        features = data["features"] = []
    if not isinstance(features, list):
        raise UnsafeDesign("the design's features are not a list")
    top = data.get("properties")
    if top is not None and not isinstance(top, dict):
        raise UnsafeDesign("the design's properties are not a table")
    site = (top or {}).get("site_config")
    if isinstance(site, dict):
        for key in _PIN_KEYS:
            if site.get(key) is not None and not is_number(site[key]):
                raise UnsafeDesign(f"the site pin's {key} is not a number")
    for i, feat in enumerate(features):
        where = f"feature {i}"
        if not isinstance(feat, dict):
            raise UnsafeDesign(f"{where} is not a feature")
        geom = feat.get("geometry")
        if isinstance(geom, dict):
            _check_coordinates(geom.get("coordinates"), where)
        elif geom is not None:
            raise UnsafeDesign(f"{where}: the geometry is not a table")
        props = feat.get("properties")
        if props is None:
            continue
        if not isinstance(props, dict):
            raise UnsafeDesign(f"{where}: the properties are not a table")
        _quieten_colours(props, where)
        if props.get("element_type") == "site_photo":
            image = props.get("image")
            if image and not (isinstance(image, str)
                              and image.startswith("data:image/")):
                _log.warning("%s: dropped a site photo that is not embedded",
                             where)
                del props["image"]
    return data
