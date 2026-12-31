"""
tests/test_page_policy.py — the map's and the 3D viewer's Content-Security-Policy
(V4.44, F388).

The loopback server sends both pages a policy (``src/web_assets.py``,
``policy_for``): script runs only from the app's own files and from the inline
scripts the page holds, each named by its hash, and a page reaches only the
server and the outside hosts named for it. So script that got into a page could
still not send what the page holds (where the person lives, the design)
anywhere else. These hold:

* the policy's parts, and the report line, which keeps a host and never a
  query (a Mapbox address carries the person's token);
* the server: the header on the two pages and no other, the report route;
* what the pages' scripts now keep to: no inline handler, no string evaluated,
  no host the policy does not name, and every host it names credited;
* the pages under it: in headless Chromium from the app's own server (a
  Windows checkout's CRLF copy of the viewer too), and in the real Qt widgets,
  where script asking another host, or an inline handler, is refused and
  reported, and the page's own loading reports nothing.

``tests/_support.headless_dom`` and ``scripts/render_yard.py`` send the same
policy, so every probe that frames either page runs under it.
"""

import base64
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from functools import partial
from http.server import ThreadingHTTPServer
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.web_assets as wa                                    # noqa: E402
from src import services                                       # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_HTML = _ROOT / "html"
_PAGES = ("/map.html", "/scene3d.html")


def _directives(policy: str) -> dict:
    out = {}
    for part in policy.split(";"):
        words = part.split()
        if words:
            out[words[0]] = words[1:]
    return out


