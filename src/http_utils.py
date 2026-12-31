"""
http_utils.py — Shared stdlib JSON-over-HTTP helper.

A single GET-and-parse-JSON helper used by every network fetcher
(``property_data``, ``terrain``, ``climate``, ``wind``). It sets a
User-Agent, applies a timeout, and returns ``None`` on any failure so
callers degrade gracefully when offline rather than crashing.

Each fetcher module keeps a thin ``_http_get_json`` wrapper (with its own
default timeout) so existing tests can still monkeypatch
``<module>._http_get_json`` — but the actual request/parse logic lives
here, in one place, instead of being copy-pasted four ways.
"""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from contextlib import contextmanager
from typing import Optional

from src.log import get_logger

log = get_logger(__name__)

#: Where the app can be found, said on every request (V3.31, FN-6).
APP_URL = "https://github.com/yarrowyarrowyarrow/Prairie-Crocus"


def user_agent() -> str:
    """The app's name and version, and where it lives: what OpenStreetMap's
    and Nominatim's usage policies ask an app to send, and what Open-Meteo's
    operators can read when a version misbehaves. The map's tile requests send
    the same string (``map_widget``).

    Until V3.31 it was ``PermaDesign/1.0`` and the pre-rebrand repository,
    kept "for providers' allow-lists"; no provider has an entry for it (the
    app has no keys and no registration), so it only named a product that no
    longer exists and a version that never changed. ``SiteAndPattern/`` until
    the V3.68 rename."""
    try:
        from src.app_version import running_version
        version = (running_version() or "dev").lstrip("V")
    except Exception:                                      # noqa: BLE001
        version = "dev"
    return f"PrairieCrocus/{version} (+{APP_URL})"


_USER_AGENT = user_agent()


#: Why a request came back with nothing (V3.90), in the words
#: ``osm_features`` has used for Overpass since V3.37, so that a caller can
#: tell whether asking again could help. Only the first three can.
BUSY = "busy"                 # 429, 502-504, or a connection dropped part way
SLOW = "slow"                 # connected, then no answer within the timeout
GARBLED = "garbled"           # an answer that was not JSON
REFUSED = "refused"           # any other HTTP error: asking again changes nothing
UNREACHABLE = "unreachable"   # no connection at all: offline, no DNS, refused

_only = threading.local()     # .here: this thread asks nobody


@contextmanager
def from_this_computer():
    """In here, on this thread, the network is not asked (V4.88): what was
    fetched before is found where it is kept, and anything else is
    :data:`UNREACHABLE`, as it is offline. For what the app works out before a
    person has asked for it (``scene3d_early_flow``): what may leave the
    computer, and when, is a promise (``services.PRIVACY``)."""
    was, _only.here = getattr(_only, "here", False), True
    try:
        yield
    finally:
        _only.here = was


def get_json(url: str, timeout: float = 20.0) -> tuple[Optional[dict], Optional[str]]:
    """GET a URL: ``(parsed JSON, None)``, or ``(None, why)`` with ``why``
    one of the words above.

    The failure *classes* are logged distinctly so a field log can tell
    "offline" (INFO, routine) from "the server rejected us" or "the payload
    didn't parse" (WARNING, a bug or an API change we should hear about).
    """
    import socket
    if getattr(_only, "here", False):
        return None, UNREACHABLE
    try:
        req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        log.warning("HTTP %s from %s", exc.code, url)
        return None, BUSY if exc.code in (429, 502, 503, 504) else REFUSED
    except urllib.error.URLError as exc:
        # urllib wraps a connect timeout in a URLError: no connection was
        # made, so it is the network, not a slow server.
        log.info("unreachable (offline?) %s: %s", url, exc.reason)
        return None, UNREACHABLE
    except (TimeoutError, socket.timeout) as exc:
        # Slow public endpoints (SoilGrids especially) time out routinely and
        # every caller has an offline fallback — routine INFO, not a warning
        # on the console of a working app.
        log.info("timed out %s: %s", url, exc)
        return None, SLOW
    except Exception as exc:  # noqa: BLE001 — transport oddities degrade the same way
        # A reset or a short read once connected: the server let go of us.
        log.warning("fetch failed %s: %s", url, exc)
        return None, BUSY
    try:
        return json.loads(raw.decode("utf-8")), None
    except (ValueError, UnicodeDecodeError) as exc:
        log.warning("non-JSON response from %s: %s", url, exc)
        return None, GARBLED


def http_get_json(url: str, timeout: float = 20.0) -> Optional[dict]:
    """GET a URL and return parsed JSON, or ``None`` on any failure.

    The ``None``-on-failure contract is what every fetcher's offline
    fallback chain is built on. A caller that would ask again asks
    :func:`get_json` instead, which says why."""
    return get_json(url, timeout=timeout)[0]
