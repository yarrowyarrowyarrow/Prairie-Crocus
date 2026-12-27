"""
src/image_cache.py — local cache + resolver for flora/fauna photos (I1).

Qt-free, stdlib-only (urllib), mirroring the graceful-degradation pattern in
``src/climate.py``: a missing or unreachable image returns ``None`` instead of
raising, so the UI simply shows no photo. Open-licensed image URLs (Wikimedia
Commons / iNaturalist / …) are fetched once and cached under the user-data dir;
the attribution + license travel with the cached file in a small JSON sidecar so
the citation can always be shown beside the photo.

The UI should call :func:`get_cached_image` on the paint path (cache-only, never
blocks) and :data:`fetches` to have a photograph fetched in the background.
"""

from __future__ import annotations

import hashlib
import heapq
import http.client
import itertools
import json
import os
import pathlib
import re
import tempfile
import threading
import time
import urllib.error
import urllib.request
from typing import Callable, Optional

from src.http_utils import _USER_AGENT  # one identity (V3.31, FN-6)
from src.log import get_logger

_log = get_logger("image_cache")

_CACHE_DIRNAME = "image_cache"
_META_FILENAME = "image_metadata.json"
_EXT_BY_CTYPE = {
    "image/png": ".png", "image/gif": ".gif", "image/webp": ".webp",
    "image/jpeg": ".jpg", "image/jpg": ".jpg",
}

# The metadata index is one JSON file shared by every surface that shows a photo
# (plant browser, analysis galleries, the 3D dossier card, the Field Study quiz)
# and written from worker threads. It therefore needs BOTH halves of write
# safety, and used to have neither:
#
#   * a lock, because the update is read-modify-write — two threads that both
#     load, both add their own entry, and both save keep only the last one's
#     work. With the quiz starting eight fetches at once, most warmed photos
#     never reached the index at all, which is why the identify pool visibly
#     failed to grow the way the code above it promises.
#   * an atomic replace, because `open(path, "w")` truncates first, so a reader
#     arriving mid-write saw a half-written file, failed to parse it, and got
#     back "no cache" — a photo silently missing rather than merely not fetched
#     yet, and non-deterministically so.
#
# `_META_LOCK` serialises writes within the process and `os.replace` makes each
# one atomic for readers, so a reader now sees either the old file or the new
# one and never a torn one.
#
# **Only a writer takes the lock** (V5.10). It is held while the file is synced
# to the disk, and a list being scrolled looks up every photograph it paints:
# on a disk that took 50 ms, one painting waited a quarter of a second.
_META_LOCK = threading.RLock()

# Parsed metadata memoised against (path, mtime, size). Reads outnumber writes
# by orders of magnitude — one quiz round asks "is there a photo for this
# plant?" for every plant in the catalogue, which was ~1,900 full parses of a
# 76 KB file on the UI thread, about half a second of blocking work that grew as
# the cache filled. Keying on the path (not just the stamp) keeps tests that
# redirect the data dir from reading each other's index. The stamp and the index
# are one tuple, put in place in one step, so a reader with no lock never has
# the one without the other.
_NOTHING_READ: tuple = (None, None)
_memo: tuple = _NOTHING_READ

# Directories we have already created this process, so the read path stops
# issuing a mkdir syscall per lookup alongside the parse it no longer does.
_made_dirs: set[str] = set()


def _cache_dir() -> pathlib.Path:
    from src.db.plants import _user_data_dir
    cache = pathlib.Path(_user_data_dir()) / _CACHE_DIRNAME
    key = str(cache)
    # `is_dir()` re-checks cheaply so a directory removed underneath us (tests
    # do this) is recreated rather than assumed.
    if key not in _made_dirs or not cache.is_dir():
        cache.mkdir(parents=True, exist_ok=True)
        _made_dirs.add(key)
    return cache


def _meta_path() -> pathlib.Path:
    return _cache_dir() / _META_FILENAME


def _meta_key(p: pathlib.Path) -> Optional[tuple]:
    """``(path, mtime, size)`` for the memo, or ``None`` if the file is gone."""
    try:
        st = p.stat()
    except OSError:
        return None
    return (str(p), st.st_mtime_ns, st.st_size)


def _load_meta() -> dict:
    """The metadata index, parsed at most once per on-disk revision.

    Callers must treat the result as read-only — it may be the shared memo.
    Use :func:`_remember` to add an entry.
    """
    global _memo
    p = _meta_path()
    stamp = _meta_key(p)
    if stamp is None:
        _memo = _NOTHING_READ
        return {}
    kept_stamp, kept = _memo
    if kept_stamp == stamp:
        return kept
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (ValueError, OSError):
        # ValueError covers JSONDecodeError and, should this ever be written
        # with ensure_ascii=False, UnicodeDecodeError too. Reading the index
        # must always degrade to "no cache" rather than propagate: several
        # callers run on a paint path or inside a Qt slot, where an escaping
        # exception is a process abort, not a stack trace.
        return {}
    if not isinstance(data, dict):
        return {}
    _memo = (stamp, data)
    return data


