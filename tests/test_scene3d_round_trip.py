"""
tests/test_scene3d_round_trip.py — a month clicked in the 3D page reaches the
window and comes back, through the real QWebChannel (V4.08, F322).

The page's half of a month (``html/scene3d/28c-months.js``,
``28b-garden.js``) is driven in headless Chromium with a stand-in window
(``test_garden_drawer``), and the window's half by calling its slot as the
page would (``test_scene3d_window``). This drives the two at once: the real
3D page in a real ``Scene3DWindow``, a bar of *In this garden* clicked, the
window's Season moved, and the month's drawer pushed back to the page. Then
*Save a picture › This view…*, and the file it wrote is read (F485): each part of
that had a test while the whole of it had never worked. And the seasons are played
(V5.43, F284): the window goes on when the page says that a month stands, and the
player's buttons in the page hold it and stop it.

The page needs WebGL, which Chromium draws without a graphics card only with
switches the suite does not otherwise use: ``tests/__init__.py`` gives every
Qt process ``--disable-gpu``, so that a graphics driver's fault cannot bring
a test process down. So the window runs in a process of its own (this file,
run with ``--child``), with ``--disable-gpu`` taken out and SwiftShader put
in; no other test's process sees either switch. Where Chromium still offers
no WebGL, the test is skipped and says so.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
from tests._support import SWIFTSHADER, qapp, slow  # noqa: E402

#: The child's one line of findings starts with this.
_MARK = "ROUND-TRIP "
_NAMES = {6: "June", 8: "August"}


def _qt_available():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        from PyQt6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
        return True
    except Exception:
        return False


def _child():
    """In the window's own process: open the 3D window on a one-tree yard,
    wait for every chunk and the bridge, click a month's bar in the drawer,
    and print what the window and the page then hold."""
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    flags = [f for f in os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", "").split()
             if f != "--disable-gpu"]
    flags += [f for f in SWIFTSHADER if f not in flags]
    os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = " ".join(flags)

    from PyQt6.QtCore import QEventLoop, Qt, QTimer
    from PyQt6.QtWidgets import QApplication
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    import PyQt6.QtWebEngineWidgets  # noqa: F401
    app = qapp()

    class _Main:
        _project = {
            "type": "FeatureCollection",
            "properties": {"site_config": {}},
            "features": [{
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [-113.5, 53.5]},
                "properties": {"element_type": "existing_tree",
                               "height_m": 9.0, "canopy_radius_m": 3.0}}],
        }

    from src.scene3d_window import Scene3DWindow
    win = Scene3DWindow(_Main())
    win.resize(960, 700)
    win.show()
    page = win.viewer.page()

    def spin(ms):
        loop = QEventLoop()
        QTimer.singleShot(ms, loop.quit)
        loop.exec()

    def ask(js):
        got = []
        page.runJavaScript(js, got.append)
        end = time.monotonic() + 10
        while not got and time.monotonic() < end:
            spin(50)
        return got[0] if got else None

    def until(js, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if ask(js) is True:
                return True
            spin(250)
        return False

    found = {"webgl": False}
    # Every chunk has run (29-camera.js is the last) and the channel is up.
    found["loaded"] = until(
        "typeof window.permaSetDoor === 'function' && typeof chooseMonth"
        " === 'function' && typeof permaEditReady === 'function'", 60)
    found["webgl"] = ask(
        "(function () { try { var c = document.createElement('canvas');"
        " return !!(c.getContext('webgl2') || c.getContext('webgl')); }"
        " catch (e) { return false; } })()") is True
    if found["webgl"]:
        found["bridge"] = until("permaEditReady()", 30)
        win.refresh()
        found["open"] = until("monthsOpen()", 30)
        found["before"] = start = win._month.value()
        found["asked"] = want = 6 if start != 6 else 8
        ask("showGarden(true, true); true")
        spin(300)
        found["bars"] = ask("document.querySelectorAll('#garden button.gbar').length")
        found["clicked"] = ask(
            "(function () { var b = document.querySelector("
            f"'#garden button.gbar[data-gmonth=\"{want}\"]');"
            " if (!b) return false; b.click(); return true; })()")
        end = time.monotonic() + 20
        while win._month.value() != want and time.monotonic() < end:
            spin(100)
        found["after"] = win._month.value()
        found["season_words"] = win.when_bar._lists["month"][0].currentText()
        until(f"!!(GARDEN && GARDEN.month === {want}) && _gWant === 0", 20)
        found["page_month"] = ask("GARDEN && GARDEN.month")
        found["waiting"] = ask("_gWant")
        found["busy"] = ask("!!document.querySelector('#garden [aria-busy=\"true\"]')")
        text = ask("(document.querySelector('#garden') || {}).innerText || ''") or ""
        found["heading"] = next((ln for ln in text.splitlines()
                                 if ln.startswith("In this garden")), "")
        # The view kept as a picture: the button, the page, and a file.
        from PyQt6.QtGui import QImage
        from src import export_place, presentation_still
        path = os.path.join(tempfile.mkdtemp(), "view.png")
        export_place.ask = lambda *_a, **_k: path
        win._still_btn.trigger()
        end = time.monotonic() + 60
        while not os.path.exists(path) and time.monotonic() < end:
            spin(200)
        image = QImage(path)
        w, h = image.width(), image.height()
        found["picture"] = [w, h]
        found["view"] = presentation_still.view_size(win.viewer.width(),
                                                     win.viewer.height())
        found["colours"] = len({image.pixel(x, y) for x in range(0, w, 97)
                                for y in range(0, h, 97)})
        found["caption"] = getattr(win._main, "_presentation_still",
                                   (None, ""))[1]

        # The seasons played: ▶ in the Season list, and the player in the page.
        def while_(still, seconds):
            end = time.monotonic() + seconds
            while still() and time.monotonic() < end:
                spin(50)
        season = win.when_bar._lists["month"][0]
        season.may_play(True)
        season.setCurrentIndex(season.findData("play"))
        season.activated.emit(season.currentIndex())
        found["plays"] = until("document.body.classList.contains('playing')", 10)
        while_(lambda: win._month.value() == want, 20)
        found["next"] = until(f"lastSceneObj.month === {want + 1}", 40)
        ask("document.getElementById('play-go').click(); true")
        while_(lambda: not win._play.held, 10)
        found["held"] = [win._play.held, win._play_timer.isActive()]
        ask("document.getElementById('play-stop').click(); true")
        while_(lambda: win._play is not None, 10)
        found["over"] = [win._play is None, until("!document.body.classList.contains('playing')", 10)]
        found["stays"] = [win._month.value() - want, ask("lastSceneObj.month") - want]
    print(_MARK + json.dumps(found), flush=True)
    win.close()
    app.processEvents()
    os._exit(0)     # Qt WebEngine's own teardown is not under test


@unittest.skipUnless(_qt_available(), "PyQt6/WebEngine not installed")
class AMonthGoesRoundTest(unittest.TestCase):

    @slow("a real Qt window loads the 3D page and draws it in software")
    def test_a_bar_clicked_in_the_page_moves_the_window_and_comes_back(self):
        out = subprocess.run(
            [sys.executable, os.path.abspath(__file__), "--child"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=240, cwd=_ROOT)
        lines = [ln for ln in out.stdout.splitlines() if ln.startswith(_MARK)]
        if not lines:
            self.fail(f"the window's process said nothing (exit {out.returncode}):"
                      f"\n{out.stderr[-3000:]}")
        r = json.loads(lines[-1][len(_MARK):])
        if not r["webgl"]:
            self.skipTest("Chromium offers no WebGL here, even in software")
        errors = [ln for ln in out.stderr.splitlines() if "[js:ERROR]" in ln]
        self.assertEqual(errors, [], "the 3D page wrote errors loading in Qt")
        self.assertTrue(r["loaded"], "the page's chunks never all ran")
        self.assertTrue(r["bridge"], "the page's QWebChannel never connected")
        self.assertTrue(r["open"], "the drawer's months cannot be opened")
        self.assertEqual(r["bars"], 12)
        self.assertTrue(r["clicked"])
        name = _NAMES[r["asked"]]
        self.assertEqual(r["after"], r["asked"],
                         "the window's Season did not move to the month clicked")
        self.assertEqual(r["season_words"], name)
        self.assertEqual(r["page_month"], r["asked"],
                         "the month's drawer did not come back to the page")
        self.assertEqual(r["waiting"], 0, "the drawer is still waiting")
        self.assertFalse(r["busy"], "the drawer is still dimmed")
        self.assertEqual(r["heading"], "In this garden · " + name)
        self.assertEqual(r["picture"], [2 * n for n in r["view"]],
                         "the view was not saved, or not as large as it is said")
        self.assertGreater(r["colours"], 30, "a picture of nothing")
        self.assertEqual(r["caption"], f"Fifth summer, {name}.")
        self.assertTrue(r["plays"], "▶ Play the seasons, and no player in the page")
        self.assertTrue(r["next"], "the next month never stood: the page said nothing, or the window did not hear it")
        self.assertEqual(r["held"], [True, False], "Pause, and it goes on")
        self.assertEqual(r["over"], [True, True], "✕, and it is not over")
        stays, stands = r["stays"]
        self.assertEqual(stays, stands, "it ends where it is")
        self.assertGreaterEqual(stays, 1)


if __name__ == "__main__":
    if "--child" in sys.argv:
        _child()
    else:
        unittest.main()
