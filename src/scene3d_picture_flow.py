"""
scene3d_picture_flow.py — the 3D view as a picture to keep (F485, V5.13;
docs/plans/V5.13-a-use-test-and-the-rain.md).

Design principle P13 (a native planting has to be loved to survive) — see
docs/DESIGN_PHILOSOPHY.md.

Look's *Save a picture › This view…* saves what is in the window: the moment its
lists say, from where the person has put themselves, in the window's own shape,
and none of the words that lie over it. Nothing is asked but where to put it. The
last one saved is in the plan that is printed next (F123).

Until V5.13 a box offered "moments and viewpoints" out of the docent's script.
The script was asked for in the wrong way, its error was swallowed, and since
V2.33 the box had held one line on every design there was: "The design at year 8
— year 8, July, overview". Nothing led to a picture of what one was looking at.

**A picture is of what was asked for**, whether or not it stands yet: the page
puts a scene it has been offered in first (``permaSnapshot``). What it cannot do
is draw before it has loaded, or a scene still being made beside the window, and
Share opens the window afresh; :func:`when_it_stands` waits for those.
"""

from __future__ import annotations

import base64
import os
from typing import Callable

from src import presentation_still as ps
from src import scene3d_make_flow as make_flow
from src import scene3d_play_flow as play_flow
from src import scene3d_stops as stops

#: How often to look whether the view is there, in ms, and how many times: a
#: first yard takes a minute where there is no graphics card. After that it is
#: taken as it is.
LOOK_MS, LOOKS = 200, 600

#: Said over the picture when Share has opened the window.
FIND = "Find the view you like, then press 🖼 Save a picture."


def _later(ms: int, fn) -> None:
    """One name, so that a test runs the chain without an event loop
    (``before_after_flow._later`` says why)."""
    from PyQt6.QtCore import QTimer
    QTimer.singleShot(ms, fn)


def _stands(win) -> bool:
    """Whether the picture is of the design at the moment the lists say."""
    return (win.viewer._loaded and not win._page_busy
            and win._maker.shown == make_flow.moment_of(win))


def when_it_stands(win, then: Callable) -> None:
    """Call ``then`` when the picture is what it says it is, its models too.
    Whoever asks last is the one that is answered; nobody is, once the window
    has been closed."""
    win._picture_run = run = getattr(win, "_picture_run", 0) + 1
    _look(win, run, LOOKS, then)


def _look(win, run: int, left: int, then: Callable) -> None:
    if win._picture_run != run or not win.isVisible():
        return

    def got(there) -> None:
        if win._picture_run != run:
            return
        if there or left <= 0:
            then()
        else:
            _later(LOOK_MS, lambda: _look(win, run, left - 1, then))

    if left > 0 and not _stands(win):
        got(False)
    else:
        win.viewer.models_ready(got)


def find_a_view(win) -> None:
    """From Share: the window is open, and the view is the person's to find."""
    from src import scene3d_doors_flow as doors_flow
    doors_flow.back_to_look(win)
    when_it_stands(win, lambda: _say(win, FIND))


def save_view(win) -> None:
    """*This view…*: ask where to put it, and put it there."""
    from src import export_place
    play_flow.rest(win)                   # the one that is seen, and not where the years have got to since
    words = stops.moment_words(*make_flow.moment_of(win))
    path = export_place.ask(
        win, "Save this view", export_place.file_name(
            win._main._project, words[:1].lower() + words[1:], ".png"),
        "PNG image (*.png)", ".png")
    if path:
        _say(win, "Saving the picture…")
        when_it_stands(win, lambda: _take(win, path))


def _take(win, path: str) -> None:
    caption = stops.moment_words(*make_flow.moment_of(win)) + "."
    width, height = ps.view_size(win.viewer.width(), win.viewer.height())

    def done(url) -> None:
        name = os.path.basename(path)
        if not url:
            _say(win, "The picture could not be drawn. Try again when the "
                      "view has come up.")
        elif not write(url, path):
            _say(win, f"“{name}” could not be written there. Try another "
                      "folder.")
        else:
            keep(win._main, path, caption)
            _say(win, f"Saved as “{name}”. The plan you print next will "
                      "have it too.")

    win.viewer.snapshot(done, px=width, height=height,
                        pixel_ratio=ps.PRINT_PIXEL_RATIO, mime="image/png",
                        quality=1.0)


def _say(win, text: str) -> None:
    from src import scene3d_edit_flow as edit_flow
    edit_flow._say(win, text)


def write(url: str, path: str) -> bool:
    """A ``data:image/...;base64,`` URL as a file. False if it is none, or
    cannot be written."""
    if not url or "," not in url:
        return False
    try:
        with open(path, "wb") as fh:
            fh.write(base64.b64decode(url.split(",", 1)[1]))
        return True
    except (OSError, ValueError):
        return False


def keep(main, path: str, caption: str) -> bool:
    """Hold the last picture on the main window, as ``(pixmap, caption)``, for
    the printed plan (F123, ``print_flow``). False when the file will not
    load."""
    from PyQt6.QtGui import QPixmap
    pixmap = QPixmap(path)
    if pixmap.isNull():
        return False
    main._presentation_still = (pixmap, caption.strip())
    return True
