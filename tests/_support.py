"""
tests/_support.py — what more than one test module needs (V3.90).

The slow tier
-------------
A test that takes ten seconds or more is marked ``@slow("why")`` and skipped
unless ``RUN_SLOW=1`` is set, which ``scripts/run_tests.py --all`` does and CI
runs. At a desk the everyday run leaves them out: the website builds, the
re-derivations from the 18 MB point cache, and the 3D render probes, which
between them were half of the suite's time (V3.90 plan, T3).

What is slow was measured, not guessed: a test or a class whose setup took
ten seconds or more on the V3.90 measurement. A cheap test stays in the fast
tier even when it drives a browser, and an expensive one moves out even when
it reads only data. When one gets slow, mark it here rather than leaving the
everyday run to absorb it; when one gets fast, take the mark off.

The skip reason begins ``slow tier``, which is how ``run_tests.py`` counts these
apart from the skips ``--max-skips`` guards: a missing dependency must still
fail CI, and leaving the slow tier out at a desk is not one.

A seeded catalogue, once per run (V3.93, T6)
--------------------------------------------
Most modules point the plant database at a temp folder and call
``init_db()``, which seeds the whole catalogue: 0.84 s, in about 130 modules.
``temp_db()`` does the pointing and puts a copy of a catalogue this run has
already seeded in the folder, so the module's own ``init_db()`` finds it current
and returns in milliseconds. The copy is made by this run's code from this
run's data, so it is what a fresh seed would have made.

The first process to ask seeds it; ``scripts/run_tests.py`` names one folder for
the whole run (``TEMPLATE_ENV``), and the others wait for it. Without the runner
(``python -m unittest``, one module by hand) each process seeds its own once.
If it cannot be had, ``temp_db()`` leaves the folder empty and ``init_db()``
seeds as it always did: slower, never wrong.

A module that changes what is seeded before it calls ``init_db()`` (a fixture
file in place of a shipped one) must not use ``temp_db()``: the copy would be
found current and the fixture never read.

The other shared pieces
-----------------------
- ``qapp()``: the one ``QApplication`` a process may have.
- ``node()`` and ``run_node(script)``: the map's and the viewers' JavaScript
  run under Node, for the tests that check a function without a browser.
  ``skip_without_node`` is their class decorator, and
  ``viewer_function(name, chunk)`` a 3D viewer's function as it stands in its
  chunk (V5.13).
- ``pixels_changed(one, two)``: the share of two pictures' pixels that are not
  the same, for a test that asks whether a thing is seen.
- ``headless_dom(page, *flags)``: one of ``html/``'s pages, served on a
  loopback port and opened in headless Chromium, for the render gates. The
  browser is found by ``scripts/render_yard.find_chromium``, the one finder.
  The map and the 3D viewer come with the app's Content-Security-Policy
  (``web_assets.policy_for``, V4.44), so every probe that frames one runs
  under it, and a page that breaks it fails the test; ``'unsafe-eval'`` is
  added, because the probes reach the viewer's own variables with the frame's
  eval (``tests/test_page_policy.py`` holds that no page script evaluates a
  string).
- ``parsed(path)``: a source file's text and tree, once a process, for the
  guards that walk ``src/`` several times.
- ``sent_scene(js)``: the scene in a message to the 3D page, read as the page
  reads it.
- ``words_on(page)``: how many words a page shows, for the pages the owner
  asked to say less (V3.55, V5.03).
- ``windows_opened(app)``: what opens as a window of its own meanwhile (V5.10).
- ``printed(project)``: every word of a design's printed plan as it is drawn,
  with its page, its place, its size and its ink; ``section`` reads one part of
  it, and ``faults`` says what is wrong on the paper (V5.11).

``tests/test_suite_setup.py`` counts the modules that still write their own
database redirection or ``QApplication``, and that count only falls: a module
moves here when it is touched.
"""

from __future__ import annotations

