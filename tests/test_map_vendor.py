"""
tests/test_map_vendor.py

Guards the V2.83 fix: the 2D design map (html/map.html) loads Leaflet and
Leaflet.draw from VENDORED, LOCAL files -- never from a CDN.

Until V2.83 both came from unpkg.com. With no internet, or with unpkg down or
blocked, the page loaded with no `L`, `01-core.js` and `04-tools.js` threw
`ReferenceError: L is not defined`, and the window opened on an empty panel:
no boundary, no placement, no overlays. The 3D viewer had been vendored since
V1.77 with its own guard (tests/test_scene3d_assets.py); the map the whole
design workflow runs on had not, and was documented as a gotcha rather than
fixed.

Map TILES still come from the network, and are allowed to: they are data, and
the map starts and draws without them. What this pins is that the code does
not.

Pure file reads -- no Qt, no DB -- but for the last class: the page, loaded in
the map widget, has its own scripts on the Qt in use (V4.04), is served by the
app's loopback server with its bridge up, and cannot read a local file (V4.40,
F353).
"""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_HTML = os.path.join(_ROOT, "html")
_MAP = os.path.join(_HTML, "map.html")
_MAP_JS = os.path.join(_HTML, "map")
_VENDOR = os.path.join(_HTML, "vendor")

# Hosts that serve code. A tile server is not on this list on purpose.
_CDN_HOSTS = ("unpkg.com", "cdn.jsdelivr.net", "cdnjs.cloudflare.com",
              "ajax.googleapis.com", "code.jquery.com")


