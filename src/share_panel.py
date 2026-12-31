"""
share_panel.py — Share: what leaves the app (V3.08).

The V3.05 surface audit found the ways a design leaves the app in four places:
File's three exports, Learn › Present (the narrated tour), View › Growth
Snapshots, and the 3D preview's Presentation still and Before / after. The owner
moved Present out of Learn ("presenting a design is an output") and Where to buy
off Site Info, and said yes to the 3D preview's outputs going here too. One
page since V3.79, when the owner retired Present (F258):

  * **Export** — the PDF, the planting plan, the order file, Growth Snapshots,
    a 3D picture and before / after, and **Where to buy**, beside the buy list
    it serves.

The Export page only calls what the File menu and the 3D preview already do;
nothing here is a second way of exporting. The 3D outputs open the preview,
because that is where they are drawn; a picture is of the view the person finds
there (F485, V5.13).
"""

from __future__ import annotations

from PyQt6.QtCore import QEvent, QTimer
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout,
    QWidget,
)

from src.ui_style import BTN_PRIMARY

#: The app's one primary colour (F209), the label at the left.
_PRIMARY = BTN_PRIMARY + "QPushButton { text-align: left; padding: 6px 10px; }"
_HEAD_STYLE = ("color: #a5d6a7; font-size: 13px; font-weight: bold; "
               "padding: 8px 0 2px 0;")
_NOTE_STYLE = "color: #90a4ae; font-size: 12px;"


def _open_picture(main):
    from src.scene3d_picture_flow import find_a_view
    from src.scene3d_window import open_3d_view
    # Neither picture wants a glide to the plant whose page is open over the
    # map, whose card would be left open over it (V4.23).
    find_a_view(open_3d_view(main, chosen=False))


def _open_before_after(main):
    from src.scene3d_window import open_3d_view
    open_3d_view(main, chosen=False)._on_before_after()


def _open_snapshots(main):
    from src.snapshot_window import open_snapshot_view
    open_snapshot_view(main)


def snapshots_gives(project) -> str:
    """What Growth Snapshots gives for ``project``: the years its window draws,
    read from ``snapshot_timeline.project_years``, the window's own rule
    (V3.19, QF-13, R28). The line said "1, 5, 15 and 30 years" while the
    window, which stops when the slowest plant is full grown, drew 1, 5, 15
    and 20 for the worked example."""
    from src.snapshot_timeline import listed_years, project_years
    try:
        years = project_years(project or {})
    except Exception:                                      # noqa: BLE001
        years = []
    if not years:
        return "the design as it grows, year by year"
    return f"the design at {listed_years(years)}"


#: ``(section, [(button, what it gives, action(main))])``, in the order a
#: person needs them: the documents to take outside, then the pictures. What
#: it gives is a sentence, or a function of the design for a line that
#: depends on it.
EXPORTS = (
    ("Take it outside", (
        ("Print the plan (PDF)…",
         "what to buy, a drawing of every bed, and each year's work",
         lambda main: main._on_export_pdf()),
        ("Planting plan…", "what to buy and where it goes, as text",
         lambda main: main._on_export_shopping_list()),
        ("Order file…", "the buy list as a spreadsheet, by supplier",
         lambda main: main._on_export_order_file()),
    )),
    ("Pictures", (
        ("Growth Snapshots…", snapshots_gives, _open_snapshots),
        ("3D picture…", "opens the 3D view: find the view you like there, then "
         "press Save a picture", _open_picture),
        ("Before / after…", "the yard now beside the design grown",
         _open_before_after),
    )),
)


