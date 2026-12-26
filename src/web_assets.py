"""
src/web_assets.py — a localhost HTTP server for the built-in 3D viewer (V1.77)
and, since V4.40, the map.

The 3D viewer (``html/scene3d.html``) is an ES-module app: it imports three.js +
Spark via ``<script type="module">`` + an importmap. Served over ``file://`` —
or a custom URL scheme — ES-module loading is at the mercy of the bundled
Chromium's local-origin rules, which a newer Chromium (pulled by the first
CI-built Windows installer) tightened, breaking the viewer with a "needs the
network" notice even online.

Serving it over a real ``http://127.0.0.1`` origin sidesteps all of that:
localhost is a normal, *secure* browsing context where ES modules, importmaps,
``fetch`` and MIME types behave exactly like any ordinary web page.

The 2D map loaded over ``file://`` until V4.40 (F353), with local content
allowed both the web and the disk: script in the map could read any of the
person's files and send them out. Served from here, a page reaches only the
``html/`` tree and the photo cache, as the 3D viewer always has, and the two
relaxations (``allow_local_page``, V4.04) went with it.

Since V4.44 (F388) both pages come with a Content-Security-Policy
(:func:`policy_for`): script runs only from these files and from the inline
scripts the page itself holds, each named by its hash, and a page reaches only
this server and the outside hosts named for it in ``_POLICY_HOSTS`` (the map
its tile hosts, the 3D viewer none). Script that got into a page could still
not send what the page holds (where the person lives, the design) anywhere
else. What a page is refused is reported to ``/__csp`` and written to the debug
log, the host only and each kind once.

The server binds to ``127.0.0.1`` on an ephemeral port, serves the bundled
``html/`` tree read-only. It runs in a daemon thread for the app's lifetime and
starts lazily on first use. (A ``/__localfile`` route served an imported yard
scan's ``.ply`` from outside ``html/`` until the scan import was removed in
V3.22, RM-2; nothing outside the tree and the image cache is served now.)

Public API (used by ``src/map3d_widget.py`` and ``src/map_widget.py``):
    builtin_viewer_url()  -> "http://127.0.0.1:<port>/scene3d.html"
    map_url()             -> "http://127.0.0.1:<port>/map.html"
    hold_text(name, data) -> "/__text/<name>", where the 3D page fetches it
    policy_for(path)      -> the page's Content-Security-Policy, or None
"""

from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import os
import re
import threading
from collections import OrderedDict
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from src.resources import resource_path

_server: "ThreadingHTTPServer | None" = None
_base_url: "str | None" = None
_lock = threading.Lock()


def _log(msg: str) -> None:
    """Append a 3D-viewer diagnostic line to ~/site-and-pattern-debug.log (opened and
    closed per call, so it survives even while the app is still running). This
    file is the durable trace we use to diagnose why the viewer won't start on a
    user's box.

    The same line is echoed to stderr only when ``PERMADESIGN_DEBUG`` is set, so
    a normal ``python main.py`` run keeps a clean terminal — every 3D-view open
    otherwise prints a dozen benign 200/checkpoint lines. Set the env var (e.g.
    ``PERMADESIGN_DEBUG=1``) to get the live terminal trace back."""
    import sys
    import time
    line = f"[web_assets {time.strftime('%H:%M:%S')}] {msg}"
    try:
        with open(os.path.join(os.path.expanduser("~"),
                               "site-and-pattern-debug.log"), "a",
                  encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass
    if os.environ.get("PERMADESIGN_DEBUG"):
        try:
            print(line, file=sys.stderr, flush=True)
        except Exception:
            pass

# Explicit JS MIME for module scripts — Chromium refuses to execute a
# `<script type="module">` whose response isn't a JavaScript MIME type.
_MIME = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".map": "application/json; charset=utf-8",
    ".wasm": "application/wasm",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".svg": "image/svg+xml",
    ".ply": "application/octet-stream",
    ".glb": "model/gltf-binary",
    ".gltf": "model/gltf+json",
}


