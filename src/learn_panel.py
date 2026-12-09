"""
learn_panel.py — Side-panel tab for the learning & sharing tools (V2.25).

Groups the teaching surfaces that used to crowd the Analysis tab:
  F48: Field Study — retrieval-practice quiz (photo ID, specialist links,
       spot-the-gap in your own design)
  F53: Lessons — the guided lesson track

Analysis answers "what is this site/design doing?"; these tabs teach it. Both
are design-aware: they read the live placed-plant/structure lists pushed by
app.py's ``_sync_planning_panel``.

**Present, the narrated tour, is retired (F258, V3.79; the owner's answer to the
V3.77 decisions).** It was Share › Present from V3.08, and the Overview and the
PDF say what a design does in plain words with the same numbers, where the tour
read like a sales pitch and once told a wild community it "began as lawn". Its
script, ``src/docent.py``, stays: the 3D preview's presentation stills and the
scripting API read it.

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md (perception is
constructed; retrieval practice and narration build the mental model the
tool is trying to teach).
"""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QScrollArea, QVBoxLayout, QWidget


class LearnPanel(QWidget):
    """Panel housing the Field Study quiz and the guided lesson track."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._placed_plants: list[dict] = []
        self._structures: list[dict] = []
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(0)

        from src.ui_style import inner_tab_stylesheet
        from src.fill_tab_widget import FillTabWidget
        self._tabs = FillTabWidget(allow_shrink=True)
        self._tabs.setDocumentMode(True)
        self._tabs.tabBar().setUsesScrollButtons(False)
        self._tabs.tabBar().setExpanding(True)
        self._tabs.tabBar().setElideMode(Qt.TextElideMode.ElideRight)
        self._tabs.setStyleSheet(inner_tab_stylesheet())

        self._build_field_study_tab()
        self._build_lesson_tab()

        layout.addWidget(self._tabs)

    def _scroll_page(self, widget) -> QScrollArea:
        page = QScrollArea()
        page.setWidgetResizable(True)
        page.setFrameShape(QFrame.Shape.NoFrame)
        page.setWidget(widget)
        return page

    # ── F48 — Field Study quiz layer ─────────────────────────────────────────

    def _build_field_study_tab(self):
        from src.field_study_widget import FieldStudyWidget
        # The quiz is design-aware: it reads the live placed-plant list so the
        # "spot the food-web gap" question is about the user's own design.
        self._field_study = FieldStudyWidget(
            plants_provider=lambda: self._placed_plants)
        # The main window's Learn tab is about the open design; the Learn
        # window says otherwise (learn_window.LearnStudioWindow).
        self._field_study.set_landscape_words("this design")
        self._tabs.addTab(self._scroll_page(self._field_study), "Field Study")

    # ── F53 — Guided lesson track ────────────────────────────────────────────

    def _build_lesson_tab(self):
        from src.lesson_track_widget import LessonTrackWidget
        # Design-aware: each step's "your design" readout is the live project.
        self._lesson_track = LessonTrackWidget(
            plants_provider=lambda: self._placed_plants,
            structures_provider=lambda: self._structures)
        self._tabs.addTab(self._scroll_page(self._lesson_track), "Lessons")

    # ── Live-design sync (pushed from app.py's _sync_planning_panel) ─────────

    def set_placed_plants(self, plants: list[dict]):
        """Update the list of placed plants (from app.py)."""
        self._placed_plants = plants
        # Guided lesson track reads the live design.
        if hasattr(self, "_lesson_track"):
            self._lesson_track.refresh()

    def set_structures(self, structures: list[dict]):
        """Update the list of placed structures (from app.py).

        Refreshes the lesson track, as :meth:`set_placed_plants` does: it
        counts structures, so dropping a bee hotel used to leave it describing
        the design as it was beforehand.
        """
        self._structures = structures
        if hasattr(self, "_lesson_track"):
            self._lesson_track.refresh()