def _read(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


class TestMapLoadsNothingFromACdn(unittest.TestCase):

    def test_map_html_names_no_cdn(self):
        # Strict on purpose: not even in a comment, so a commented-out CDN tag
        # cannot be uncommented back into service without this noticing.
        src = _read(_MAP)
        for host in _CDN_HOSTS:
            self.assertFalse(host in src, f"html/map.html names {host}")

    def test_no_map_script_names_a_cdn(self):
        # The site pin's icon URLs lived in 06-overlays.js, not in map.html,
        # which is why checking the page alone was not enough.
        for name in sorted(os.listdir(_MAP_JS)):
            if name.endswith(".js"):
                src = _read(os.path.join(_MAP_JS, name))
                for host in _CDN_HOSTS:
                    self.assertFalse(host in src,
                                     f"html/map/{name} names {host}")

    def test_every_script_and_stylesheet_is_local_and_exists(self):
        src = _read(_MAP)
        refs = (re.findall(r'<script[^>]+src="([^"]+)"', src)
                + re.findall(r'<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"',
                             src))
        self.assertTrue(refs, "found no scripts or stylesheets in map.html")
        for ref in refs:
            # Qt's qwebchannel.js is no longer named here: the widget puts it
            # in (V4.40), so a qrc: ref is outside the app like any other.
            self.assertFalse(re.match(r"^[a-z]+://", ref),
                             f"map.html loads {ref} from outside the app")
            self.assertTrue(os.path.isfile(os.path.join(_HTML, ref)),
                            f"map.html names {ref}, which does not exist")

    def test_leaflet_loads_before_the_map_scripts(self):
        # The split map scripts are classic scripts sharing globals (V1.64);
        # every one of them assumes `L` already exists.
        src = _read(_MAP)
        leaflet = src.index('src="vendor/leaflet/leaflet.js"')
        draw = src.index('src="vendor/leaflet-draw/leaflet.draw.js"')
        first_map_script = src.index('src="map/01-core.js"')
        self.assertLess(leaflet, draw)
        self.assertLess(draw, first_map_script)


class TestVendoredLeaflet(unittest.TestCase):

    def test_the_versions_are_the_ones_recorded(self):
        # html/vendor/README.md records these; a refresh must update both.
        self.assertIn("Leaflet 1.9.4",
                      _read(os.path.join(_VENDOR, "leaflet", "leaflet.js"))[:300])
        self.assertIn("Leaflet.draw 1.0.4",
                      _read(os.path.join(_VENDOR, "leaflet-draw",
                                         "leaflet.draw.js"))[:300])
        readme = _read(os.path.join(_VENDOR, "README.md"))
        self.assertIn("1.9.4", readme)
        self.assertIn("1.0.4", readme)

    def test_every_image_the_stylesheets_name_is_vendored(self):
        # Both stylesheets reference images relative to themselves; a missing
        # one is a blank toolbar button or an invisible marker, not an error.
        for sub, css in (("leaflet", "leaflet.css"),
                         ("leaflet-draw", "leaflet.draw.css")):
            text = _read(os.path.join(_VENDOR, sub, css))
            for ref in re.findall(r"url\(['\"]?([^'\")]+)['\"]?\)", text):
                if ref.startswith("#"):
                    continue      # url(#default#VML), an old IE behaviour
                self.assertTrue(os.path.isfile(os.path.join(_VENDOR, sub, ref)),
                                f"{sub}/{css} names {ref}, not vendored")

    def test_the_licences_travel_with_the_code(self):
        for sub in ("leaflet", "leaflet-draw"):
            self.assertTrue(os.path.isfile(os.path.join(_VENDOR, sub, "LICENSE")),
                            f"html/vendor/{sub}/LICENSE is missing")


def _have_webengine() -> bool:
    try:
        from PyQt6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
        return True
    except ImportError:
        return False


@unittest.skipUnless(_have_webengine(), "PyQt6-WebEngine not installed")
class TestTheMapPageHasItsOwnScripts(unittest.TestCase):
    """The page in the real map widget, on the Qt in use.

    The same empty map, from another cause (V4.04): on Qt WebEngine 6.14
    (PyQt6 6.12), allowing a ``file://`` page remote tiles turned its file
    access off, ``leaflet.js`` and every ``html/map/*.js`` were refused without
    a console line, and the window opened with no map and no bridge.

    Since V4.40 (F353) the page is served by the app's loopback server, as the
    3D viewer is, and gets Qt's ``qwebchannel.js`` from the widget: a ``qrc:``
    script is refused to an http page, silently. What the move is for: script
    in the map, which read a local file in V4.32's proof, can no longer."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from tests._support import qapp
        cls._app = qapp()

    def _widget(self):
        from src.map_widget import MapWidget
        w = MapWidget()
        self.addCleanup(w.deleteLater)
        self.addCleanup(w.close)
        return w

    def _wait(self, until, seconds=30):
        """Turn the event loop until ``until()`` is true or the time is up;
        ``until``'s last answer."""
        import time
        from PyQt6.QtCore import QEventLoop, QTimer
        deadline = time.monotonic() + seconds
        while True:
            done = until()
            if done or time.monotonic() > deadline:
                return done
            loop = QEventLoop()
            QTimer.singleShot(100, loop.quit)
            loop.exec()

    def _ask(self, w, js, accept):
        """Run ``js`` in the page, again only once its last answer is back,
        until an answer passes ``accept``; the last answer, or None."""
        answer, pending = [], [False]

        def got(value):
            pending[0] = False
            answer.append(value)

        def until():
            if answer and accept(answer[-1]):
                return True
            if not pending[0]:
                pending[0] = True
                w.page().runJavaScript(js, got)
            return False

        self._wait(until)
        return answer[-1] if answer else None

    def _loaded(self):
        w = self._widget()
        w.resize(400, 300)
        w.show()
        self.assertEqual(self._ask(w, "typeof L", lambda a: a == "object"),
                         "object",
                         "the map page has no Leaflet: its scripts were refused")
        return w

    def test_leaflet_is_there_once_the_page_has_loaded(self):
        self._loaded()

    def test_it_is_served_by_the_app_and_its_bridge_comes_up(self):
        from src import web_assets
        w = self._loaded()
        url = w.url()
        self.assertEqual(url.toString(), web_assets.map_url())
        self.assertEqual((url.scheme(), url.host()), ("http", "127.0.0.1"))
        # The page calls bridge.onMapReady() once its channel is up: with no
        # channel script it never can, and nothing in Python hears a click.
        self.assertTrue(self._wait(lambda: w.is_ready),
                        "the map's bridge never came up")

    def test_script_in_it_cannot_read_a_local_file(self):
        import json
        import pathlib
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                         encoding="utf-8") as fh:
            fh.write("a file of the person's own")
        self.addCleanup(os.unlink, fh.name)
        secret = pathlib.Path(fh.name).as_uri()
        w = self._loaded()
        js = """(function () {
          window.__f353 = {};
          function xhr(name, url) {
            try {
              var x = new XMLHttpRequest();
              x.open('GET', url, true);
              x.onload = function () { window.__f353[name] = 'read ' + x.responseText.length; };
              x.onerror = function () { window.__f353[name] = 'refused'; };
              x.send();
            } catch (e) { window.__f353[name] = 'refused (' + e.name + ')'; }
          }
          xhr('own', 'map/01-core.js');
          xhr('file', SECRET);
          fetch(SECRET).then(function (r) { return r.text(); }).then(
            function (t) { window.__f353.fetch = 'read ' + t.length; },
            function () { window.__f353.fetch = 'refused'; });
        })(); 'asked'""".replace("SECRET", json.dumps(secret))
        self.assertEqual(self._ask(w, js, lambda a: a == "asked"), "asked")
        got = self._ask(w, "JSON.stringify(window.__f353 || {})",
                        lambda a: len(json.loads(a or "{}")) == 3)
        got = json.loads(got or "{}")
        # The control: the page can read its own files, so a refusal below is
        # about the file being the person's, not a page that cannot ask.
        self.assertTrue(str(got.get("own", "")).startswith("read "), got)
        self.assertTrue(str(got.get("file", "")).startswith("refused"), got)
        self.assertEqual(got.get("fetch"), "refused", got)


if __name__ == "__main__":
    unittest.main()
