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
