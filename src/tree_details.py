"""
tree_details.py — say what a tree already in the yard is (V3.81, F276).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

Two places ask, with one form: the scan's review (``features_scan_flow``),
beside each tree it found, and the map, from a tree's right-click menu
(*Tree details…*). The form is *What it is* (``existing_trees.choices``: not
sure, a conifer, a broadleaf tree, or a catalogue tree by name), *Height* and
(in both, since V3.96) *Crown across*, with a line saying how the tree is
drawn in 3D and, for a scanned tree, what the scan knew of it
(``existing_trees.scan_words``, V3.95). Writing the answer is
``existing_trees.apply_choice``; this module only asks and saves, one undo step
an answer.
"""

from __future__ import annotations

from contextlib import nullcontext

from PyQt6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout, QLabel,
    QVBoxLayout, QWidget,
)

from src import existing_trees

#: The height a person may give a tree, and its crown across, metres.
HEIGHT_RANGE = (1.0, 40.0)
CROWN_RANGE = (1.0, 30.0)


class TreeDetailsForm(QWidget):
    """*What it is* and *Height* for one tree (and, asked for, *Crown
    across*: V3.96), and how it is drawn."""

    def __init__(self, parent=None, trees=None, *, crown: bool = False):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        form = QFormLayout()
        self.what = QComboBox()
        self.what.setAccessibleName("What it is")
        for value, words in existing_trees.choices(trees):
            self.what.addItem(words, value)
        self.height = QDoubleSpinBox()
        self.height.setRange(*HEIGHT_RANGE)
        self.height.setSingleStep(0.5)
        self.height.setDecimals(1)
        self.height.setSuffix(" m")
        self.height.setAccessibleName("Height")
        form.addRow("What it is:", self.what)
        form.addRow("Height:", self.height)
        self.crown = None
        if crown:
            self.crown = QDoubleSpinBox()
            self.crown.setRange(*CROWN_RANGE)
            self.crown.setSingleStep(0.5)
            self.crown.setDecimals(1)
            self.crown.setSuffix(" m")
            self.crown.setAccessibleName("Crown across")
            form.addRow("Crown across:", self.crown)
        lay.addLayout(form)
        self.note = QLabel("")
        self.note.setWordWrap(True)
        self.note.setStyleSheet("color: #b0bec5; font-size: 12px;")
        lay.addWidget(self.note)
        self._props: dict = {}
        self._crown_shown = None
        self._trees = trees
        self.what.currentIndexChanged.connect(self._follow)

    def show_tree(self, props: dict) -> None:
        self._props = props
        i = self.what.findData(existing_trees.choice_of(props))
        self.what.setCurrentIndex(max(0, i))
        self.height.setValue(float(props.get("height_m") or 6.0))
        if self.crown is not None:
            self.crown.setValue(2 * float(props.get("canopy_radius_m") or 3.0))
            self._crown_shown = self.crown.value()
        self.note.setText(self._note(props))

    def _follow(self, *_):
        """The line about the 3D follows the answer as it is chosen."""
        props = dict(self._props)
        existing_trees.apply_choice(props, self.what.currentData(),
                                    trees=self._trees)
        self.note.setText(self._note(props))

    @staticmethod
    def _note(props: dict) -> str:
        # What the scan knew of it first (V3.95): the city's record, measured
        # or estimated, whose the class is; then how it is drawn.
        line = " ".join(w for w in (existing_trees.scan_words(props),
                                    existing_trees.drawn_words(props)) if w)
        if props.get("source") == "canopy-height":
            line += (" Its height was read off a map of tree heights, to "
                     "about 3 m, made from satellite pictures of "
                     f"{_imagery_years()}: a tree felled or planted since is "
                     "not in it.")
        return line

    def answer(self) -> tuple:
        """``(choice, height_m)``."""
        return self.what.currentData(), round(self.height.value(), 1)

    def crown_m(self):
        """The crown across, metres; ``None`` when the form has no box or the
        person left it as shown (a tree with no crown stored is shown 6 m)."""
        if self.crown is None or self.crown.value() == self._crown_shown:
            return None
        return round(self.crown.value(), 1)


def _imagery_years() -> str:
    from src.canopy_tiff import IMAGERY_YEARS
    return IMAGERY_YEARS


class TreeDetailsDialog(QDialog):
    def __init__(self, props: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Tree details")
        lay = QVBoxLayout(self)
        self.form = TreeDetailsForm(self, crown=True)
        self.form.show_tree(props)
        lay.addWidget(self.form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok
                                   | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)


def _checkpoint(main, label: str):
    persistence = getattr(main, "_persistence", None)
    return (persistence.checkpoint(label) if persistence is not None
            else nullcontext())


def save(main, feature: dict, choice: str, height_m: float,
         crown_m=None) -> bool:
    """Write an answer onto a tree, as one undo step, and redraw what reads
    it. Returns whether anything changed."""
    props = dict(feature.get("properties") or {})
    if not existing_trees.apply_choice(props, choice, height_m=height_m,
                                       crown_m=crown_m):
        return False
    with _checkpoint(main, "tree details"):
        feature["properties"] = props
    main._mark_modified()
    main._map_events._reload_existing_features()
    return True


def _exec(dialog) -> int:
    """Run a dialog (tests replace this)."""
    return dialog.exec()


def open_for(main, marker_id: str, struct_id: str, lat: float,
             lng: float) -> bool:
    """The map's *Tree details…*: ask, then save. Returns whether it saved."""
    from src.tree_edit_flow import _find
    feat = _find(main, struct_id, lat, lng)
    if feat is None or (feat.get("properties") or {}).get(
            "element_type") != "existing_tree":
        return False
    from PyQt6.QtWidgets import QWidget as _W
    dialog = TreeDetailsDialog(feat["properties"],
                               main if isinstance(main, _W) else None)
    if not _exec(dialog):
        return False
    choice, height = dialog.form.answer()
    return save(main, feat, choice, height, dialog.form.crown_m())
