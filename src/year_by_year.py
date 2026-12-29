"""
year_by_year.py — Design › Over time's *Year by year*: the yard growing up in
front of you (F408, V5.03; docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md.

It was a slider, a paragraph and a plan of sixty lines in a box that scrolled
inside the page. It is the yard from the side now (``growth_picture``), a year
at a time, and under it **only what that year asks of you**: two or three jobs,
each with its sign. The whole plan, with every plant it names, is one press
away in a fold, in the words the printed plan has.

* **The slider is the map's too**: a year chosen here is drawn on the map a
  tenth of a second later (:attr:`YearByYear.shown`), as it always was. On
  planting day the map goes back to the design as it was drawn.
* **The five stages are buttons** (``conversion_plan.MILESTONES``), and *Watch
  it grow* walks the slider through the years, the first ten slowly: that is
  where a planting changes the most.
* **How many plants are full size** is ``timeline_growth``'s count, a range
  where the growth sources disagree (P9); the rest of what it has to say about
  a year waits behind the ⓘ beside it.

The card is handed the design as it changes (:meth:`~YearByYear.set_plants`,
:meth:`~YearByYear.show_schedule`) and works on it only for somebody looking
(:meth:`~YearByYear.refresh`).
"""

from __future__ import annotations

import html
from typing import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPolygonF
from PyQt6.QtWidgets import (
    QAbstractButton, QHBoxLayout, QStackedWidget, QVBoxLayout,
)

from src import growth_picture as gp
from src import picture_style as ps
from src.conversion_plan import MILESTONES, stage_index
from src.design_cards import (
    Card, Choice, Fold, Why, clear, link, marked, slider, text,
)
from src.growth_view import GrowthPicture
from src.pictures import Key, Meter

#: The section's name on the page.
HEADING = "Year by year"
_ABOUT = ("The yard from the side, each plant at its height that summer, in "
          "front of a pale outline of the design full grown. The sizes are "
          "the 3D view's, and the map shows the year you choose as well.")
_EMPTY = "Place plants to watch the yard grow up."
#: How long *Watch it grow* stays on a year (ms): the first ten, then the rest.
_SLOW, _QUICK = 340, 110


def full_size_words(t) -> str:
    """How many of the plants are full grown, in a few words: a range where
    the growth sources disagree."""
    if not t.total:
        return ""
    low, high = (int(100 * n / t.total) for n in (t.least, t.most))
    much = f"{low}%" if low == high else f"{low}–{high}%"
    return f"{much} of plants full size"


def plan_html(schedule) -> str:
    """The whole plan, stage by stage, in the printed plan's words."""
    out = []
    for stage in schedule.stages:
        out.append(f"<p style='margin:6px 0 2px 0; color:{ps.INK};'><b>"
                   f"{html.escape(stage.year_label)} · "
                   f"{html.escape(stage.stage)}</b></p>")
        out += [f"<p style='margin:0 0 2px 10px;'>"
                f"{html.escape(task, quote=False)}</p>"
                for task in stage.tasks]
    return "".join(out)


