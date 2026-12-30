"""
area_details.py — what a drawn path or bed is made of, asked again (V5.22,
F526 and F534).

A right-click on it says *Details…*, as a tree's does (``tree_details``): the
same questions the Yard tab asked before it was drawn (``option_form``), with
what it costs under them, so that a path can be gravel for a moment and
flagstone again. Until V5.22 it had to be taken away and drawn once more, and
somebody comparing two prices did that twice. One undo step an answer.

:func:`priced` puts what an area costs under the pointer on the map when it is
drawn or reshaped, in the words every other place uses (``loose_ground``).
"""

from __future__ import annotations

from contextlib import nullcontext

from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QFormLayout, QVBoxLayout, QWidget,
)

from src import loose_ground, option_form
from src import yard_kinds as yk


class AreaDetailsDialog(QDialog):
    def __init__(self, feature: dict, parent=None):
        super().__init__(parent)
        self._feature = feature
        kind = yk.kind_of(feature)
        self.setWindowTitle(f"{kind.words} details")
        lay = QVBoxLayout(self)
        form = QFormLayout()
        self.boxes = option_form.add_rows(form, kind, yk.answers_of(feature),
                                          self._say_price)
        lay.addLayout(form)
        self.price = option_form.price_line()
        lay.addWidget(self.price)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok
                                   | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)
        self._say_price()

    def answers(self) -> dict:
        return {key: option_form.value_of(box)
                for key, box in self.boxes.items()}

    def _say_price(self) -> None:
        option_form.say(self.price, loose_ground.words_for(dict(
            self._feature,
            properties=yk.answered(self._feature, self.answers()))))


def _exec(dialog) -> int:
    """Run a dialog (tests replace this)."""
    return dialog.exec()


def _area(main, shape_id: str):
    """The drawn area of that id with something to change about it."""
    found = next((f for f in (main._project or {}).get("features", [])
                  if (f.get("properties") or {}).get("shape_id") == shape_id),
                 None)
    return found if found is not None and yk.has_details(found) else None


def open_for(main, shape_id: str) -> bool:
    """The map's *Details…*: ask, then save. Returns whether it saved."""
    feature = _area(main, shape_id)
    if feature is None:
        return False
    dialog = AreaDetailsDialog(feature,
                               main if isinstance(main, QWidget) else None)
    return bool(_exec(dialog)) and save(main, feature, dialog.answers())


def save(main, feature: dict, answers: dict) -> bool:
    """Write the answers onto the area as one undo step, and draw it again in
    its place. Returns whether anything changed."""
    from src.project import feature_to_shape
    if answers == yk.answers_of(feature):
        return False
    props = yk.answered(feature, answers)
    persistence = getattr(main, "_persistence", None)
    with (persistence.checkpoint(f"{yk.kind_of(feature).words.lower()} details")
          if persistence is not None else nullcontext()):
        feature["properties"] = props
    drawn = feature_to_shape(feature)
    if drawn is not None:
        main.map_widget.load_shape(drawn)
    main._mark_modified()
    return True


def priced(main, feature: dict) -> str:
    """What one area costs, said under the pointer on the map from now on, and
    returned for the line that says it was drawn: ". Gravel: about $130–$240,
    delivery apart", or "" (then the map is told nothing: a new area has no
    price there, and a reshaped one's was taken away by the map itself)."""
    words = loose_ground.words_for(feature)
    if not words:
        return ""
    main.map_widget.set_area_note(
        (feature.get("properties") or {}).get("shape_id") or "", words)
    return f". {words}"
