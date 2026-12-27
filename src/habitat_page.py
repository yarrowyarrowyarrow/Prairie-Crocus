"""
habitat_page.py — Design › Habitat: the score and its seven parts, what would
raise it, how sure we are, and who does the work (F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P6 — see docs/DESIGN_PHILOSOPHY.md.

The page was 488 words on the park: a number, a paragraph about lawn, bulleted
sentences, two bands with a sentence each, two strips of stretched photographs
cut by a scroll bar, five ticks nobody could use yet and a hint over each. The
same facts now, the picture first:

* **The score** on a dial, and its seven parts as bars, each as long as it can
  count for, so the empty end of a bar is what there is to gain. Under them up
  to three things that would raise it most, each a press from where it is done.
* **How sure are we?** The kinds recorded near here as shares of the whole,
  and the natural community's layers ticked.
* **The plants doing the work** and **the animals with the most to eat here**,
  in photographs that open their pages.
* **Two lenses to turn on**: the relationship web on the map (its filters
  appear with it) and what one plant holds up.
* Every figure and sentence that was here is in *What the score is made of*.

``habitat_words`` has the words, ``habitat_score`` the arithmetic. The page is
filled when it is on screen (``AnalysisPanel``'s ``LiveRefresh``); the web and
the list of plants to pull follow every edit, as they have since V2.42.
"""

from __future__ import annotations

from html import escape
from typing import Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from src import habitat_words as words_of
from src import picture_style as ps
from src.design_cards import (
    Card, Fold, Page, Pair, Why, clear, link, nothing, text,
)
from src.habitat_lenses import PullAPlant, RelationshipWeb
from src.photo_tiles import (
    PhotoCredits, TileGrid, animal_rows, animal_tile, plant_rows, plant_tile,
)
from src.pictures import Dial, Key, RangeBars, Shares, Span, Steps
from src.qt_safety import put_away

#: The records' four shares: one green, darker as there are fewer, and for
#: nothing known the empty bar itself.
_RECORD_INK = {"high": "#8ccf91", "medium": ps.LEAF, "low": "#458449",
               "unknown": ps.WELL}
#: How far up its three steps a likeness is.
_STEP = {"high": 3, "medium": 2, "low": 1}


