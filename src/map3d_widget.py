"""
src/map3d_widget.py — Map3DWidget, the embedded 3D viewport.

A ``QWebEngineView`` that mirrors ``src/map_widget.MapWidget`` for 3D. It
shows the built-in viewer ``html/scene3d.html`` (V1.62), a self-contained
three.js scene that renders the *design itself*: terrain, extruded
buildings/footprints, instanced plant archetypes on the growth timeline,
boundary, structures, and a sun-driven shadow light. (Until V3.91 it first
looked for a separately built viewer in ``web3d/dist/``; nobody built it, and
it had none of the editing, walking or flight, so the lookup went.)

The page registers guarded hooks (``window.permaSetSun``,
``window.permaSetPlants``, ``window.permaSetScene`` and the rest), driven from
Python via ``src/map3d_js`` builders. The widget re-pushes the
last scene on ``loadFinished`` so a push that raced the page load is never
lost (the ``&&`` guards silently drop early calls).
"""

from __future__ import annotations

import os
from datetime import datetime

from PyQt6.QtCore import QObject, Qt, QUrl, pyqtSignal, pyqtSlot
from PyQt6.QtWebChannel import QWebChannel
from PyQt6.QtWebEngineWidgets import QWebEngineView

from src import map3d_js
# Qt's qwebchannel.js for the page; in web_page since V4.40, the map needing
# it too (and still named here, where the 3D's tests look for it).
from src.web_page import inject_channel_script


