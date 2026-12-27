"""
src/scene3d_window.py — the "3D Preview" window (V1.62).

Hosts a :class:`src.map3d_widget.Map3DWidget` with the controls that make
the 3D view useful for lawn-to-habitat persuasion:

  * **three doors (V4.03, F327; ``src/scene3d_doors_flow.py``):** *Look*
    (the three viewpoints, Reset view, the Flyover, *Save a picture*),
    *Walk* (*Look closer*, Plant, Remove, the Net) and *Fly*
    (the creature, from a dozen of the design's own visitors, *Tour its
    year*, *Show its plants*), each showing only its own tools, the same
    with Advanced tools on or off;
  * in every door's first row, *When*, *Season* and *Time of day* as lists
    of named stops (V3.44, F261); it opens on the fifth summer, in July,
    mid-afternoon, from the street (``src/scene3d_stops.py``); and 🌼 *In
    this garden*, what the moment holds (V4.06, F321;
    ``src/scene3d_garden_flow.py``);
  * behind ⚙, a growth-timeline year slider, month + hour sliders driving
    the shadow-casting sun (same ``src/solar`` path as the 2D shade engine,
    so the two always agree), and Detail. The sliders are the one record of
    the moment; the lists set them and follow them;
  * since V3.08 no Refresh button: the window follows the design, rebuilding
    once edits pause (``src/follow_design.py``, F89).

The scene itself comes from :func:`src.scene_contract.build_scene` — the
window owns no geometry. Terrain is fetched cache-first on a worker
QThread (``zoning.scene_elevation_grid``: since V4.26 the fine heights, out
to the trees and buildings round the outline) and the scene is re-pushed
when it lands, so opening the window never blocks the UI on the network.
It is fetched again when the design no longer fits the ground held
(``zoning.ground_wanted``): another design opened, or a scan farther out.

``open_3d_view(main)`` is the entry point the View menu uses; it keeps a
singleton window on ``main._scene3d_window`` (no new MainWindow method —
the architecture guard's method ceiling stays meaningful).
"""

from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt, QThread, QSettings, QTimer
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QComboBox, QLabel, QPushButton, QSlider, QVBoxLayout, QWidget,
)

from src.map3d_widget import Map3DWidget
from src.scene3d_workers import (PhotoWarmWorker as _PhotoWarmWorker,
                                 TerrainWorker as _TerrainWorker)
from src.scene3d_slider_marks import TimeMarks, marked
from src.branding import APP_NAME

# V2.44: these three live in src/scene3d_toolbar.py, which both 3D windows
# build controls from, so the numbers and labels have one home
# (tests/test_viewer_controls.py). V3.44: the moment is that toolbar's WHEN
# group, and since V4.03 the Look door's viewpoints are its VIEWPOINTS
# group (VIEWS without its Walk, which is a door now). The fine sliders are still built
# here, because a dozen places read `self._year` / `_month` / `_hour`
# (`_when`, `_push_scene`, the Flyover, the stills, before_after_flow) and
# they are the one record of the moment; the named lists set and follow them.
from src.scene3d_toolbar import (
    DETAIL_KEY as _DETAIL_KEY,
    DETAIL_LABELS as _DETAIL_LABELS,
    Scene3DToolBar, WHEN as _WHEN, VIEWPOINTS as _VIEWPOINTS,
)
from src import catalogue_reads
from src import scene_text
from src import scene3d_creatures as creatures
from src import scene3d_stops as stops
from src import time_track, window_place
from src.step_slider import StepSlider
# V4.03 (F327): the three doors (Look, Walk, Fly) over the viewer, and the
# short list of creatures the Fly door offers.
from src import scene3d_doors_flow as doors_flow
from src import scene3d_creature_list as creature_list
# V2.46: plant / remove / net in the design itself. The buttons, the mode and
# the bridge slots all live there, so this window gains one layout call.
from src import scene3d_edit_flow as edit_flow
from src import scene3d_tour_flow as tour_flow
from src import scene3d_ahead_flow as ahead_flow
from src import scene3d_garden_flow as garden_flow
from src import scene3d_rain_flow as rain_flow
from src import scene3d_make_flow as make_flow
from src import scene3d_settle_flow as settle_flow

#: While a slider moves, at most one scene push in this many milliseconds;
#: the last value always lands (V3.44: a drag of Year was up to 25 pushes).
PUSH_EVERY_MS = 80

_MONTH_FULL = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]


def _save_data_url(url: str, path: str) -> bool:
    """Write a ``data:image/...;base64,`` URL to disk. False if there isn't one."""
    import base64
    if not url or "," not in url:
        return False
    try:
        with open(path, "wb") as fh:
            fh.write(base64.b64decode(url.split(",", 1)[1]))
        return True
    except (OSError, ValueError):
        return False


def keep_still(main, path: str, spec: dict) -> bool:
    """Hold the last presentation still on the main window, as ``(pixmap,
    caption)``, for the PDF export (F123). False when the file will not load."""
    from PyQt6.QtGui import QPixmap
    pixmap = QPixmap(path)
    if pixmap.isNull():
        return False
    caption = (spec.get("caption") or spec.get("title") or "").strip()
    main._presentation_still = (pixmap, caption)
    return True


