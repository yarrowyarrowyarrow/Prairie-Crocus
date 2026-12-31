"""Does the app's own 3D window take a design, and does a second driver take the
viewer's shaders? (V4.81)

    python tools/app_3d_window.py DESIGN.perma.geojson OUT [--detail 0|1|2] [--views house,street,above]

``scripts/render_yard.py`` draws the viewer's page by itself, in Playwright's
Chromium. This opens the design in the app, as File → Open… does, opens View →
3D Preview…, and says which driver drew, which of the viewer's shaders it
refused and what the page complained of; it leaves with 1 if there was any. So it
finds what the other cannot: anything between a saved design and the page, and a
shader one driver takes and another does not (this one is Mesa's, OpenGL in
software, in Qt's Chromium).

**Its pictures have their depth since V4.86.** Until then, in long runs of
frames, the sky was over the ground and a house was seen through its front, and
this file said to judge looks by ``render_yard.py`` alone. The browser inside Qt
drops the page's depth test in the middle of a frame here and goes on saying it
is on; ``sayDepthAgain`` (``html/scene3d/01-core.js``) switches it off and on as
each frame begins. One frame in some hundreds can still be caught half way, so
take a picture again before believing that one. Playwright's Chromium on the same
driver never does it.

It needs, once in a container: ``apt-get install -y xvfb libxcb-cursor0
libxcb-xinerama0 libxkbcommon-x11-0 libxcb-icccm4 libxcb-keysyms1
libxcb-shape0``. The catalogue is a copy that is thrown away, and nothing is
fetched (``tests/__init__.py``'s guard). How fast the preview is on a graphics
card, only the owner's screen can say (``docs/OWNER_CHECKS.md``).
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
#: What gives Qt's Chromium WebGL where there is neither a screen nor a card.
MESA = {"QT_QPA_PLATFORM": "xcb", "LIBGL_ALWAYS_SOFTWARE": "1", "GALLIUM_DRIVER": "llvmpipe", "QT_XCB_GL_INTEGRATION": "xcb_egl"}
#: Its models are in, and the yard is, with its plants: they come after it (V4.86).
READY = "!!(window.permaModelsReady && permaModelsReady() && designGroup && designGroup.children.length > 2 && window.permaQuick && !permaQuick().waiting)"
#: The window's own frame.
FRAME = "renderer.render(scene, camera); renderer.domElement.toDataURL('image/jpeg', 0.9)"
SAYS = """(function () {
  const g = renderer.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'), ps = renderer.info.programs || [];
  return JSON.stringify({ driver: e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : '?', detail: QUALITY, shaders: ps.length,
    failed: ps.filter((p) => p.diagnostics && !p.diagnostics.runnable).map((p) => String(p.cacheKey).slice(0, 80)),
    error: (document.getElementById('err') || {}).style && document.getElementById('err').style.display !== 'none' ? document.getElementById('err').textContent.slice(0, 200) : '' });
})()"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("design"), ap.add_argument("out")
    ap.add_argument("--detail", type=int, default=2)
    ap.add_argument("--views", default="house,street,above")
    a = ap.parse_args()
    if not os.environ.get("DISPLAY"):                 # give it a screen, and start again
        os.execvpe("xvfb-run", ["xvfb-run", "-a", "-s", "-screen 0 1280x900x24 +extension GLX", sys.executable, *sys.argv],
                   {**os.environ, **MESA})
    os.environ.update(MESA)
    sys.path.insert(0, str(ROOT))
    import tests                                      # noqa: F401  offline, and its own data folder; it turns graphics off too:
    from tests._support import qapp, temp_db
    os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--no-sandbox --ignore-gpu-blocklist"
    import PyQt6.QtWebEngineWidgets                   # noqa: F401  before the application is made
    from PyQt6.QtCore import QEventLoop, QTimer
    temp_db()
    app = qapp()                                      # noqa: F841  kept: Qt ends with it
    from src.app import MainWindow
    from src.scene3d_window import open_3d_view

    def wait(ms):
        loop = QEventLoop(); QTimer.singleShot(ms, loop.quit); loop.exec()

    def ask(call, seconds=60):
        got, loop = [], QEventLoop()
        call(lambda r: (got.append(r), loop.quit()))
        QTimer.singleShot(seconds * 1000, loop.quit); loop.exec()
        return got[0] if got else None

    out, began = Path(a.out), time.monotonic()
    out.mkdir(parents=True, exist_ok=True)
    main_window = MainWindow()
    wait(4000)                                        # the map's page, as a person would have waited
    main_window._load_from_path(a.design)
    window = open_3d_view(main_window)
    window.resize(1100, 700)
    view = window.viewer
    js = lambda code: ask(lambda done: view.page().runJavaScript(code, done))      # noqa: E731

    def ready():
        while not js(READY):
            if time.monotonic() - began > 300:
                print("the 3D page is not ready:", js("(document.body.innerText || '').slice(0, 300)"))
                return False
            wait(500)
        return True

    if not ready():
        return 1
    view.set_quality(a.detail)
    wait(3000)
    if not ready():
        return 1
    print(main_window.windowTitle(), "|", len(main_window._placed_plants), "plants")
    for name in filter(None, a.views.split(",")):
        view.show_view(name)
        wait(2500)                                    # the loop chooses what is near enough to be drawn whole
        url = js(FRAME)
        if url and "," in url:
            (out / f"{name}.jpg").write_bytes(base64.b64decode(url.split(",", 1)[1]))
            print("kept", out / f"{name}.jpg")
    said = json.loads(js(SAYS) or "{}")
    print(json.dumps(said, indent=1))
    print(f"{time.monotonic() - began:.0f} s")
    sys.stdout.flush()
    os._exit(1 if said.get("failed") or said.get("error") or not said else 0)


if __name__ == "__main__":
    sys.exit(main())