def _sha(text: str) -> str:
    return "'sha256-" + base64.b64encode(
        hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii") + "'"


def _page_scripts():
    """The pages, the app's own scripts for them (not the vendored
    libraries), and the Python that writes script into them."""
    files = [_HTML / "map.html", _HTML / "scene3d.html"]
    files += sorted((_HTML / "map").glob("*.js"))
    files += sorted((_HTML / "scene3d").glob("*.js"))
    files += [_ROOT / "src" / name for name in (
        "map_js.py", "map3d_js.py", "map_widget.py", "map3d_widget.py")]
    files += [_ROOT / "src" / "controllers" / "map_events.py"]
    return files


def _report(blocked, directive="img-src", page="/map.html", source=None,
            line=None) -> bytes:
    body = {"document-uri": "http://127.0.0.1:5000" + page,
            "effective-directive": directive, "violated-directive": directive,
            "blocked-uri": blocked}
    if source:
        body["source-file"] = source
        body["line-number"] = line
    return json.dumps({"csp-report": body}).encode("utf-8")


class ThePolicyTest(unittest.TestCase):
    def test_each_page_the_app_opens_has_one_and_no_other_page_does(self):
        for page in _PAGES:
            self.assertTrue(wa.policy_for(page), page)
        for other in ("/yard_probe.html", "/map/01-core.js", "/site/index.html",
                      "/sprite_gallery.html", "/no-such.html"):
            self.assertIsNone(wa.policy_for(other), other)

    def test_script_runs_only_from_the_app_and_the_pages_own_inline_scripts(self):
        mp = _directives(wa.policy_for("/map.html"))
        self.assertEqual(mp["script-src"], ["'self'"])   # the map has none inline
        vw = _directives(wa.policy_for("/scene3d.html"))
        self.assertEqual(vw["script-src"][0], "'self'")
        # The importmap, the boot script and the module that loads three.js.
        self.assertEqual(len(vw["script-src"]), 4)
        for policy in (mp, vw):
            for word in policy["script-src"]:
                self.assertTrue(word == "'self'" or word.startswith("'sha256-"), word)

    def test_the_hashes_are_of_the_inline_scripts_as_the_parser_reads_them(self):
        page = (_HTML / "scene3d.html").read_text(encoding="utf-8")
        found = [m.group(1) for m in re.finditer(
            r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", page, re.S)]
        self.assertEqual(len(found), 3)
        want = [_sha(text) for text in found]
        self.assertEqual(wa.inline_script_hashes(page), want)
        # Checked out on Windows: CRLF, or an old Mac's lone CR. Chromium hashes
        # the text after the parser has made both LF.
        self.assertEqual(wa.inline_script_hashes(page.replace("\n", "\r\n")), want)
        self.assertEqual(wa.inline_script_hashes(page.replace("\n", "\r")), want)
        self.assertEqual(wa.inline_script_hashes(page.encode("utf-8")), want)

    def test_a_script_named_in_a_comment_is_not_taken_for_one(self):
        page = ("<html><!-- a <script src=\"qrc:x\"> once stood here -->"
                "<script>var a = 1;</script><script src=\"b.js\"></script>"
                "<script type=\"importmap\">{\"imports\": {}}</script></html>")
        self.assertEqual(wa.inline_script_hashes(page),
                         [_sha("var a = 1;"), _sha("{\"imports\": {}}")])

    def test_the_map_reaches_its_tile_hosts_and_the_viewer_none(self):
        mp = _directives(wa.policy_for("/map.html"))
        self.assertEqual(mp["img-src"], ["'self'", "data:", "blob:",
                                         "https://server.arcgisonline.com",
                                         "https://tile.openstreetmap.org",
                                         "https://api.mapbox.com"])
        self.assertEqual(mp["connect-src"], ["'self'", "data:", "blob:",
                                             "https://server.arcgisonline.com"])
        vw = _directives(wa.policy_for("/scene3d.html"))
        for name in ("img-src", "connect-src"):
            self.assertEqual(vw[name], ["'self'", "data:", "blob:"], name)

    def test_the_rest_is_shut(self):
        for page in _PAGES:
            d = _directives(wa.policy_for(page))
            self.assertEqual(d["default-src"], ["'self'"])
            self.assertEqual(d["style-src"], ["'self'", "'unsafe-inline'"])
            self.assertEqual(d["font-src"], ["'self'", "data:"])
            for shut in ("object-src", "base-uri", "form-action", "frame-src"):
                self.assertEqual(d[shut], ["'none'"], (page, shut))
            self.assertEqual(d["report-uri"], [wa.REPORT_PATH])

    def test_a_test_server_may_add_eval_and_the_app_does_not(self):
        with_eval = _directives(wa.policy_for("/map.html",
                                              extra_script=("'unsafe-eval'",)))
        self.assertEqual(with_eval["script-src"], ["'self'", "'unsafe-eval'"])
        server = (pathlib.Path(wa.__file__).read_text(encoding="utf-8"))
        self.assertNotIn("extra_script=(", server.split("def policy_for")[0])
        self.assertIn("policy_for(url_path, data)", server)


class TheReportLineTest(unittest.TestCase):
    def test_a_host_and_never_its_path_or_query(self):
        line = wa.report_line(_report(
            "https://api.mapbox.com/styles/v1/mapbox/satellite-v9/tiles/1/2/3"
            "?access_token=pk.not-a-real-token"))
        self.assertEqual(line, "csp: /map.html refused img-src https://api.mapbox.com")
        self.assertNotIn("token", line)

    def test_chromiums_words_stay_and_the_script_that_asked_is_named(self):
        line = wa.report_line(_report("inline", "script-src-attr", "/scene3d.html",
                                      "http://127.0.0.1:5000/scene3d/01-core.js?x=1", 9))
        self.assertEqual(line, "csp: /scene3d.html refused script-src-attr inline "
                               "(01-core.js:9)")
        self.assertIn("refused script-src eval", wa.report_line(
            _report("eval", "script-src")))

    def test_nothing_in_a_report_starts_a_line_of_its_own(self):
        line = wa.report_line(_report("https://evil.example/\nfake line",
                                      "img-src\nforged"))
        self.assertNotIn("\n", line)
        self.assertNotIn("\r", line)

    def test_what_is_not_a_report_is_nothing(self):
        for body in (b"", b"not json", b"[]", b'{"csp-report": "x"}', b"\xff\xfe"):
            self.assertIsNone(wa.report_line(body), body)


def _request(url, body=None, method="GET"):
    req = urllib.request.Request(url, data=body, method=method,
                                 headers={"Content-Type": "application/csp-report"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.headers
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers


class TheServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = wa._ensure_server()

    def setUp(self):
        wa._reported.clear()
        self.lines = []
        patch = mock.patch.object(wa, "_log", self.lines.append)
        patch.start()
        self.addCleanup(patch.stop)

    def test_the_two_pages_come_with_their_policy_and_nothing_else_does(self):
        for page in _PAGES:
            status, headers = _request(self.base + page + "?graphics=auto")
            self.assertEqual(status, 200)
            self.assertEqual(headers.get("Content-Security-Policy"),
                             wa.policy_for(page), page)
        for other in ("/map/01-core.js", "/yard_probe.html",
                      "/vendor/leaflet/leaflet.js"):
            status, headers = _request(self.base + other)
            self.assertEqual(status, 200, other)
            self.assertIsNone(headers.get("Content-Security-Policy"), other)

    def test_a_report_is_written_once_and_answered_with_nothing(self):
        body = _report("https://elsewhere.example/a.png?where=home")
        for _ in range(3):
            status, _h = _request(self.base + wa.REPORT_PATH, body, "POST")
            self.assertEqual(status, 204)
        csp = [line for line in self.lines if line.startswith("csp:")]
        self.assertEqual(csp, ["csp: /map.html refused img-src https://elsewhere.example"])

    def test_a_run_writes_only_so_many(self):
        with mock.patch.object(wa, "_REPORTS_KEPT", 2):
            for n in range(5):
                _request(self.base + wa.REPORT_PATH,
                         _report(f"https://host{n}.example/"), "POST")
        self.assertEqual(len([l for l in self.lines if l.startswith("csp:")]), 2)

    def test_nothing_else_is_taken_by_post_and_junk_is_dropped(self):
        status, _h = _request(self.base + "/map.html", b"x", "POST")
        self.assertEqual(status, 404)
        status, _h = _request(self.base + wa.REPORT_PATH, b"\x00junk", "POST")
        self.assertEqual(status, 204)
        self.assertEqual([l for l in self.lines if l.startswith("csp:")], [])

    def test_the_viewers_checkpoint_is_one_line_however_it_is_sent(self):
        # The page's /__log ping writes what it is sent: an error's stack has
        # newlines, and script in the page could forge a line of its own.
        sent = "error: boom\ncsp: /map.html refused nothing" + "x" * 400
        status, _h = _request(self.base + "/__log?m="
                              + urllib.parse.quote(sent))
        self.assertEqual(status, 204)
        page = [line for line in self.lines if line.startswith("page: ")]
        self.assertEqual(len(page), 1)
        self.assertNotIn("\n", page[0])
        self.assertTrue(page[0].startswith("page: error: boom?csp:"), page[0])
        self.assertEqual(len(page[0]), len("page: ") + 320)
        self.assertFalse(any(line.startswith("csp:") for line in self.lines))


class WhatThePagesKeepToTest(unittest.TestCase):
    """Rules the policy makes for anyone writing these pages' scripts."""

    def test_no_inline_handler_in_either_page_or_its_scripts(self):
        handler = re.compile(r"(?<![\w.-])on[a-z]+\s*=\s*\\?[\"']")
        bad = []
        for path in _page_scripts():
            text = path.read_text(encoding="utf-8")
            for n, line in enumerate(text.splitlines(), 1):
                if (handler.search(line) or "javascript:" in line
                        or re.search(r"setAttribute\(\s*['\"]on", line)):
                    bad.append(f"{path.relative_to(_ROOT)}:{n}: {line.strip()[:80]}")
        self.assertEqual(bad, [], "the policy refuses these; use a listener "
                         "(01-core.js's data-graphics and data-gone show how)")

    def test_no_script_of_theirs_evaluates_a_string(self):
        evals = re.compile(r"(?<![\w.])eval\(|new Function\(|"
                           r"set(?:Timeout|Interval)\(\s*['\"`]")
        bad = []
        for path in _page_scripts():
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if evals.search(line):
                    bad.append(f"{path.relative_to(_ROOT)}:{n}: {line.strip()[:80]}")
        self.assertEqual(bad, [])

    def test_every_host_the_maps_scripts_reach_is_in_its_policy(self):
        policy = wa.policy_for("/map.html")
        reached = set()
        for path in [_HTML / "map.html", *sorted((_HTML / "map").glob("*.js"))]:
            text = path.read_text(encoding="utf-8")
            for m in re.finditer(r"https?://([A-Za-z0-9.-]+)", text):
                before = text[max(0, m.start() - 6):m.start()]
                if not before.endswith('href="'):       # a credit's link
                    reached.add(m.group(1))
        self.assertTrue(reached, "found no tile host: the pattern is stale")
        for host in sorted(reached):
            self.assertIn("https://" + host, policy, host)

    def test_every_host_the_policy_names_is_credited(self):
        credited = services.hosts()
        for page, kinds in wa._POLICY_HOSTS.items():
            for hosts in kinds.values():
                for origin in hosts:
                    self.assertIn(origin.split("://", 1)[1], credited, (page, origin))


def _chromium():
    try:
        from scripts.render_yard import find_chromium
        return find_chromium()
    except Exception:                                    # noqa: BLE001
        return None


_OFFLINE = ("--no-proxy-server",
            "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1")


def _dump(url: str, *flags: str) -> str:
    proc = subprocess.run(
        [_chromium(), "--headless", "--no-sandbox", "--disk-cache-size=1",
         *_OFFLINE, *flags,
         "--virtual-time-budget=12000", "--dump-dom", url],
        capture_output=True, text=True, timeout=180, encoding="utf-8")
    return proc.stdout


@unittest.skipIf(_chromium() is None, "no Chromium binary (set CHROME= to run this gate)")
class ThePagesInChromiumTest(unittest.TestCase):
    """Both pages from the app's own server, under the app's policy exactly
    (the probes add eval): each runs, and nothing is reported refused."""

    def setUp(self):
        wa._reported.clear()
        self.lines = []
        patch = mock.patch.object(wa, "_log", self.lines.append)
        patch.start()
        self.addCleanup(patch.stop)

    def _refused(self):
        return [line for line in self.lines if line.startswith("csp:")]

    def test_the_map_runs_and_asks_for_nothing_it_is_refused(self):
        dom = _dump(wa.map_url())
        self.assertIn("leaflet-container", dom, "the map's scripts did not run")
        self.assertEqual(self._refused(), [])

    def test_the_viewer_runs_its_three_inline_scripts(self):
        # No WebGL: the screen that offers another way of drawing is written
        # by 01-core.js, which the module loads (the importmap's three.js
        # first), into the box the boot script fills: all three ran.
        dom = _dump(wa.builtin_viewer_url() + "?graphics=auto&os=linux",
                    "--disable-webgl")
        self.assertIn('class="gfx-ask"', dom, "the viewer's scripts did not run")
        self.assertIn('data-graphics="card"', dom)
        self.assertEqual(self._refused(), [])

    def test_a_windows_checkouts_crlf_page_runs_too(self):
        """The Windows installer is built from a Windows checkout, whose pages
        may carry CRLF: hashed as they lie on disk the viewer's scripts are
        refused (measured), so the server hashes them as the parser reads
        them."""
        page = (_HTML / "scene3d.html").read_bytes().replace(b"\r\n", b"\n") \
            .replace(b"\n", b"\r\n")
        self.assertIn(b"\r\n", page)
        refused = []

        class CrlfHandler(wa._Handler):
            def do_GET(self):                            # noqa: N802
                if self.path.split("?")[0] != "/scene3d.html":
                    return super().do_GET()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(page)))
                self.send_header("Content-Security-Policy",
                                 wa.policy_for("/scene3d.html", page))
                self.end_headers()
                self.wfile.write(page)

            def do_POST(self):                           # noqa: N802
                size = int(self.headers.get("Content-Length") or 0)
                refused.append(wa.report_line(self.rfile.read(size)))
                self.send_response(204)
                self.send_header("Content-Length", "0")
                self.end_headers()

        try:
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), CrlfHandler)
        except OSError as exc:
            raise unittest.SkipTest(f"cannot bind a local port: {exc}")
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        dom = _dump(f"http://127.0.0.1:{httpd.server_address[1]}/scene3d.html"
                    "?graphics=auto&os=linux", "--disable-webgl")
        self.assertIn('class="gfx-ask"', dom, "the CRLF page's scripts were refused")
        self.assertEqual(refused, [])


def _webengine():
    try:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        return True
    except Exception:                                    # noqa: BLE001
        return False


_PROBE = """(function () {
  window.__f388 = {};
  var img = new Image();
  img.onload = function () { window.__f388.img = 'loaded'; };
  img.onerror = function () { window.__f388.img = 'refused'; };
  img.src = 'https://not-in-the-policy.invalid/where.png';
  fetch('https://not-in-the-policy.invalid/send').then(
    function () { window.__f388.fetch = 'sent'; },
    function () { window.__f388.fetch = 'refused'; });
  var b = document.createElement('button');
  b.setAttribute('onclick', 'window.__f388.handler = "ran"');
  document.body.appendChild(b);
  b.click();
  b.remove();
  if (!window.__f388.handler) window.__f388.handler = 'refused';
  return true;
})()"""


@unittest.skipUnless(_webengine(), "no Qt WebEngine here")
class TheWidgetsTest(unittest.TestCase):
    """The real map and 3D widgets on the Qt in use: the page's own loading
    reports nothing; script asking a host the policy does not name, or an
    inline handler, is refused, and each refusal reaches the debug log."""

    @classmethod
    def setUpClass(cls):
        from tests._support import qapp
        cls._app = qapp()

    def setUp(self):
        wa._reported.clear()
        self.lines = []
        patch = mock.patch.object(wa, "_log", self.lines.append)
        patch.start()
        self.addCleanup(patch.stop)

    def _wait(self, until, seconds=30):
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

    def _ask(self, w, js, accept, seconds=30):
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

        self._wait(until, seconds)
        return answer[-1] if answer else None

    def _refused(self, page):
        return sorted(line for line in self.lines
                      if line.startswith(f"csp: {page} "))

    def _holds(self, w, page):
        # Its own loading: give any report a second to arrive, then none.
        self._wait(lambda: False, seconds=1.5)
        self.assertEqual(self._refused(page), [])
        self._ask(w, _PROBE, lambda a: a is True)
        got = self._ask(w, "JSON.stringify(window.__f388 || {})",
                        lambda a: bool(a) and '"img"' in a and '"fetch"' in a)
        self.assertEqual(json.loads(got), {"img": "refused", "fetch": "refused",
                                           "handler": "refused"})
        want = {f"csp: {page} refused img-src https://not-in-the-policy.invalid",
                f"csp: {page} refused connect-src https://not-in-the-policy.invalid"}
        self.assertTrue(self._wait(lambda: want <= {
            line.split(" (")[0] for line in self._refused(page)}, seconds=10),
            self._refused(page))
        self.assertTrue(any("refused script-src-attr inline" in line
                            for line in self._refused(page)), self._refused(page))

    def test_the_map_keeps_its_policy(self):
        from src.map_widget import MapWidget
        w = MapWidget()
        self.addCleanup(w.deleteLater)
        self.addCleanup(w.close)
        w.resize(400, 300)
        w.show()
        self.assertEqual(self._ask(w, "typeof L", lambda a: a == "object"), "object",
                         "the map's scripts did not run under its policy")
        self.assertTrue(self._wait(lambda: w.is_ready), "the map's bridge never came up")
        # The legend's button and its x were inline onclicks until V4.44:
        # pressed as a person presses them, they open and close it.
        legend = ("(function () {"
                  " var shown = function () { return document.getElementById("
                  "'map-legend').classList.contains('visible'); };"
                  " var was = shown();"
                  " document.getElementById('legend-toggle').click();"
                  " var opened = shown();"
                  " document.querySelector('#map-legend .legend-close').click();"
                  " return [was, opened, shown()].join(); })()")
        self.assertEqual(self._ask(w, legend, lambda a: isinstance(a, str)),
                         "false,true,false")
        self._holds(w, "/map.html")

    def test_the_viewer_keeps_its_policy(self):
        from src.map3d_widget import Map3DWidget
        w = Map3DWidget()
        self.addCleanup(w.deleteLater)
        self.addCleanup(w.close)
        w.resize(400, 300)
        w.show()
        # three.js through the importmap, the module's globals, the boot
        # script's ping and 01-core.js, whether or not there is WebGL here.
        ran = self._ask(w, "[typeof THREE, typeof window._pinglog, "
                           "typeof window.permaAskGraphics].join()",
                        lambda a: a == "object,function,function", seconds=45)
        self.assertEqual(ran, "object,function,function",
                         "the viewer's scripts did not run under its policy")
        self._holds(w, "/scene3d.html")


if __name__ == "__main__":
    unittest.main()