class Scene3DWindow(QWidget):
    """3D preview of the current design (growth year + sun controls)."""

    def __init__(self, main):
        super().__init__(None)   # top-level window
        self._main = main
        self._elevation = None
        #: The box the ground held was read over, the one being read, and
        #: whether the last read came back (``zoning.scene_box``, V4.26).
        self._terrain_box = self._fetch_box = None
        self._fetch_ok = False
        #: Whether it was read off this computer alone, before the window was
        #: opened (V4.88, ``scene3d_early_flow``): opening it asks in full.
        self._ground_early = False
        self._thread = None
        self._worker = None
        self._photo_thread = None
        self._photo_worker = None
        #: The scene that stands (``make_flow.standing``, ``brief``; ``_scene``).
        self._standing = None
        #: The shade simulation, kept between pushes (build_scene's ``memo``).
        self._memo: dict = {}
        #: The cards and what they were built from (``walk_cards.key``, V4.23).
        self._dossier: dict = {}
        self._cards_key = None
        self._cards_kept: dict = {}         # walk_cards.kept (V4.38, F340)
        #: The catalogue's answers for the creatures and In this garden,
        #: asked once while the same kinds stand (V4.45, F383).
        self._reads = catalogue_reads.Reads()
        #: The design the opening view was last shown for (its scene origin).
        self._shown_origin = None
        self._creature_chosen = False     # the person picked one themselves
        self._push_waiting = False
        self._push_timer = QTimer(self)
        self._push_timer.setSingleShot(True)
        self._push_timer.setInterval(PUSH_EVERY_MS)
        self._push_timer.timeout.connect(self._on_push_interval)
        self.setWindowTitle(f"{APP_NAME}: 3D Preview")
        window_place.fit(self, 960, 700)
        # The app's dark surface (F209, V3.08): a top-level window inherits
        # nothing from the main window's stylesheet.
        from src.ui_style import WINDOW_STYLE
        self.setStyleSheet(WINDOW_STYLE)

        self.viewer = Map3DWidget(self)
        make_flow.attach(self)        # the sliders' scenes, beside the window (V4.86, F396)
        settle_flow.attach(self)      # what follows the picture (V4.86, F396)
        ahead_flow.attach(self)       # and what is next, while it rests (F340)

        # V4.11 (F324, F325): the Year slider is planting summer to Fully
        # grown, left to right, and the months are as wide as what flowers in
        # them in this design (src/time_track.py); value() and setValue()
        # still speak in years and months.
        self._year = StepSlider(time_track.YEAR_TRACK, stops.OPENING["year"])
        self._year_lbl = QLabel()
        self._year.stepped.connect(self._on_controls_changed)

        self._month = StepSlider(time_track.month_track({}), stops.OPENING["month"])
        self._month_lbl = QLabel()          # shows the current month name
        self._month_ids = None              # the kinds its track was laid for
        self._pushed_year = None            # the year of the last scene pushed
        self._hour = QSlider(Qt.Orientation.Horizontal)
        # Full 24 h so you can drag into night — a moonlit scene with moths & bats
        # instead of the day's bees & butterflies (V2.12).
        self._hour.setRange(0, 23)
        self._hour.setValue(stops.OPENING["hour"])
        self._sun_lbl = QLabel()
        self._month.stepped.connect(self._on_controls_changed)
        self._hour.valueChanged.connect(self._on_controls_changed)

        self._year.setToolTip("Watch the design grow — drag to a future year")
        self._month.setToolTip("Season — shifts foliage colour and the sun")
        self._hour.setToolTip(
            "Time of day — drives the sun; drag past dusk for a moonlit night "
            "(moths, bats and glowing blooms)")
        for slider, name in ((self._year, "Year"),
                             (self._month, "Time of year"),
                             (self._hour, "Time of day")):
            slider.setAccessibleName(name)
        # Marks under each, and the moment over the handle while it is
        # dragged (V3.99, F315): when the sun is up here follows the month.
        self._marks = TimeMarks(self._year, self._month, self._hour)

        # The moment as named stops (V3.44), in every door's first row, and
        # where to look from, in the Look door's (V4.03). The sliders above
        # stay the record of the moment (a dozen places read them); the lists
        # set them and follow them.
        self.when_bar = Scene3DToolBar(
            self, groups=(_WHEN,), year=self._year.value(),
            month=self._month.value(), hour=self._hour.value())
        self.when_bar.year_changed.connect(self._year.setValue)
        self.when_bar.month_changed.connect(self._month.setValue)
        self.when_bar.hour_changed.connect(self._hour.setValue)
        self.view_bar = Scene3DToolBar(self, groups=(_VIEWPOINTS,))
        self.view_bar.view_requested.connect(self._show_view)
        # A person's click moves the camera rather than cutting (V3.99, F309).
        self.view_bar.reset_view.connect(
            lambda: self.viewer.reset_view(ease=True))

        # Detail / quality — lower it if the 3D view is sluggish on this machine
        # (drives window.permaOfferQuality in the viewer). Shared with the gallery.
        self._detail = QComboBox()
        self._detail.addItems(_DETAIL_LABELS)
        self._detail.setToolTip(
            "Stylised — faceted low-poly plants: a clear diagram of the "
            "planting, and by far the fastest\n"
            "Balanced — the built-in geometry\n"
            "Lifelike — the full modelled library: real leaves, bark grain "
            "and each plant's own shape")
        self._detail.setCurrentIndex(
            max(0, min(2, int(QSettings().value(_DETAIL_KEY, 1)))))
        self._detail.currentIndexChanged.connect(self._on_detail)
        from src.graphics_flow import follow_detail      # V3.84, F267
        follow_detail(self.viewer, self._detail)

        # A render you can put in a proposal (F69), and before / after / in
        # five years (F76): the Look door's *Save a picture* menu (V4.03).
        self._still_btn = QAction("🖼 Presentation still…", self)
        self._still_btn.setToolTip(
            "Render this design at print resolution — pick the moment and the "
            "viewpoint, and save an image for a proposal or a printout")
        self._still_btn.triggered.connect(self._on_presentation_still)
        self._ba_btn = QAction("⏳ Before / after…", self)
        self._ba_btn.setToolTip(
            "Render your yard now, at year 1 and at year 5 as one page — "
            "included in the next PDF you export")
        self._ba_btn.triggered.connect(self._on_before_after)

        # The two modes that take the camera (V4.03): the Walk and Fly doors
        # turn them on (src/scene3d_doors_flow.py), and the handlers below
        # listen to them, as they listened to the old buttons.
        self._walking = QAction(self)
        self._walking.setCheckable(True)
        self._walking.toggled.connect(self._on_walk)
        # "Fly as a pollinator": a first-person fly-through (F37; butterflies
        # and moths V2.12) as a native bee, butterfly or moth whose nectar
        # plants glow (bloom-gated), a butterfly's caterpillar hosts green.
        self._flying = QAction(self)
        self._flying.setCheckable(True)
        self._flying.toggled.connect(self._on_bee_mode)
        # Which one: the Fly door's *As:* list, a dozen of the design's own
        # visitors and then all of them (V4.03, src/scene3d_creature_list.py).
        self._bee_combo = QComboBox()
        self._bee_combo.setToolTip(
            "Choose the bee, butterfly or moth to fly as: first the ones "
            "recorded near your yard that your plants are food for, the "
            "ones on the most of your plants first, then all of them")
        self._bee_combo.setAccessibleName("Fly as")
        self._bee_combo.setMinimumHeight(24)
        self._creature_rows = creatures.rows()
        self._bee_combo.currentIndexChanged.connect(self._on_bee_target_changed)
        self._bee_combo.activated.connect(self._on_creature_activated)

        # "Tour its year": hop flower to flower while the season advances
        # under you (V2.12), each kind in flower before the month moves on
        # (V4.01, F319).
        self._tour_btn = QPushButton("🌸 Tour its year")
        self._tour_btn.setCheckable(True)
        self._tour_btn.setToolTip(
            "Fly a hands-free tour of this creature's months: it visits one "
            "flower of each kind in bloom, then moves to the next month, and "
            "says when a month has nothing for it. Toggle off to take back the "
            "controls.")
        self._tour_btn.toggled.connect(self._on_tour)
        self._tour_months: list = []          # flight months of the current creature
        self._tour_timer = None

        # "Show its plants": the creature's card, with the plants in THIS
        # design it uses lit on the ground (V4.06, the owner's YD17). Until
        # then a spotlight with a label over each plant and one of it touring
        # them, drawn for the overview, which lifted the camera out of the
        # flight; the lights are seen from the air, so the flight goes on.
        self._spot_btn = QPushButton("✨ Show its plants")
        self._spot_btn.setToolTip(
            "Open this creature's card and light its plants in your design, "
            "a ring on the ground round each; the flight goes on")
        self._spot_btn.clicked.connect(
            lambda _c=False: garden_flow.show_its_plants(self))

        # "Flyover" — a hands-free cinematic tour that grows the design, cycles
        # the seasons, and dips into night, while the camera slowly orbits: the
        # lawn-to-habitat pitch in ~60 s (V2.13).
        self._fly_btn = QPushButton("🎬 Flyover")
        self._fly_btn.setCheckable(True)
        self._fly_btn.setToolTip(
            "Play a cinematic tour: watch the design grow year by year, the "
            "seasons turn, a summer shower run off the roof (when the house "
            "has downspouts), and night fall — with the camera orbiting. "
            "Toggle off to take back the controls.")
        self._fly_btn.toggled.connect(self._on_flyover)
        self._fly_timer = None
        self._fly_frames: list = []
        self._fly_idx = 0
        # Space in the picture pauses the Flyover (V3.99, F309): the viewer
        # holds its orbit and says so, and the storyboard waits here.
        self.viewer.bridge.flyover_paused.connect(self._on_flyover_paused)
        # The tour's flyer asks for the next month when it has visited each
        # kind in flower (V4.01, F319).
        self.viewer.bridge.tour_next.connect(self._on_tour_next)

        # *Who's here* (the roster and a label over every creature, V2.13)
        # went in V4.06: 🌼 *In this garden* lists who is out in every door,
        # and names a creature while its row is hovered (the owner's YD17).

        self._last_origin = None

        # V3.05: the sliders need room (at 1148 px they were once 15 px wide,
        # a handle that read as a checkbox). Since V4.03 they are the ⚙ row's,
        # for everyone (the owner's YD14), with Detail.
        for slider in (self._year, self._month, self._hour):
            slider.setMinimumWidth(110)
        fine = [(QLabel("Year:"), marked(self._year, self._marks.year),
                 self._year_lbl, 2),
                (QLabel("Time of year:"),
                 marked(self._month, self._marks.month), self._month_lbl, 1),
                (QLabel("Time of day:"), marked(self._hour, self._marks.hour),
                 self._sun_lbl, 1),
                (QLabel("Detail:"), self._detail, None, 0)]

        # The strip (V4.03, F327): three doors, the moment and ⚙, and the
        # open door's own tools. The trowel, the net and Look closer are the
        # Walk door's (src/scene3d_edit_flow.py: a design edit goes on the undo
        # stack, redraws the map and counts toward the score); the window is
        # the same with Advanced tools on or off (the owner's YD12).
        self.doors = doors_flow.build(self, fine)
        garden_flow.wire(self)

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        root.addWidget(self.doors)
        root.addWidget(self.viewer, 1)

        creature_list.fill(self)
        self._update_labels()
        self._editable = edit_flow.connect_bridge(self)
        # Esc in the picture: back to Look (V4.03); a bench clicked in it: Walk (V4.98).
        self.viewer.bridge.back_to_look.connect(
            lambda: doors_flow.back_to_look(self))
        self.viewer.bridge.walk_asked.connect(lambda: doors_flow.enter(self, "walk"))

    def _show_view(self, key: str) -> None:
        """Look from a named viewpoint (``scene3d_stops.VIEWS``), in the Look
        door: a walk, a flight and the Flyover own the camera, so each is
        left first."""
        doors_flow.enter(self, "look")
        if self._fly_btn.isChecked():
            self._fly_btn.setChecked(False)
        self.viewer.show_view(key, ease=True)

    def _current_plant_pick(self) -> dict | None:
        """What the Plants panel has selected, as ``{plant_id, common_name}``.

        Deliberately the *same* selection the map's "Place" button uses rather
        than a second species combo in this window: picking a plant in one
        place and planting it in another is one decision, and two pickers that
        can disagree is how a user ends up planting something they did not
        choose.
        """
        # Plant one, from a month with nothing here for a creature (V4.09,
        # F335): the plant it put on the trowel, until the trowel goes down.
        if getattr(self, "_trowel_pick", None):
            return dict(self._trowel_pick)
        try:
            sel = self._main.plant_panel.selected_plant()
        except Exception:      # noqa: BLE001
            return None
        if not sel or not sel.get("id"):
            return None
        return {"plant_id": int(sel["id"]),
                "common_name": sel.get("common_name") or "plant"}

    # ── scene plumbing ────────────────────────────────────────────────────

    def _when(self) -> datetime:
        return datetime(2025, self._month.value(), 21, self._hour.value(), 0)

    def _update_labels(self):
        y = self._year.value()
        self._year_lbl.setText("fully grown" if y == 0 else f"year {y}")
        self._month_lbl.setText(_MONTH_FULL[self._month.value() - 1])
        self._sun_lbl.setText(f"{self._hour.value()}:00")
        self._marks.place(self._last_origin, self._month.value())
        # The named stops say what the sliders say, whoever moved them.
        self.when_bar.set_time(year=y, month=self._month.value(),
                               hour=self._hour.value(), quiet=True)
        edit_flow.refresh_hint(self)

    @property
    def _scene(self):
        """The scene that stands, all of it, for whoever lists what is in it."""
        return make_flow.standing(self)

    @_scene.setter
    def _scene(self, scene) -> None:
        self._standing = scene

    def _lay_month_track(self, ids: tuple) -> None:
        """The Time of year slider's months as wide as what flowers in them
        in this design (F325): laid again only when the kinds placed (``ids``,
        ``make_flow.Made.kinds``) change, every placed one counted whether or
        not it stands this year, so the track does not shift as the Year
        slider moves."""
        if ids == self._month_ids:
            return
        self._month_ids = ids
        self._month.set_track(time_track.month_track(time_track.in_flower(ids)))
        self._marks.month.update()

    def _push_scene(self, *, now: bool = False):
        """The design as it is now, at the moment the sliders say, built here
        and at once (``scene3d_make_flow.push``); with ``now``, by the page at
        once too, for a still, which places its camera in it. The sliders have
        a way that does not hold the window: ``make_flow.slide``."""
        self._push_waiting = False
        make_flow.push(self, now=now)

    def _cards_for(self, scene: dict, *, again: bool = False) -> tuple:
        """Click-to-inspect content (V2.29): the sourced ecology behind every
        species on screen, pushed so a click opens a card with no round trip.
        ``(work, then)``: what is worked out beside the window, and what is
        done with it here (``scene3d_make_flow``, V4.86).

        Built again only when what the cards read changes (``walk_cards.key``:
        the place and the plants standing) or ``again`` (a photo came), and
        not for one of the last few keys (``walk_cards.kept``, V4.38). Until
        V4.23 they were built with every scene, the Season and Time sliders'
        ticks too, which change no card: about two thirds of a tick; until
        V4.45 with every year. The viewer marks the year and the month on an
        open card itself (10-inspect.js)."""
        was, store = self._cards_key, self._cards_kept

        def work():
            from src import walk_cards       # one card for both windows (V3.39)
            key = walk_cards.key(scene)
            if key == was and not again:
                return ()
            if again:
                store.clear()                # a photo came: any card may show it
            cards = walk_cards.kept(         # the last few years' (F340)
                store, key, lambda: walk_cards.build(scene, plant_would=True))
            return key, cards, scene_text.cards(cards)

        def then(got):
            if got is None:            # the card is a read nicety
                self._dossier, self._cards_key = {}, None
                self.viewer.set_dossier({})
            elif got:
                key, self._dossier, data = got
                # An empty build (a failure reads as one) is tried again next push.
                self._cards_key = key if self._dossier else None
                self.viewer.set_dossier(self._dossier, data)   # kept for Fly as… (V4.18)
        return work, then

    def _on_new_design(self, scene: dict) -> None:
        """The first scene of a design (the window just opened, or another
        design was): the opening view (D5: from the street, or from the house
        when the house hides the planting from the street), unless a walk, a
        flight or the Flyover owns the camera. The creature the Fly door
        starts on follows in ``creature_list.fill_for`` (``settle_flow``)."""
        if not any(c.isChecked() for c in
                   (self._walking, self._flying, self._fly_btn)):
            from src.scene_views import opening_view
            self.viewer.show_view(opening_view(scene.get("views")))

    def _on_creature_activated(self, index: int) -> None:
        """The person picked from the list: their creature from now on, kept
        through edits and other designs, or *More…*, every one of them."""
        creature_list.on_activated(self, index)

    # ── the presentation still (F69) ────────────────────────────────────────

    def _on_presentation_still(self):
        """Render the design at print resolution and save it.

        The stills come from the docent script, so the choices on offer are the
        ones the app already knows how to narrate — "the design at year 12, in
        August, from the sidewalk" — rather than a bare year/month/camera form.
        """
        from PyQt6.QtWidgets import QFileDialog, QInputDialog
        from src import presentation_still as ps

        stills = ps.presentation_stills(self._main._project)
        cover = ps.cover_still(self._main._project)
        options, specs = [], []
        for st in ([cover] if cover else []) + stills:
            label = (f"{st['title']} — year {st['year']}, "
                     f"{_MONTH_FULL[st['month'] - 1]}, {st['camera']}")
            if label in options:
                continue
            options.append(label)
            specs.append(st)
        if not options:
            return
        choice, ok = QInputDialog.getItem(
            self, "Presentation still", "Moment and viewpoint:",
            options, 0, False)
        if not ok:
            return
        spec = specs[options.index(choice)]
        path, _ = QFileDialog.getSaveFileName(
            self, "Save presentation still",
            f"design-year{spec['year']}.png", "PNG image (*.png)")
        if not path:
            return
        self._render_still(spec, path)

    def _on_before_after(self):
        """Before / after / in five years (F76) — see before_after_flow."""
        from src import before_after_flow
        return before_after_flow.on_before_after(self)

    def _render_still(self, spec, path):
        """Set the scene to the still's moment, then capture it.

        Two QTimer hops rather than one call: the sliders have to re-push the
        scene and the camera preset has to land in the viewer before the
        renderer is asked for a frame, and the bridge is one-directional so
        there is nothing to await. The sprite gallery's contact sheet chains
        the same way.
        """
        from PyQt6.QtCore import QTimer
        from src import presentation_still as ps
        req = ps.render_request(spec)
        for widget, value in ((self._year, spec["year"]),
                              (self._month, spec["month"])):
            widget.blockSignals(True)
            widget.setValue(value)
            widget.blockSignals(False)
        self._update_labels()
        self._push_scene(now=True)
        self.viewer.set_camera_preset(req["camera"])

        def _capture():
            def _done(url):
                if _save_data_url(url, path):
                    # Kept for the printed plan (F123, V3.05): the PDF has
                    # drawn a still page since F69, and nothing ever handed
                    # it one. Kept the way before_after_flow keeps F76's.
                    keep_still(self._main, path, spec)
                    self._main.statusBar().showMessage(
                        f"Presentation still saved to {path}; the plan you "
                        "print next will include it", 6000)
                else:
                    self._main.statusBar().showMessage(
                        "Could not render the still — let the 3D view finish "
                        "loading and try again.", 6000)
            self.viewer.snapshot(_done, px=req["width"], height=req["height"],
                                 pixel_ratio=req["pixel_ratio"],
                                 mime="image/png", quality=1.0)

        QTimer.singleShot(450, _capture)

    def _on_controls_changed(self, *_):
        """A slider moved. The labels follow at once; the scene is asked for
        at once too (``make_flow.slide``) unless one was in the last
        ``PUSH_EVERY_MS``, in which case that interval's end asks for whatever
        the sliders say by then."""
        self._update_labels()
        if self._push_timer.isActive():
            self._push_waiting = True
            return
        make_flow.slide(self)
        self._push_timer.start()

    def _on_push_interval(self):
        """From a timer, so nothing may escape (an exception out of a Qt slot
        ends the process: ``follow_design._rebuild``)."""
        if not self._push_waiting:
            return
        self._push_waiting = False
        try:
            make_flow.slide(self)
            self._push_timer.start()
        except Exception:                                  # noqa: BLE001
            pass

    def _on_detail(self, level: int):
        """Detail combo → viewer quality. The viewer makes the scene again at
        the new density itself, beside the one that stands (V4.90)."""
        QSettings().setValue(_DETAIL_KEY, int(level))
        self.viewer.set_quality(level)
        make_flow.another_detail(self)

    # ── "Fly as a pollinator" (F37 increment 2; butterflies/moths V2.12) ──
    # The list is the Fly door's short one since V4.03
    # (src/scene3d_creature_list.py); the door is the verb.

    def _current_creature(self):
        """The chosen creature dict, or None (an empty list)."""
        settle_flow.finish(self)            # of this scene, not the last one
        return creature_list.current(self)

    def _push_targets(self):
        """Push the selected creature's plant selections + avatar kind to the
        viewer, and remember its flight months for the seasonal tour."""
        creature = self._current_creature()
        self._tour_months = []
        if creature is None:
            self.viewer.set_bee_targets([], "", "bee", [])
            return
        fid, kind, name = creature["fid"], creature["kind"], creature["name"]
        nectar_ids: list = []
        host_ids: list = []
        flight: list = []
        appearance = None
        try:
            if creature["taxon"] == "bee":
                from src.bee_habitat import (target_plant_ids_for_bee,
                                             flight_months_for_bee)
                nectar_ids = target_plant_ids_for_bee(fid)
                flight = flight_months_for_bee(fid)
            else:
                from src.lep_habitat import (nectar_plant_ids_for_lep,
                                             larval_host_ids_for_lep,
                                             flight_months_for_lep)
                nectar_ids = nectar_plant_ids_for_lep(fid)
                host_ids = larval_host_ids_for_lep(fid)
                flight = flight_months_for_lep(fid)
            from src.scene_wildlife import appearance_for_fauna
            appearance = appearance_for_fauna(fid)   # style the avatar to species
        except Exception:      # noqa: BLE001
            nectar_ids, host_ids = [], []
        self.viewer.set_bee_targets(nectar_ids, name, kind, host_ids, appearance)
        # The tour's months, and what would flower in each (V4.01, F319).
        tour_flow.push_plan(self, nectar_ids, flight)

    def _on_bee_mode(self, on: bool):
        """The first-person flight (the Fly door, ``self._flying``). Pushes
        the current creature's target plants before entering so the beacons
        are ready; the walk and the Flyover give way."""
        if on:
            for mode in (self._walking, self._fly_btn):
                if mode.isChecked():
                    mode.setChecked(False)
            self._push_targets()
        else:
            # Leaving fly mode also ends any running tour.
            if self._tour_btn.isChecked():
                self._tour_btn.setChecked(False)
        self.viewer.set_bee_mode(on, ease=True)

    def _on_walk(self, on: bool):
        """The third-person walk (the Walk door, ``self._walking``).
        Exclusive with the flight and the Flyover."""
        if on:
            for mode in (self._flying, self._fly_btn):
                if mode.isChecked():
                    mode.setChecked(False)
        self.viewer.set_walk_mode(on, ease=True)
        # Leaving the walk puts the trowel and the net down (V4.03).
        edit_flow.set_walking(self, on)

    def _on_bee_target_changed(self, *_):
        if creature_list.on_index_changed(self):
            return                      # *More…* is not a creature
        creature = self._current_creature()
        self.doors.set_fly_kind((creature or {}).get("kind", "bee"))
        creature_list.show_photo(self)
        if self._flying.isChecked():
            self._push_targets()

    # ── Seasonal "Tour the year" (V2.12) ──────────────────────────────────

    # The viewer paces the tour since V4.01 (F319): it asks for the next month
    # when it has visited each kind in flower. The glue is scene3d_tour_flow.
    def _on_tour(self, on: bool):
        tour_flow.on_tour(self, on)

    def _on_tour_next(self):
        tour_flow.on_next(self)

    def _advance_tour_month(self):
        tour_flow.advance(self)

    # ── Cinematic "Flyover" (V2.13) ───────────────────────────────────────

    def _on_flyover(self, on: bool):
        """Start/stop the cinematic flyover. Turns off the interactive modes,
        enables the viewer's auto-orbit, and steps the storyboard on a timer."""
        from PyQt6.QtCore import QTimer
        if on:
            for mode in (self._flying, self._walking):
                if mode.isChecked():
                    mode.setChecked(False)
            self.viewer.set_cinematic(True)
            # The Flyover is the presentation mode (V4.18, F308): the strip
            # goes, the picture has the window and the keys, and carries
            # its own way out (Esc, or the letterbox's Leave).
            self.doors.setVisible(False)
            self.viewer.setFocus()
            # A shower after the seasons when there is roof water to show
            # (V4.16: a beat of the tour, never a button of its own).
            self._fly_frames = stops.flyover_storyboard(
                rain=rain_flow.has_downspouts(self))
            self._fly_idx = 0
            if self._fly_timer is None:
                self._fly_timer = QTimer(self)
                self._fly_timer.timeout.connect(self._advance_flyover)
            self._advance_flyover()               # show the first beat at once
            self._fly_timer.start(2200)
        else:
            if self._fly_timer is not None:
                self._fly_timer.stop()
            self.viewer.set_cinematic(False)
            self.viewer.show_rain(False)
            self.doors.setVisible(True)

    def _on_flyover_paused(self, paused: bool):
        """Hold or go on with the Flyover's storyboard (Space in the picture).
        A pause after the Flyover was switched off changes nothing."""
        if self._fly_timer is None or not self._fly_btn.isChecked():
            return
        if paused:
            self._fly_timer.stop()
        else:
            self._fly_timer.start(2200)

    def _advance_flyover(self):
        """Apply the next storyboard keyframe (looping), pushing the scene once
        and updating the caption."""
        if not self._fly_frames:
            return
        year, month, hour, big, sub = self._fly_frames[self._fly_idx]
        self._fly_idx = (self._fly_idx + 1) % len(self._fly_frames)
        # Set all three sliders without three separate scene pushes.
        for w, v in ((self._year, year), (self._month, month), (self._hour, hour)):
            w.blockSignals(True); w.setValue(v); w.blockSignals(False)
        self._update_labels()
        self.viewer.set_cinematic_caption(big, sub)
        make_flow.slide(self)
        # The shower is held while it falls; every other beat is 2.2 s.
        rain = (year, month, hour, big, sub) == stops.RAIN_BEAT
        if rain:                     # (after its scene: another month ends a shower)
            make_flow.after(self, lambda: rain_flow.play(self))
        if self._fly_timer is not None and self._fly_timer.isActive():
            self._fly_timer.setInterval(stops.RAIN_HOLD_MS if rain else 2200)

    def follow_design(self):
        """The design changed (``src/follow_design.py``): rebuild the scene,
        as the retired Refresh button did, without warming the photo cache
        again for every edit."""
        self._start_terrain_fetch()     # first: it may let go of the ground
        make_flow.changed(self)

    def refresh(self):
        """Re-read the live project (and read the ground, when the one held
        does not reach the design)."""
        if self._unseen:                # what was made ready is asked for now (V4.88)
            self._unseen = False
            self.viewer.set_unseen(False)
        # Apply the saved detail level before the first scene push so the
        # initial build honours it (queued until the viewer's JS is ready).
        self.viewer.set_quality(self._detail.currentIndex())
        self._cards_key = None        # opened again: the cards afresh (V4.23)
        self._cards_kept.clear()
        self._reads = catalogue_reads.Reads()       # and the catalogue (V4.45)
        self._start_terrain_fetch()     # first: it may let go of the ground
        self._photos_wanted = True      # after the picture (settle_flow)
        self._push_scene()

    # ── terrain (cache-first, off-thread) ─────────────────────────────────

    def _boundary_latlng(self, project=None):
        from src.scene_contract import _boundary_ring
        return _boundary_ring(project or self._main._project)

    def _site_config(self, project=None) -> dict:
        return ((project or self._main._project).get("properties", {})
                or {}).get("site_config", {}) or {}

    def _ground_to_read(self, again: bool = False, project=None):
        """What the ground is to be read for (``zoning.scene_elevation_grid``'s
        three), when the one held does not reach all of the design
        (``zoning.ground_wanted``, V4.26): on opening, after another design is
        opened, after a scan brings in trees farther out. Another place's
        ground is let go at once: flat until its own comes. ``again``: though
        it reaches. ``project``: of another design than the open one."""
        boundary = self._boundary_latlng(project)
        site_config = self._site_config(project)
        if not boundary and site_config.get("latitude") is None:
            self._elevation = self._terrain_box = None    # (another design's: V4.88)
            return None    # nowhere to fetch terrain for
        from src import zoning
        around = zoning.scene_points(project or self._main._project)
        wanted = zoning.ground_wanted(self._terrain_box, boundary,
                                      site_config, around)
        if wanted is None and again:
            wanted = self._terrain_box, True
        if wanted is None:
            return None    # the ground held reaches all of it
        self._fetch_box, keep = wanted
        if not keep:
            self._elevation = self._terrain_box = None
        return boundary, site_config, around

    def _start_terrain_fetch(self):
        """Read the ground, if there is any to read (:meth:`_ground_to_read`)."""
        if self._thread is not None:
            return    # one at a time; its end asks again (_cleanup_thread)
        where, self._ground_early = self._ground_to_read(self._ground_early), False
        if where is None:
            return
        self._thread = QThread(self)
        self._worker = _TerrainWorker(*where)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.done.connect(self._on_terrain_done)
        self._worker.done.connect(self._thread.quit)
        self._thread.finished.connect(self._cleanup_thread)
        self._thread.start()

    def _on_terrain_done(self, elevation):
        self._fetch_ok = bool(elevation)
        if elevation:
            self._terrain_box = self._fetch_box
            if elevation != self._elevation:    # (what this computer had of it is mostly all of it: V4.88)
                self._elevation = elevation
                if self.isVisible():            # (closed meanwhile: it is there for the next opening)
                    make_flow.changed(self)

    # ── species photos (cache warm, off-thread) ───────────────────────────────

    def _start_photo_warm(self):
        """Warm the whole catalogue's photos in the background.

        The dossier only ever sends photos that are already cached (it must not
        block a push), so without this the first click on a species shows no
        photo and the second one does. Runs once per window; failures are silent.
        """
        if self._photo_thread is not None:
            return
        self._photo_thread = QThread(self)
        self._photo_worker = _PhotoWarmWorker()
        self._photo_worker.moveToThread(self._photo_thread)
        self._photo_thread.started.connect(self._photo_worker.run)
        self._photo_worker.batch.connect(self._on_photos_warmed)
        self._photo_worker.done.connect(self._photo_thread.quit)
        self._photo_thread.finished.connect(self._cleanup_photo_thread)
        self._photo_thread.start()

    def _on_photos_warmed(self):
        """Re-push the dossier so photos that just landed show on the next
        click (and in *Fly as…*'s card, which reads ``_dossier``: V4.23)."""
        scene = getattr(self, "_scene", None)
        if scene:
            self._maker.beside(make_flow.FOLLOWS, "photos", *self._cards_for(scene, again=True))

    def _cleanup_photo_thread(self):
        if self._photo_thread is not None:
            self._photo_thread.deleteLater()
        self._photo_thread = None
        self._photo_worker = None

    def _cleanup_thread(self):
        if self._thread is not None:
            self._thread.deleteLater()
        self._thread = None
        self._worker = None
        # The design may have moved on while its ground was read (V4.26):
        # another design opened, a scan farther out. Not once closed, and
        # not after a read that failed (offline): the next edit asks again,
        # as before, where asking here would ask again at once, for ever.
        if self._fetch_ok and self.isVisible():
            held = self._elevation
            self._start_terrain_fetch()
            if self._elevation is not held:
                make_flow.changed(self)

    def closeEvent(self, event):
        self._push_timer.stop()
        make_flow.stop(self)
        settle_flow.stop(self)
        ahead_flow.stop(self)
        if self._tour_timer is not None:
            self._tour_timer.stop()
        # The Flyover ends with the window (V4.23): its own handler stops the
        # storyboard, takes the letterbox and the rain down and brings the
        # strip back. Stopping the timer alone left the window, which is kept
        # and shown again, frozen on one caption with no buttons.
        if self._fly_btn.isChecked():
            self._fly_btn.setChecked(False)
        if self._fly_timer is not None:
            self._fly_timer.stop()
        t = self._thread
        if t is not None and t.isRunning():
            t.quit()
            t.wait(2000)
        # The warmer sleeps between requests on a cancellable wait, so this
        # returns promptly rather than blocking on an in-flight download.
        if self._photo_worker is not None:
            self._photo_worker.cancel()
        pt = self._photo_thread
        if pt is not None and pt.isRunning():
            pt.quit()
            pt.wait(3000)
        super().closeEvent(event)


