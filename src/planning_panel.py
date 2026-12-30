"""
planning_panel.py — the state behind Design › Over time's *Year by year* and
*Hours of work*, Design › Water and Site › Notes.

These were the Planning tab's pages until V3.08, which moved each where its
question is asked (``src/side_panel_layout.py``). Since V5.03 (F408) three of
them are drawn elsewhere, in pictures: ``src/year_by_year.py``,
``src/hours_card.py`` and ``src/water_page.py``. This panel still builds them,
is handed the design by ``app._sync_planning_panel``, and fills the one on
screen (``src/live_refresh.py``); the design journal is its own.
"""

from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout, QLabel, QPushButton, QTextEdit, QVBoxLayout, QWidget,
)


class PlanningPanel(QWidget):
    """See the module notes."""

    # V4 signal: notes changed
    notes_changed = pyqtSignal(str)

    # A map note (Draw → 📝 Note) was clicked in the Notes tab — frame it
    # on the map. Payload: lat, lng.
    map_note_focus_requested = pyqtSignal(float, float)

    # Timeline signal: year slider changed
    timeline_year_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._placed_plants: list[dict] = []
        self._structures: list[dict] = []
        self._project_notes: str = ""
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(0)

        from src.ui_style import inner_tab_stylesheet
        from src.fill_tab_widget import FillTabWidget
        # Six wide sub-tabs on a narrow panel — opt into shrink-to-fit so they all
        # stay visible (with elide), instead of a scroll chevron hiding "Notes".
        self._tabs = FillTabWidget(allow_shrink=True)
        self._tabs.setDocumentMode(True)
        # Show every sub-tab at once — no scroll chevron hiding "Notes". The
        # FillTabBar spreads them edge-to-edge; labels are kept short enough
        # that all six fit without eliding on a narrow side panel.
        self._tabs.tabBar().setUsesScrollButtons(False)
        self._tabs.tabBar().setExpanding(True)
        self._tabs.tabBar().setElideMode(Qt.TextElideMode.ElideRight)
        # The Analysis strip's tighter padding: at 4px 10px six labels need
        # more than the panel's width and "Timeline" was cut off (V3.05).
        self._tabs.setStyleSheet(inner_tab_stylesheet()
                                 + "QTabBar::tab { padding: 4px 6px; }")

        self._build_maintenance_tab()
        # Wildlife and Harvest became Design › Food in V3.08 (src/food_page.py),
        # one calendar with people's food kept apart from the animals'.
        self._build_water_tab()
        self._build_timeline_tab()
        self._build_notes_tab()

        layout.addWidget(self._tabs)

        # V3.05: these four pages fill themselves from the design, on screen,
        # where each used to open on a Calculate button over an empty box whose
        # result then went stale with the next edit (src/live_refresh.py).
        # Since V3.08 these pages sit in the Design tab, and
        # src/side_panel_layout.py points ``_live`` at its strip.
        from src.live_refresh import LiveRefresh
        self._live = LiveRefresh(self, self._tabs, {
            self._maint_page: self._calc_maintenance,
            self._water_page: self._calc_water,
        })

    def _poke(self, *_args) -> None:
        """An input of a live page changed: refill whichever is on screen."""
        live = getattr(self, "_live", None)
        if live is not None:
            live.poke()

    # ── Hours of work (P2) ───────────────────────────────────────────────────

    def _build_maintenance_tab(self):
        from src.hours_card import HoursCard
        self._maint_page = card = HoursCard()
        self._avail_hours, self._maint_results = card.avail, card.results
        self._tabs.addTab(card, "Effort")

    def _calc_maintenance(self):
        """The care calendar's hours, as the PDF prints them (V3.20, OV-6).
        This page had its own arithmetic: "Year 3+" used the year-10
        multiplier and a single figure, where the calendar gives Years 2–4 a
        band of its own and every band a ±35% range, so the example read 9 h
        here and 18–38 h in the PDF for the same years (OVF-2)."""
        if not self._placed_plants and not self._structures:
            self._maint_page.show_nothing()
            return
        from src.maintenance_calendar import (
            build_maintenance_calendar, year1_by_type,
        )
        ground = self._ground_now()
        self._maint_page.show_hours(
            build_maintenance_calendar(self._placed_plants, self._structures,
                                       ground=ground),
            year1_by_type(self._placed_plants, ground=ground))

    # ── Water (P6) ───────────────────────────────────────────────────────────

    def _build_water_tab(self):
        from src.water_page import WaterPage
        self._water_page = page = WaterPage()
        self._garden_area, self._roof_area = page.garden_m2, page.roof_m2
        self._rain_barrels = page.barrel_count
        self._has_swale, self._has_pond = page.swales, page.ponds
        self._own_roofs: list = []             # each its m² (frontage.roofs_in)
        self._spouts = 0                       # the downspouts it has
        self._box_starts: dict = {}            # a box → [as built, last given]
        self._water_answer, self._water_results = page.answer, page.results
        page.changed.connect(self._poke)
        self._tabs.addTab(page, "Water")

    def _calc_water(self):
        """The design's water, by ``src/water_budget.py`` (V3.20, OV-7): a row
        for every type, the site's own rainfall when fetched, and the weekly
        rule where a seasonal "surplus" was (R4, R38)."""
        yard = {"site_config": getattr(self, "_site_config", None),
                "roof_results": getattr(self, "_roof_results", None),
                "roofs": self._own_roofs, "spouts": self._spouts}
        if not self._placed_plants:
            self._water_page.show_nothing(**yard)
            return
        self._water_page.show_water(
            self._placed_plants, reach=getattr(self, "_tap_reach", None),
            **yard)

    def set_water_from(self, project: dict) -> None:
        """What the page takes from the design itself: each plant's distance to
        the nearest spigot (V3.76), the yard's own roofs (V5.13, F459) and how
        many downspouts it has, whose water comes later (V5.21, F533)."""
        from src.frontage import roofs_in
        from src.runoff import downspouts
        from src.water_budget import tap_reach
        self._tap_reach = tap_reach(project)
        self._own_roofs = roofs_in(project)
        self._spouts = len(downspouts((project or {}).get("features")))
        self._start_roof()
        self._poke()

    def set_roof_water(self, results: list) -> None:
        """Each downspout's water as ``src/runoff.py`` followed it (V3.86,
        F281), for the page's roof table."""
        self._roof_results = list(results or [])
        self._start_roof()
        self._poke()

    def _start_roof(self) -> None:
        """The roof the downspouts drain, else the yard's own. Until V5.13 it
        was 80 m² until there were downspouts, beside a house the scan had
        measured at 137."""
        drained = sum(r.roof_m2 or 0.0
                      for r in getattr(self, "_roof_results", None) or [])
        self._start_box(self._roof_area, drained or sum(self._own_roofs))

    def _start_box(self, box, value: float) -> None:
        """A box starts from the design, and holds what a person types over it
        until the design's own number changes. With nothing of its kind in the
        design it is back where it began, and not at the last design's."""
        begun, last = self._box_starts.setdefault(box, [box.value(), 0.0])
        value = round(float(value or 0.0), 1)
        if value == last:
            return
        self._box_starts[box][1] = value
        box.blockSignals(True)
        box.setValue(value or begun)
        box.blockSignals(False)

    def set_site_config(self, site_config: dict) -> None:
        """The site's fetched data, for the Water page's rainfall (V3.20)."""
        self._site_config = dict(site_config or {})
        self._poke()

    # ── The design journal (V4) ──────────────────────────────────────────────

    def _build_notes_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        # Below the site walk on Site › Notes since V3.08, whose page has the
        # margins already.
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(6)

        heading = QLabel("Design journal")
        heading.setStyleSheet(
            "color: #a5d6a7; font-size: 12px; font-weight: bold; "
            "padding: 4px 0 2px 0;")
        layout.addWidget(heading)

        # Timestamp button
        btn_row = QHBoxLayout()
        btn_ts = QPushButton("+ Add Timestamp")
        btn_ts.setStyleSheet(
            "QPushButton { background: #37474f; color: #b0bec5; border: 1px solid #546e7a; "
            "border-radius: 4px; padding: 4px 8px; }"
            "QPushButton:hover { background: #455a64; }"
        )
        btn_ts.clicked.connect(self._insert_timestamp)
        btn_row.addWidget(btn_ts)

        btn_heading = QPushButton("+ Section")
        btn_heading.setStyleSheet(
            "QPushButton { background: #37474f; color: #b0bec5; border: 1px solid #546e7a; "
            "border-radius: 4px; padding: 4px 8px; }"
            "QPushButton:hover { background: #455a64; }"
        )
        btn_heading.clicked.connect(self._insert_section)
        btn_row.addWidget(btn_heading)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        # Text editor
        self._notes_edit = QTextEdit()
        self._notes_edit.setAccessibleName("Design notes")
        self._notes_edit.setPlaceholderText(
            "Write your design notes here...\n\n"
            "Suggestions:\n"
            "• Soil test results (pH, nutrients)\n"
            "• Drainage observations\n"
            "• Microclimate notes\n"
            "• Design rationale & goals\n"
            "• Seasonal observations\n"
            "• Plant performance notes"
        )
        self._notes_edit.setStyleSheet(
            "QTextEdit { background: #1a2a1a; color: #c8e6c9; border: 1px solid #5a8a5a; "
            "border-radius: 4px; padding: 6px; font-size: 12px; font-family: 'Consolas', 'Courier New', monospace; }"
        )
        self._notes_edit.textChanged.connect(self._on_notes_changed)
        heading.setBuddy(self._notes_edit)
        # In a scrolling page, so it holds a height rather than taking one.
        self._notes_edit.setMinimumHeight(180)
        layout.addWidget(self._notes_edit, 1)

        # Word count
        self._notes_count = QLabel("0 words")
        self._notes_count.setStyleSheet("color: #90a4ae; font-size: 12px;")
        layout.addWidget(self._notes_count)

        # ── Notes pinned on the map (Draw → 📝 Note) ─────────────────────────
        # The journal above and the on-map observations are one record: every
        # map note is listed here, and clicking one frames it on the map. The
        # button that pins one is an advanced tool, so the simple app's page
        # has nothing here until there is one (set_advanced_tools).
        self._map_notes_header = QLabel("Notes pinned on the map")
        self._map_notes_header.setStyleSheet(
            "color: #a5d6a7; font-size: 12px; font-weight: bold; "
            "padding: 6px 0 2px 0;")
        layout.addWidget(self._map_notes_header)

        self._map_notes_hint = QLabel(
            "None yet — use Draw → 📝 Note to pin an observation to a spot "
            "on the map. It will show up here; click it to jump there.")
        self._map_notes_hint.setWordWrap(True)
        self._map_notes_hint.setStyleSheet("color: #90a4ae; font-size: 12px;")
        layout.addWidget(self._map_notes_hint)

        map_notes_box = QWidget()
        self._map_notes_list = QVBoxLayout(map_notes_box)
        self._map_notes_list.setContentsMargins(0, 0, 0, 0)
        self._map_notes_list.setSpacing(2)
        layout.addWidget(map_notes_box)

        # Site › Notes since V3.08, beside the site walk's questions.
        self._notes_page = tab
        self._tabs.addTab(tab, "Notes")
        self._show_map_notes_words()

    #: Whether 📝 Note is on the Draw row.
    _can_pin_notes = False

    def set_advanced_tools(self, on: bool) -> None:
        """Told by the switch (``advanced_tools.ADVANCED_HOOKS``). Until V5.09
        the simple app's page said to use 📝 Note, a button it hides (F418)."""
        self._can_pin_notes = on
        self._show_map_notes_words()

    def _show_map_notes_words(self) -> None:
        some = self._map_notes_list.count() > 0
        self._map_notes_header.setVisible(some or self._can_pin_notes)
        self._map_notes_hint.setVisible(self._can_pin_notes and not some)

    def set_map_notes(self, notes: list[dict]):
        """Render the map-note list (``[{id, text, lat, lng}]``) in the Notes
        tab. Called from app.py's ``_sync_planning_panel`` so it tracks note
        add/remove, undo/redo, and project load."""
        lst = getattr(self, "_map_notes_list", None)
        if lst is None:
            return
        while lst.count():
            item = lst.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        for n in notes or []:
            btn = QPushButton("📍 " + (n.get("text") or "(no text)"))
            btn.setToolTip("Show this note on the map")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(
                "QPushButton { text-align: left; padding: 4px 8px; "
                "color: #c8e6c9; background: #1a2a1a; "
                "border: 1px solid #5a8a5a; border-radius: 4px; }"
                "QPushButton:hover { border-color: #81c784; }")
            lat, lng = n.get("lat"), n.get("lng")
            if lat is not None and lng is not None:
                btn.clicked.connect(
                    lambda _=False, a=float(lat), b=float(lng):
                    self.map_note_focus_requested.emit(a, b))
            lst.addWidget(btn)
        self._show_map_notes_words()

    def _insert_timestamp(self):
        ts = datetime.now().strftime("\n--- %Y-%m-%d %H:%M ---\n")
        self._notes_edit.insertPlainText(ts)

    def _insert_section(self):
        self._notes_edit.insertPlainText("\n## \n")
        cursor = self._notes_edit.textCursor()
        cursor.movePosition(cursor.MoveOperation.Left)
        self._notes_edit.setTextCursor(cursor)

    def _on_notes_changed(self):
        text = self._notes_edit.toPlainText()
        word_count = len(text.split()) if text.strip() else 0
        self._notes_count.setText(f"{word_count} words")
        self.notes_changed.emit(text)

    # ── Year by year (P1) ────────────────────────────────────────────────────

    def _build_timeline_tab(self):
        from src.year_by_year import YearByYear
        self._timeline_page = card = YearByYear()
        self._year_slider, self._timeline_timer = card.slider, card.timer
        card.shown.connect(self.timeline_year_changed)
        self._tabs.addTab(card, "Timeline")

    def start_over(self):
        """Another design, or no page to choose a year on (V5.13, F513)."""
        self._timeline_page.start_over()

    def set_conversion_schedule(self, schedule):
        """The year-by-year conversion plan (F17), a
        ``conversion_plan.ConversionSchedule``, or ``None``."""
        self._timeline_page.show_schedule(schedule)

    # ── What it is handed ────────────────────────────────────────────────────

    def set_placed_plants(self, plants: list[dict]):
        """Update the list of placed plants (from app.py)."""
        self._placed_plants = plants
        self._timeline_page.set_plants(plants)
        self._poke()

    def set_structures(self, structures: list[dict]):
        """Update the list of placed structures (from app.py). The Water page's
        barrels, ponds and swales start from what is placed (V3.05)."""
        self._structures = structures
        from src.design_inputs import water_features
        found = water_features(structures)
        for box, key in ((self._rain_barrels, "rain_barrels"),
                         (self._has_pond, "ponds"),
                         (self._has_swale, "swales")):
            box.blockSignals(True)
            box.setValue(found[key])
            box.blockSignals(False)
        self._poke()

    def set_ground(self, ground) -> None:
        """The planting area and its cover once grown
        (``maintenance_calendar.ground_of``), which the hours are worked out
        from since V3.80; or a function that works it out, asked when a page
        with the hours is on the screen (V4.90: it is a third of a second in a
        park of two thousand plants, and was done after every edit)."""
        self._ground = ground
        self._poke()

    def _ground_now(self):
        ground = getattr(self, "_ground", None)
        if callable(ground):
            ground = self._ground = ground()
        return ground

    def set_site_area(self, area_m2: float) -> None:
        """The Water page's garden area starts from the drawn boundary
        (V3.05)."""
        self._start_box(self._garden_area, area_m2)
        self._poke()

    def set_notes(self, text: str):
        """Load notes from project (called on project open)."""
        self._notes_edit.blockSignals(True)
        self._notes_edit.setPlainText(text)
        self._notes_edit.blockSignals(False)
        self._project_notes = text
        # The counter listens to edits, which the block above silences: count
        # what was loaded, or a page of notes reads "0 words" (V3.05 audit).
        self._notes_count.setText(f"{len(text.split()) if text.strip() else 0} words")

    def get_notes(self) -> str:
        """Return current notes text."""
        return self._notes_edit.toPlainText()
