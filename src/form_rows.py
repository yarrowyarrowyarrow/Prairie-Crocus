"""
form_rows.py: a form's values wrap, and each stands as tall as its words
(V3.19, R8; a box that grows, F519, V5.20).

Site Info's values arrive with the pin, after the guard against sideways scroll
had measured the empty page: "Aspen Parkland (central AB / SK)  (auto)" beside
"Growing-degree days:" needed 425 px of 402 in DejaVu Sans, the font CI draws
in. A value set at build time and one added later both wrap, so the next row
cannot bring it back.
"""

from __future__ import annotations

from PyQt6.QtCore import QEvent, QObject
from PyQt6.QtWidgets import QFormLayout, QLabel, QWidget


def wrap_values(page: QWidget) -> None:
    """Every value a form on ``page`` shows wraps, in the column's whole width.

    macOS's style holds a form's fields to their size hint, and a wrapped
    label hints at a quarter of 80 characters, so there "May 12 → Sep 18  (128
    days)" was laid out 127 px wide in a row one line tall, and drew as two
    lines cut through the middle (V3.19, QF-5 review). Fusion and Windows
    already grow the fields; this says so for the Mac too."""
    for form in page.findChildren(QFormLayout):
        form.setFieldGrowthPolicy(
            QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        for row in range(form.rowCount()):
            item = form.itemAt(row, QFormLayout.ItemRole.FieldRole)
            value = item.widget() if item is not None else None
            if isinstance(value, QLabel):
                value.setWordWrap(True)
        _PlacedAgain(form)


class _PlacedAgain(QObject):
    """Places a form's rows anew whenever its box gets another size.

    Qt does not by itself. With another row in it the box is made smaller for
    a moment, its rows are squeezed to one line each, and when the box then
    gets the height it asked for they stay squeezed: on a small laptop
    *Advanced tools* cut the last line off the frost dates and the ecoregion.
    """

    def __init__(self, form: QFormLayout):
        super().__init__(form.parentWidget())
        self._form = form
        form.parentWidget().installEventFilter(self)

    def eventFilter(self, _box, event) -> bool:        # noqa: N802 (Qt override)
        if event.type() == QEvent.Type.Resize:
            self._form.update()
        return False
