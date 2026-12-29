"""
analysis_panel.py — the Design tab's widget, and the builder of two Site pages.

Builds:
  A1: Sun Path / Shadow overlay   } Site › Sun & Shade and Site › Wind since
  A4: Wind / Windbreak effect     } V3.07 (src/side_panel_layout.py moves them)
  H1: Habitat (src/habitat_page.py since V5.03): the score and what is behind it
  Through the year: src/food_page.py, the Bees page, the Wildlife and Harvest
        calendars (V3.08) and This Month (V3.55) as one; Food until V3.55
The Design tab's other pages (Overview, Planted, Over time, Water) are built
by other panels and put in this strip by src/side_panel_layout.py. The Report
card was retired in V3.55 (F270).

(The Sector, Season and Forage tabs were retired in V2.25: sun and wind cover
the sector wedges' job, the season tile filter added no design value, and the
forage calendar is Design › Food's month by month (V3.08). The Field Study / Lessons /
Present teaching tabs moved to the top-level Learn tab — src/learn_panel.py.)
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QSpinBox,
    QFormLayout, QSlider, QCheckBox,
    QGroupBox, QFrame, QScrollArea,
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer

# One colour for the main action, the app's green, and grey for the rest
# (F209, V3.08): Sun & Shade's primary was orange, Wind's teal and blue.
from src.ui_style import BTN_PRIMARY, BTN_SECONDARY


class AnalysisPanel(QWidget):
    """Panel with analysis overlay controls (A1-A4)."""

    # A1: Sun path
    sun_path_requested = pyqtSignal(dict)   # {lat, lng, date_key, show_shadows}
    sun_path_cleared = pyqtSignal()
    sun_time_changed = pyqtSignal(int)      # minutes since midnight (V2.37 scrub)
    sun_redraw_requested = pyqtSignal(dict)  # redraw at the existing anchor

    # A1 (V2.38): the cast-shade half, moved here from SitePanel so one date
    # and one clock drive the arc and the shadows together.
    shade_requested = pyqtSignal(dict)    # {"when": (month, day, hour, minute)}
    shade_cleared   = pyqtSignal()
    shade_opacity   = pyqtSignal(float)   # 0..1, live slider
    shade_zones_requested = pyqtSignal()  # classify planting zones → tag cache
    add_casters_requested = pyqtSignal()  # the first line's link (V3.81)
    shade_zones_visible_changed = pyqtSignal(bool)  # show/hide the zone grid

    # A4: Wind/windbreak
    wind_requested = pyqtSignal(dict)   # {direction_from, speed_label, words}: the arrows
    wind_cleared = pyqtSignal()
    wind_data_requested = pyqtSignal()      # fetch real wind data for the site
    # Live wind-shadow overlay (V1.68).
    wind_shadow_toggled = pyqtSignal(bool)
    wind_angle_changed_live = pyqtSignal(int)   # dial scrub (JS-only redraw)
    wind_shadow_commit = pyqtSignal(int)        # dial released (Python merge)
    # Snow-catch microsites (Step 3): winter drifts in the lee of windbreaks.
    snow_catch_toggled = pyqtSignal(bool)

    # "What the bee sees" map overlay (F37 increment 3): the Bees tab asks the
    # 2D map to recolour by the selected bee's floral-resource value.
    bee_map_overlay_requested = pyqtSignal(dict)   # {"bee": name, "styles": {pid: fit}}
    bee_map_overlay_cleared = pyqtSignal()

    # F5: relationship web — a whole graph payload from
    # src.relationship_graph.build_relationship_graph, drawn by
    # html/map/07-network.js.
    relationship_overlay_requested = pyqtSignal(dict)
    relationship_overlay_cleared = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._placed_plants: list[dict] = []
        self._structures: list[dict] = []
        # Sun & Shade: the site's location, so the clock can span this site's
        # real daylight before anything has been drawn.
        self._sun_lat: float | None = None
        self._sun_lng: float | None = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(0)

        from src.ui_style import inner_tab_stylesheet
        from src.fill_tab_widget import FillTabWidget
        # Five sub-tabs on a narrow panel — opt into shrink-to-fit (with
        # elide) so labels compress instead of the strip clipping off-screen
        # (the Planning panel uses the same trick for its six tabs).
        self._tabs = FillTabWidget(allow_shrink=True)
        self._tabs.setDocumentMode(True)
        self._tabs.tabBar().setUsesScrollButtons(False)
        self._tabs.tabBar().setExpanding(True)
        self._tabs.tabBar().setElideMode(Qt.TextElideMode.ElideRight)
        # Tighter horizontal padding than the stock sub-tab style: six names in
        # a panel of 320 to 480 px. It is the least a name keeps, not what it
        # gets: the bar shares out whatever room is left (V5.09, F426).
        self._tabs.setStyleSheet(inner_tab_stylesheet()
                                 + "QTabBar::tab { padding: 4px 3px; }")

        self._build_sun_tab()
        # Manual contour drawing moved to Site → Slope analysis (it's
        # site-scale terrain analysis and lives next to the auto-contour
        # generator there).
        self._build_wind_tab()
        self._build_habitat_tab()
        # This Month went to Design › Through the year in V3.55 (F270): one
        # calendar, not two.
        # Field Study / Lessons / Present moved to the top-level Learn tab
        # (src/learn_panel.py, V2.25) — teaching tools, not analysis.
        self._build_food_tab()

        layout.addWidget(self._tabs)
        # V3.05: the score fills itself when its page is on screen and the
        # design changes; it had a Calculate button over an empty box, and a
        # result that went stale with the next edit (src/live_refresh.py).
        from src.live_refresh import LiveRefresh
        self._live = LiveRefresh(self, self._tabs,
                                 {self._habitat_page: self._habitat_page.refresh,
                                  self._food: self._food.refresh})

    # ═════════════════════════════════════════════════════════════════════════
    #  A1 — Sun Path / Shadow
    # ═════════════════════════════════════════════════════════════════════════

    def _build_sun_tab(self):
        """Sun & Shade — one date, one clock, both answers (V2.38).

        This was two tabs. Analysis → Sun Path drew the arc from its own date
        combo, after a button press and a map click. Site → Features & Shade
        cast the shadows from a *different* date combo and a different clock,
        one tab across. They were computing the same instant from the same
        ``solar`` module and could not be made to agree without setting both.
        Now the date and the time are asked once, and the answer is the sun
        where it is and the shadow it throws.

        The existing-features *import* stayed on the Site tab: entering what is
        already on the ground is data capture, not analysis, and folding the
        two together is what made "Features & Shade" two things under one
        label. V3.37 brought the features back as a list, at the owner's ask,
        closed until opened: which of them cast the shade, a tick each, and
        Scan this area to bring them in (src/shade_features.py). Since V3.81
        (F278) they are added on Placement › Yard › Already here, which the
        page's first line links to.
        """
        page = QScrollArea()
        page.setWidgetResizable(True)
        page.setFrameShape(QFrame.Shape.NoFrame)
        tab = QWidget()
        page.setWidget(tab)
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(8)

        # The first line says what casts the shade and links to where it is
        # added (V3.81, F278, the owner's D4): Placement › Yard › Already
        # here. Refreshed by update_caster_summary.
        self._caster_summary = QLabel("")
        self._caster_summary.setWordWrap(True)
        self._caster_summary.setTextFormat(Qt.TextFormat.RichText)
        self._caster_summary.setOpenExternalLinks(False)
        self._caster_summary.linkActivated.connect(
            lambda _href: self.add_casters_requested.emit())
        layout.addWidget(self._caster_summary)

        info = QLabel(
            "Pick a date and drag the clock: the sun moves, and the shadows "
            "with it."
        )
        info.setWordWrap(True)
        info.setStyleSheet("color: #90a4ae; font-size: 12px;")
        layout.addWidget(info)

        self._build_sun_when_group(layout)
        # The shade first (V3.14, the owner's ask): where the shadow falls is
        # what a planting decision needs; the arc is the explanation of it.
        self._build_shade_group(layout)
        self._build_sun_arc_group(layout)
        self._build_shade_zones_group(layout)
        # Wired last, in one place: every one of these handlers reads controls
        # from more than one group, so connecting inside a builder would make
        # the tab's construction order load-bearing.
        self._sun_date.currentIndexChanged.connect(self._on_sun_date_changed)
        self._sun_time_slider.valueChanged.connect(self._on_sun_time_scrubbed)
        self._sun_shadows.toggled.connect(self._on_sun_option_changed)
        self._sun_shadow_length.toggled.connect(self._on_sun_option_changed)
        # Bring the clock and the leaf-off note in line with the opening date
        # without emitting a redraw for an arc nobody has drawn yet.
        self._apply_date_to_controls()

        # Results area
        self._sun_info = QLabel("")
        self._sun_info.setWordWrap(True)
        self._sun_info.setStyleSheet("color: #ffcc80; font-size: 12px; padding: 4px;")
        layout.addWidget(self._sun_info)

        layout.addStretch()
        # Hosted by the Site tab since V3.07 (src/side_panel_layout.py); built
        # and run here, so nothing about how it works moved with it.
        self._sun_page = page
        self._tabs.addTab(page, "Sun && Shade")

    def _build_sun_when_group(self, layout):
        """The single date + single clock that drive both the arc and the shade."""
        from src import sun_shade

        box = QGroupBox("When")
        box.setStyleSheet(self._GROUP_STYLE)
        v = QVBoxLayout(box)
        v.setContentsMargins(6, 6, 6, 6)
        v.setSpacing(4)

        form = QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)

        self._sun_date = QComboBox()
        for label, data in sun_shade.date_choices():
            self._sun_date.addItem(label, data)
        # Open in the season the user is standing in — the Site panel's shade
        # combo already did this and the sun path did not, so the two disagreed
        # from the first frame.
        self._sun_date.setCurrentIndex(sun_shade.nearest_key_date_index())
        form.addRow("Date:", self._sun_date)

        # Time of day. This control existed before V2.37 as a three-position
        # morning/noon/evening slider that was connected to nothing and read by
        # nothing — a draggable control that did not do anything, which is worse
        # than not having one. It is now a real scrub in minutes, clamped to the
        # selected date's actual daylight, and it moves the sun, its shadow ray
        # and the cast shade together.
        self._sun_time_slider = QSlider(Qt.Orientation.Horizontal)
        self._sun_time_slider.setRange(*sun_shade.DEFAULT_WINDOW)
        self._sun_time_slider.setSingleStep(15)
        self._sun_time_slider.setPageStep(60)
        self._sun_time_slider.setValue(15 * 60)   # mid-afternoon: long, clearly
                                                  # directional shadows to start
        self._sun_time_slider.setToolTip(
            "Drag to move the sun along its arc and swing the shadows with it.\n"
            "Range is that date's sunrise to sunset.\n\n"
            "This is SUN time, not clock time: 12:00 is when the sun is "
            "highest.\nIn Alberta that lands about 1½ hours before noon on a "
            "summer clock\n(daylight saving plus the distance to the "
            "time-zone meridian).")
        self._sun_time_label = QLabel("Sun time  15:00")
        # addRow(label, field) does not link them (only addRow("text", field)
        # does), and the label carries the time too: name the slider itself.
        self._sun_time_slider.setAccessibleName("Sun time")
        form.addRow(self._sun_time_label, self._sun_time_slider)
        v.addLayout(form)

        # Two update rates, deliberately. The sun marker is JS-only over a
        # payload the map already holds, so it follows the drag at full rate.
        # The shade recompute re-runs an elevation grid plus a full polygon
        # pass on a worker thread, so it waits for the drag to settle.
        self._shade_scrub = QTimer(self)
        self._shade_scrub.setSingleShot(True)
        self._shade_scrub.setInterval(180)
        self._shade_scrub.timeout.connect(self._emit_shade_for_scrub)

        # Leaf-off honesty note (V2.13): shown for leaf-off dates so the
        # lighter shadows under tagged deciduous trees aren't read as a bug.
        self._shade_leafoff_note = QLabel(
            "🍂 Deciduous trees are shown leaf-off for this date — bare "
            "branches cast ~30% shade. Trees marked without a type still "
            "cast full shade.")
        self._shade_leafoff_note.setWordWrap(True)
        self._shade_leafoff_note.setStyleSheet("color: #90a4ae; font-size: 12px;")
        self._shade_leafoff_note.setVisible(False)
        v.addWidget(self._shade_leafoff_note)

        layout.addWidget(box)

    def _build_sun_arc_group(self, layout):
        """The sun's arc across the sky, drawn on the map."""
        box = QGroupBox("The sun's arc")
        box.setStyleSheet(self._GROUP_STYLE)
        v = QVBoxLayout(box)
        v.setContentsMargins(6, 6, 6, 6)
        v.setSpacing(4)

        form = QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)

        self._sun_shadows = QCheckBox("Show shadow direction arrows")
        self._sun_shadows.setChecked(True)
        form.addRow(self._sun_shadows)

        self._sun_shadow_length = QCheckBox("Show shadow length indicators")
        self._sun_shadow_length.setChecked(False)
        form.addRow(self._sun_shadow_length)

        arc_row = QHBoxLayout()
        arc_label = QLabel("Arc radius:")
        arc_row.addWidget(arc_label)
        self._sun_arc_radius = QSpinBox()
        arc_label.setBuddy(self._sun_arc_radius)
        self._sun_arc_radius.setRange(20, 500)
        self._sun_arc_radius.setValue(80)
        self._sun_arc_radius.setSuffix(" m")
        self._sun_arc_radius.setToolTip(
            "Minimum arc radius in metres. The arc auto-sizes to ~22% of the\n"
            "viewport so it's always legible — this value sets a lower bound."
        )
        arc_row.addWidget(self._sun_arc_radius)
        arc_row.addStretch()
        form.addRow(arc_row)
        v.addLayout(form)

        btn_row = QHBoxLayout()
        # V2.38: this used to read "Place Sun Path…" and mean it — the arc
        # would not draw until you had also found and clicked the right bit of
        # map. The centre is now the boundary centroid (or the site pin) unless
        # you say otherwise, so the common case costs one click instead of two
        # plus aim.
        btn_show = QPushButton("Show sun path")
        btn_show.setToolTip(
            "Draw the sun's arc centred on your property.\n"
            "Use 'Move…' to centre it somewhere specific instead.")
        # Secondary since V3.14: Show shade is the page's main action.
        btn_show.setStyleSheet(BTN_SECONDARY)
        btn_show.clicked.connect(self._on_show_sun_path)
        btn_row.addWidget(btn_show)

        btn_move = QPushButton("Move…")
        btn_move.setToolTip(
            "Click this, then click the map to centre the arc on a "
            "particular bed or tree.")
        btn_move.setStyleSheet(BTN_SECONDARY)
        btn_move.clicked.connect(self._on_move_sun_path)
        btn_row.addWidget(btn_move)

        btn_clear = QPushButton("Clear")
        btn_clear.setStyleSheet(BTN_SECONDARY)
        btn_clear.clicked.connect(self.sun_path_cleared.emit)
        btn_row.addWidget(btn_clear)
        v.addLayout(btn_row)

        layout.addWidget(box)
        # Behind View → Advanced tools (V3.21, src/advanced_tools.py).
        self._sun_arc_box = box

    def _build_shade_group(self, layout):
        """The shade the site's trees and buildings actually cast, at that hour."""
        box = QGroupBox("Cast shade")
        box.setStyleSheet(self._GROUP_STYLE)
        box.setToolTip("Cast shade from existing trees/buildings and the "
                       "design's own canopy, at the date and time above.")
        v = QVBoxLayout(box)
        v.setContentsMargins(6, 6, 6, 6)
        v.setSpacing(4)

        # V3.37, the owner's ask: the trees and buildings themselves, closed
        # until opened, each ticked while it casts (src/shade_features.py).
        # The caster inventory (V2.13) is the page's first line since V3.81.
        from src.shade_features import ShadeFeatures
        self.shade_features = ShadeFeatures()
        self.update_caster_summary(None)
        v.addWidget(self.shade_features)

        opa_row = QHBoxLayout()
        opa_row.addWidget(QLabel("Opacity:"))
        self._shade_opacity = QSlider(Qt.Orientation.Horizontal)
        self._shade_opacity.setAccessibleName("Shade opacity")
        self._shade_opacity.setRange(0, 100)
        self._shade_opacity.setValue(50)
        self._shade_opacity.valueChanged.connect(
            lambda val: self.shade_opacity.emit(val / 100.0))
        opa_row.addWidget(self._shade_opacity)
        v.addLayout(opa_row)

        btn_row = QHBoxLayout()
        btn_show = QPushButton("Show shade")
        btn_show.setToolTip(
            "Cast the shade of the site's trees, buildings and the design's "
            "own canopy\nat the date and time above.")
        # The primary button, as ui_style's tiers always said it was; it had
        # a grey of its own beside a green Show sun path (V3.14).
        btn_show.setStyleSheet(BTN_PRIMARY)
        btn_show.clicked.connect(self._on_show_shade)
        btn_row.addWidget(btn_show)
        btn_clear = QPushButton("Clear")
        btn_clear.setStyleSheet(BTN_SECONDARY)
        btn_clear.clicked.connect(self.shade_cleared.emit)
        btn_row.addWidget(btn_clear)
        v.addLayout(btn_row)

        layout.addWidget(box)

    def _build_shade_zones_group(self, layout):
        """Classify every planting spot full sun / partial / full shade."""
        box = QGroupBox("Planting zones")
        box.setStyleSheet(self._GROUP_STYLE)
        v = QVBoxLayout(box)
        v.setContentsMargins(6, 6, 6, 6)
        v.setSpacing(4)

        # Classify each planting cell from the season-average grid and cache
        # the tags (src/db/shade_zones.py) so plant matching can read them
        # without recomputing.
        btn_classify = QPushButton("Classify planting zones")
        btn_classify.setStyleSheet(BTN_SECONDARY)
        btn_classify.setToolTip(
            "Tag every spot full sun / partial shade / full shade from the "
            "season-average shade, and cache it for plant matching.")
        btn_classify.clicked.connect(self.shade_zones_requested.emit)
        v.addWidget(btn_classify)

        zrow = QHBoxLayout()
        self._zones_show_cb = QCheckBox("Show on map")
        self._zones_show_cb.setChecked(True)
        self._zones_show_cb.setToolTip(
            "Show/hide the classified planting zones on the map.")
        self._zones_show_cb.toggled.connect(self.shade_zones_visible_changed.emit)
        zrow.addWidget(self._zones_show_cb)
        legend = QLabel(
            '<span style="color:#ffd54f">■</span> Full sun&nbsp;&nbsp;'
            '<span style="color:#fb8c00">■</span> Part shade&nbsp;&nbsp;'
            '<span style="color:#5c6bc0">■</span> Full shade')
        legend.setStyleSheet("font-size: 12px;")
        zrow.addWidget(legend)
        zrow.addStretch()
        v.addLayout(zrow)

        self._shade_zone_status = QLabel("")
        self._shade_zone_status.setWordWrap(True)
        self._shade_zone_status.setStyleSheet("color: #a5d6a7; font-size: 12px;")
        v.addWidget(self._shade_zone_status)

        layout.addWidget(box)

    # ── Reading the two controls ─────────────────────────────────────────────

    def _sun_config(self) -> dict:
        """The current Sun Path settings. One builder, so "place it" and
        "redraw it where it already is" cannot drift apart."""
        from src import sun_shade
        d = sun_shade.resolve_date(self._sun_date.currentData())
        return {
            "date": d.isoformat(),
            "date_label": self._sun_date.currentText(),
            "show_shadows": self._sun_shadows.isChecked(),
            "show_shadow_length": self._sun_shadow_length.isChecked(),
            "arc_radius": self._sun_arc_radius.value(),
        }

    def _shade_when(self) -> tuple[int, int, int, int]:
        """``(month, day, hour, minute)`` — the same instant the arc is drawn
        for, read from the same two controls."""
        from src import sun_shade
        d = sun_shade.resolve_date(self._sun_date.currentData())
        mins = self._sun_time_slider.value()
        return (d.month, d.day, mins // 60, mins % 60)

    def _on_show_sun_path(self):
        self.sun_path_requested.emit(self._sun_config())
        # Hand the keyboard to the clock so ←/→ sweep the day immediately.
        self._sun_time_slider.setFocus(Qt.FocusReason.OtherFocusReason)

    def _on_move_sun_path(self):
        """Re-centre the arc by clicking the map (the old default)."""
        cfg = dict(self._sun_config())
        cfg["pick_anchor"] = True
        self.sun_path_requested.emit(cfg)

    def _on_show_shade(self):
        self.shade_requested.emit({"when": self._shade_when()})
        self._sun_time_slider.setFocus(Qt.FocusReason.OtherFocusReason)

    def set_sun_info(self, text: str):
        self._sun_info.setText(text)

    # ── Time-of-day scrub (V2.37; drives the shade too since V2.38) ──────────

    def set_sun_window(self, sunrise_hour: float, sunset_hour: float):
        """Clamp the time slider to a date's real daylight, after a draw.

        You cannot drag the sun to 3 a.m. in June because there is no sun
        there, and a slider that lets you ask an impossible question has to
        answer it with nothing.
        """
        lo = int(max(0, min(23 * 60 + 59, round(sunrise_hour * 60))))
        hi = int(max(lo + 1, min(24 * 60 - 1, round(sunset_hour * 60))))
        self._apply_time_window(lo, hi)

    def _apply_time_window(self, lo: int, hi: int):
        """Set the clock's range, keeping the current reading where it can be
        kept — re-dating should not throw away the hour you were looking at."""
        cur = self._sun_time_slider.value()
        blocked = self._sun_time_slider.blockSignals(True)
        self._sun_time_slider.setRange(lo, hi)
        self._sun_time_slider.setValue(max(lo, min(hi, cur)))
        self._sun_time_slider.blockSignals(blocked)
        self._sun_time_slider.setEnabled(True)
        self._update_sun_time_label()
        # Draw the marker at the opening position so the control is visibly
        # live rather than waiting to be discovered.
        self.sun_time_changed.emit(self._sun_time_slider.value())

    def set_site_location(self, lat, lng):
        """Remember where the site is, so the clock can span its real daylight
        before anything has been drawn.

        Called from ``_mark_modified``, i.e. on every feature mutation, so it
        returns early when nothing moved — re-clamping emits, and emitting
        crosses into JS."""
        if (lat, lng) == (self._sun_lat, self._sun_lng):
            return
        self._sun_lat, self._sun_lng = lat, lng
        self._reclamp_time_to_date()
        # Through the year names the animals recorded near the pin (V3.55).
        self._food.set_site(lat, lng)
        self._habitat_page.set_site(lat, lng)
        self._live.poke()
        # The Wind tab's empty state asked for a pin that was already down
        # (V3.05 audit); say what is actually missing. Since V3.07 the rose
        # comes with the pin's site data (src/wind_flow.py).
        if self._wind_shown is None:
            self.set_wind_status(
                self._NO_WIND_YET if lat is None else
                "No wind for this pin yet: it arrives with the site's data, or "
                "press Refresh wind data.")

    def _reclamp_time_to_date(self):
        from src import sun_shade
        d = sun_shade.resolve_date(self._sun_date.currentData())
        lo, hi = sun_shade.daylight_window(
            getattr(self, "_sun_lat", None), getattr(self, "_sun_lng", None), d)
        self._apply_time_window(lo, hi)

    def _update_sun_time_label(self):
        from src import sun_shade
        # "Sun time", not "Time": solar.sunrise_sunset and solar.sun_position
        # both work in local *solar* time — noon is when the sun is highest —
        # and the shade worker consumes the same convention. Labelling it as
        # clock time would be a quiet ~1½-hour lie on an Alberta summer day
        # (P9: say what the model actually computes).
        self._sun_time_label.setText(
            f"Sun time  {sun_shade.clock(self._sun_time_slider.value())}")

    def _on_sun_time_scrubbed(self, minutes: int):
        self._update_sun_time_label()
        # Immediate: the receiver only moves one marker in JS over a payload it
        # already holds, so this follows the drag.
        self.sun_time_changed.emit(int(minutes))
        # Debounced: the shade recompute is a worker-thread grid pass.
        self._shade_scrub.start()

    def _emit_shade_for_scrub(self):
        """Fire the debounced shade recompute — but only if shade is on screen.

        Merging the two controls means the clock now belongs to both features,
        and a scrub meant for the arc must not conjure a shade overlay nobody
        asked for. ``only_if_active`` asks the main window, which is the one
        thing that knows: the flag lives there, survives undo/redo and project
        load, and a copy of it here would be a second truth to keep in step.
        """
        self.shade_requested.emit(
            {"when": self._shade_when(), "only_if_active": True})

    def _on_sun_option_changed(self, _checked=False):
        """An arrow/length toggle only matters to an arc already on the map."""
        self.sun_redraw_requested.emit(self._sun_config())

    def _apply_date_to_controls(self):
        """Re-clamp the clock to the selected date and show/hide the leaf-off
        note. No signals out — this is the part that is safe to run at build."""
        from src import sun_shade
        data = self._sun_date.currentData()
        month = sun_shade.resolve_date(data).month if data is not None else None
        self._shade_leafoff_note.setVisible(sun_shade.is_leaf_off(month))
        self._reclamp_time_to_date()

    def _on_sun_date_changed(self, _index: int):
        """Changing the date re-clamps the clock, redraws the arc where it
        already is, and re-casts the shade for the new day.

        It used to re-enter anchor-placement mode, so comparing the solstices —
        the single most obvious thing to do on this tab — meant picking a date,
        pressing a button and re-clicking the map, every time.
        """
        self._apply_date_to_controls()
        self.sun_redraw_requested.emit(self._sun_config())
        self._shade_scrub.start()

    # ── The caster inventory, shown here and on the Site tab ────────────────

    def set_plants_year(self, year: int, from_3d: bool = False) -> None:
        """The year the map's shade counts the design's plants at (V3.81,
        F293): Sun & Shade's first line says it."""
        from src.shade import plants_year_words
        self._plants_words = plants_year_words(year, from_3d)

    def update_caster_summary(self, project_dict: dict | None):
        """Refresh the 'Casting shade: …' line from the project's existing
        features. Same formatter as the Site tab's copy — that one answers
        "did my import land?", this one answers "will this shade be real?"."""
        lbl = getattr(self, "_caster_summary", None)
        if lbl is None:
            return
        from src import sun_shade
        buildings, trees = sun_shade.caster_counts(project_dict)
        if not hasattr(self, "_plants_words"):
            from src.scene3d_stops import OPENING
            self.set_plants_year(OPENING["year"])
        text, have = sun_shade.caster_summary(
            buildings, trees, where=sun_shade.YARD_LINK_WORDS,
            off=sun_shade.switched_off(project_dict), off_where="below",
            plants=self._plants_words)
        colour = "#a5d6a7" if have else "#ffcc80"
        lbl.setText(sun_shade.caster_line_html(text, colour))
        lbl.setAccessibleName(text)
        lbl.setStyleSheet("font-size: 12px;")
        sc = ((project_dict or {}).get("properties") or {}).get("site_config")
        self.shade_features.refresh(project_dict, sc)

    def tick_zones(self, on: bool):
        """'Show on map' says whether the zones are on it (without re-emitting),
        whoever put them there or took them off (src/ground_picture.py)."""
        self._zones_show_cb.blockSignals(True)
        self._zones_show_cb.setChecked(on)
        self._zones_show_cb.blockSignals(False)

    def set_shade_zone_status(self, text: str):
        """Show a short result line under the Classify button."""
        if hasattr(self, "_shade_zone_status"):
            self._shade_zone_status.setText(text)

    # ═════════════════════════════════════════════════════════════════════════
    #  A4 — Wind / Windbreak
    # ═════════════════════════════════════════════════════════════════════════

    _GROUP_STYLE = (
        "QGroupBox { border: 1px solid #2e4a2e; border-radius: 4px; "
        "margin-top: 10px; padding-top: 12px; }"
        "QGroupBox::title { color: #a5d6a7; subcontrol-origin: margin; "
        "left: 6px; padding: 0 3px; }"
    )

    _NO_WIND_YET = "No wind yet: it comes with your yard's pin (Site Info)."

    def _build_wind_tab(self):
        # Scrollable page — three grouped steps stack taller than the panel
        # at small window heights.
        page = QScrollArea()
        page.setWidgetResizable(True)
        page.setFrameShape(QFrame.Shape.NoFrame)
        tab = QWidget()
        page.setWidget(tab)
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(8)

        # What the wind does in this yard, said first, as the Slope page does
        # (F504; src/yard_wind.py reads it, src/wind_shadow_flow.py asks).
        from src import design_cards as dc, yard_wind
        said_group = QGroupBox("The wind in your yard")
        said_group.setStyleSheet(self._GROUP_STYLE)
        sg = QHBoxLayout(said_group)
        sg.setSpacing(4)
        self._wind_said = dc.text(yard_wind.BEFORE, "body")
        sg.addWidget(self._wind_said, 1)
        sg.addWidget(dc.Why("the wind in your yard", yard_wind.WHY), 0,
                     Qt.AlignmentFlag.AlignTop)
        layout.addWidget(said_group)

        # ── Step 1: real wind data (seasonal rose + current reading) ────────
        data_group = QGroupBox("1 · This site's wind")
        data_group.setStyleSheet(self._GROUP_STYLE)
        dg = QVBoxLayout(data_group)
        dg.setSpacing(6)

        # The rose arrives with the pin (V3.07, src/wind_flow.py); this
        # fetches it again, with a reading of the wind now.
        btn_fetch = QPushButton("Refresh wind data")
        # Secondary since the pin brings the rose (V3.07).
        btn_fetch.setStyleSheet(BTN_SECONDARY)
        btn_fetch.setToolTip(
            "Fetch this site's wind again from Open-Meteo, with a reading of "
            "the wind right now. The rose is kept for use offline.")
        btn_fetch.clicked.connect(self.wind_data_requested.emit)
        dg.addWidget(btn_fetch)

        from src.wind_rose_widget import WindRoseWidget
        self._wind_rose = WindRoseWidget()
        self._wind_rose.setToolTip(
            "Wind rose: each petal points where wind blows FROM; a longer "
            "petal = wind from there more often. Colour is strength — light "
            "blue (calm/light) through green and orange to red (very strong).")
        dg.addWidget(self._wind_rose)

        self._wind_current_lbl = QLabel("")
        self._wind_current_lbl.setStyleSheet("color: #b3e5fc; font-size: 12px;")
        self._wind_current_lbl.hide()             # it has a line when it has words
        dg.addWidget(self._wind_current_lbl)

        self._wind_shown: dict | None = None      # the rose the page shows
        self._wind_status_lbl = QLabel(self._NO_WIND_YET)
        self._wind_status_lbl.setWordWrap(True)
        self._wind_status_lbl.setStyleSheet("color: #90a4ae; font-size: 12px;")
        dg.addWidget(self._wind_status_lbl)

        layout.addWidget(data_group)

        # ── Step 2: the wind the map draws (the dial) ───────────────────────
        dir_group = QGroupBox("2 · Which wind to look at")
        dir_group.setStyleSheet(self._GROUP_STYLE)
        rg = QVBoxLayout(dir_group)
        rg.setSpacing(6)

        dial_row = QHBoxLayout()
        from src.compass_dial import CompassDial
        self._wind_dial = CompassDial()
        self._wind_dial.setAccessibleName("Wind direction")
        self._wind_dial.setValue(270)
        self._wind_dial.setFixedSize(96, 96)
        self._wind_dial.setToolTip(
            "The side the wind comes from, north at the top.\n"
            "Your yard's strong wind sets it; drag to test other "
            "directions — the live wind shadow follows as you turn.")
        self._wind_dial.valueChanged.connect(self._on_wind_dial)
        self._wind_dial.sliderReleased.connect(
            lambda: self.wind_shadow_commit.emit(self._wind_dial.value()))
        dial_row.addWidget(self._wind_dial)

        dial_text = QVBoxLayout()
        dial_text.setSpacing(2)
        self._wind_dial_lbl = QLabel(self._dir_text(270))
        self._wind_dial_lbl.setStyleSheet(
            "color: #b3e5fc; font-size: 13px; font-weight: bold;")
        dial_text.addWidget(self._wind_dial_lbl)
        dial_hint = QLabel("Your yard's strong wind sets it. Turn the dial to "
                           "try another.")
        dial_hint.setWordWrap(True)
        dial_hint.setStyleSheet("color: #90a4ae; font-size: 12px;")
        dial_text.addWidget(dial_hint)
        dial_text.addStretch()
        dial_row.addLayout(dial_text, 1)
        rg.addLayout(dial_row)

        layout.addWidget(dir_group)

        # ── Step 3: what to draw on the map ──────────────────────────────────
        overlay_group = QGroupBox("3 · Show on the map")
        overlay_group.setStyleSheet(self._GROUP_STYLE)
        og = QVBoxLayout(overlay_group)
        og.setSpacing(6)

        # Each acts at once and follows the design (V5.13, F438; wired in
        # src/wind_shadow_flow.py). What one is still waiting for is said below.
        self._wind_shadow_chk = QCheckBox("Live wind shadow (sheltered zones)")
        self._wind_shadow_chk.setToolTip(
            "The ground that the house, fences, hedges, trees and shrubs keep "
            "the wind off, with your plants fully grown: the darker, the "
            "calmer. It follows the dial and every change to the design.")
        self._wind_shadow_chk.toggled.connect(self.wind_shadow_toggled.emit)
        og.addWidget(self._wind_shadow_chk)

        # Snow-catch microsites (Step 3): winter snow drifts into the lee of
        # windbreaks — deeper-insulated, moister, slightly warmer planting spots.
        self._snow_catch_chk = QCheckBox("Snow catch (winter drifts in lee)")
        self._snow_catch_chk.setToolTip(
            "Where winter snow drifts behind the house, fences, trees and "
            "shrubs — insulated, moister microsites. Uses the wind of the "
            "yard's winter, not the dial's.")
        self._snow_catch_chk.toggled.connect(self.snow_catch_toggled.emit)
        og.addWidget(self._snow_catch_chk)

        self._wind_arrows = QCheckBox("Wind direction arrows")
        self._wind_arrows.setToolTip(
            "Arrows across the map showing which way the wind on the dial "
            "blows.")
        self._wind_arrows.toggled.connect(self._on_wind_arrows)
        og.addWidget(self._wind_arrows)

        self._wind_needs: dict = {}
        self._wind_need_lbl = QLabel("")
        self._wind_need_lbl.setWordWrap(True)
        self._wind_need_lbl.setStyleSheet("color: #ffcc80; font-size: 12px;")
        self._wind_need_lbl.hide()
        og.addWidget(self._wind_need_lbl)

        layout.addWidget(overlay_group)

        layout.addStretch()
        # Hosted by the Site tab since V3.07, like Sun & Shade.
        self._wind_page = page
        self._tabs.addTab(page, "Wind")

    @staticmethod
    def _dir_text(deg: int) -> str:
        """'Wind from NW (315°)' — the dial's one human-readable readout."""
        from src.wind import dir_label
        return f"Wind from {dir_label(deg)} ({deg % 360}°)"

    # What the page's switches say and are told (src/wind_shadow_flow.py).

    def wind_from(self) -> int:
        """Where the wind on the page is from, in degrees: the dial."""
        return self._wind_dial.value()

    def wind_rose(self) -> dict | None:
        """The rose the page shows, or None before there is one."""
        return self._wind_shown

    def show_wind_from(self, deg) -> None:
        """Turn the dial without its layers being asked again."""
        blocked = self._wind_dial.blockSignals(True)
        self._wind_dial.setValue(int(deg) % 360)
        self._wind_dial.blockSignals(blocked)
        self._wind_dial_lbl.setText(self._dir_text(int(deg)))

    def show_wind_shadow_on(self, on: bool) -> None:
        blocked = self._wind_shadow_chk.blockSignals(True)
        self._wind_shadow_chk.setChecked(on)
        self._wind_shadow_chk.blockSignals(blocked)

    def _on_wind_arrows(self, on: bool) -> None:
        if not on:
            self.wind_cleared.emit()
            return
        from src.wind import speed_category
        annual = (self._wind_shown or {}).get("annual") or {}
        self.wind_requested.emit({
            "direction_from": self.wind_from(),
            "speed_label": speed_category(annual.get("mean_speed")),
            "words": self._dir_text(self.wind_from()),
        })

    def wind_arrows_on(self) -> bool:
        return self._wind_arrows.isChecked()

    def wind_arrows_again(self) -> None:
        if self._wind_arrows.isChecked():
            self._on_wind_arrows(True)

    def set_wind_need(self, layer: str, words: str) -> None:
        """What a ticked layer is still waiting for, under the switches."""
        self._wind_needs[layer] = words
        said = "\n".join(dict.fromkeys(w for w in self._wind_needs.values() if w))
        self._wind_need_lbl.setText(said)
        self._wind_need_lbl.setVisible(bool(said))

    # ── Real wind data (V1.67) ──────────────────────────────────────────────

    def set_wind_status(self, text: str):
        self._wind_status_lbl.setText(text)

    def add_wind_status(self, text: str):
        """Said before what is there, where it is read first."""
        self.set_wind_status(f"{text}\n{self._wind_status_lbl.text()}")

    def set_wind_words(self, lines: list) -> None:
        """What the wind does in this yard, a sentence each."""
        from src import design_cards, yard_wind
        design_cards.say(self._wind_said, lines or [yard_wind.BEFORE])

    def _on_wind_dial(self, value: int):
        self._wind_dial_lbl.setText(self._dir_text(value))
        self.wind_arrows_again()
        self.wind_angle_changed_live.emit(value)

    def set_wind_data(self, rose: dict, current: dict | None):
        """Populate the Wind tab from a fetched rose + current reading: draw the
        rose, turn the dial to its strong wind (F504; its commonest, until
        then), and show the live reading."""
        self._wind_shown = rose or None
        if not rose:
            self.set_wind_status(
                "Wind data unavailable (offline and nothing cached).")
            self._wind_rose.set_block(None)
            return
        annual = rose.get("annual") or {}
        self._wind_rose.set_block(annual)

        from src.wind import strong_from
        strong = strong_from(annual)
        if strong:
            self.show_wind_from(strong["deg"])
        self.wind_arrows_again()

        if current:
            self._wind_current_lbl.setText(
                f"Now: {current['speed']:.0f} km/h from {current['dir_label']}"
                + (f", gusts {current['gusts']:.0f}" if current.get("gusts")
                   else ""))
        else:
            self._wind_current_lbl.setText("")
        self._wind_current_lbl.setVisible(bool(current))

        label = annual.get("prevailing_label")
        mean = annual.get("mean_speed")
        # A region's wind is one direction and one speed: nobody counted its
        # calm hours, and "calm 0%" was said of them all the same (P9).
        calm = "" if rose.get("approximate") else (
            f" · calm {annual.get('calm_pct') or 0:.0f}%")
        src = rose.get("source", "")
        where = (f"Most often from the {label}" if label
                 else "From no one direction")
        if strong and strong["hard"]:
            where += (", the strong winds (orange and red, 20 km/h and over) "
                      "too" if strong["label"] == label else
                      "; the strong winds (orange and red, 20 km/h and over) "
                      f"mostly from the {strong['label']}")
        self.set_wind_status(
            f"{where} · mean {mean:.0f} km/h{calm}  ({src}).")

    def untick_wind(self) -> None:
        for box in (self._wind_shadow_chk, self._snow_catch_chk,
                    self._wind_arrows):
            box.setChecked(False)

    def forget_wind(self) -> None:
        """Another design takes this one's place, with a wind of its own."""
        self._wind_shown = None
        self._wind_rose.set_block(None)
        self._wind_current_lbl.hide()
        self.show_wind_from(270)
        self.set_wind_status(self._NO_WIND_YET)
        self.set_wind_words([])

    # ── Habitat and Through the year ─────────────────────────────────────

    def _build_habitat_tab(self):
        """Design › Habitat (src/habitat_page.py since V5.03): the score, how
        sure we are, who does the work, and the two lenses, whose web goes to
        the map through this panel's signals."""
        from src.habitat_page import HabitatPage
        page = self._habitat_page = HabitatPage()
        page.web.overlay_requested.connect(self.relationship_overlay_requested)
        page.web.overlay_cleared.connect(self.relationship_overlay_cleared)
        self._tabs.addTab(page, "Habitat")

    def _build_food_tab(self):
        """Design › Through the year (src/food_page.py): the owner's "what it
        feeds" page, the Bees page, Planning's Wildlife and Harvest calendars
        and, since V3.55, This Month, in one; called Food until V3.55. Its
        map view rides the Bees page's two signals, which app.py already sends
        to the map."""
        from src.food_page import FoodPage
        self._food = FoodPage()
        self._food.map_overlay_requested.connect(self.bee_map_overlay_requested)
        self._food.map_overlay_cleared.connect(self.bee_map_overlay_cleared)
        self._tabs.addTab(self._food, "Through the year")

    # ── What the pages are told ──────────────────────────────────────────

    def set_placed_plants(self, plants: list[dict]):
        """Update the list of placed plants (from app.py)."""
        self._placed_plants = plants
        # The web and the list of plants to pull follow every edit, seen or
        # not (V2.42); the rest of both pages fills itself when it is on
        # screen (the LiveRefresh poke).
        self._food.set_placed_plants(plants)
        self._habitat_page.set_placed_plants(plants)
        self._live.poke()

    def set_structures(self, structures: list[dict]):
        """Update the list of placed structures (from app.py)."""
        self._structures = structures
        # A bee hotel's yearly job is in Through the year's months (V3.79).
        self._food.set_structures(structures)
        self._habitat_page.set_structures(structures)
        self._live.poke()

    def set_lawn_conversion(self, summary: dict | None):
        """The lawn-conversion summary (``lawn_zones.conversion_summary``), so
        Habitat's comparison names the ground it is about (F10)."""
        self._habitat_page.set_lawn(summary)
