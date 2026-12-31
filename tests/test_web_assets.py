"""
tests/test_web_assets.py — the loopback asset server's routes (V2.29).

src/web_assets.py is Qt-free stdlib HTTP, so the real server is started here on
an ephemeral loopback port and driven with urllib. The interesting part is what it
REFUSES: it exists to serve a bundled html/ tree to an embedded browser, and each
extra route is a hole in that containment. The `/__image` route added for the 3D
click-to-learn card is the narrowest of them — a key resolved inside the photo
cache and nowhere else — and this is the test that keeps it that way.
"""

import os
import pathlib
import re
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
import urllib.request
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.db.plants as _plants_mod           # noqa: E402
import src.image_cache as ic                  # noqa: E402
import src.web_assets as wa                   # noqa: E402

_PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00"
        b"\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82")


def _get(url):
    """(status, body, content_type). A 4xx/5xx comes back as a status, not a
    raised exception, so a test can assert on it."""
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return (resp.status, resp.read(),
                    resp.headers.get("Content-Type") or "")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(), exc.headers.get("Content-Type") or ""


class ImageRouteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.mkdtemp(prefix="permadesign_webassets_")
        cls._orig_dir = _plants_mod._user_data_dir
        _plants_mod._user_data_dir = lambda: pathlib.Path(cls._tmp)
        # Cache one photo through the real fetch path (a file:// URL, so this
        # runs offline) and remember how it is addressed.
        src_png = os.path.join(cls._tmp, "src.png")
        with open(src_png, "wb") as fh:
            fh.write(_PNG)
        cls.url = pathlib.Path(src_png).as_uri()
        cls.cached = ic.fetch_and_cache_image(cls.url, "© Tester", "CC0")
        cls.key = ic.cache_key(cls.url)
        # A file OUTSIDE the cache, to prove the route cannot reach it.
        cls.outside = os.path.join(cls._tmp, "secret.png")
        with open(cls.outside, "wb") as fh:
            fh.write(_PNG)
        cls.base = wa._ensure_server()

    @classmethod
    def tearDownClass(cls):
        _plants_mod._user_data_dir = cls._orig_dir

    def _image(self, key):
        return _get(self.base + "/__image?k=" + urllib.parse.quote(str(key)))

    def test_a_cached_photo_is_served_with_an_image_mime(self):
        status, body, ctype = self._image(self.key)
        self.assertEqual(status, 200)
        self.assertEqual(body, _PNG)
        self.assertTrue(ctype.startswith("image/"), ctype)

    def test_an_unknown_key_is_404_not_an_error_page(self):
        self.assertEqual(self._image("0123456789abcdef")[0], 404)

    def test_a_missing_or_empty_key_is_404(self):
        self.assertEqual(_get(self.base + "/__image")[0], 404)
        self.assertEqual(self._image("")[0], 404)

    def test_the_route_cannot_be_walked_out_of_the_cache(self):
        """The key is resolved against the cache's own metadata, so a path is
        not a key — but assert it explicitly, because the route takes a URL
        parameter."""
        for hostile in ("../../etc/passwd",
                        "..%2f..%2fetc%2fpasswd",
                        "/etc/passwd",
                        self.outside,
                        os.path.basename(self.outside),
                        pathlib.Path(self.outside).as_uri()):
            status, _body, _ctype = self._image(hostile)
            self.assertEqual(status, 404, f"{hostile} was not refused")

    def test_a_non_image_in_the_cache_is_still_refused(self):
        """The cache dir also holds image_metadata.json; the route serves image
        MIME types only, so the sidecar is not reachable through it."""
        meta = ic._meta_path()
        self.assertTrue(meta.exists())
        self.assertEqual(self._image(meta.stem)[0], 404)


