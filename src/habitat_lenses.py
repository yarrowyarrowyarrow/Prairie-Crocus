"""
habitat_lenses.py — Design › Habitat's two things to try: the relationship web
drawn on the map (F5) and what one plant holds up (F46). F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md.

Design principle P3 — see docs/DESIGN_PHILOSOPHY.md.

Both follow every edit, seen or not. A list of plants rebuilt only when a
button was pressed was reported (V2.42) as "a somewhat arbitrary list", which
is what it had become; and a web that is on should grow as a shrub is placed.

* **The web's filters come with the web** (V5.03): five ticks that did
  nothing until another was ticked stood on the page with a sentence over
  them. ``overlay_switches`` still holds them while it is off.
* **A person's choice of plant survives an edit**, and is dropped only when
  that plant leaves the design; the answer is worked out again with it, so it
  never describes the design before.
"""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QCheckBox, QComboBox, QVBoxLayout

from src import glyphs
from src import picture_style as ps
from src.design_cards import (
    Card, Fold, Pair, clear, let_wheel_through, marked, text,
)
from src.habitat_words import pulled

#: The web's filters: ``(key, its words, its tip, on at first, the edge kinds
#: it turns on)``. Grouped rather than listed one a kind: seven boxes are a
#: database's schema wearing a page, and the question is "show me the food
#: web", not "show me seed_food". Every kind is offered once
#: (``tests/test_relationship_graph.py``).
WEB_LAYERS = (
    ("food", "Food", "Who eats, sips and lays eggs here", True,
     ("larval_host", "nectar", "pollen", "fruit_food", "seed_food")),
    ("shelter", "Shelter", "Nest sites and cover", True,
     ("nesting", "cover")),
    ("companion", "Companion plants", "Good together, or best kept apart",
     False, ("companion_friend", "companion_enemy")),
    ("community", "Same community", "Plants of one plant community", False,
     ("co_planted",)),
    ("derived", "Feeding the same animals",
     "Inferred: two plants recorded as food for one animal", False,
     ("shared_fauna",)),
)

_BOX = (f"QCheckBox {{ color: {ps.BODY}; font-size: {ps.TEXT}px; "
        "background: transparent; min-height: 24px; }"
        "QCheckBox:disabled { color: #6b8a72; }")


