"""
option_form.py — a yard kind's options as the rows of a form (V5.22, out of
``yard_palette``).

Two places ask what a path is made of or what covers a bed: Placement › Yard,
before it is drawn, and its *Details…* on the map, after (``area_details``).
Both ask with these rows, made from ``yard_kinds``' table (``Kind.options``):
a list for what has choices, a box for a number, a line for words. An option
asked only of some answers (``Option.only``) shows while one of them is given,
in its words: a path of gravel asks *Gravel to add*, one of flagstone nothing.

A question an area never answered stays unanswered (P9): a bed from before
*There now* was asked says *Not said*, and pressing OK does not make it lawn.
"""

from __future__ import annotations

from typing import Callable, Mapping, Optional

from PyQt6.QtWidgets import (
    QComboBox, QDoubleSpinBox, QFormLayout, QLabel, QLineEdit, QWidget,
)

from src import yard_kinds as yk

#: The answer of an area nobody answered for, and of one this version has no
#: words for.
NOT_SAID, AS_IT_IS = "Not said", "As it is"
#: Under the rows, what one of it costs (``loose_ground``).
PRICE_STYLE = "color: #c8e6c9; font-size: 12px;"


def add_rows(form: QFormLayout, kind, said: Optional[Mapping] = None,
             changed: Optional[Callable] = None) -> dict:
    """A row for each of ``kind``'s options at the end of ``form``, holding
    what was ``said``, or its default where ``said`` does not name it. Returns
    the boxes by the option's key; ``changed`` is called whenever one is given
    another answer."""
    boxes = {}
    for opt in kind.options:
        boxes[opt.key] = box = _box(opt, (said or {}).get(opt.key,
                                                          opt.default))
        form.addRow(opt.words + ":", box)

    def follow(*_):
        for opt in kind.options:
            if opt.only:
                _follow(form, kind, opt, boxes)
        if changed is not None:
            changed()

    for box in boxes.values():
        _said(box).connect(follow)
    for opt in kind.options:
        if opt.only:
            _follow(form, kind, opt, boxes)
    return boxes


def _follow(form: QFormLayout, kind, opt, boxes: Mapping) -> None:
    """Show ``opt``'s row while the answer it goes with is given, and say its
    words with that answer in them."""
    key, answers = opt.only
    said, box = value_of(boxes[key]), boxes[opt.key]
    form.setRowVisible(box, said in answers)
    if said in answers:
        named = dict(yk.option(kind, key).choices).get(said, said)
        words = opt.words.format(**{key: named})
        form.labelForField(box).setText(words + ":")
        box.setAccessibleName(words)


def _box(opt, value) -> QWidget:
    if opt.choices:
        box = QComboBox()
        if all(value != one for one, _words in opt.choices):
            box.addItem(AS_IT_IS if value not in (None, "") else NOT_SAID,
                        value)
        for one, words in opt.choices:
            box.addItem(words, one)
        box.setCurrentIndex(max(0, box.findData(value)))
    elif opt.text:
        box = QLineEdit(str(value or ""))
    else:
        step = opt.step or 0.5
        box = QDoubleSpinBox()
        box.setRange(opt.lo, opt.hi)
        box.setSingleStep(step)
        box.setDecimals(0 if step >= 1 else 1 if step >= 0.5 else 2)
        box.setSuffix(f" {opt.unit}" if opt.unit else "")
        box.setSpecialValueText(opt.least)
        box.setValue(float(value if value is not None else opt.lo))
    box.setAccessibleName(opt.words)
    return box


def _said(box: QWidget):
    """The signal of a box given another answer."""
    if isinstance(box, QComboBox):
        return box.currentIndexChanged
    return box.textChanged if isinstance(box, QLineEdit) else box.valueChanged


def value_of(box: QWidget):
    """What a box says."""
    if isinstance(box, QComboBox):
        return box.currentData()
    if isinstance(box, QLineEdit):
        return box.text().strip()
    return round(box.value(), 2)


def price_line() -> QLabel:
    """The line a price is said in: hidden while there is none."""
    line = QLabel("")
    line.setWordWrap(True)
    line.setStyleSheet(PRICE_STYLE)
    line.setVisible(False)
    return line


def say(line: QLabel, words: str) -> None:
    line.setText(words)
    line.setVisible(bool(words))