class HabitatPage(Page):
    """See the module notes."""

    plant_requested = pyqtSignal(int)
    animal_requested = pyqtSignal(int)
    #: A target in ``yard_overview_flow``'s words: a filter, a yard kind.
    action_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__("Habitat", parent)
        self._placed: list = []
        self._structures: list = []
        self._lat = self._lng = None
        self._lawn: Optional[dict] = None
        self._ecoregion_at = self._ecoregion = None
        self.result = None

        self.empty = self.add(nothing(words_of.EMPTY))
        self._build_score()
        self._build_sure()
        self.working = self._shelf(
            "Plants doing the work",
            "How many kinds of animal are recorded eating each: its leaves, "
            "nectar, pollen, seed or fruit.")
        self.eating = self._shelf(
            "Animals with the most to eat here",
            "How many of the plants here each is recorded eating. Records of "
            "what eats what, not sightings in your yard.")
        self.web = self.add(RelationshipWeb())
        self.pull = self.add(PullAPlant())
        self._build_folds()
        self.col.addStretch(1)
        self._show_cards(False)

    # ── Building ─────────────────────────────────────────────────────────

    def _build_score(self) -> None:
        card = self.score_card = self.add(Card("Habitat score",
                                               why=words_of.ABOUT))
        top = clear()
        line = QHBoxLayout(top)
        line.setContentsMargins(0, 0, 0, 0)
        line.setSpacing(16)
        self.dial = Dial(size=118)
        line.addWidget(self.dial)
        side = QVBoxLayout()
        side.setSpacing(4)
        side.addStretch(1)
        self.grade = text("", "figure")
        side.addWidget(self.grade)
        self.lawn = text("", "note")
        side.addWidget(self.lawn)
        side.addStretch(1)
        line.addLayout(side, 1)
        self.parts = RangeBars(pale=ps.WELL)
        card.add(Pair(top, self.parts, wide=680, gap=14, shares=(3, 5)))
        self.raise_head = card.add(text("What would raise it", "head"))
        self._raises = QVBoxLayout()
        self._raises.setSpacing(0)
        card.col.addLayout(self._raises)
        self.raises: list = []

    def _build_sure(self) -> None:
        card = self.sure_card = self.add(Card("How sure are we?"))
        near = clear()
        col = QVBoxLayout(near)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(6)
        head = QHBoxLayout()
        head.setSpacing(4)
        head.addWidget(text("Recorded growing here", "strong"), 1)
        self.near_why = Why("records near here")
        head.addWidget(self.near_why)
        col.addLayout(head)
        self.near = Shares()
        col.addWidget(self.near)
        self.near_key = Key()
        col.addWidget(self.near_key)
        self.near_words = text("", "note")
        col.addWidget(self.near_words)
        col.addStretch(1)

        like = clear()
        col = QVBoxLayout(like)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(6)
        head = QHBoxLayout()
        head.setSpacing(4)
        head.addWidget(text("Like the natural community", "strong"), 1)
        self.like_why = Why("the natural community here")
        head.addWidget(self.like_why)
        col.addLayout(head)
        band = QHBoxLayout()
        band.setSpacing(10)
        self.like_steps = Steps()
        band.addWidget(self.like_steps)
        self.like_words = text("", "body")
        band.addWidget(self.like_words, 1)
        col.addLayout(band)
        self.like_key = Key()
        col.addWidget(self.like_key)
        col.addStretch(1)
        card.add(Pair(near, like, wide=520, gap=16))

    def _shelf(self, title: str, why: str) -> TileGrid:
        card = self.add(Card(title, why=why))
        grid = card.add(TileGrid())
        grid.card = card
        grid.pressed.connect(self._pressed)
        return grid

    def _build_folds(self) -> None:
        self.numbers = self.add(Fold("What the score is made of"))
        col = QVBoxLayout(self.numbers.body)
        col.setContentsMargins(0, 0, 0, 0)
        self.table = text("", "body")
        self.table.setTextFormat(Qt.TextFormat.RichText)
        self.table.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse)
        col.addWidget(self.table)
        self.credits = self.add(PhotoCredits(
            lambda: self.working.tiles() + self.eating.tiles()))

    # ── What the page is told ────────────────────────────────────────────

    def set_placed_plants(self, plants: list) -> None:
        """The web and the list of plants to pull follow every edit; the rest
        waits until the page is seen."""
        self._placed = list(plants or [])
        self.web.show_design(self._placed)
        self.pull.show_design(self._placed, self._structures)

    def set_structures(self, structures: list) -> None:
        self._structures = list(structures or [])
        self.pull.show_design(self._placed, self._structures)

    def set_site(self, lat, lng) -> None:
        self._lat, self._lng = lat, lng

    def set_lawn(self, summary: Optional[dict]) -> None:
        """The lawn being converted (``lawn_zones.conversion_summary``), so
        the comparison names the ground it is about (F10)."""
        self._lawn = summary or None
        self.lawn.setText(words_of.lawn_line(self._lawn))

    def ecoregion(self) -> Optional[str]:
        """The pin's ecoregion, kept while the pin stands: the lookup sweeps
        the shipped map's outlines, and the page is redrawn on every edit."""
        if self._lat is None or self._lng is None:
            return None
        at = (self._lat, self._lng)
        if self._ecoregion_at != at:
            try:
                from src.ecoregion import lookup_ecoregion
                self._ecoregion = lookup_ecoregion(*at)
            except Exception:                              # noqa: BLE001
                self._ecoregion = None
            self._ecoregion_at = at
        return self._ecoregion

    def score_words(self) -> str:
        """'87 / 100', or '—' with nothing to score."""
        return f"{self.result.total} / 100" if self.result else "—"

    # ── Filling it ───────────────────────────────────────────────────────

    def refresh(self) -> None:
        """Work the page out from the design as it is now."""
        from src.habitat_score import HabitatScoreError, compute_habitat_score
        try:
            # The ecoregion re-bases the layers onto the reference
            # community's own (F129): a prairie planting is not marked
            # against a forest's stack it was never going to fill.
            self.result = compute_habitat_score(
                self._placed, self._structures, ecoregion=self.ecoregion(),
                site_config={"latitude": self._lat, "longitude": self._lng})
        except HabitatScoreError:
            self.result = None
            self.empty.words.setText("The plant list could not be read.")
        else:
            self.empty.words.setText(words_of.EMPTY)
        self._show_cards(self.result is not None)
        if self.result is None:
            return
        self.pull.set_site(ecoregion=self.ecoregion(), site_config={
            "latitude": self._lat, "longitude": self._lng})
        self._fill_score()
        fidelity, established = self._fill_sure()
        fed = self._fill_shelves()
        self._fill_table(fed, established, fidelity)
        self.credits.fill()

    def _show_cards(self, on: bool) -> None:
        """All of it, none of it, or for a yard with no plant yet (a pond and
        a brush pile score) what does not need one."""
        self.empty.setVisible(not on)
        for w in (self.score_card, self.numbers):
            w.setVisible(on)
        for w in (self.sure_card, self.working.card, self.eating.card,
                  self.web, self.pull, self.credits):
            w.setVisible(on and bool(self._placed))

    def _fill_score(self) -> None:
        from src.habitat_score import habitat_nudges
        r = self.result
        self.dial.show_figure(r.total / 100, str(r.total), "of 100",
                              f"Habitat score: {r.total} of 100, {r.grade}")
        self.grade.setText(r.grade)
        self.lawn.setText(words_of.lawn_line(self._lawn))
        parts = words_of.parts(r)
        self.parts.show_rows(
            [Span(p.name, p.score, p.most, p.count, p.words) for p in parts],
            words="Its seven parts. " + ". ".join(p.words for p in parts))
        while self._raises.count():
            w = self._raises.takeAt(0).widget()
            put_away(w)
        self.raises = habitat_nudges(r, limit=3)
        self.raise_head.setVisible(bool(self.raises))
        for n in self.raises:
            self._raises.addWidget(self._raise(n))

    def _raise(self, nudge: dict) -> QWidget:
        """One thing to add, a press from where it is done."""
        points = round(nudge["headroom"])
        said = f"{nudge['short']}  +{points}"
        if not nudge["target"]:
            line = text(said, "body")
            line.setToolTip(nudge["text"])
            return line
        button = link(said, f"{nudge['short']}, up to {points} points more",
                      nudge["text"])
        button.clicked.connect(
            lambda _on=False, t=nudge["target"]:
            self.action_requested.emit(t))
        return button

    def _fill_sure(self) -> tuple:
        from src.establishment import establishment_for_design, summary_band
        from src.reference_fidelity import _LAYER_WORD, fidelity
        try:
            est = establishment_for_design(self._placed, self.ecoregion())
        except Exception:                                  # noqa: BLE001
            est = {"known": False, "lines": ["The records could not be read."]}
        shares = words_of.records(est)
        self.near.show_parts(
            [(w, n, _RECORD_INK[k]) for k, w, n in shares],
            "Kinds recorded growing here: "
            + ", ".join(f"{n} {w}" for _k, w, n in shares))
        self.near_key.show_key(
            [(_RECORD_INK[k] if k != "unknown" else False, f"{n} {w}")
             for k, w, n in shares])
        self.near.setVisible(bool(shares))
        self.near_words.setVisible(not shares)
        self.near_words.setText("" if shares else
                                " ".join(est.get("lines") or []))
        self.near_why.set_words(
            " ".join([summary_band(est).blurb if len(shares) == 1 else
                      "Counted from collected and photographed plants with a "
                      "place on the map, in your ecoregion: twenty or more is "
                      "well recorded, eight to nineteen recorded, three to "
                      "seven barely recorded.",
                      *(est.get("lines") or [])]) if shares else "")

        try:
            like = fidelity(self._placed, self.ecoregion())
        except Exception:                                  # noqa: BLE001
            from src.confidence import UNKNOWN
            like = {"band": UNKNOWN, "layers": {}, "lines": []}
        band = like["band"]
        self.like_steps.setVisible(band.known)
        self.like_steps.show_step(_STEP.get(band.key, 0), band.label)
        self.like_words.setText(band.label)
        self.like_key.show_key(
            [(bool(d.get("present")), _LAYER_WORD.get(k, k))
             for k, d in (like.get("layers") or {}).items()],
            words=" ".join(like.get("lines") or []))
        self.like_why.set_words(" ".join([band.blurb,
                                          *(like.get("lines") or [])]))
        return like, est

    def _fill_shelves(self) -> dict:
        """The two shelves of photographs, and what the design is recorded as
        food for."""
        from src import what_it_feeds as feeds
        ids = sorted(self.result.scored_plant_ids)
        records = feeds.yard_records(self._lat, self._lng)
        rows, food = plant_rows(ids), feeds.plant_food(ids)
        working = words_of.workers(self.result, rows, food)
        self.working.show_tiles(
            [plant_tile(row, note, f"{n} kinds" if n != 1 else "1 kind")
             for row, n, note in working], rows=1)
        self.working.card.setVisible(bool(working))

        fed = [a for a in feeds.animals_fed(ids) if a["food"]
               and feeds.counted(records, a)]
        best = words_of.best_fed(fed)
        photos = animal_rows(a["fauna_id"] for a in best)
        tiles = []
        for a in best:
            row = photos.get(a["fauna_id"])
            if row:
                n = sum(1 for kinds in a["plants"].values()
                        if any(k in feeds.FOOD_KINDS for k in kinds))
                tiles.append(animal_tile(
                    row, a["name"], f"{n} plant{'s' if n != 1 else ''} here"))
        self.eating.show_tiles(tiles, rows=1)
        self.eating.card.setVisible(bool(tiles))
        return feeds.food_counts(ids, records=records)

    def _fill_table(self, fed: dict, est: dict, like: dict) -> None:
        """Everything the pictures stand for, as a table and sentences."""
        cell = "<td style='padding:2px 14px 2px 0'>"
        rows = "".join(
            f"<tr>{cell}{escape(p.name)}</td>{cell}{escape(p.count)}</td>"
            f"<td align='right' style='padding:2px 0'>{p.score:g} of "
            f"{p.most:g}</td></tr>"
            for p in words_of.parts(self.result))
        said = words_of.notes(self.result, self._placed, fed, lat=self._lat,
                              lng=self._lng)
        said += (est.get("lines") or []) + (like.get("lines") or [])
        said.append(words_of.KEYSTONE)
        self.table.setText(
            f"<b>{escape(self.result.grade)}: {self.score_words()}</b>"
            f"<table cellspacing='0'>{rows}</table>"
            + "".join(f"<p style='margin:5px 0 0 0'>{escape(line, quote=False)}</p>"
                      for line in said))

    def _pressed(self, key: str) -> None:
        kind, _, which = key.partition(":")
        if which.isdigit():
            (self.plant_requested if kind == "plant"
             else self.animal_requested).emit(int(which))