import ast
import contextlib
import functools
import gc
import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import threading
import time
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

_HTML = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "html")

SLOW_TIER = "slow tier"


def run_slow() -> bool:
    """Whether this run includes the slow tier."""
    return os.environ.get("RUN_SLOW") == "1"


def slow(why: str):
    """Mark a test, or a class, as slow tier. A marked class runs neither its
    tests nor its ``setUpClass``, which is usually where the time is."""
    return unittest.skipUnless(
        run_slow(),
        f"{SLOW_TIER}: {why} (RUN_SLOW=1 or scripts/run_tests.py --all)")


#: The folder a run's processes share the seeded catalogue in, named by
#: ``scripts/run_tests.py``.
TEMPLATE_ENV = "PRAIRIE_CROCUS_TEST_TEMPLATE"
_template: "str | None" = None      # this process's answer once asked: a path or ""


def _build_template(path: str) -> None:
    import src.db.plants as plants
    saved = (plants._DATA_DIR, plants._DB_PATH)
    build = tempfile.mkdtemp(dir=os.path.dirname(path))
    try:
        plants._DATA_DIR = build
        plants._DB_PATH = os.path.join(build, "catalogue.db")
        plants.init_db()
        os.replace(plants._DB_PATH, path)
    finally:
        plants._DATA_DIR, plants._DB_PATH = saved
        shutil.rmtree(build, ignore_errors=True)