def _write_meta_locked(meta: dict) -> None:
    """Replace the index atomically. Caller holds ``_META_LOCK``."""
    global _memo
    p = _meta_path()
    tmp = ""
    try:
        fd, tmp = tempfile.mkstemp(dir=str(p.parent), prefix=".meta-",
                                   suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, p)
        tmp = ""
    except OSError:
        return  # graceful — a photo credit is not worth an exception
    finally:
        if tmp:
            try:
                os.unlink(tmp)
            except OSError:
                pass
    _memo = (_meta_key(p), meta)


def _remember(url: str, entry: dict) -> None:
    """Merge one entry into the index without losing a concurrent writer's."""
    with _META_LOCK:
        meta = dict(_load_meta())
        meta[url] = entry
        _write_meta_locked(meta)


def _is_local_file(url: str) -> bool:
    return bool(url) and "://" not in url and os.path.exists(url)


def cache_key(url: str) -> str:
    """Stable opaque handle for a photo's cache entry.

    The same sha256 stem :func:`fetch_and_cache_image` names files with, exposed
    so a consumer can *address* a cached image without holding its URL. That is
    what lets the 3D viewer show a photo: the loopback server resolves a key
    inside the cache directory only (``web_assets`` ``/__image``), so no remote
    URL ever reaches the browser and nothing outside the cache is addressable.
    """
    return hashlib.sha256((url or "").encode("utf-8")).hexdigest()[:16]


def cached_path_for_key(key: str) -> Optional[str]:
    """Local path for a :func:`cache_key`, or ``None``. Never touches the
    network, and never returns anything outside the cache directory."""
    if not key or not key.isalnum():
        return None
    cache = _cache_dir()
    for entry in _load_meta().values():
        filename = entry.get("filename", "")
        if filename and os.path.splitext(filename)[0] == key:
            p = cache / filename
            if p.exists():
                return str(p)
    return None


def credit_line(attribution: str = "", license_str: str = "") -> str:
    """The one-line photo credit, formatted the same way everywhere.

    Showing an open-licensed photo obliges us to show who made it and under what
    licence; three call sites used to build this string separately, dropping the
    licence, which is how a credit goes missing from one of them.

    The licence is appended only when the attribution does not already name one.
    iNaturalist's attribution reads "(c) Someone, some rights reserved (CC BY),
    uploaded by Someone", so pasting the ``cc-by`` slug after it says the same
    thing twice in two notations.
    """
    attribution = (attribution or "").strip()
    license_str = (license_str or "").strip()
    if attribution and license_str and _names_a_licence(attribution):
        license_str = ""
    return " · ".join(p for p in (attribution, license_str) if p)


# Enough to recognise "this text already states the licence". Deliberately broad:
# a doubled credit is cosmetic, a missing one is a licence violation, so anything
# uncertain falls through to appending the slug.
_LICENCE_WORDS = ("cc0", "public domain", "creative commons")


def _names_a_licence(text: str) -> bool:
    low = text.lower()
    if any(w in low for w in _LICENCE_WORDS):
        return True
    # "CC BY", "CC BY-SA", "CC-BY-NC" … — 'cc' followed by a licence letter code.
    return bool(re.search(r"\bcc[\s-]?(by|nd|sa|nc|zero)\b", low))


def get_cached_image(url: str) -> Optional[str]:
    """Local path for ``url`` if it's already available (a real local file, or a
    previously-cached download), else ``None``. Never touches the network — safe
    to call from a paint path.

    "Safe" is enforced here rather than trusted at each call site: this is
    reached from paint paths and from Qt slots (the analysis galleries, the
    plant-list delegate, the quiz), and an exception escaping a slot aborts the
    process instead of raising. A cache lookup has no failure worth propagating
    — "no photo" is always a valid answer.
    """
    if not url:
        return None
    try:
        if _is_local_file(url):
            return url
        entry = _load_meta().get(url)
        if entry:
            p = _cache_dir() / entry.get("filename", "")
            if p.exists():
                return str(p)
    except Exception:      # noqa: BLE001 — see the docstring
        return None
    return None


#: Seconds a connection may say nothing, the first time and the second. One
#: photograph in four thousand hung here where the next answered in a fifth of
#: a second (V5.10), and one that does not come is a minute's wait.
WAITS = (4.0, 10.0)
#: There is no second time when the first took longer than this. The photo store
#: has eight addresses, each is tried for as long as a wait, and where none
#: answers the two together were nearly two minutes.
LONG = 2 * WAITS[0]