class RelationshipWeb(Card):
    """The switch, its filters, and what the picture on the map holds."""

    overlay_requested = pyqtSignal(dict)
    overlay_cleared = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(
            "Relationship web",
            why="Draws on the map which plants feed, host and shelter which "
                "animals. The animals sit on a ring outside the planting: a "
                "diagram, not where they live.", parent=parent)
        self._placed: list = []
        self.toggle = QCheckBox("Show the relationship web on the map")
        self.toggle.setStyleSheet(_BOX)
        self.toggle.toggled.connect(self._turned)
        self.add(self.toggle)
        halves = [clear(), clear()]
        for half in halves:
            col = QVBoxLayout(half)
            col.setContentsMargins(18, 0, 0, 0)
            col.setSpacing(0)
        self.boxes: dict = {}
        for i, (key, words, tip, on, _kinds) in enumerate(WEB_LAYERS):
            box = QCheckBox(words)
            box.setChecked(on)
            box.setToolTip(tip)
            box.setStyleSheet(_BOX)
            box.toggled.connect(self._refiltered)
            halves[i // 3].layout().addWidget(box)
            self.boxes[key] = box
        for half in halves:
            half.layout().addStretch(1)
        self.filters = self.add(Pair(*halves, wide=360, gap=0))
        self.summary = self.add(text("", "note"))
        self.more = self.add(Fold("More about this web"))
        self.details = text("", "note")
        col = QVBoxLayout(self.more.body)
        col.setContentsMargins(0, 0, 0, 0)
        col.addWidget(self.details)
        self._show(False)

    def _show(self, on: bool) -> None:
        self.filters.setVisible(on)
        self.summary.setVisible(on)
        self.more.setVisible(on and bool(self.details.text()))

    def kinds(self) -> tuple:
        """The edge kinds the ticked filters select."""
        return tuple(k for key, _w, _t, _on, kinds in WEB_LAYERS
                     if self.boxes[key].isChecked() for k in kinds)

    def show_design(self, placed: list) -> None:
        self._placed = placed
        if self.toggle.isChecked():
            self._draw()

    def _turned(self, on: bool) -> None:
        self._show(on)
        if on:
            self._draw()
        else:
            self.overlay_cleared.emit()

    def _refiltered(self, _on: bool) -> None:
        if self.toggle.isChecked():
            self._draw()

    def _draw(self) -> None:
        """Work the web out and send it to the map. Never raises: a lens that
        can break the page is worse than none."""
        kinds = self.kinds()
        try:
            from src.relationship_graph import (
                build_relationship_graph, summary_lines)
            graph = build_relationship_graph(self._placed, kinds=kinds)
            lines = summary_lines(graph)
        except Exception as exc:                           # noqa: BLE001
            self._say([f"Relationship web unavailable: {exc}"])
            self.overlay_cleared.emit()
            return
        self._say(lines if kinds else ["Pick at least one of these to draw."])
        self.overlay_requested.emit(graph)

    def _say(self, lines: list) -> None:
        """What the web holds, and folded under it what it leaves out and
        whose records it draws."""
        self.summary.setText(lines[0] if lines else "")
        self.details.setText("\n".join(lines[1:]))
        self.more.setVisible(len(lines) > 1)


class PullAPlant(Card):
    """Pick a plant, and see what the design would lose without it."""

    NONE, PICK = "Place plants first", "— pick a plant to test —"

    def __init__(self, parent=None):
        super().__init__("What does each plant hold up?", parent=parent)
        self._placed: list = []
        self._structures: list = []
        self.site: dict = {}
        self.combo = QComboBox()
        self.combo.setAccessibleName("Plant to pull")
        self.combo.setToolTip(
            "Pick a plant to see what removing it would cost: the animals "
            "left with nothing here, and the score.")
        self.combo.setMinimumContentsLength(12)
        self.combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        let_wheel_through(self.combo)
        self.combo.currentIndexChanged.connect(self._pulled)
        self.add(self.combo)
        self.answer = clear()
        col = QVBoxLayout(self.answer)
        col.setContentsMargins(0, 2, 0, 0)
        col.setSpacing(4)
        self.verdict = text("", "body")
        col.addWidget(self.verdict)
        self.score = text("", "note")
        col.addWidget(self.score)
        self._lost = QVBoxLayout()
        self._lost.setSpacing(3)
        col.addLayout(self._lost)
        self.answer.setVisible(False)
        self.add(self.answer)
        self.show_design([], [])

    def set_site(self, **site) -> None:
        """What the page scores with (``ecoregion``, ``site_config``), so
        that the card and the dial say one score."""
        if site != self.site:
            self.site = site
            self._pulled()

    def show_design(self, placed: list, structures: list) -> None:
        self._placed, self._structures = placed, structures
        combo, before = self.combo, self.combo.currentData()
        names: dict = {}
        for p in placed:
            pid = p.get("plant_id")
            if pid is not None and pid not in names:
                names[pid] = p.get("common_name") or f"plant {pid}"
        combo.blockSignals(True)
        combo.clear()
        combo.addItem(self.PICK if names else self.NONE, None)
        for pid, name in sorted(names.items(), key=lambda kv: kv[1].lower()):
            combo.addItem(name, pid)
        combo.setEnabled(bool(names))
        if before in names:
            combo.setCurrentIndex(combo.findData(before))
        combo.blockSignals(False)
        self._pulled()

    def _pulled(self, *_) -> None:
        pid, r = self.combo.currentData(), None
        if pid is not None:
            try:
                from src.plant_impact import pull_plant_impact
                r = pull_plant_impact(self._placed, self._structures, int(pid),
                                      **self.site)
            except Exception:                              # noqa: BLE001
                r = None              # never let a lens break the page
        self.answer.setVisible(r is not None)
        if r is None:
            return
        lead, score, gone = pulled(r)
        self.verdict.setText(lead)
        self.score.setText(score)
        while self._lost.count():
            w = self._lost.takeAt(0).widget()
            w.setParent(None)
            w.deleteLater()
        for taxon, words in gone:
            row = marked(lambda p, r, t=taxon: glyphs.animal(
                p, r, t, ps.STATUS["look"], ps.CARD), words)
            row.words.setAccessibleName(f"Left with nothing here: {words}")
            self._lost.addWidget(row)
