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
the map widget, has its own scripts on the Qt in use (V4.04).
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
            if ref.startswith("qrc:"):
                continue      # Qt's own qwebchannel.js, compiled into Qt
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
    """The same empty map, from another cause (V4.04). On Qt WebEngine 6.14
    (PyQt6 6.12), allowing the page remote tiles turns its file access off:
    ``leaflet.js`` and every ``html/map/*.js`` are refused without a console
    line, and the window opens with no map and no bridge. Found taking V4.04's
    screenshots; 6.11, the Windows installer's, kept both on."""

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

    def test_it_may_read_its_own_files_and_the_tiles(self):
        from PyQt6.QtWebEngineCore import QWebEngineSettings
        s = self._widget().page().settings()
        attr = QWebEngineSettings.WebAttribute
        self.assertTrue(s.testAttribute(attr.LocalContentCanAccessFileUrls))
        self.assertTrue(s.testAttribute(attr.LocalContentCanAccessRemoteUrls))

    def test_leaflet_is_there_once_the_page_has_loaded(self):
        import time
        from PyQt6.QtCore import QEventLoop, QTimer
        w = self._widget()
        w.resize(400, 300)
        w.show()
        answer, deadline = [], time.monotonic() + 30
        while time.monotonic() < deadline:
            loop = QEventLoop()
            QTimer.singleShot(250, loop.quit)
            loop.exec()
            if answer and answer[-1] == "object":
                break
            w.page().runJavaScript("typeof L", answer.append)
        self.assertEqual(answer[-1:], ["object"],
                         "the map page has no Leaflet: its scripts were refused")


if __name__ == "__main__":
    unittest.main()