class Scene3DBridge(QObject):
    """JS → Python for the built-in viewer (V2.43).

    The 3D viewer had no channel until now, and that was deliberate: the
    inspect dossier is pre-pushed so a click costs no round trip. Editing the
    scene needs the other direction, so this mirrors the long-proven bridge in
    ``src/map_widget.MapBridge`` rather than inventing a second mechanism (a
    ``runJavaScript`` poll was the alternative and would have been a poll).

    Three signals, deliberately dumb — the viewer reports *what happened
    where*, in scene metres, and every decision about it is made in Python.
    ``src/reference_edit.py`` turns the coordinates into a placement; the
    project dict keeps its single write path.
    """

    #: (x_east_m, y_north_m, plant_id, common_name)
    plant_requested = pyqtSignal(float, float, int, str)
    #: (x_east_m, y_north_m)
    pull_requested = pyqtSignal(float, float)
    #: (kind, key) — kind is 'plant' (key is a plant id) or 'fauna' (a name).
    #: NOT named ``inspected``: QWebChannel exposes signals and slots in one
    #: namespace, and a signal sharing a slot's name shadows it on the JS side
    #: with a connect/disconnect object that is not callable. The viewer calls
    #: ``bridge.inspected(...)``, so that name has to belong to the slot.
    species_inspected = pyqtSignal(str, str)
    #: (scientific_or_common name) — the net (V2.44). Separate from
    #: ``species_inspected`` because *caught* and *walked past* are different
    #: claims about how well somebody knows a species, and the ledger stores
    #: which it was.
    species_caught = pyqtSignal(str)
    #: (name) — swung at, and missed because it was too far away (V2.46). The
    #: net in the walker's hand has a reach; a creature beyond it is a *miss*,
    #: not a catch, and the difference has to reach the user or the click just
    #: appears not to have worked.
    out_of_reach = pyqtSignal(str)
    #: (plant_id) — *Plant one* on an animal's card in the walk (V3.39): put
    #: that plant on the trowel. ``choosePlant`` is the slot, for the reason
    #: ``species_inspected`` is not named ``inspected``.
    plant_chosen = pyqtSignal(int)
    #: (paused) — Space in the Flyover (V3.99, F309): the window holds the
    #: storyboard while the viewer holds the orbit. ``flyoverPaused`` is the
    #: slot, for the reason ``species_inspected`` is not named ``inspected``.
    flyover_paused = pyqtSignal(bool)
    #: Tour the year's flyer has visited each kind in flower this month, or
    #: found none (V4.01, F319): the window moves the month on. ``tourNext``
    #: is the slot, for the reason ``species_inspected`` is not ``inspected``.
    tour_next = pyqtSignal()
    #: Esc in the picture, in Walk or Fly or during the Flyover (V4.03,
    #: F327): back to Look. ``backToLook`` is the slot, for the reason
    #: ``species_inspected`` is not named ``inspected``.
    back_to_look = pyqtSignal()
    #: A bench was clicked in Look (V4.98, F406; ``html/scene3d/20d-bench.js``):
    #: the Walk door is to be opened, and he is sitting on it. ``walkAsked`` is the slot.
    walk_asked = pyqtSignal()
    #: (shown) — *In this garden* was closed in the page, by its × (V4.06,
    #: F321): the 🌼 button follows. ``gardenShown`` is the slot, for the
    #: reason ``species_inspected`` is not named ``inspected``.
    garden_shown = pyqtSignal(bool)
    #: (month 1–12) — a month on a card or in *In this garden* was clicked
    #: (V4.08, F322): the window moves its own Season there, the record of
    #: the moment. ``monthChosen`` is the slot, for the reason
    #: ``species_inspected`` is not named ``inspected``.
    month_chosen = pyqtSignal(int)
    #: (shown) — the field journal was closed in the page, by its × (V4.13,
    #: F329): the 📓 button follows. ``journalShown`` is the slot.
    journal_shown = pyqtSignal(bool)
    #: ("hold" or "stop") — the player in the picture, by its buttons, Space or
    #: Esc (V5.43, F284; ``src/scene3d_play_flow.py``). ``playAsked`` is the slot.
    play_asked = pyqtSignal(str)
    #: The scene last handed over is on the screen (V4.86, F396): what follows
    #: a picture may be worked out (``src/scene3d_settle_flow.py``).
    #: ``sceneShown`` is the slot.
    scene_shown = pyqtSignal()
    #: (room) — a scene handed over ahead of its time is ready, and what there
    #: is room for beside it (V4.86, F396; ``src/scene3d_ahead_flow.py``): 2,
    #: whatever is next; 1, another year of the month that stands, which has the
    #: same pictures; 0, nothing. ``sceneForeseen`` is the slot.
    scene_foreseen = pyqtSignal(int)
    #: The page could not fetch the scene it was told of (V4.88, F397): it is
    #: to be sent whole. ``sceneMissed`` is the slot.
    scene_missed = pyqtSignal()

    @pyqtSlot(float, float, int, str)
    def plantAt(self, x: float, y: float, plant_id: int, common_name: str):
        self.plant_requested.emit(x, y, plant_id, common_name)

    @pyqtSlot(int)
    def choosePlant(self, plant_id: int):
        self.plant_chosen.emit(plant_id)

    @pyqtSlot(str)
    def caught(self, name: str):
        self.species_caught.emit(name)

    @pyqtSlot(float, float)
    def pullAt(self, x: float, y: float):
        self.pull_requested.emit(x, y)

    @pyqtSlot(str, str)
    def inspected(self, kind: str, key: str):
        self.species_inspected.emit(kind, key)

    @pyqtSlot(str)
    def outOfReach(self, name: str):
        self.out_of_reach.emit(name)

    @pyqtSlot(bool)
    def flyoverPaused(self, paused: bool):
        self.flyover_paused.emit(bool(paused))

    @pyqtSlot()
    def tourNext(self):
        self.tour_next.emit()

    @pyqtSlot()
    def backToLook(self):
        self.back_to_look.emit()

    @pyqtSlot()
    def walkAsked(self):
        self.walk_asked.emit()

    @pyqtSlot(bool)
    def gardenShown(self, shown: bool):
        self.garden_shown.emit(bool(shown))

    @pyqtSlot(int)
    def monthChosen(self, month: int):
        self.month_chosen.emit(int(month))

    @pyqtSlot(bool)
    def journalShown(self, shown: bool):
        self.journal_shown.emit(bool(shown))

    @pyqtSlot(str)
    def playAsked(self, what: str):
        self.play_asked.emit(str(what))

    @pyqtSlot()
    def sceneShown(self):
        self.scene_shown.emit()

    @pyqtSlot(int)
    def sceneForeseen(self, room: int):
        self.scene_foreseen.emit(int(room))

    @pyqtSlot()
    def sceneMissed(self):
        self.scene_missed.emit()


