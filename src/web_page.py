"""
src/web_page.py — the map and the 3D viewer stay on their own page (V4.32).

Both views show one page of the app's own, wired to Python through a web
channel. Until V4.32 nothing stopped that page from being *replaced*: a click
on a credit link in the map's corner ("Leaflet", "© OpenStreetMap") loaded
that website into the map view itself. The map was gone until the app was
restarted, and the website was handed the bridge the map uses.

``GuardedPage`` is the page class both views build on. Its one rule:

* the app's own pages (a local file, the app's loopback server, ``data:`` and
  ``about:`` documents Qt makes itself) load as before;
* a link a person clicked to anywhere else opens in their own browser, which
  is what ``src/services.py`` already tells them it does;
* anything else that would take the main frame somewhere else is refused.

Frames inside the page are left alone: the app has none, and tiles and
pictures are requests, not navigations, so the rule never sees them.

``may_stay`` is the rule as a plain function, so it is tested without a
window (``tests/test_web_page.py``).
"""
from __future__ import annotations

from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWebEngineCore import QWebEnginePage

#: Schemes that are the app's own content, never somebody's website.
_OWN_SCHEMES = frozenset({"file", "qrc", "data", "about", "blob"})
#: The loopback server ``src/web_assets.py`` serves the 3D viewer from.
_OWN_HOSTS = frozenset({"127.0.0.1", "localhost", "::1", "[::1]"})
#: What a clicked link may open in the person's browser.
_BROWSER_SCHEMES = frozenset({"http", "https", "mailto"})


def may_stay(scheme: str, host: str) -> bool:
    """Is this address one of the app's own pages?"""
    scheme = (scheme or "").lower()
    if scheme in _OWN_SCHEMES:
        return True
    return scheme == "http" and (host or "").lower() in _OWN_HOSTS


class GuardedPage(QWebEnginePage):
    """A page that cannot be navigated away from the app's own content."""

    def acceptNavigationRequest(self, url: QUrl, nav_type, is_main_frame: bool) -> bool:
        if not is_main_frame or may_stay(url.scheme(), url.host()):
            return True
        clicked = QWebEnginePage.NavigationType.NavigationTypeLinkClicked
        if nav_type == clicked and url.scheme().lower() in _BROWSER_SCHEMES:
            QDesktopServices.openUrl(url)
        return False