class WhatTheWindowHasForItsPageTest(unittest.TestCase):
    """A scene of the 3D view and its cards, fetched by the page (V4.88, F397).
    They hold a person's design and where they live, and any program on this
    computer can ask this server."""

    def setUp(self):
        self.base = wa._ensure_server()
        self.addCleanup(wa.let_texts_go)

    def test_it_is_served_under_the_name_it_is_held_by(self):
        from src import scene_text
        at = wa.hold_text(scene_text.name(), b'{"plants":[]}')
        with urllib.request.urlopen(self.base + at, timeout=10) as resp:
            self.assertEqual(resp.read(), b'{"plants":[]}')
            self.assertEqual(resp.headers["Cache-Control"], "no-store")
            self.assertTrue(resp.headers["Content-Type"].startswith("text/plain"))
            self.assertIsNone(resp.headers["Access-Control-Allow-Origin"], "another site's page can read none of it")

    def test_nobody_else_can_find_it(self):
        """The name is too long to guess, no address lists them, and a wrong one
        is not said back; nor is a right one written in the log."""
        from src import scene_text
        names = {scene_text.name() for _ in range(50)}
        self.assertEqual(len(names), 50)
        self.assertGreaterEqual(min(map(len, names)), 22, "128 bits")
        at = wa.hold_text(names.pop(), b"where they live")
        said = []
        with mock.patch.object(wa, "_log", said.append):
            for path in (wa.TEXT_PATH, wa.TEXT_PATH[:-1], wa.TEXT_PATH + "..", at[:-1], at + "/", "/__text/%2e%2e/x"):
                status, body, _mime = _get(self.base + path)
                self.assertEqual(status, 404, path)
                self.assertNotIn(b"where they live", body)
                self.assertNotIn(at[len(wa.TEXT_PATH):-1].encode(), body)
            self.assertEqual(_get(self.base + at)[0], 200)
        self.assertNotIn(at[len(wa.TEXT_PATH):-1], " ".join(said))

    def test_the_newest_are_held_and_none_once_the_window_has_closed(self):
        ats = [wa.hold_text(f"name{n}", str(n).encode()) for n in range(wa._TEXTS_HELD + 2)]
        wa.hold_text("name2", b"2")                       # asked for again: the newest now
        wa.hold_text("one more", b"")
        self.assertEqual([at for at in ats if _get(self.base + at)[0] == 200],
                         [ats[2], *ats[4:]])
        wa.let_texts_go()
        self.assertEqual({_get(self.base + at)[0] for at in ats}, {404})

    def test_a_page_that_reads_no_further_is_nothing_wrong(self):
        """A newer one was offered: the page lets go of the old one half read."""
        import socket
        at = wa.hold_text("long", b"x" * 20_000_000)
        said = []
        with mock.patch.object(wa, "_log", said.append), mock.patch("sys.stderr") as err:
            with socket.create_connection(self.base.removeprefix("http://").split(":"), timeout=10) as s:
                s.sendall(f"GET {at} HTTP/1.1\r\nHost: x\r\n\r\n".encode())
                self.assertIn(b"200", s.recv(100))
            self.assertEqual(_get(self.base + wa.hold_text("next", b"ok"))[:2], (200, b"ok"))
        self.assertEqual(said, [])
        err.write.assert_not_called()

    def test_nor_is_a_page_that_goes_away_between_two_requests(self):
        """Or before its first. The server waited for the next request with
        nothing round it, so a connection dropped just then was a traceback on
        the error stream. ``test_one_connection_carries_many_files`` leaves its
        last answer unread, and on GitHub's slower machine its traceback was
        still being printed when the test above began to watch (V5.04)."""
        import socket
        import struct
        import threading
        at = wa.hold_text("short", b"y" * 5000)

        def leaves_the_answer(s):
            s.sendall(f"GET {at} HTTP/1.1\r\nHost: x\r\n\r\n".encode())
            self.assertIn(b"200", s.recv(100))

        srv = wa._server
        serve, let_go = srv.finish_request, srv.shutdown_request
        for before_it_goes in (leaves_the_answer, lambda s: None):
            taken, over = threading.Event(), threading.Event()
            # The server says it lets a connection go after any traceback of it.
            with mock.patch.object(srv, "finish_request", lambda *a: (taken.set(), serve(*a))), \
                 mock.patch.object(srv, "shutdown_request", lambda r: (let_go(r), over.set())), \
                 mock.patch("sys.stderr") as err:
                s = socket.create_connection(self.base.removeprefix("http://").split(":"), timeout=10)
                self.assertTrue(taken.wait(10), "nobody took the connection")
                before_it_goes(s)
                # A reset, as a page's process that has gone sends: not a goodbye.
                s.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER,
                             struct.pack("hh" if os.name == "nt" else "ii", 1, 0))
                s.close()
                self.assertTrue(over.wait(10), "the connection was never let go")
                err.write.assert_not_called()


