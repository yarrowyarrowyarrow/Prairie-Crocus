"""
status_line.py — the window's bottom line, silent until it has something to say
(V5.09, F418).

It opened on "Lat: — , Lng: —", "Zone: —" and "Mode: Ready", three labels for
nothing, on a screen a person planting a yard meets first. Now each label is
there once it holds something:

  * the zone, once a pin or an outline gives one;
  * this month's jobs, once there are plants (``month_tasks``);
  * the tool in hand and what to do with it, while there is one (``Ready`` is
    how the callers say that there is none);
  * the pointer's latitude and longitude, with Advanced tools on: a hidden box
    of ``advanced_tools.ADVANCED_CONTROLS``.

What only happened ("Outline added") is a passing message, never the tool's
line: that line is an instruction, and stays as long as the tool does.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel, QStatusBar

from src.climate import zone_label
from src.elided_label import ElidedLabel

#: What a caller says when no tool is in hand.
READY = "Ready"

#: The thin line after a label that says something. An empty one has none, and
#: takes no room: hiding it instead would fight the bar, which hides and shows
#: its labels itself round every passing message.
_ENDED = "QLabel { border-right: 1px solid #37474f; padding: 0 8px 0 2px; }"


def build(main) -> QStatusBar:
    """The bar and its four labels, on ``main`` under the names the rest of
    the app writes to."""
    main._sb_coords = QLabel("")
    main._sb_zone = QLabel("")
    main._sb_mode = QLabel("")
    for label in (main._sb_zone, main._sb_mode):     # a design file's words
        label.setTextFormat(Qt.TextFormat.PlainText)
    # Cut to fit rather than widening the window (src/elided_label.py).
    main._sb_tasks = ElidedLabel("")
    main._sb_tasks.setStyleSheet("color: #a5d6a7; font-size: 12px;")
    main._sb_coords.setMinimumWidth(220)     # or it breathes with the pointer
    main._sb_mode.setContentsMargins(0, 0, 8, 0)     # clear of the window's edge
    bar = QStatusBar(main)
    # An empty label is no patch of the panels' colour on the bar's.
    bar.setStyleSheet("QLabel { background: transparent; }")
    bar.addWidget(main._sb_coords)
    bar.addWidget(main._sb_zone)
    bar.addWidget(main._sb_tasks, 1)
    bar.addPermanentWidget(main._sb_mode)
    return bar


def _say(label: QLabel, text: str) -> None:
    if bool(text) != bool(label.text()):
        label.setStyleSheet(_ENDED if text else "")
    label.setText(text)


def show_zone(main, zone) -> None:
    """The hardiness zone, or nothing while there is no place to have one."""
    _say(main._sb_zone, "" if zone is None else zone_label(zone))


def show_mode(main, text: str) -> None:
    """The tool in hand and what to do with it; nothing for :data:`READY`."""
    main._sb_mode.setText("" if text == READY else text)


def show_pointer(main, lat: float, lng: float) -> None:
    _say(main._sb_coords, f"Lat: {lat:.5f} , Lng: {lng:.5f}")
