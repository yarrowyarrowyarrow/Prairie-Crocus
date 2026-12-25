"""
src/scene3d_early_flow.py — the 3D view, begun before it is asked for (V4.88,
F397).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The owner, 24 December 2026: *"It takes 20 s from when I click the 3d preview
button for the image to actually load"*. Hardly any of that work needs the
click. The page has to load, the graphics driver to compile its programs, and
the design's plants to be made, and the design has been on the map for a while
by then. So for somebody who uses the 3D view it is done while they are at the
map: its window and page are made behind the start screen, with the design they
looked at in it last, and a design that is opened, or was edited and has rested,
has its picture made ready. The click finds it there, or on its way, and then it
goes on at its full pace. (The one behind the start screen is a guess, and a good
one: *Continue* is that screen's first row. Another design has at least its page
and its programs there, and every kind of plant the two have in common.)

**It is for the click, and nobody is to notice it:**

* only for somebody who uses the 3D view (it was opened in this sitting or one
  of the :data:`SITTINGS` before), on a computer with the memory for it and with
  a graphics card that is known to have drawn it (:func:`may`);
* never while a mouse button is held or a dialog is up, and never while the 3D
  window is open, which follows the design by itself (``follow_design``);
* the scene is made beside the window's thread (``scene3d_make_flow.ready``), and
  the page works in small steps, on fewer threads and with less for the card at a
  time (``html/scene3d/28h-quick.js``, ``permaUnseen``). When the picture is there
  the page is told that it is hidden, and does nothing;
* **nothing is asked of the network** (``http_utils.from_this_computer``): the
  ground is what was read of it before, and flat where it never was. The click
  asks for it, as it always did; so it does for the plants' photographs;
* what only somebody who looks at it needs is left until they do: the cards, the
  lists, the months either side.

**It is never why the app does not start, or ends.** Before the window is made,
and before each picture is, a mark is left in the settings (:data:`MARK_KEY`), and
taken away when it is there, when the window is opened, and when the app is closed.
A launch that finds it knows how the last one ended, and begins nothing until the
person has opened the 3D view themselves and seen it. A page that ends on its own
ends this for the sitting, and the click makes a new one
(``scene3d_window.window_for``).

Only ``main.py`` installs it, so no test and no script has a window it did not
ask for.
"""

from __future__ import annotations

import os
import time

from PyQt6.QtCore import QObject, QSettings, Qt, QTimer
from PyQt6.QtWidgets import QApplication

from src import graphics_mode, machine_memory
from src.log import get_logger

_log = get_logger("scene3d_early_flow")

#: One letter for each of the last sittings, this one last: ``y`` where the 3D
#: view was opened. And how many before this one are asked.
SITTINGS_KEY = "viewer3d/sittings"
SITTINGS = 3
#: :data:`BEGUN` while one is being made; :data:`OFF` after a launch that ended
#: with it so.
MARK_KEY = "viewer3d/early"
BEGUN, OFF = "begun", "off"
#: The file of the design that was last looked at in 3D.
LAST_KEY = "viewer3d/last"

#: The memory it needs, in gigabytes, and what a design of more than
#: :data:`MANY` plants needs. (The example park's page, of 2,147, holds 1.5.)
MEMORY, MANY, MEMORY_FOR_MANY = 8, 800, 16

#: How long after the app's start the window is made; after a design is opened,
#: its picture begun; after the last edit; and until it is tried again while a
#: hand or a dialog is in the way. In ms.
START_MS, OPEN_MS, EDIT_MS, AGAIN_MS = 1500, 600, 7000, 500
#: How long a page with nothing in it yet has to show that it does no harm.
PAGE_MS = 15000
#: One that takes longer than this is no help, in seconds.
LIMIT_S = 120


def _text(settings, key: str) -> str:
    return str(settings.value(key, "") or "")


