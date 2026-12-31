"""
fruit_tree_form.py — the *Fruit tree* row of the Yard list (V5.21, F527): which
fruit, how large it grows, and what it asks for before it bears.

The owner, 29 December 2026, asked for "orchard style fruit trees (apple, pear,
plum, cherry)" in a park design. They are things of the yard and no plants of
the design (``src/fruit_trees.py`` says why, and holds every fact shown here);
this is the form alone, under the Yard list's own name and *Place on the map*
button (``src/yard_palette.py``).
"""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox, QDoubleSpinBox, QFormLayout, QLabel, QVBoxLayout, QWidget,
)

from src import fruit_trees

#: What a person may type for a grown tree, metres: from one on a dwarfing
#: rootstock to one on a seedling's.
HEIGHT_RANGE = (1.5, 10.0)
CROWN_RANGE = (1.0, 10.0)


class FruitTreeForm(QWidget):
    #: Another fruit chosen: the map, when it is already placing one, goes on
    #: with this one.
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        form = QFormLayout()
        self.which = QComboBox()
        self.which.setAccessibleName("Which fruit")
        for rec in fruit_trees.trees():
            self.which.addItem(rec["common_name"].capitalize(), rec["key"])
        self.height = self._metres("Height when grown", HEIGHT_RANGE)
        self.crown = self._metres("Crown when grown", CROWN_RANGE)
        form.addRow("Which fruit:", self.which)
        form.addRow("Height when grown:", self.height)
        form.addRow("Crown when grown:", self.crown)
        lay.addLayout(form)
        self.note = QLabel("")
        self.note.setWordWrap(True)
        self.note.setStyleSheet("color: #b0bec5; font-size: 12px;")
        lay.addWidget(self.note)
        self.which.currentIndexChanged.connect(self._follow)
        self._follow()

    @staticmethod
    def _metres(words: str, limits: tuple) -> QDoubleSpinBox:
        box = QDoubleSpinBox()
        box.setRange(*limits)
        box.setSingleStep(0.5)
        box.setDecimals(1)
        box.setSuffix(" m")
        box.setAccessibleName(words)
        return box

    def record(self) -> dict:
        return fruit_trees.by_key(self.which.currentData()) or {}

    def _follow(self, *_):
        """The size most of this fruit's trees grow to, and what to know."""
        rec = self.record()
        if not rec:
            return
        self.height.setValue(rec["mature_height_meters"])
        self.crown.setValue(rec["mature_canopy_m"])
        self.height.setToolTip(fruit_trees.size_words(rec))
        self.note.setText(" ".join(w for w in (
            fruit_trees.needs(rec), fruit_trees.hardy_words(rec)) if w))
        self.changed.emit()

    def props(self) -> dict:
        """The tree as the design stores it."""
        return fruit_trees.props_for(self.which.currentData(),
                                     self.height.value(), self.crown.value())

    def struct_def(self) -> dict:
        """The tree as the map places it."""
        from src.db.structures import feature_def_of
        return feature_def_of(self.props())