class ContainmentTest(unittest.TestCase):
    """The pre-existing routes, pinned alongside the new one."""

    @classmethod
    def setUpClass(cls):
        cls.base = wa._ensure_server()

    def test_the_html_tree_is_served(self):
        status, body, ctype = _get(self.base + "/scene3d.html")
        self.assertEqual(status, 200)
        self.assertIn(b"scene3d", body)
        self.assertTrue(ctype.startswith("text/html"), ctype)

    def test_nothing_outside_the_html_root_is_served(self):
        for path in ("/../main.py", "/..%2fmain.py", "/../../etc/passwd"):
            self.assertNotEqual(_get(self.base + path)[0], 200, path)

    def test_no_local_file_route_is_left(self):
        """V3.22 (RM-2): /__localfile served a yard scan's .ply from outside
        the html tree; it went with the scan import, a .ply included."""
        with tempfile.NamedTemporaryFile(suffix=".ply", delete=False) as fh:
            fh.write(b"ply")
            ply = fh.name
        try:
            url = (self.base + "/__localfile?path="
                   + urllib.parse.quote(os.path.abspath(ply)))
            self.assertEqual(_get(url)[0], 404)
            self.assertFalse(hasattr(wa, "local_file_url"))
        finally:
            os.unlink(ply)


class TheMapIsServedHereTest(unittest.TestCase):
    """The map left ``file://`` in V4.40 (F353). There, with local content
    allowed both the web and the disk (V4.04's ``allow_local_page``), script
    in the map read a file of a tester's choosing and could send it on (V4.32's
    proof). Served here, a page reaches the ``html/`` tree and the photo cache,
    as the 3D viewer always has, and the relaxation is gone from both views."""

    _ROOT = pathlib.Path(__file__).resolve().parent.parent

    @classmethod
    def setUpClass(cls):
        cls.base = wa._ensure_server()

    def _page(self):
        return (self._ROOT / "html" / "map.html").read_text(encoding="utf-8")

    def test_the_map_is_served(self):
        self.assertEqual(wa.map_url(), self.base + "/map.html")
        status, body, ctype = _get(wa.map_url())
        self.assertEqual(status, 200)
        self.assertIn(b'<div id="map">', body)
        self.assertTrue(ctype.startswith("text/html"), ctype)

    def test_every_script_and_stylesheet_it_names_is_served_as_itself(self):
        """A script served as anything but JavaScript is not run; a sheet
        that is not CSS is not applied. Either is an empty map."""
        page = self._page()
        scripts = re.findall(r'<script[^>]+src="([^"]+)"', page)
        sheets = re.findall(r'<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"',
                            page)
        self.assertGreater(len(scripts), 20)
        self.assertEqual(len(sheets), 2)
        for refs, kind in ((scripts, "text/javascript"), (sheets, "text/css")):
            for ref in refs:
                status, _body, ctype = _get(self.base + "/" + ref)
                self.assertEqual(status, 200, ref)
                self.assertTrue(ctype.startswith(kind), f"{ref}: {ctype}")

    def test_every_picture_its_stylesheets_name_is_served(self):
        """Leaflet's marker and layer icons and the drawing toolbar's
        sprites, relative to the sheet that names them: a missing one is a
        blank button, not an error."""
        page = self._page()
        for sheet in re.findall(
                r'<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"', page):
            folder = sheet.rsplit("/", 1)[0]
            css = (self._ROOT / "html" / sheet).read_text(encoding="utf-8")
            refs = [r for r in re.findall(r"url\(['\"]?([^'\")]+)['\"]?\)", css)
                    if not r.startswith("#")]
            self.assertTrue(refs, sheet)
            for ref in refs:
                status, _body, ctype = _get(f"{self.base}/{folder}/{ref}")
                self.assertEqual(status, 200, f"{sheet}: {ref}")
                self.assertTrue(ctype.startswith("image/"), f"{ref}: {ctype}")

    def test_the_page_asks_for_no_qrc_script(self):
        """Qt's qwebchannel.js is put in by Python (``web_page.
        inject_channel_script``): Qt WebEngine refuses an http page a qrc:
        script without a word, and the bridge never comes up."""
        self.assertNotIn('src="qrc:', self._page())

    def test_neither_view_relaxes_local_content(self):
        for name in ("map_widget.py", "map3d_widget.py", "web_assets.py",
                     "web_page.py"):
            text = (self._ROOT / "src" / name).read_text(encoding="utf-8")
            self.assertNotIn("LocalContentCanAccess", text, name)
            self.assertNotIn("allow_local_page(", text, name)
        self.assertFalse(hasattr(wa, "allow_local_page"))

    def test_both_views_put_the_channel_script_in_themselves(self):
        for name in ("map_widget.py", "map3d_widget.py"):
            text = (self._ROOT / "src" / name).read_text(encoding="utf-8")
            self.assertIn("inject_channel_script(self.page())", text, name)

    def test_the_maps_own_files_stay_out_of_the_debug_log(self):
        """About fifty files on every launch, and the 3D viewer's two hundred
        (V4.86), into a log nothing trims; a failure is still written, and the
        3D page itself, whose script says how far it got."""
        lines = []
        with mock.patch.object(wa, "_log", lines.append):
            for path in ("/map.html", "/map/01-core.js",
                         "/vendor/leaflet/leaflet.js",
                         "/vendor/leaflet-draw/leaflet.draw.js",
                         "/scene3d/01-core.js", "/vendor/three/three.core.js",
                         "/assets/models/manifest.json",
                         "/scene3d/no-such-chunk.js",
                         "/map/no-such-script.js", "/scene3d.html"):
                _get(self.base + path)
        trace = "\n".join(lines)
        for quiet in ("200 /scene3d/", "200 /vendor/three", "200 /assets"):
            self.assertNotIn(quiet, trace)
        self.assertIn("404 (missing) /scene3d/no-such-chunk.js", trace)
        self.assertNotIn("200 /map", trace)
        self.assertNotIn("200 /vendor/leaflet", trace)
        self.assertIn("404 (missing) /map/no-such-script.js", trace)
        self.assertIn("200 /scene3d.html", trace)

    def test_one_connection_carries_many_files(self):
        """V4.86: the viewer asks for two hundred, and each was a connection
        of its own. A refusal, an empty answer and a report too long to read
        whole leave the connection fit for the next, or close it."""
        import http.client
        conn = http.client.HTTPConnection(urllib.parse.urlparse(self.base).netloc,
                                          timeout=10)
        self.addCleanup(conn.close)
        for path, status in (("/scene3d/01-core.js", 200), ("/favicon.ico", 204),
                             ("/__log?m=ok", 204), ("/scene3d/chunks.js", 200)):
            conn.request("GET", path)
            sock = conn.sock
            with mock.patch.object(wa, "_log", lambda _line: None):
                resp = conn.getresponse()
                body = resp.read()
            self.assertEqual(resp.status, status, path)
            self.assertEqual(bool(body), status == 200, path)
            self.assertIs(conn.sock, sock, path)      # still the same one
        conn.request("POST", wa.REPORT_PATH, b"{" + b" " * (wa._REPORT_MAX + 9))
        resp = conn.getresponse()
        resp.read()
        self.assertEqual(resp.status, 204)
        conn.request("GET", "/scene3d/chunks.js")
        self.assertEqual(conn.getresponse().status, 200)


if __name__ == "__main__":
    unittest.main()