def may(settings) -> bool:
    """Whether the 3D view is begun early on this computer, for this person."""
    drawn_by = _text(settings, graphics_mode.RENDERER_KEY)
    return ("y" in _text(settings, SITTINGS_KEY)
            and _text(settings, MARK_KEY) != OFF
            and bool(drawn_by) and not graphics_mode.is_software(drawn_by)
            and graphics_mode.mode_of(settings) != graphics_mode.SOFTWARE
            and machine_memory.at_least(MEMORY))


def launched(settings) -> None:
    """A sitting begins."""
    from src.scene3d_toolbar import DETAIL_KEY
    if _text(settings, MARK_KEY) == BEGUN:
        _log.warning("the app ended while a 3D view nobody had asked for was being made: "
                     "none is, until one has been opened")
        settings.setValue(MARK_KEY, OFF)
    # (Before this was written down: somebody who has chosen its detail uses it.)
    before = _text(settings, SITTINGS_KEY) or ("y" if settings.contains(DETAIL_KEY) else "")
    settings.setValue(SITTINGS_KEY, (before + "n")[-1 - SITTINGS:])


def opened(settings, path=None) -> None:
    """The person has the 3D view on the screen, and its yard in it: the design
    in the file ``path``, where it is in one."""
    settings.setValue(SITTINGS_KEY, _text(settings, SITTINGS_KEY)[:-1] + "y")
    settings.setValue(MARK_KEY, "")
    if path:
        settings.setValue(LAST_KEY, str(path))


def likely(settings) -> str:
    """The file of the design that will be opened next, most likely: the last one
    looked at in 3D, or else the one *Continue* opens. "" where neither is
    there any more."""
    from src import saves
    path = _text(settings, LAST_KEY)
    return path if path and os.path.isfile(path) else saves.last_design()


def install(main, app, settings=None) -> None:
    """From ``main.py``, when the main window is made."""
    settings = settings if settings is not None else QSettings()
    launched(settings)
    main._early_3d = Early(main, settings)
    app.aboutToQuit.connect(main._early_3d.end)
    main._early_3d.poke(START_MS)


def watch(main, win) -> None:
    """The main window's 3D window was made, whoever asked for it."""
    early = getattr(main, "_early_3d", None)
    if early is not None:
        win.viewer.bridge.scene_shown.connect(lambda: early.shown(win))
        win.viewer.page().renderProcessTerminated.connect(lambda *_: early.died(win))


def _plants(project) -> int:
    return sum(1 for f in (project or {}).get("features") or []
               if (f.get("properties") or {}).get("element_type") == "plant")


def _room_for(project) -> bool:
    return machine_memory.at_least(MEMORY_FOR_MANY if _plants(project) > MANY else MEMORY)


def _in_the_way(main) -> bool:
    """Whether a hand is on something, or a dialog is up. (The start screen is
    one: it is up before there is a main window to be in the way of.)"""
    return QApplication.mouseButtons() != Qt.MouseButton.NoButton or (main.isVisible() and (
        QApplication.activeModalWidget() or QApplication.activePopupWidget()) is not None)


