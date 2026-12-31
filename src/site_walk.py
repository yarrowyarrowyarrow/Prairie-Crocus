"""
site_walk.py — Site › Notes: the walk's ten questions and the photo under the
map (F6, F24, P11). Out of ``site_panel`` in V5.28, whose class these are part
of.

Design principle P11 — see docs/DESIGN_PHILOSOPHY.md.

**One answer box at a time** (V5.28, F566). The page was ten questions over ten
open boxes, a form nobody starts. Now it is a list: pressing a question's words
opens its box and shuts the one before, and a question that has been answered
shows the answer where its box was. Ticking a question opens it too: a tick is
usually the start of a sentence.

The photo's width, how strongly it shows and *Remove* are on the page only
with a photo to use them on.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox, QDoubleSpinBox, QFormLayout, QGroupBox, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QSlider, QTextEdit, QVBoxLayout, QWidget,
)

from src import ui_style

_FIELD = ("background: #1a2a1a; color: #c8e6c9; border: 1px solid #5a8a5a; "
          "font-size: 12px;")


class QuestionWords(QLabel):
    """A question's words, wrapping beside the box it ticks (V3.03), which a
    QCheckBox's own cannot: at 12 px the longest needed 392 px and the tab
    scrolled sideways. The box carries the question as its name, for a screen
    reader. A press on the words, or Enter with the keyboard on them, opens
    the answer (V5.28)."""

    pressed = pyqtSignal()

    def __init__(self, text: str, box: QCheckBox, parent=None):
        super().__init__(text, parent)
        self._box = box
        self.setWordWrap(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setAccessibleName(f"Answer: {text}")
        self.setStyleSheet(
            "QLabel { color: #c8e6c9; font-size: 12px; "
            "border: 1px solid transparent; }"
            "QLabel:focus { border: 1px solid #ffe082; }")

    def keyPressEvent(self, event):  # noqa: N802 (Qt override)
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter,
                           Qt.Key.Key_Space):
            self.pressed.emit()
            return
        super().keyPressEvent(event)

    def mousePressEvent(self, event):  # noqa: N802 (Qt override)
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()             # so the release comes here
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):  # noqa: N802 (Qt override)
        if (event.button() == Qt.MouseButton.LeftButton
                and self.rect().contains(event.position().toPoint())):
            self.pressed.emit()
            return
        super().mouseReleaseEvent(event)


class SiteWalk:
    """The Notes page of :class:`src.site_panel.SitePanel`."""

    def _build_field_notes_page(self, layout):
        from src.field_notes import FIELD_PROMPTS

        info = QLabel("Walk your yard and note what you see.")
        info.setWordWrap(True)
        info.setStyleSheet("color: #90a4ae; font-size: 12px;")
        layout.addWidget(info)

        # F32 (V3.05): the same questions on paper, for the walk itself.
        print_btn = QPushButton("Print this sheet…")
        print_btn.setToolTip("These questions as a page to take outside, with "
                             "your answers so far")
        print_btn.clicked.connect(self.print_field_sheet_requested)
        layout.addWidget(print_btn)

        # Debounce so a flurry of keystrokes emits one update.
        self._fn_timer = QTimer(self)
        self._fn_timer.setSingleShot(True)
        self._fn_timer.setInterval(400)
        self._fn_timer.timeout.connect(
            lambda: self.field_notes_changed.emit(self.get_field_notes()))

        box = QGroupBox("What does the site tell you?")
        box.setStyleSheet(ui_style.GROUP_STYLE)
        box_layout = QVBoxLayout(box)
        box_layout.setSpacing(6)

        self._fn_checks: dict = {}
        self._fn_notes: dict = {}
        self._fn_said: dict = {}
        self._fn_open = None            # the one question whose box is open
        for key, prompt in FIELD_PROMPTS:
            cb = QCheckBox()
            cb.setAccessibleName(prompt)
            cb.toggled.connect(self._fn_edited)
            cb.toggled.connect(lambda on, k=key: self._fn_ticked(k, on))
            words = QuestionWords(prompt, cb)
            words.pressed.connect(lambda k=key: self._fn_press(k))
            question = QHBoxLayout()
            question.setSpacing(6)
            question.addWidget(cb, 0, Qt.AlignmentFlag.AlignTop)
            question.addWidget(words, 1)
            le = QLineEdit()
            le.setPlaceholderText("what you noticed…")
            le.setAccessibleName(f"What you noticed: {prompt}")
            le.setStyleSheet("QLineEdit { " + _FIELD
                             + " border-radius: 3px; padding: 3px; }")
            le.textChanged.connect(self._fn_edited)
            le.returnPressed.connect(lambda: self._fn_show(None))
            said = QLabel("")
            said.setWordWrap(True)
            said.setTextFormat(Qt.TextFormat.PlainText)
            said.setIndent(24)
            said.setStyleSheet("color: #ffe082; font-size: 12px;")
            box_layout.addLayout(question)
            box_layout.addWidget(le)
            box_layout.addWidget(said)
            self._fn_checks[key] = cb
            self._fn_notes[key] = le
            self._fn_said[key] = said
        self._fn_show(None)
        layout.addWidget(box)

        free_label = QLabel("Anything else you noticed")
        free_label.setStyleSheet(
            "color: #a5d6a7; font-size: 12px; font-weight: bold; "
            "padding: 4px 0 2px 0;")
        layout.addWidget(free_label)

        self._fn_free = QTextEdit()
        free_label.setBuddy(self._fn_free)
        self._fn_free.setPlaceholderText(
            "Clay near the fence; the back corner stays wet; "
            "magpies nest in the spruce…")
        self._fn_free.setStyleSheet("QTextEdit { " + _FIELD
                                    + " border-radius: 4px; padding: 6px; }")
        self._fn_free.setMinimumHeight(110)
        self._fn_free.textChanged.connect(self._fn_edited)
        layout.addWidget(self._fn_free)

        # The design journal and the map's notes arrive here (V3.08).
        self._journal_slot = QWidget()
        slot = QVBoxLayout(self._journal_slot)
        slot.setContentsMargins(0, 0, 0, 0)
        slot.setSpacing(0)
        layout.addWidget(self._journal_slot)

        self._build_site_photo_group(layout)

        layout.addStretch()

    # ── The questions ────────────────────────────────────────────────────────

    def _fn_show(self, key) -> None:
        """Open ``key``'s box and shut the rest; ``None`` shuts them all."""
        self._fn_open = key
        for k, le in self._fn_notes.items():
            note = le.text().strip()
            le.setVisible(k == key)
            self._fn_said[k].setText(note)
            self._fn_said[k].setVisible(bool(note) and k != key)

    def _fn_press(self, key) -> None:
        opens = self._fn_open != key
        self._fn_show(key if opens else None)
        if opens:
            self._fn_notes[key].setFocus(Qt.FocusReason.OtherFocusReason)

    def _fn_ticked(self, key, on: bool) -> None:
        if on and not getattr(self, "_fn_loading", False):
            self._fn_show(key)

    def _fn_edited(self, *_args):
        """Any field-notes edit → (debounced) emit, unless we're loading."""
        if getattr(self, "_fn_loading", False):
            return
        self._fn_timer.start()

    def get_field_notes(self) -> dict:
        """Current field-notes as a raw dict (normalized on store by app.py)."""
        observations = {}
        for key, cb in getattr(self, "_fn_checks", {}).items():
            note = self._fn_notes[key].text().strip()
            if cb.isChecked() or note:
                observations[key] = {"checked": cb.isChecked(), "note": note}
        free = self._fn_free.toPlainText().strip() if hasattr(self, "_fn_free") else ""
        return {"observations": observations, "free_text": free}

    def set_field_notes(self, notes):
        """Load a (normalized) field-notes dict into the widgets without
        re-emitting. Called on project open / new project."""
        if not hasattr(self, "_fn_checks"):
            return
        from src.field_notes import normalize
        n = normalize(notes)
        self._fn_loading = True
        try:
            obs = n["observations"]
            for key, cb in self._fn_checks.items():
                entry = obs.get(key) or {}
                cb.setChecked(bool(entry.get("checked")))
                self._fn_notes[key].setText(entry.get("note", ""))
            self._fn_free.setPlainText(n["free_text"])
            self._fn_show(None)
        finally:
            self._fn_loading = False

    # ── The photo under the map (F24, P11) ───────────────────────────────────

    def _build_site_photo_group(self, layout):
        """Import, width, opacity, show/hide, remove. The photo itself is
        placed/redrawn by app.py via src/site_photo_flow.py; this panel only
        drives it."""
        box = QGroupBox("Photo under the map")
        box.setStyleSheet(ui_style.GROUP_STYLE)
        v = QVBoxLayout(box)
        v.setSpacing(6)

        self._sp_add_btn = QPushButton("Add a photo…")
        self._sp_add_btn.setToolTip(
            "A photo of your yard from above, centred on your pin.")
        self._sp_add_btn.clicked.connect(self._on_add_site_photo_clicked)
        v.addWidget(self._sp_add_btn)

        self._sp_controls = QWidget()
        controls = QVBoxLayout(self._sp_controls)
        controls.setContentsMargins(0, 0, 0, 0)
        v.addWidget(self._sp_controls)
        self._sp_status = QLabel("")
        self._sp_status.setWordWrap(True)
        self._sp_status.setStyleSheet("color: #b0bec5; font-size: 12px;")
        controls.addWidget(self._sp_status)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self._sp_width = QDoubleSpinBox()
        self._sp_width.setRange(2.0, 500.0)
        self._sp_width.setSingleStep(1.0)
        self._sp_width.setValue(30.0)
        self._sp_width.setSuffix(" m")
        self._sp_width.valueChanged.connect(
            lambda val: None if self._sp_loading
            else self.site_photo_width_changed.emit(float(val)))
        form.addRow("Width across:", self._sp_width)

        self._sp_opacity = QSlider(Qt.Orientation.Horizontal)
        self._sp_opacity.setRange(10, 100)
        self._sp_opacity.setValue(70)
        self._sp_opacity.valueChanged.connect(
            lambda val: None if self._sp_loading
            else self.site_photo_opacity_changed.emit(val / 100.0))
        form.addRow("Opacity:", self._sp_opacity)
        controls.addLayout(form)

        self._sp_visible = QCheckBox("Show on map")
        self._sp_visible.setChecked(True)
        self._sp_visible.setStyleSheet("color: #c8e6c9; font-size: 12px;")
        self._sp_visible.toggled.connect(
            lambda on: None if self._sp_loading
            else self.site_photo_visible_changed.emit(bool(on)))
        controls.addWidget(self._sp_visible)

        self._sp_remove_btn = QPushButton("Remove the photo")
        self._sp_remove_btn.clicked.connect(self.site_photo_clear_requested)
        controls.addWidget(self._sp_remove_btn)

        self._sp_loading = False
        layout.addWidget(box)
        self.set_site_photo_state(False)

    def _on_add_site_photo_clicked(self):
        from src import export_place
        path = export_place.pick(
            self, "Add site photo",
            "Images (*.jpg *.jpeg *.png *.webp);;All files (*)", "photo")
        if path:
            self.site_photo_import_requested.emit(path)

    def set_site_photo_state(self, available: bool, *, width_m: float = 30.0,
                             opacity: float = 0.7, visible: bool = True,
                             name: str = ""):
        """Show + populate the site-photo controls (called by app.py after
        import / project load / clear). Signals are suppressed while we sync so
        loading a project doesn't echo edits back out."""
        if not hasattr(self, "_sp_width"):
            return
        self._sp_loading = True
        try:
            self._sp_controls.setVisible(available)
            for w in (self._sp_width, self._sp_opacity, self._sp_visible,
                      self._sp_remove_btn):
                w.setEnabled(available)
            if available:
                self._sp_width.setValue(float(width_m))
                self._sp_opacity.setValue(int(round(opacity * 100)))
                self._sp_visible.setChecked(bool(visible))
            self._sp_status.setText(f"Showing: {name}" if name else "")
            self._sp_status.setVisible(bool(name))
        finally:
            self._sp_loading = False