def _download(url: str) -> Optional[tuple[bytes, str]]:
    """``(the file, its type)``, or ``None``. A connection that hangs or drops
    part way is tried once more; one refused, or not there, is not."""
    # A descriptive User-Agent: some hosts (incl. iNaturalist) reject the
    # default urllib agent with HTTP 403.
    try:
        req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    except ValueError:
        return None
    began = time.monotonic()
    for wait in WAITS:
        if time.monotonic() - began > LONG:
            return None
        try:
            with urllib.request.urlopen(req, timeout=wait) as resp:
                return resp.read(), resp.headers.get("Content-Type") or ""
        except http.client.HTTPException:
            continue                              # it dropped part way
        except (urllib.error.URLError, OSError, ValueError) as exc:
            if not isinstance(getattr(exc, "reason", exc),
                              (TimeoutError, ConnectionResetError)):
                return None
    return None


def fetch_and_cache_image(url: str, attribution: str = "",
                          license_str: str = "") -> Optional[str]:
    """Download ``url`` to the cache and record its attribution/license. Returns
    the local path, or ``None`` on any failure. A local file path is returned
    as-is. Already-cached URLs are served from cache."""
    if not url:
        return None
    if _is_local_file(url):
        return url
    cached = get_cached_image(url)
    if cached:
        return cached
    data, ctype = _download(url) or (b"", "")
    if not data:
        return None
    ctype = ctype.split(";")[0].strip()
    ext = _EXT_BY_CTYPE.get(ctype.lower(), os.path.splitext(url)[1] or ".jpg")
    filename = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16] + ext
    try:
        with open(_cache_dir() / filename, "wb") as f:
            f.write(data)
    except OSError:
        return None
    _remember(url, {"filename": filename,
                    "attribution": attribution, "license": license_str})
    return str(_cache_dir() / filename)


def resolve_image(url: str, attribution: str = "", license_str: str = "",
                  fetch_if_missing: bool = True) -> Optional[str]:
    """Resolve ``url`` to a local path: cache/local first, then (optionally)
    fetch+cache. Returns ``None`` if unavailable."""
    cached = get_cached_image(url)
    if cached or not fetch_if_missing:
        return cached
    return fetch_and_cache_image(url, attribution, license_str)


class Fetches:
    """Photographs fetched in the background, a few at a time.

    * **The latest asked for comes first**, and one painting's in the order
      they were drawn: someone who has scrolled past two hundred is looking at
      the last eight.
    * **Closing the app never waits for one.** These are daemon threads, not
      Qt's pool, which is waited for at exit: on a network where nothing
      answered, the app was still running nearly two minutes after its window
      had gone (V5.10), and an update cannot install over an app that is
      running."""

    AT_ONCE = 4

    def __init__(self):
        self._lock = threading.Lock()
        self._waiting: list = []          # a heap: (when, nth, what to fetch)
        self._nth = itertools.count()
        self._working = 0
        self._round = 0                   # goes up at every ``forget``

    def ask(self, url: str, attribution: str, license_str: str,
            then: Callable[[Optional[str]], None]) -> None:
        """Fetch ``url``, and call ``then`` with where it is on this computer,
        or ``None``. ``then`` is called on the thread that fetched it, and
        must not raise."""
        when = -int(time.monotonic() * 4)
        with self._lock:
            heapq.heappush(self._waiting, (
                when, next(self._nth), (url, attribution, license_str, then)))
            if self._working >= self.AT_ONCE:
                return
            self._working += 1
        threading.Thread(target=self._work, name="photographs",
                         daemon=True).start()

    def forget(self) -> None:
        """The app is closing: fetch no more, and say nothing of what is still
        on its way."""
        with self._lock:
            self._waiting.clear()
            self._round += 1

    def busy(self) -> bool:
        """True while one is being fetched, or waits to be."""
        return bool(self._working)

    def _work(self) -> None:
        while True:
            with self._lock:
                if not self._waiting:
                    self._working -= 1
                    return
                url, attribution, license_str, then = heapq.heappop(
                    self._waiting)[-1]
                asked = self._round
            came = None
            try:
                came = resolve_image(url, attribution, license_str)
            except Exception:                              # noqa: BLE001
                _log.warning("Could not keep the photograph at %s", url,
                             exc_info=True)
            if asked == self._round:
                then(came)


#: The app's one, for every photograph but those the quiz and the 3D view fetch
#: one after another (``src/photo_warm.py``, which has a way to be stopped).
fetches = Fetches()