def _mime_for(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    return (_MIME.get(ext)
            or mimetypes.guess_type(path)[0]
            or "application/octet-stream")


def _html_root() -> str:
    return os.path.realpath(resource_path("html"))


# The pages' own files: the map's on every launch (V4.40, F353), about fifty,
# and the 3D viewer's (V4.86, F396), over two hundred, each a line that opened
# and closed the log while the viewer waited for the file. A success is not
# written to the debug log, which nothing trims; a failure is, and so is the
# 3D page itself and how far its script got (``/__log``).
_QUIET = ("/map.html", "/map/", "/vendor/", "/scene3d/", "/assets/")


# ── The pages' policy (V4.44, F388) ─────────────────────────────────────────
# The two pages the app opens, and the outside hosts each may reach. Every
# other host is refused, so script in a page cannot send what it holds
# anywhere else. A host the map's tiles move to goes here, or the map is blank
# (tests/test_page_policy.py fails on a tile host named in html/map/ and not
# here, and on a host here that src/services.py does not credit).
_POLICY_HOSTS = {
    "/map.html": {
        # Esri: the basemap, the satellite tiles and its tilemap's depth
        # (fetched, 05-features.js); OpenStreetMap: the fallback basemap;
        # Mapbox: satellite past zoom 22, only with a person's own token.
        "img-src": ("https://server.arcgisonline.com",
                    "https://tile.openstreetmap.org",
                    "https://api.mapbox.com"),
        "connect-src": ("https://server.arcgisonline.com",),
    },
    "/scene3d.html": {},
}

#: Where a page reports what it was refused (``report-uri``).
REPORT_PATH = "/__csp"
_REPORT_MAX = 16384     # bytes of a report read; a report is under 1 KB
_REPORTS_KEPT = 64      # lines written in a run, each kind once
_reported: set = set()
_reported_lock = threading.Lock()


# ── A text on its way to the 3D page (V4.88, F397) ──────────────────────────
# What the window has for its page to fetch: a month's scene, the plants' cards
# (``scene_text``, which says why they are not sent as scripts). They hold a
# person's design and where they live, and this server answers whoever on this
# computer asks it. So each lies under a name nobody can guess, which is told
# to the page alone and never written down: not in the log, not in an answer to
# anybody else.

TEXT_PATH = "/__text/"
#: How many are held, the newest: one that is asked for after so many others
#: have been offered is not wanted any more.
_TEXTS_HELD = 12
_texts: "OrderedDict[str, bytes]" = OrderedDict()
_texts_lock = threading.Lock()


def hold_text(name: str, data: bytes) -> str:
    """Hold ``data`` under ``name`` (``scene_text.name``) for the 3D page to
    fetch, and return its address."""
    with _texts_lock:
        _texts.pop(name, None)
        _texts[name] = data
        while len(_texts) > _TEXTS_HELD:
            _texts.popitem(last=False)
    return TEXT_PATH + name


def let_texts_go() -> None:
    """The 3D window closed: none of them is anybody's to fetch."""
    with _texts_lock:
        _texts.clear()


class _InlineScripts(HTMLParser):
    """The text of every ``<script>`` without a ``src`` in a page."""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.found: list = []
        self._into = None

    def handle_starttag(self, tag, attrs):
        if tag == "script" and not any(k == "src" for k, _v in attrs):
            self._into = []

    def handle_data(self, data):
        if self._into is not None:
            self._into.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._into is not None:
            self.found.append("".join(self._into))
            self._into = None


def inline_script_hashes(page) -> list:
    """``'sha256-…'`` for each inline script of ``page`` (bytes or text), as
    Chromium hashes it: after the HTML parser has turned CRLF and a lone CR
    into LF. A page checked out on Windows carries CRLF; hashed as it lies on
    disk, its scripts would be refused (measured, V4.44)."""
    if isinstance(page, bytes):
        page = page.decode("utf-8", "replace")
    page = page.replace("\r\n", "\n").replace("\r", "\n")
    parser = _InlineScripts()
    parser.feed(page)
    parser.close()
    return ["'sha256-" + base64.b64encode(
        hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii") + "'"
        for text in parser.found]


def policy_for(url_path: str, page=None, *, extra_script=()) -> "str | None":
    """The Content-Security-Policy for ``url_path`` when it is a page the app
    opens, else None. ``page`` is the page as served (read from the tree when
    not given). Styles may be inline (the pages and their scripts write
    ``style``): a style reaches only the hosts ``img-src`` and ``font-src``
    allow. ``extra_script`` adds sources to ``script-src``; the app passes
    none (the test servers add ``'unsafe-eval'``, because the probes reach a
    page's own variables with its frame's eval)."""
    hosts = _POLICY_HOSTS.get(url_path)
    if hosts is None:
        return None
    if page is None:
        try:
            with open(os.path.join(_html_root(), url_path.lstrip("/")),
                      "rb") as fh:
                page = fh.read()
        except OSError:
            return None
    script = ["'self'", *inline_script_hashes(page), *extra_script]
    local = ("'self'", "data:", "blob:")
    return "; ".join((
        "default-src 'self'",
        "script-src " + " ".join(script),
        "style-src 'self' 'unsafe-inline'",
        "img-src " + " ".join(local + tuple(hosts.get("img-src", ()))),
        "connect-src " + " ".join(local + tuple(hosts.get("connect-src", ()))),
        "font-src 'self' data:",
        "object-src 'none'",
        "base-uri 'none'",
        "form-action 'none'",
        "frame-src 'none'",
        "report-uri " + REPORT_PATH,
    ))


def _plain(value, limit: int = 80) -> str:
    """Printable ASCII, cut short: nothing a report says can start a line of
    its own in the log."""
    return re.sub(r"[^\x20-\x7e]", "?", str(value or ""))[:limit]


def _origin(uri) -> str:
    """What was refused, as a scheme and host: never a path or a query (a
    Mapbox address carries the person's token). Chromium's keywords
    (``inline``, ``eval``, ``data``, ``blob``) stay as they are."""
    uri = str(uri or "")
    parts = urlparse(uri)
    if parts.scheme in ("http", "https", "ws", "wss") and parts.hostname:
        port = f":{parts.port}" if parts.port else ""
        return _plain(f"{parts.scheme}://{parts.hostname}{port}")
    return _plain(parts.scheme or uri, 24) or "?"


def report_line(body: bytes) -> "str | None":
    """One line for the debug log from a ``report-uri`` report, or None when
    it is not one: the page, the directive, what was refused (its host
    only) and the script and line that asked."""
    try:
        report = json.loads(body.decode("utf-8", "replace")).get("csp-report")
    except (ValueError, AttributeError):
        return None
    if not isinstance(report, dict):
        return None
    what = report.get("effective-directive") or report.get("violated-directive")
    page = urlparse(str(report.get("document-uri") or "")).path
    line = f"csp: {_plain(page) or '?'} refused {_plain(what, 40) or '?'} " \
           f"{_origin(report.get('blocked-uri'))}"
    source = report.get("source-file")
    if source:
        at = report.get("line-number")
        line += (f" ({_plain(os.path.basename(urlparse(str(source)).path), 60)}"
                 f":{at if isinstance(at, int) else '?'})")
    return line


def _note_report(line: str) -> None:
    """Write a refusal once a run: a blocked tile host refuses every tile."""
    with _reported_lock:
        if line in _reported or len(_reported) >= _REPORTS_KEPT:
            return
        _reported.add(line)
    _log(line)


class _Handler(BaseHTTPRequestHandler):
    # One connection carries many files (V4.86, F396): the viewer asks for two
    # hundred, and each was a connection and a thread of its own. Every answer
    # says its length. Without the second line a small file sent after its
    # headers waits for the browser's receipt of them, up to a fifth of a
    # second on Windows.
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True

    # Silence the default per-request stderr logging.
    def log_message(self, *args):  # noqa: D401
        pass

    def handle_one_request(self):
        """A connection dropped between two requests, or before its first, has
        ended and nothing is wrong (V5.04); each was a traceback on the error
        stream. Qt's pages close theirs politely: a test's client did not."""
        try:
            super().handle_one_request()
        except ConnectionError:
            self.close_connection = True

    def do_GET(self):  # noqa: N802 (http.server API)
        parsed = urlparse(self.path)

        # Chromium auto-requests /favicon.ico for any loaded page; the embedded
        # viewer has no tab and ships no icon, so answer a quiet 204 instead of
        # letting it fall through to a (harmless but noisy) logged 404.
        if parsed.path == "/favicon.ico":
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        # Diagnostic checkpoint endpoint: the viewer page pings this so we can
        # see how far its script got (independent of the JS console, which on
        # some boxes never reaches Python). Returns 204. What it is sent is
        # cut to one printable line (V4.44), as a report is: a newline in it
        # (an error's stack has them) wrote lines of their own into the log.
        # 320 keeps the boot script's "error: " and its 300 characters whole.
        if parsed.path == "/__log":
            qs = parse_qs(parsed.query)
            _log("page: " + _plain((qs.get("m") or [""])[0], 320))
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        # A text the window has told the page of (V4.88).
        if parsed.path.startswith(TEXT_PATH):
            with _texts_lock:
                data = _texts.get(parsed.path[len(TEXT_PATH):])
            if data is None:
                _log("404 a text that is not held")
                self.send_error(404)
            else:
                try:
                    self._send(data, "text/plain; charset=utf-8")
                except OSError:            # a newer one was offered: nobody reads this to its end
                    self.close_connection = True
            return

        # Cached species photos for the 3D click-to-learn card. The key is
        # resolved INSIDE the image
        # cache directory and nowhere else, so no remote URL reaches the browser
        # and no path outside the cache is addressable.
        if parsed.path == "/__image":
            qs = parse_qs(parsed.query)
            key = (qs.get("k") or [""])[0]
            target = None
            try:
                from src.image_cache import cached_path_for_key
                target = cached_path_for_key(key)
            except Exception:                      # noqa: BLE001 — graceful
                target = None
            if target and _mime_for(target).startswith("image/"):
                self._serve(target)
            else:
                _log(f"404 {parsed.path}")
                self.send_error(404)
            return

        root = _html_root()
        target = os.path.realpath(os.path.join(root, parsed.path.lstrip("/")))
        # Containment: never serve anything outside the bundled html/ tree.
        if target == root or target.startswith(root + os.sep):
            self._serve(target, parsed.path)
        else:
            _log(f"404 (outside root) {parsed.path}")
            self.send_error(404)

    def do_POST(self):  # noqa: N802 (http.server API)
        """Only the pages' reports of what their policy refused (V4.44)."""
        if urlparse(self.path).path != REPORT_PATH:
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            size = 0
        body = self.rfile.read(min(size, _REPORT_MAX)) if size > 0 else b""
        line = report_line(body)
        if line:
            _note_report(line)
        self.send_response(204)
        if size > _REPORT_MAX:              # the rest is not the next request
            self.send_header("Connection", "close")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _serve(self, target: str, url_path: str = ""):
        if not target or not os.path.isfile(target):
            _log(f"404 (missing) {url_path or target}")
            self.send_error(404)
            return
        try:
            with open(target, "rb") as fh:
                data = fh.read()
        except OSError:
            _log(f"500 (read failed) {url_path or target}")
            self.send_error(404)
            return
        mime = _mime_for(target)
        if not url_path.startswith(_QUIET):
            _log(f"200 {url_path or os.path.basename(target)}  [{mime}]  {len(data)}B")
        try:
            self._send(data, mime, policy_for(url_path, data) if url_path else None)
        except OSError as e:
            _log(f"write failed for {url_path}: {e}")
            self.close_connection = True

    def _send(self, data: bytes, mime: str, policy: "str | None" = None):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if policy:
            self.send_header("Content-Security-Policy", policy)
        self.end_headers()
        self.wfile.write(data)


def _ensure_server() -> str:
    """Start the loopback server once (idempotent) and return its base URL."""
    global _server, _base_url
    with _lock:
        if _server is not None:
            return _base_url  # type: ignore[return-value]
        srv = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        srv.daemon_threads = True
        port = srv.server_address[1]
        threading.Thread(
            target=srv.serve_forever, name="web-assets-server", daemon=True
        ).start()
        _server = srv
        _base_url = f"http://127.0.0.1:{port}"
        _log(f"server started at {_base_url}  (html root: {_html_root()})")
        return _base_url


def builtin_viewer_url() -> str:
    """URL for the built-in three.js viewer (starts the server on first call)."""
    return _ensure_server() + "/scene3d.html"



def map_url() -> str:
    """URL of the map (``html/map.html``), served as the 3D viewer is (V4.40,
    F353); starts the server on first call."""
    return _ensure_server() + "/map.html"
