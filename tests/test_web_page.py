"""The map and the 3D viewer stay on the app's own page (V4.32, src/web_page.py).

A click on a credit link used to load that website into the map view itself,
with the map's bridge still attached and no way back but a restart.
"""
import pathlib
import unittest
from unittest import mock

try:
    from PyQt6.QtCore import QUrl
    from PyQt6.QtWebEngineCore import QWebEnginePage
    from src import web_page
    _QT = None
except Exception as exc:                       # pragma: no cover
    _QT = f"needs PyQt6 and PyQt6-WebEngine: {exc}"

from tests._support import qapp

_ROOT = pathlib.Path(__file__).resolve().parent.parent


@unittest.skipIf(_QT, _QT or "")
class TheRule(unittest.TestCase):
    def test_the_apps_own_pages_stay(self):
        for scheme, host in (("file", ""), ("qrc", ""), ("data", ""),
                             ("about", ""), ("http", "127.0.0.1"),
                             ("HTTP", "LocalHost")):
            self.assertTrue(web_page.may_stay(scheme, host), (scheme, host))

    def test_a_website_does_not(self):
        for scheme, host in (("https", "leafletjs.com"),
                             ("http", "example.org"), ("https", "127.0.0.1"),
                             ("ftp", "127.0.0.1"), ("javascript", ""),
                             ("", "")):
            self.assertFalse(web_page.may_stay(scheme, host), (scheme, host))


@unittest.skipIf(_QT, _QT or "")
class ThePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = qapp()
        cls.page = web_page.GuardedPage()

    @classmethod
    def tearDownClass(cls):
        cls.page.deleteLater()

    def _ask(self, url, kind, main=True):
        with mock.patch.object(web_page.QDesktopServices, "openUrl") as opened:
            took = self.page.acceptNavigationRequest(QUrl(url), kind, main)
        return took, [c.args[0].toString() for c in opened.call_args_list]

    def test_a_clicked_credit_link_opens_in_the_browser_instead(self):
        clicked = QWebEnginePage.NavigationType.NavigationTypeLinkClicked
        took, opened = self._ask("https://www.openstreetmap.org/copyright", clicked)
        self.assertFalse(took, "the map view itself went to the website")
        self.assertEqual(opened, ["https://www.openstreetmap.org/copyright"])

    def test_a_redirect_nobody_clicked_goes_nowhere(self):
        for kind in (QWebEnginePage.NavigationType.NavigationTypeTyped,
                     QWebEnginePage.NavigationType.NavigationTypeRedirect,
                     QWebEnginePage.NavigationType.NavigationTypeOther):
            took, opened = self._ask("https://example.org/", kind)
            self.assertFalse(took)
            self.assertEqual(opened, [])

    def test_a_clicked_link_that_is_not_a_web_address_opens_nothing(self):
        clicked = QWebEnginePage.NavigationType.NavigationTypeLinkClicked
        took, opened = self._ask("javascript:alert(1)", clicked)
        self.assertFalse(took)
        self.assertEqual(opened, [])

    def test_the_apps_own_pages_load(self):
        other = QWebEnginePage.NavigationType.NavigationTypeOther
        for url in ("file:///x/html/map.html", "http://127.0.0.1:5123/scene3d.html",
                    "about:blank", "data:text/html,x"):
            took, opened = self._ask(url, other)
            self.assertTrue(took, url)
            self.assertEqual(opened, [])


class BothViewsAreGuarded(unittest.TestCase):
    """Read from the source, so it holds where Qt is absent too."""

    def test_the_one_page_class_is_a_guarded_page(self):
        text = (_ROOT / "src" / "map_widget.py").read_text(encoding="utf-8")
        self.assertIn("class _LoggingPage(GuardedPage):", text)
        self.assertIn("self.setPage(_LoggingPage(self))", text)
        three = (_ROOT / "src" / "map3d_widget.py").read_text(encoding="utf-8")
        # Made by viewer_profile.page, on the 3D view's own profile (V4.86).
        self.assertIn("self.setPage(viewer_profile.page(_LoggingPage, self))",
                      three)

    def test_no_other_view_is_made_with_a_bare_page(self):
        for path in (_ROOT / "src").rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            if "QWebEngineView(" in text or "(QWebEngineView)" in text:
                self.assertIn(path.name, ("map_widget.py", "map3d_widget.py"),
                              f"{path.name} makes a web view: give it a "
                              f"GuardedPage (src/web_page.py)")


if __name__ == "__main__":
    unittest.main()