class _Play(QAbstractButton):
    """Start and stop, drawn: a typeface's own arrow is a coloured picture on
    some systems."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(30, 30)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggled.connect(self._name)
        self._name(False)

    def _name(self, on: bool) -> None:
        self.setAccessibleName("Stop" if on else "Watch it grow")
        self.setToolTip("Stop" if on else "Watch it grow, year by year")
        self.update()

    def enterEvent(self, event):                         # noqa: N802 (Qt)
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):                         # noqa: N802 (Qt)
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#388e3c" if self.underMouse() else "#2e7d32"))
        p.drawEllipse(QRectF(1, 1, 28, 28))
        p.setBrush(QColor("#ffffff"))
        if self.isChecked():
            p.drawRect(QRectF(10, 9.5, 3.6, 11))
            p.drawRect(QRectF(16.4, 9.5, 3.6, 11))
        else:
            p.drawPolygon(QPolygonF([QPointF(11.5, 8.8), QPointF(21.5, 15),
                                     QPointF(11.5, 21.2)]))


class YearByYear(Card):
    """See the module notes."""

    #: The year to draw on the map, once the slider has rested.
    shown = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(HEADING, why=_ABOUT, parent=parent)
        #: Where the design is read from; the page sets it.
        self.project: Callable[[], dict] = dict
        self._plants: list = []
        self._schedule = None
        self._sides: list = []
        self._facing = 0

        self.turn = link("From the back", tip="See the yard from its other "
                                              "side")
        self.turn.clicked.connect(self._turn_round)
        self.head.addWidget(self.turn, 0, Qt.AlignmentFlag.AlignTop)
        self.empty = self.add(text(_EMPTY, "note"))
        self.inside = self.add(clear())
        col = QVBoxLayout(self.inside)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(8)
        self.picture = GrowthPicture()
        col.addWidget(self.picture)
        self.key = Key()
        col.addWidget(self.key)
        col.addLayout(self._build_slider())
        self.stages = Choice([(w, tip) for w, tip in _stage_words()],
                             "The stage to show")
        self.stages.chosen.connect(self._go_to_stage)
        col.addWidget(self.stages)
        col.addLayout(self._build_year())
        self.jobs = QStackedWidget()
        clear(self.jobs)
        col.addWidget(self.jobs)
        self.rings = text("", "note")
        col.addWidget(self.rings)
        self.plan_words = text("", "body")
        self.plan_words.setTextFormat(Qt.TextFormat.RichText)
        self.plan_words.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse)
        self.plan = Fold("The whole plan", self.plan_words)
        col.addWidget(self.plan)
        self._write_plan()
        self._show()

    def _build_slider(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(10)
        self.play = _Play()
        self.play.toggled.connect(self._play)
        row.addWidget(self.play)
        # The range reaches to the slowest plant's maturity once there is a
        # design (``set_plants``).
        self.slider = slider("Year", 0, 20)
        self.slider.setPageStep(5)
        self.slider.valueChanged.connect(self._turned)
        self.slider.sliderPressed.connect(self.stop)
        row.addWidget(self.slider, 1)
        # The map follows once the slider rests.
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(100)
        self.timer.timeout.connect(
            lambda: self.shown.emit(self.slider.value()))
        self._ticker = QTimer(self)
        self._ticker.timeout.connect(self._tick)
        return row

    def _build_year(self) -> QVBoxLayout:
        """The year and its stage; under them how many plants are grown."""
        self.year = text("", "figure", wrap=False)
        self.stage = text("", "body")
        self.more = Why("this year")
        named = QHBoxLayout()
        named.setSpacing(8)
        named.addWidget(self.year)
        named.addWidget(self.stage, 1, Qt.AlignmentFlag.AlignBottom)
        named.addWidget(self.more, 0, Qt.AlignmentFlag.AlignBottom)
        self.full = Meter()
        self.size = text("", "note", wrap=False)
        sized = QHBoxLayout()
        sized.setSpacing(10)
        sized.addWidget(self.full, 1)
        sized.addWidget(self.size)
        col = QVBoxLayout()
        col.setSpacing(3)
        col.addLayout(named)
        col.addLayout(sized)
        return col

    # ── What it is handed ────────────────────────────────────────────────

    def set_plants(self, plants: list) -> None:
        """The design's plants changed. The slider reaches to the slowest
        one's maturity, 20 to 60 years (N5, V4.99); and where it stands past
        planting day the map's year is drawn again (V4.23): a plant placed,
        pulled or moved kept the sizes of the plants before, and a ring where
        one had stood."""
        self._plants = list(plants or [])
        from src.succession import timeline_max_years
        try:
            most = timeline_max_years(self._plants)
        except Exception:                                  # noqa: BLE001
            most = 20
        past = self.slider.value() > most
        self.slider.blockSignals(True)
        self.slider.setMaximum(most)
        self.slider.setPageStep(max(1, most // 4))
        self.slider.blockSignals(False)
        if past or self.slider.value() > 0:
            self.timer.start()

    def show_schedule(self, schedule) -> None:
        """The plan's stages (``conversion_plan``), or ``None``: written on
        the next :meth:`refresh`, for somebody looking."""
        if schedule != self._schedule:
            self._schedule, self._unwritten = schedule, True

    def _write_plan(self) -> None:
        self._unwritten = False
        schedule = self._schedule
        while self.jobs.count():
            old = self.jobs.widget(0)
            self.jobs.removeWidget(old)
            old.deleteLater()
        for stage in (schedule.stages if schedule else ()):
            self.jobs.addWidget(_jobs(stage))
        self.plan_words.setText(plan_html(schedule) if schedule else "")
        self.plan.setVisible(bool(schedule))
        self.jobs.setVisible(bool(schedule))

    def refresh(self) -> None:
        """The design as it is now: from the side, and its plan."""
        if self._unwritten:
            self._write_plan()
        sides = gp.sides_of(self.project() or {})
        if sides != self._sides:
            self._sides = sides
            self._facing = min(self._facing, max(0, len(sides) - 1))
            self._face()
        self._show()

    # ── The year ─────────────────────────────────────────────────────────

    def _turned(self, year: int) -> None:
        if self._sides:
            self.picture.show_year(year)
        self._show()
        self.timer.start()

    def _show(self) -> None:
        """What is under the picture, for the slider's year."""
        some = bool(self._plants or self._sides)
        self.empty.setVisible(not some)
        self.inside.setVisible(some)
        self.turn.setVisible(len(self._sides) > 1)
        year = self.slider.value()
        self.year.setText("Planting day" if year <= 0 else f"Year {year}")
        from src.succession import restoration_stage, year_label
        self.stage.setText("" if year <= 0 else restoration_stage(year))
        self.slider.setAccessibleDescription(year_label(year))
        self._pick_stage()
        if some:
            self._count(year)

    def _count(self, year: int) -> None:
        from src.db.plants import get_plant
        from src.timeline_growth import at_year
        t = at_year(year, self._plants, get_plant)
        # Year 0 is the map with the design as drawn, all of it full size;
        # planting day is none of it.
        some = max(1, t.total) if year > 0 else 0
        self.size.setText(full_size_words(t) if some else "Nursery size")
        self.full.show_share(t.least / some if some else 0.0, t.summary,
                             high=t.most / some if some else 0.0)
        self.more.set_words(t.summary)
        self.rings.setText(
            "Dashed brown rings on the map: their size if the USDA's growth rate "
            "holds." if t.other else "")
        self.rings.setVisible(bool(t.other))

    def _pick_stage(self) -> None:
        i = stage_index(self.slider.value())
        self.stages.choose(i)
        if i < self.jobs.count():
            self.jobs.setCurrentIndex(i)

    def _go_to_stage(self, i: int) -> None:
        self.stop()
        self.slider.setValue(MILESTONES[i][0])

    # ── The two sides of it ──────────────────────────────────────────────

    def _face(self) -> None:
        side = self._sides[self._facing] if self._sides else gp.Side()
        self.picture.show_side(side, self.slider.value())
        self.key.show_key(self.picture.key())
        if len(self._sides) > 1:
            other = self._sides[1 - self._facing].seen
            words = ("From the back" if "back" in other else
                     "From the street" if "street" in other else
                     "From the front")
            self.turn.setText(f"{words} ▸")
            self.turn.setAccessibleName(words)

    def _turn_round(self) -> None:
        self._facing = 1 - self._facing
        self._face()

    # ── Watch it grow ────────────────────────────────────────────────────

    def _play(self, on: bool) -> None:
        if not on:
            self._ticker.stop()
            return
        if self.slider.value() >= self.slider.maximum():
            self.slider.setValue(0)
        self._ticker.start(_SLOW)

    def _tick(self) -> None:
        year = self.slider.value() + 1
        self.slider.setValue(year)
        self._ticker.setInterval(_SLOW if year < 10 else _QUICK)
        if year >= self.slider.maximum():
            self.stop()

    def stop(self) -> None:
        self.play.setChecked(False)

    def start_over(self) -> None:
        """Planting day again, and the map with the design as it was drawn."""
        self.stop()
        self.slider.setValue(0)

    def hideEvent(self, event):                          # noqa: N802 (Qt)
        self.stop()
        super().hideEvent(event)


def _stage_words() -> list:
    """``[(a button's words, what it is called aloud)]``."""
    from src.succession import restoration_stage
    out = [("Planting", "Planting day. The map shows the design as drawn")]
    for i, (year, label) in enumerate(MILESTONES[1:]):
        out.append((label if i == 0 else label.split(" ", 1)[1],
                    f"{label}: {restoration_stage(year).lower()}"))
    return out


def _jobs(stage):
    """A stage's jobs, a line each: its sign, a few words, and the plants it
    is about on asking."""
    from src import glyphs
    from src.conversion_plan import names_words
    box = clear()
    col = QVBoxLayout(box)
    col.setContentsMargins(0, 2, 0, 0)
    col.setSpacing(6)
    for job in stage.jobs:
        line = marked(lambda p, r, key=job.sign: glyphs.job(p, r, key),
                      job.words)
        if job.names:
            line.setToolTip(names_words(job.names))
            line.words.setAccessibleDescription(names_words(job.names))
        col.addWidget(line)
    col.addStretch(1)
    return box