def window_for(main) -> Scene3DWindow:
    """The singleton 3D preview of ``main``'s design, made if there is none
    and not shown: :func:`open_3d_view` shows it as a window, and
    ``scene3d_dock`` beside the map (V4.04)."""
    win = getattr(main, "_scene3d_window", None)
    if getattr(getattr(win, "viewer", None), "died", False) and not win.isVisible():
        win.close()                          # its page has ended, and would show nothing (V4.88)
        win.deleteLater()
        win = None
    if win is None:
        win = Scene3DWindow(main)
        main._scene3d_window = win
        from src import follow_design        # the map's shade year (V3.81)
        follow_design.watch_3d_year(main, win)
        from src import scene3d_early_flow   # who opens it, and how it ends (V4.88)
        scene3d_early_flow.watch(main, win)
    return win


def open_3d_view(main, view: str = "", *,
                 chosen: bool = True) -> Scene3DWindow:
    """Show (or raise) the singleton 3D preview for ``main``'s design, where
    it is: in its own window, or beside the map.

    ``view`` is a named viewpoint to show (``scene3d_stops.VIEWS``): the
    Overview's street item asks for the street. Without one the camera goes
    to the plant whose page is open over the map (V4.22,
    ``scene3d_chosen``), and with none a window already open keeps the camera
    where the person left it. ``chosen=False`` is for a caller that places
    the camera itself, Share's still and before/after (V4.23)."""
    win = window_for(main)
    win.show()
    win.raise_()
    win.activateWindow()
    win.refresh()
    if view:
        win._show_view(view)
    elif chosen:   # the plant whose page is open over the map (V4.22, F308)
        from src import scene3d_chosen
        scene3d_chosen.look(main, win)
    return win