def _repo_path(*parts) -> str:
    try:
        from src.resources import resource_path
        return resource_path(*parts)
    except Exception:
        return os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            *parts)


def builtin_viewer_path() -> str | None:
    """Path to the built-in three.js viewer (``html/scene3d.html``)."""
    p = _repo_path("html", "scene3d.html")
    return p if p and os.path.exists(p) else None


def graphics_query() -> str:
    """``?graphics=<mode>&os=<win|mac|linux>`` for the page (V3.84): which way
    it is being drawn, so its error screen offers the right next step, and a
    line said once when the last launch's choice was undone."""
    from src import graphics_flow
    return graphics_flow.query()


def memory_query() -> str:
    """``&memory=<gigabytes>`` for the page (V4.88, F397): how much it may
    keep of the months it has made is by the machine's (``28g-ahead.js``).
    Nothing where the system does not say, and then the browser's own guess."""
    from src import machine_memory
    has = machine_memory.gigabytes()
    return f"&memory={has:.1f}" if has else ""


def _where(made) -> tuple:
    """``(address, what it is of)`` of a scene that has been written out
    (``scene3d_make_flow.Made``), held for the page from now on; nothing of
    one that has not, or cannot be."""
    if made is None or not made.lines:
        return ()
    from src.web_assets import hold_text
    return hold_text(made.name, made.lines), made.of