def seeded_template() -> "str | None":
    """The path of this run's seeded catalogue, seeding it if no process has;
    ``None`` when it cannot be had."""
    global _template
    if _template is not None:
        return _template or None
    folder = os.environ.get(TEMPLATE_ENV)
    if not folder:
        folder = tempfile.mkdtemp(prefix="prairie_crocus_template_")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "catalogue.db")
    failed = path + ".failed"
    if not os.path.exists(path):
        try:
            os.close(os.open(path + ".lock",
                             os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            mine = True
        except FileExistsError:
            mine = False
        if mine:
            try:
                _build_template(path)
            except Exception as exc:                       # noqa: BLE001
                with open(failed, "w", encoding="utf-8") as fh:
                    fh.write(repr(exc))
        else:
            # Another process is seeding it: a few seconds, a minute at most.
            deadline = time.monotonic() + 60
            while (not os.path.exists(path) and not os.path.exists(failed)
                   and time.monotonic() < deadline):
                time.sleep(0.05)
    _template = path if os.path.exists(path) else ""
    return _template or None


def temp_db(name: str = "permadesign_test.db",
            prefix: str = "permadesign_test_") -> str:
    """Point the plant database at a new temp folder, with this run's seeded
    catalogue copied into it, and return the folder. The module still calls
    ``init_db()`` itself, as before; it now finds the catalogue current."""
    import src.db.plants as plants
    folder = tempfile.mkdtemp(prefix=prefix)
    plants._DATA_DIR = folder
    plants._DB_PATH = os.path.join(folder, name)
    template = seeded_template()
    if template:
        shutil.copyfile(template, plants._DB_PATH)
    return folder


def qapp():
    """The process's one ``QApplication``, made if there is none. Named: an
    empty argv aborts the next ``QWebEngineView`` in the process (see
    ``test_architecture_guard``'s ``…_with_an_empty_argv``)."""
    from PyQt6.QtWidgets import QApplication
    return QApplication.instance() or QApplication(["prairie-crocus-tests"])


@contextlib.contextmanager
def windows_opened(app):
    """``with windows_opened(app) as seen:`` lists the class of each widget
    that opens as a window of its own meanwhile. One told to show itself before
    it is on its page is a window, for an instant (V5.10)."""
    from PyQt6.QtCore import QEvent, QObject
    seen: list = []

    class _Watch(QObject):
        def eventFilter(self, what, event):               # noqa: N802 (Qt)
            if (event.type() == QEvent.Type.Show and what.isWidgetType()
                    and what.isWindow()):
                seen.append(type(what).__name__)
            return False
    watch = _Watch()
    app.installEventFilter(watch)
    try:
        yield seen
    finally:
        app.removeEventFilter(watch)


def in_the_widest_font(app) -> str:
    """Draw this process in DejaVu Sans, the font CI draws in, where the
    machine has it; the family drawn in. About 12% wider than Windows' own, so
    a page that fits in it fits. Call it before the widgets are made.

    What fits "is only as strict as the font the run draws in", and V5.03
    passed in a session and failed on GitHub by 10 px (V5.04)."""
    from PyQt6.QtGui import QFont, QFontDatabase, QFontInfo
    if "DejaVu Sans" in QFontDatabase.families():
        for asked in ("Segoe UI", "Arial", "sans-serif"):
            QFont.insertSubstitution(asked, "DejaVu Sans")
        font = QFont(app.font())
        font.setFamilies(["DejaVu Sans"])
        app.setFont(font)
    return QFontInfo(app.font()).family()


def words_on(body) -> int:
    """How many words a page shows: every label and button that is not folded
    away. What is drawn in a picture, and the names under its photographs, are
    the picture's own and are not counted."""
    from PyQt6.QtWidgets import QAbstractButton, QLabel
    return sum(len(re.sub(r"<[^>]+>", " ", w.text()).split())
               for w in body.findChildren((QLabel, QAbstractButton))
               if w.isVisibleTo(body))


@functools.lru_cache(maxsize=None)
def parsed(path) -> "tuple[str, ast.Module]":
    """A source file's text and syntax tree, read and parsed once a process.

    The guards that walk the tree walked it again for each check:
    ``test_architecture_guard`` parsed 3,454 files where 907 are read (V3.93).
    A module runs in a process of its own, so nothing is kept past it and no
    tree can be stale. The tree is shared: read it, never change it. A file
    that will not parse raises, as ``ast.parse`` does.

    Kept trees are frozen out of the garbage collector: a few hundred of them
    alive made every later collection walk them, and the cache alone made the
    module slower (10.9 s to 13.8 s; frozen, 6 s). ``gc.freeze()`` freezes
    everything alive at the time, which in a process that ends with its
    module only means cyclic garbage from before it is not reclaimed."""
    text = pathlib.Path(path).read_text(encoding="utf-8")
    tree = ast.parse(text)
    gc.freeze()
    return text, tree


def node() -> "str | None":
    """A Node.js binary, or ``None``."""
    return shutil.which("node") or shutil.which("nodejs")


skip_without_node = unittest.skipIf(node() is None, "no node binary")


def run_node(script: str):
    """Run ``script`` under Node, read from stdin, and return what it printed,
    parsed as JSON: the script ends with ``console.log(JSON.stringify(…))``."""
    proc = subprocess.run([node(), "-"], input=script, capture_output=True,
                          text=True, timeout=60, encoding="utf-8")
    if proc.returncode != 0:
        raise AssertionError(f"node failed: {proc.stderr}")
    return json.loads(proc.stdout)


def viewer_function(name: str, chunk: str) -> str:
    """The viewer's function ``name``, word for word out of
    ``html/scene3d/<chunk>``, for :func:`run_node`."""
    text = (pathlib.Path(__file__).resolve().parent.parent
            / "html" / "scene3d" / chunk).read_text(encoding="utf-8")
    found = re.search(r"^function %s\(.*?^}\n" % name, text, re.S | re.M)
    if not found:
        raise AssertionError(f"{chunk} no longer defines {name}")
    return found.group(0)


def sent_scene(js: str) -> "dict | None":
    """The scene (or the cards) in one of ``src/map3d_js.py``'s calls, as the
    page has it: ``JSON.parse('…')``, or where the app's own server holds it
    (V4.88), read from there and at the hour the call says. None for a call
    that carries none."""
    note = re.search(r'\((\{"fetch": .*\})\);$', js, re.S)
    if note is not None:
        from src import map3d_js, scene_text, web_assets
        said = json.loads(note.group(1))
        return dict(scene_text.read(web_assets._texts[said["fetch"][len(web_assets.TEXT_PATH):]]),
                    **{k: said[k] for k in map3d_js.LIGHT if k in said})
    m = re.search(r"JSON\.parse\('((?:[^'\\]|\\.)*)'\)", js, re.S)
    if m is None:
        return None
    return json.loads(re.sub(r"\\(.)", r"\1", m.group(1), flags=re.S))


def by_rule(scene: dict) -> dict:
    """``scene`` with every plant marked to be drawn by the general layers,
    whatever is made by hand for its species (``handModelFor`` in
    ``html/scene3d/15j-byhand.js``, V4.53). A test of a general layer builds
    its scenes through this, so its subjects stay its subjects as more
    species get a model of their own: V4.55 made seven grasses and seven
    sedges and rushes, and the tufts' test read back nothing for them."""
    for plant in scene.get("plants") or []:
        plant["by_rule"] = True
    return scene


#: What a WebGL page needs to draw in a headless Chromium with no GPU.
SWIFTSHADER = ("--disable-gpu-sandbox", "--enable-unsafe-swiftshader",
               "--use-angle=swiftshader")


#: What the probes add to a page's policy: they read the viewer's top-level
#: variables with ``frame.contentWindow.eval``, which the app never does.
PROBE_SCRIPT = ("'unsafe-eval'",)


class _Quiet(SimpleHTTPRequestHandler):
    """``html/``, with the app's policy on its two pages and a ``/__csp``
    route that keeps what a page reports it was refused."""

    def log_message(self, *args):
        pass

    def end_headers(self):
        from urllib.parse import urlparse
        from src import web_assets
        path = urlparse(self.path).path
        if path in web_assets._POLICY_HOSTS:
            try:
                with open(self.translate_path(path), "rb") as fh:
                    page = fh.read()
            except OSError:
                page = None
            if page is not None:
                self.send_header("Content-Security-Policy", web_assets.policy_for(
                    path, page, extra_script=PROBE_SCRIPT))
        super().end_headers()

    def do_POST(self):  # noqa: N802 (http.server API)
        from src import web_assets
        size = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(min(size, 16384)) if size > 0 else b""
        if self.path.split("?")[0] == web_assets.REPORT_PATH:
            reports = getattr(self.server, "csp_reports", None)
            if reports is not None:
                reports.append(web_assets.report_line(body) or repr(body[:200]))
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()


def headless_dom(page: str, *flags: str, budget: int = 45000,
                 timeout: int = 240) -> subprocess.CompletedProcess:
    """Serve ``html/`` on a loopback port, open ``html/<page>`` (a query or a
    fragment may follow) in headless Chromium with ``flags``, and return the
    finished process: its ``stdout`` is the page as ``--dump-dom`` printed it
    after ``budget`` ms of virtual time. Skips the test when no port is free
    or Chromium will not run; the caller has already skipped when there is
    no Chromium at all.

    The map and the 3D viewer are served with the app's policy, and a report
    that one of them was refused something fails the test (AssertionError):
    in the app that something would not have run."""
    from scripts.render_yard import find_chromium
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", 0),
                                    functools.partial(_Quiet, directory=_HTML))
    except OSError as exc:                              # no loopback port
        raise unittest.SkipTest(f"cannot bind a local port: {exc}")
    httpd.csp_reports = []
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{httpd.server_address[1]}/{page}"
    try:
        proc = subprocess.run(
            [find_chromium(), "--headless", "--no-sandbox", "--disk-cache-size=1",
             *flags,
             f"--virtual-time-budget={budget}", "--dump-dom", url],
            capture_output=True, text=True, timeout=timeout, encoding="utf-8")
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise unittest.SkipTest(f"Chromium would not run headlessly: {exc}")
    finally:
        httpd.shutdown()
        httpd.server_close()
    if httpd.csp_reports:
        raise AssertionError(f"{page} broke the page's Content-Security-Policy: "
                             + "; ".join(sorted(set(httpd.csp_reports))))
    return proc


def pixels_changed(one: bytes, two: bytes) -> float:
    """The share of two pictures' pixels that differ by more than a JPEG's noise:
    what a render test asks when a thing should be seen. Never how many bytes
    they weigh, nor how long they took (V4.83). Skips with no Qt to read them."""
    try:
        from PyQt6.QtGui import QImage
    except ImportError:
        raise unittest.SkipTest("no PyQt6 to read a picture with")
    raw = []
    for data in (one, two):
        im = QImage.fromData(data).convertToFormat(QImage.Format.Format_RGB32)
        bits = im.constBits(); bits.setsize(im.sizeInBytes()); raw.append(bytes(bits))
    a, b = raw
    assert len(a) == len(b) and a, "two pictures of one size"
    apart = [abs(a[i] - b[i]) + abs(a[i + 1] - b[i + 1]) + abs(a[i + 2] - b[i + 2]) for i in range(0, len(a), 4)]
    return sum(v > 60 for v in apart) / len(apart)


def printed(project: dict, placed=None, **more) -> list:
    """What ``pdf_export.export_pdf`` writes for ``project``, as
    ``pdf_sheet.Said``s. Read as it is drawn and not out of the file: that takes
    pdftotext, which GitHub's test machine does not have. The caller holds
    ``qapp()`` and has pointed the catalogue somewhere (``temp_db``)."""
    from src.pdf_export import export_pdf
    from src.project_store import ProjectStore
    if placed is None:
        placed = list(ProjectStore(project).placed_plants)
    folder = tempfile.mkdtemp(prefix="printed_plan_")
    try:
        return export_pdf(os.path.join(folder, "plan.pdf"), project, placed,
                          **more).said
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def section(said: list, title: str = "") -> str:
    """The words of the part of a printed plan under ``title`` (the first page
    without one), in the order they were written, as one line."""
    from src.pdf_sheet import SECTION
    out, on = [], not title
    for s in said:
        if s.points == SECTION.points:
            on = s.words == title
        if on:
            out.append(s.words)
    return " ".join(" ".join(out).split())


def faults(said: list) -> list:
    """What is wrong on a printed plan's paper: type too small to read
    outdoors, words off the edge of a page, words over other words."""
    from src.pdf_sheet import FOOT_MM, LEAST_PT, MARGIN_MM, Paper
    across, down = Paper.ACROSS, 279.4 - 2 * MARGIN_MM
    out, pages = [], {}
    for s in said:
        pages.setdefault(s.page, []).append(s)
        if s.points < LEAST_PT:
            out.append(f"p{s.page} {s.words!r} is {s.points:.1f} point")
        if not (-0.3 <= s.x and s.x + s.width <= across + 0.3
                and -0.5 <= s.y and s.y + s.height <= down + 0.5):
            out.append(f"p{s.page} {s.words!r} runs off the page")
        elif s.y + s.height > down - FOOT_MM + 0.5 and s.y < down - FOOT_MM:
            out.append(f"p{s.page} {s.words!r} runs into the foot")
    for page, words in pages.items():
        words.sort(key=lambda s: s.y)
        for n, a in enumerate(words):
            for b in words[n + 1:]:
                if b.y > a.y + a.height:
                    break
                # The letters themselves stand in the middle of their line.
                if (a.x + 0.3 < b.x + b.width and b.x + 0.3 < a.x + a.width
                        and a.y + 0.28 * a.height < b.y + 0.72 * b.height
                        and b.y + 0.28 * b.height < a.y + 0.72 * a.height):
                    out.append(f"p{page} {a.words!r} is over {b.words!r}")
    return out