class Early(QObject):
    """What is made ready for one main window."""

    def __init__(self, main, settings):
        super().__init__(main)
        self._main, self._settings = main, settings
        self._design = self._path = None  # the one there was at the last word, to tell another from an edit; and its file
        self._opening = False             # what is waited for is another one
        self._guessed = False             # one was made ready before any was open
        self._since = None                # when the one being made was begun
        self._turn = 0                    # which that is
        self._seen = None                 # the design that was looked at last
        self._over = False                # nothing more in this sitting
        self._rest, self._limit = QTimer(self), QTimer(self)
        for timer, what in ((self._rest, self._go), (self._limit, self._too_long)):
            timer.setSingleShot(True)
            timer.timeout.connect(what)

    # ── when ───────────────────────────────────────────────────────────────

    def poke(self, ms: int = 0) -> None:
        """The design is another one, or was edited. (Of what opening one brings
        with it, each has its word a moment after the last.)"""
        design = getattr(self._main, "_project", None)
        self._opening = design is not self._design or (self._opening and self._rest.isActive())
        if design is not self._design:
            self._design, self._path = design, getattr(self._main, "_project_path", None)
        if not self._over:
            self._rest.start(ms or (OPEN_MS if self._opening else EDIT_MS))

    def _go(self) -> None:
        """From a timer, so nothing may escape."""
        try:
            if self._over or not may(self._settings):
                return
            win = getattr(self._main, "_scene3d_window", None)
            if win is not None and win.isVisible():
                return
            if _in_the_way(self._main):
                self._rest.start(AGAIN_MS)
                return
            from src.scene3d_window import window_for
            if win is None:
                self._mark()              # (a graphics driver that cannot have it would end the app here)
                QTimer.singleShot(PAGE_MS, self._page_is_well)
            win, project = window_for(self._main), self._main._project
            if _plants(project):
                if _room_for(project):
                    self._begin(win, project)
            elif not self._guessed and not self._main.isVisible():
                self._guess(win)
        except Exception:                                  # noqa: BLE001
            _log.exception("a 3D view before it was asked for")
            self.end(over=True)

    # ── how ────────────────────────────────────────────────────────────────

    def _guess(self, win) -> None:
        """The start screen is up, and no design is open yet."""
        from src import scene3d_make_flow as make_flow
        self._guessed, path, turn = True, likely(self._settings), self._turn
        if not path:
            return

        def work():
            from src.project import load_project
            return load_project(path)

        def then(project) -> None:
            if project and turn == self._turn and not self._over and not win.isVisible() \
                    and not _plants(self._main._project) and _plants(project) and _room_for(project):
                self._begin(win, project)
        win._maker.beside(make_flow.AHEAD, "guess", work, then)

    def _begin(self, win, project) -> None:
        from src import scene3d_make_flow as make_flow
        self._turn += 1
        turn, self._since = self._turn, time.monotonic()
        self._mark()
        self._limit.start(LIMIT_S * 1000)
        win._unseen = True
        win.viewer.set_unseen(True)
        win.viewer.set_quality(win._detail.currentIndex())
        where = win._ground_to_read(project=project)
        if where is None:
            make_flow.ready(win, project)
            return

        def work():
            from src import http_utils, zoning
            with http_utils.from_this_computer():
                return zoning.scene_elevation_grid(*where)

        def then(elevation) -> None:
            if turn != self._turn or not win._unseen:
                return                    # (opened meanwhile, it reads its own)
            if elevation:
                win._elevation, win._terrain_box, win._ground_early = elevation, win._fetch_box, True
            make_flow.ready(win, project)
        win._maker.beside(make_flow.ASKED, "ground", work, then)

    def shown(self, win) -> None:
        """The page's word that the last scene it was given is drawn."""
        if win.isVisible():
            if self._seen is not self._main._project:
                self._seen = self._main._project
                opened(self._settings, getattr(self._main, "_project_path", None) or self._path)
            self._done()
        elif self._since is not None:
            _log.info("a 3D view was made ready in %.1f s, before it was asked for", time.monotonic() - self._since)
            self._done()
            win.viewer.page().setVisible(False)

    def _mark(self) -> None:
        self._settings.setValue(MARK_KEY, BEGUN)
        self._settings.sync()             # (it is for a launch that does not end as it should)

    def _page_is_well(self) -> None:
        if self._since is None:
            self._done()

    def _done(self) -> None:
        self._limit.stop()
        self._since = None
        if _text(self._settings, MARK_KEY) == BEGUN:
            self._settings.setValue(MARK_KEY, "")

    def _too_long(self) -> None:
        win = getattr(self._main, "_scene3d_window", None)
        if win is None or win.isVisible():
            return                        # somebody looks at it by now
        _log.warning("a 3D view was not ready after %d s, and nobody had asked for it", LIMIT_S)
        self.end(over=True)
        win.viewer.page().setVisible(False)

    def died(self, win) -> None:
        """Its page has ended: by itself, or with the window."""
        if win.viewer.died:
            if self._since is not None:
                self._settings.setValue(MARK_KEY, OFF)
            self.end(over=True)

    def end(self, *, over: bool = False) -> None:
        """No more: the app closes, or (``over``) not in this sitting."""
        self._rest.stop()
        self._over = self._over or over
        self._done()