class SharePanel(QWidget):
    """The Share tab: the Export page (Present retired in V3.79, F258)."""

    def __init__(self, main, parent=None):
        super().__init__(parent)
        from src.fill_tab_widget import FillTabWidget
        from src.ui_style import inner_tab_stylesheet
        self._main = main
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(0)
        self._tabs = FillTabWidget()
        self._tabs.setDocumentMode(True)
        self._tabs.tabBar().setUsesScrollButtons(False)
        self._tabs.tabBar().setExpanding(True)
        self._tabs.setStyleSheet(inner_tab_stylesheet())
        # One page: no strip of one tab over it (F258, V3.79).
        self._tabs.setTabBarAutoHide(True)
        layout.addWidget(self._tabs)
        self.export_page = self._build_export()
        self._tabs.addTab(self.export_page, "Export")
        # A line that depends on the design is read again when the page comes
        # on screen and after edits while it is there (V3.19, QF-13).
        self._follow = QTimer(self)
        self._follow.setSingleShot(True)
        self._follow.setInterval(150)
        self._follow.timeout.connect(self.refresh_lines)
        self.export_page.installEventFilter(self)

    def _build_export(self) -> QScrollArea:
        page = QScrollArea()
        page.setWidgetResizable(True)
        page.setFrameShape(QFrame.Shape.NoFrame)
        body = QWidget()
        page.setWidget(body)
        lay = QVBoxLayout(body)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(6)
        self.buttons: dict = {}
        self.notes: dict = {}
        self._live: list = []      # (button, note, gives(project))
        self.sections: dict = {}
        for section, rows in EXPORTS:
            # Each section in its own container, so the pictures can wait
            # behind View → Advanced tools (V3.21, src/advanced_tools.py).
            holder = QWidget()
            holder_lay = QVBoxLayout(holder)
            holder_lay.setContentsMargins(0, 0, 0, 0)
            holder_lay.setSpacing(6)
            lay.addWidget(holder)
            self.sections[section] = holder
            head = QLabel(section)
            head.setStyleSheet(_HEAD_STYLE)
            holder_lay.addWidget(head)
            for words, gives, action in rows:
                row = QHBoxLayout()
                btn = QPushButton(words)
                btn.setStyleSheet(_PRIMARY)
                btn.clicked.connect(lambda _c=False, a=action: a(self._main))
                row.addWidget(btn)
                note = QLabel("")
                note.setWordWrap(True)
                note.setStyleSheet(_NOTE_STYLE)
                if callable(gives):
                    self._live.append((btn, note, gives))
                else:
                    _say(btn, note, gives)
                row.addWidget(note, 1)
                holder_lay.addLayout(row)
                self.buttons[words] = btn
                self.notes[words] = note
        self.pictures = self.sections["Pictures"]
        # One width, so what each gives lines up beside it (V5.09).
        for btn in self.buttons.values():
            btn.ensurePolished()
        width = max(b.sizeHint().width() for b in self.buttons.values())
        for btn in self.buttons.values():
            btn.setMinimumWidth(width)
        self.refresh_lines()
        # Where to buy arrives here from Site Info (src/side_panel_layout.py).
        self._export_layout = lay
        lay.addStretch()
        return page

    def add_to_export(self, widget: QWidget) -> None:
        """Put ``widget`` at the end of the Export page, above its stretch."""
        lay = self._export_layout
        lay.insertWidget(lay.count() - 1, widget)

    def refresh_lines(self) -> None:
        """Say again what the lines that depend on the design say."""
        project = getattr(self._main, "_project", None)
        for btn, note, gives in self._live:
            _say(btn, note, gives(project))

    def design_changed(self) -> None:
        """The design changed (``follow_design.request_sync``): read the lines
        again once the edits pause, if the page is on screen."""
        if self.export_page.isVisible():
            self._follow.start()

    def eventFilter(self, obj, event) -> bool:                 # noqa: N802
        if obj is self.export_page and event.type() == QEvent.Type.Show:
            self.refresh_lines()
        return False


def _say(btn: QPushButton, note: QLabel, gives: str) -> None:
    note.setText(gives)
    # Beside the button, so not in a pop-up over it as well (V5.28).
    btn.setAccessibleDescription(gives[:1].upper() + gives[1:])
