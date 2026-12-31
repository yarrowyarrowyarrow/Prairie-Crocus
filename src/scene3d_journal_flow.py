"""
src/scene3d_journal_flow.py — the field journal in the 3D window (V4.13,
F329; planned in docs/plans/V4.13-a-net-and-a-journal.md): the window's part.

Design principle P11 — see docs/DESIGN_PHILOSOPHY.md (the journal is the
record of having walked up to an animal).

What the journal says is ``src/field_journal.py`` (Qt-free); how it looks is
``html/scene3d/28d-journal.js``. This is the glue: the Walk door's 📓 button,
which reads the ledger afresh and opens the drawer; a catch or a look while it
is open writes the new line in at once; the page's × puts the button up; and
leaving the walk closes it with the rest of the Walk door's tools.
"""

from __future__ import annotations

from src import field_journal

BUTTON = ("📓 Field journal",
          "Everyone you have met in the garden: who you caught with the net, "
          "and who you looked at closely, with when")


def button(win):
    """The Walk door's 📓, checkable, connected; kept as
    ``win._journal_btn``."""
    from PyQt6.QtWidgets import QPushButton

    btn = QPushButton(BUTTON[0])
    btn.setCheckable(True)
    btn.setAccessibleName("Field journal")
    btn.setToolTip(BUTTON[1])
    btn.toggled.connect(lambda on: on_toggled(win, on))
    win._journal_btn = btn
    win.viewer.bridge.journal_shown.connect(lambda on: on_shown(win, on))
    return btn


def on_toggled(win, on: bool) -> None:
    """📓 pressed: read the ledger and open the drawer, or close it."""
    if on:
        push(win)
    win.viewer.show_journal(bool(on))


def push(win) -> None:
    """The journal as the ledger holds it now."""
    win.viewer.set_journal(field_journal.from_database())


def refresh(win) -> None:
    """A catch or a look was just written: the open journal shows it."""
    btn = getattr(win, "_journal_btn", None)
    if btn is not None and btn.isChecked():
        push(win)


def close(win) -> None:
    """Leaving the walk: the journal goes with the net."""
    btn = getattr(win, "_journal_btn", None)
    if btn is not None and btn.isChecked():
        btn.setChecked(False)


def on_shown(win, on: bool) -> None:
    """The page closed the drawer itself (its ×): the button follows,
    without sending the page its own news back."""
    btn = getattr(win, "_journal_btn", None)
    if btn is not None and btn.isChecked() != bool(on):
        btn.blockSignals(True)
        btn.setChecked(bool(on))
        btn.blockSignals(False)