class Map3DWidget(QWebEngineView):
    """Embedded 3D viewport: the built-in scene3d viewer. Sun and scene are
    driven via ``map3d_js``."""

    #: The page turned its detail down to keep moving (V3.84, F267): a
    #: window's Detail list follows it, without saving it as the choice.
    detail_lowered = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        # Route the viewer's JS console like the 2D map does (src/map_widget):
        # genuine errors go to stderr, but info/warnings go to the debug log
        # only — so benign three.js / ANGLE shader warnings (e.g. Windows'
        # "warning X3203: signed/unsigned mismatch, unsigned assumed") don't
        # clutter the terminal. Set before load() so early messages are caught.
        # On a profile of its own in the app, so that the programs a driver has
        # compiled are there at the next launch (V4.86, F396).
        from src import viewer_profile
        from src.map_widget import _LoggingPage
        self.setPage(viewer_profile.page(_LoggingPage, self))
        #: Its page's process has ended (out of memory, a driver): nothing
        #: shows here any more, and ``window_for`` makes another (V4.88).
        self.died = False
        self.page().renderProcessTerminated.connect(self._on_page_died)
        builtin = builtin_viewer_path()
        self._pending_js: list[str] = []
        self._loaded = False
        self.loadFinished.connect(self._on_load_finished)

        # JS → Python (V2.43). Wired before load() so the page cannot finish
        # loading ahead of it.
        self.bridge = Scene3DBridge(self)
        self._channel = QWebChannel(self.page())
        self._channel.registerObject("bridge", self.bridge)
        self.page().setWebChannel(self._channel)
        # Qt's qwebchannel.js, put in before the page's own scripts (V4.04).
        # The page is served over http://127.0.0.1, and a newer Qt WebEngine
        # (6.14; 6.11 still allowed it) refuses a remote page a qrc: script,
        # so the bridge never connected: Plant, Remove, the net and Esc did
        # nothing. Qt's advice for a page that is not local is to inject it.
        inject_channel_script(self.page())

        # No relaxation of local content (V4.40, F353): the viewer is an http
        # page of the loopback server, where they never applied, and the
        # yard scan's .ply they once served went in V3.22 (RM-2).

        from src.web_assets import _log as _wlog
        _wlog(f"Map3DWidget: builtin={builtin!r}")
        if builtin:
            # The built-in viewer is an ES-module app; serve it (and its vendored
            # three.js + Spark) over a localhost http:// origin so module loading
            # behaves like a normal web page — not subject to file:// origin
            # rules or the bundled Chromium version (see src/web_assets.py).
            from src.web_assets import builtin_viewer_url
            # ``threads``: its background threads load beside it (V4.86, F396).
            url = builtin_viewer_url() + graphics_query() + "&threads=1" + memory_query()
            _wlog(f"loading built-in viewer via {url}")
            self.load(QUrl(url))
            # A button on the page's error screen asks for another way to
            # draw by setting the page's title (V3.84, F267): the bridge is
            # not up when WebGL failed, and a title always arrives.
            self.titleChanged.connect(self._on_title)
        else:   # not shipped (a broken bundle): do not crash the window
            self.setHtml("<html><body style='background:#16201a;color:#90a4ae;"
                         "font-family:sans-serif'><p style='padding:2em'>"
                         "3D viewer assets missing (html/scene3d.html)."
                         "</p></body></html>")

    def _on_page_died(self, status, code):
        if status == self.page().RenderProcessTerminationStatus.NormalTerminationStatus:
            return
        self.died = True
        from src.log import get_logger
        get_logger("map3d_widget").error("the 3D view's page has ended: %s, code %s", status.name, code)

    def _on_title(self, title: str):
        from src import graphics_flow
        graphics_flow.on_page_title(self, title)

    def _on_load_finished(self, ok: bool):
        try:
            from src.web_assets import _log as _wlog
            _wlog(f"loadFinished(ok={ok}) url={self.url().toString()}")
        except Exception:
            pass
        self._loaded = True
        for js in self._pending_js:
            self.page().runJavaScript(js)
        self._pending_js = []

    def run_js(self, js: str):
        if not js:
            return
        if not self._loaded:
            # The page hasn't registered its hooks yet; the && guards would
            # silently drop this call. Queue and replay on loadFinished.
            self._pending_js.append(js)
            return
        self.page().runJavaScript(js)

    def apply_scene(self, scene: dict):
        """Push a full Scene JSON (``src.scene_contract.build_scene``), built
        before the call returns: a still, an edit's own window."""
        self.run_js(map3d_js.set_scene(scene))

    def offer_scene(self, scene: dict, made=None):
        """Hand over the scene the sliders ask for (V4.86, F396): shown as
        soon as it can be, and never before a newer one. ``made``, here and
        below, is where it has been written out (``scene3d_make_flow.Made``):
        the page is told where that lies, and fetches it (V4.88, F397)."""
        self.run_js(map3d_js.offer_scene(scene, *_where(made)))

    def move_light(self, light: dict):
        """Another hour of the scene that stands, or is on its way (V4.86)."""
        self.run_js(map3d_js.move_light(light))

    def foresee_scene(self, scene: dict, made=None):
        """Hand over a scene a slider could ask for next, to be made ready
        and not shown (V4.86, F396). ``bridge.scene_foreseen`` says when."""
        self.run_js(map3d_js.foresee_scene(scene, *_where(made)))

    def set_unseen(self, on: bool):
        """Nobody sees this view, and it is to make what it is given all the
        same (V4.88, F397, ``scene3d_early_flow``). Qt stops the clocks of a
        page whose window is not on the screen; this one is told that it is."""
        if on:
            self.page().setVisible(True)
        self.run_js(map3d_js.set_unseen(on))

    def snapshot(self, callback, *, px: int = 320, height: int = 0,
                 pixel_ratio: int = 0, mime: str = "", quality: float = 0.0):
        """Render the current scene to a data URL and hand it to ``callback``.

        Drives the sprite gallery's contact sheet at 320 px, and a picture of
        the view at print resolution (F69, F485) — ``pixel_ratio`` multiplies
        the drawing buffer, which is the only way to get a ~300 dpi page image
        out of a viewport-sized capture."""
        if not self._loaded:
            callback("")
            return
        self.page().runJavaScript(
            map3d_js.snapshot(px, height=height, pixel_ratio=pixel_ratio,
                              mime=mime, quality=quality), callback)

    def set_camera_preset(self, name: str):
        """Place the camera at a named preset ('overview' | 'orbit' | 'walk' |
        'sidewalk')."""
        self.run_js(map3d_js.set_camera_preset(name))

    def show_view(self, name: str, ease: bool = False):
        """Look from a named viewpoint: 'street' | 'house' | 'above' (V3.44);
        ``ease`` moves there rather than cutting (V3.99, a person's click)."""
        self.run_js(map3d_js.show_view(name, ease))

    def look_at_plant(self, target: dict, ease: bool = False):
        """Look at one plant and open its card (V4.22, F308)."""
        self.run_js(map3d_js.look_at_plant(target, ease))

    def reset_view(self, ease: bool = False):
        """Reset view: the whole yard, or the walker or flyer at their start."""
        self.run_js(map3d_js.reset_view(ease))

    def models_ready(self, callback):
        """Ask whether the baked GLB archetypes have loaded (``bool`` to
        ``callback``). Snapshotting before this is true captures the procedural
        fallback geometry instead of what the app actually draws."""
        if not self._loaded:
            callback(False)
            return
        self.page().runJavaScript(map3d_js.models_ready(), callback)

    def set_quality(self, level: int):
        """Set the viewer's geometry detail (0 Stylised · 1 Balanced · 2 Lifelike)."""
        self.run_js(map3d_js.set_quality(level))

    def set_bee_mode(self, on: bool, ease: bool = False):
        """Enter/leave the "fly as a bee" first-person mode (F37 increment 2).
        Entering takes the keyboard (V3.78, F282): the button pressed to start
        kept it, so WASD went to the toolbar until the view was clicked."""
        self.run_js(map3d_js.set_bee_mode(on, ease))
        if on:
            self.setFocus(Qt.FocusReason.OtherFocusReason)

    def set_bee_targets(self, plant_ids: list, bee_label: str = "",
                        kind: str = "bee", host_ids: list = None,
                        appearance: dict = None, feeds: bool = True):
        """Mark the chosen pollinator's plants so the fly-through beacons them
        (F37 increment 2). ``plant_ids`` are adult nectar plants; ``bee_label``
        names the creature in the HUD; ``kind`` picks the avatar
        (bee/butterfly/moth); ``host_ids`` are larval-host "nursery" markers;
        ``appearance`` styles the avatar to the species (V2.12); ``feeds`` is
        False for an adult known not to feed (V5.30)."""
        self.run_js(map3d_js.set_bee_targets(
            plant_ids, bee_label, kind, host_ids, appearance, feeds))

    def set_bee_lights(self, which: str):
        """Which of its flowers are lit: all, one of each kind, or none
        (V5.27, F565; ``src/scene3d_lights_flow.py``)."""
        self.run_js(map3d_js.set_bee_lights(which))

    def set_tour_plan(self, plan: dict):
        """Tell the fly view the tour's months and, for each, the plants that
        would flower for the creature (``src.scene3d_tour.plan``, V4.01)."""
        self.run_js(map3d_js.set_tour_plan(plan))

    def say(self, text: str):
        """Show a line in the 3D window for a few seconds (V4.01, F318)."""
        self.run_js(map3d_js.say(text))

    def set_door(self, name: str):
        """Tell the viewer which door is open, for Esc (V4.03, F327)."""
        self.run_js(map3d_js.set_door(name))

    def set_bee_tour(self, on: bool):
        """Toggle the fly-through's seasonal nectar tour (V2.12)."""
        self.run_js(map3d_js.set_bee_tour(on))

    def set_wildlife(self, creatures: list, summary: dict = None):
        """Populate the scene with ambient wildlife + an optional roster-headline
        support summary (V2.12/V2.13)."""
        self.run_js(map3d_js.set_wildlife(creatures, summary))

    def set_insects(self, on: bool):
        """Draw the insects, or leave them out (V5.22, F535)."""
        self.run_js(map3d_js.set_insects(on))

    def set_walk_mode(self, on: bool, ease: bool = False):
        """Enter/leave third-person "walk the garden" mode (V2.12); entering
        takes the keyboard, as the fly view does (V3.78); ``ease`` moves the
        camera back to the overview on leaving rather than cutting (V3.99)."""
        self.run_js(map3d_js.set_walk_mode(on, ease))
        if on:
            self.setFocus(Qt.FocusReason.OtherFocusReason)

    def set_edit_mode(self, mode: str, pick: dict = None):
        """Put the trowel in the user's hand — ``'plant'``, ``'pull'`` or
        ``''`` (V2.43). Answers on ``bridge.plant_requested`` /
        ``bridge.pull_requested``."""
        self.run_js(map3d_js.set_edit_mode(mode, pick))

    def set_cinematic(self, on: bool):
        """Toggle the cinematic flyover (V2.13)."""
        self.run_js(map3d_js.set_cinematic(on))

    def set_cinematic_caption(self, big: str, sub: str = ""):
        """Set the flyover's lower-third caption (V2.13)."""
        self.run_js(map3d_js.set_cinematic_caption(big, sub))

    def set_play(self, says: dict | None):
        """What is played through, for the player in the picture (V5.43)."""
        self.run_js(map3d_js.set_play(says))

    def next_caption(self, year: int, month: int, big: str, sub: str = ""):
        """The caption that goes up with that moment's picture (V5.13)."""
        self.run_js(map3d_js.next_caption(year, month, big, sub))

    def set_garden(self, block: dict):
        """*In this garden*'s month, pushed with each scene (V4.06, F321)."""
        self.run_js(map3d_js.set_garden(block))

    def show_garden(self, on: bool):
        """Open or close *In this garden*'s drawer (V4.06)."""
        self.run_js(map3d_js.show_garden(on))

    def set_journal(self, block: dict):
        """The field journal's content (V4.13, F329)."""
        self.run_js(map3d_js.set_journal(block))

    def show_journal(self, on: bool):
        """Open or close the field journal (V4.13)."""
        self.run_js(map3d_js.show_journal(on))

    def set_water(self, items: list):
        """Each downspout's water, for the rain moment (V4.15, F330)."""
        self.run_js(map3d_js.set_water(items))

    def show_rain(self, on: bool):
        """Start or stop the rain moment (V4.15)."""
        self.run_js(map3d_js.show_rain(on))

    def show_creature(self, name: str, plant_ids: list):
        """The creature's card, its plants lit on the ground (V4.06, YD17)."""
        self.run_js(map3d_js.show_creature(name, plant_ids))

    def set_dossier(self, dossier: dict, data: bytes = None):
        """Hand the viewer the click-to-inspect learning content (V2.29)."""
        from src import scene_text
        from src.web_assets import hold_text
        self.run_js(map3d_js.set_dossier(
            dossier, hold_text(scene_text.name(), data) if data else None))

    def set_wildlife_labels(self, on: bool):
        """Toggle the wildlife roster + always-on name labels (V2.13)."""
        self.run_js(map3d_js.set_wildlife_labels(on))

    def set_sun_for(self, lat: float, lng: float, when: datetime):
        """Point the 3D sun for a place/time (reuses ``src/solar`` via map3d_js)."""
        self.run_js(map3d_js.set_sun_for(lat, lng, when))

    def set_scene(self, placed_plants, year: int, get_plant=None):
        """Push per-plant 3D state for ``placed_plants`` at ``year`` to the scene,
        using the shared ``src/scene3d`` state so it matches the 2D timeline."""
        from src.scene3d import placed_plants_3d_state
        records = placed_plants_3d_state(placed_plants, year, get_plant=get_plant)
        self.run_js(map3d_js.set_plants(records))
