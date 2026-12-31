"""
year_cards.py — Design › Through the year: the year as a chart to press, and
the pressed month in photographs (F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P10 — see docs/DESIGN_PHILOSOPHY.md.

The owner has called the month by month "far and away the most useful
information" and, twice, too many words. It was twelve lines that opened to
lists of names. Now, in the order the owner gave in V3.55:

* **The year** (``MonthChart``): a column a month in the colours in flower,
  what is in fruit and to harvest beneath. A press opens the month under it.
  This month is open on arrival, or in a quiet month the first ahead with
  something in flower or fruit, until a person presses one; theirs is kept
  while the design changes, and an open 3D view goes to it too
  (``month_opened``, V5.13, F490).
* **The month**: the plants in flower, in fruit and to harvest, the most
  planted first, each its photograph (a press opens the plant's page); people's
  harvest kept apart from the animals' fruit; three animals eating here, each
  with the plant it comes for; one thing to go and look at; the jobs.
* **Caterpillars to birds**: the plants that grow the caterpillars, and the
  chickadee they would raise.
* **Animals that depend on a few plants**: the ones fed here, and dashed, the
  ones a plant could be added for. These two stand side by side where the
  panel is wide enough.

``through_the_year`` works everything out; this only draws. Its caveats (the
animals are records, not promises) are behind an ⓘ beside what they are about.
"""

from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPen
from PyQt6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from src import glyphs
from src import picture_style as ps
from src import through_the_year as year_of
from src.design_cards import Card, Pair, Why, clear, marked, text
from src.month_chart import MonthChart
from src.photo_tiles import (
    TileGrid, animal_rows, animal_tile, plant_rows, plant_tile,
)
from src.pictures import Picture
from src.poison_words import CHECK_FIRST
from src.season_picture import season

#: The page's cards, in reading order (the look-up is ``food_page``'s).
SECTIONS = ("The year, month by month", "Caterpillars to birds",
            "Animals that depend on a few plants")

EMPTY = "Place plants to see their year, and who they feed."
#: The bird the caterpillar story is about, by the name the records use.
CHICKADEE = "Poecile atricapillus"
MONTH_NOTE = ("The month is when the plant offers the food: its flowers, its "
              "fruit, or its leaves from May to September.")


class _Swatch(QWidget):
    """The chart's own colour, at the head of the shelf it counts."""

    def __init__(self, colour: str, parent=None):
        super().__init__(parent)
        self._colour = colour
        self.setFixedSize(12, 20)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        from PyQt6.QtGui import QPainter
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(self._colour))
        p.drawRoundedRect(QRectF(0, 5, 10, 10), 3, 3)


class Shelf(QWidget):
    """A few words and the photographs they are about."""

    def __init__(self, colour: str = "", *, rows: int = 1, why: str = "",
                 parent=None, **grid):
        super().__init__(parent)
        clear(self)
        self._rows = rows
        col = QVBoxLayout(self)
        col.setContentsMargins(0, 2, 0, 0)
        col.setSpacing(5)
        line = QHBoxLayout()
        line.setSpacing(4)
        if colour:
            line.addWidget(_Swatch(colour))
        self.words = text("", "strong", wrap=False)
        line.addWidget(self.words)
        self.why = Why(why, "") if why else None
        if self.why is not None:
            line.addWidget(self.why)
        line.addStretch(1)
        col.addLayout(line)
        self.grid = TileGrid(**grid)
        self.grid.setAccessibleName("")
        col.addWidget(self.grid)

    def show_shelf(self, words: str, tiles: list) -> None:
        """Nothing at all where there is nothing to show."""
        self.words.setText(words)
        self.setVisible(bool(tiles))
        self.grid.show_tiles(tiles, rows=self._rows)


class _Arrow(Picture):
    """*Becomes*, between two photographs."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(26, 26)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        p.setPen(QPen(QColor(ps.CARD), 2))
        p.setBrush(QColor(ps.HEAD))
        p.drawEllipse(QRectF(1.5, 1.5, 23, 23))
        p.setPen(QPen(QColor(ps.CARD), 2.2, Qt.PenStyle.SolidLine,
                      Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.drawLine(8, 13, 18, 13)
        p.drawLine(14, 9, 18, 13)
        p.drawLine(14, 17, 18, 13)


class ChainGrid(TileGrid):
    """Plants, an arrow, and the bird their caterpillars raise: always one
    row, the plants that grow the most first."""

    MORE = False

    def __init__(self, parent=None):
        super().__init__(parent, least=72, most=4, lines=3)
        self._arrow = _Arrow(self)

    def _up(self, n: int) -> list:
        every = len(self._all)
        return (list(range(every)) if every <= n
                else list(range(n - 1)) + [every - 1])

    def _place(self) -> None:
        super()._place()
        last = self._buttons[-1] if len(self._buttons) > 1 else None
        self._arrow.setVisible(last is not None and last.x() > 0)
        if last is not None:
            tall = round(last.width() * last.SHAPE)
            self._arrow.move(last.x() - self.GAP // 2 - 13,
                             last.y() + tall // 2 - 13)
            self._arrow.raise_()


class YearCards(QWidget):
    """The year, the month, the two stories. ``plant_requested(id)`` and
    ``animal_requested(id)`` when a photograph or a name is pressed."""

    plant_requested = pyqtSignal(int)
    animal_requested = pyqtSignal(int)
    #: Somebody pressed a month, here or on the Overview's chart.
    month_opened = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        clear(self)
        self.now = datetime.now().month
        self._picked = 0                 # the month a person pressed
        self._year = None
        self._counts: dict = {}          # plant name -> how many are planted
        self._rows: dict = {}            # plant name -> its catalogue row
        self._animals: dict = {}         # fauna id -> its catalogue row
        self.col = QVBoxLayout(self)
        self.col.setContentsMargins(0, 0, 0, 0)
        self.col.setSpacing(8)
        self._build_year()
        self._build_caterpillars()
        self._build_depends()

    # ── What is on it ────────────────────────────────────────────────────

    def _build_year(self) -> None:
        self.year_card = card = Card(SECTIONS[0])
        self.summary = card.add(text(EMPTY, "note"))
        self.chart = MonthChart(plot=104)
        self.chart.picked.connect(self._on_picked)
        card.add(self.chart)
        self.month_name = text("", "figure", wrap=False)
        self.month_note = text("", "note", wrap=False)
        self.month_note.setAlignment(Qt.AlignmentFlag.AlignBottom)
        self._month_row = clear()
        line = QHBoxLayout(self._month_row)
        line.setContentsMargins(0, 4, 0, 0)
        line.setSpacing(8)
        line.addWidget(self.month_name)
        line.addWidget(self.month_note)
        line.addStretch(1)
        card.add(self._month_row)
        self.gap = card.add(text("Nothing in flower.", "strong"))
        self.gap.setStyleSheet(self.gap.styleSheet().replace(
            ps.INK, ps.STATUS["look"]))
        self.flowers = card.add(self._shelf(ps.FLOWER, rows=2))
        self.fruit = self._shelf(ps.FRUIT, least=80, lines=3)
        self.harvest = self._shelf(ps.HARVEST, why="eating these", least=80,
                                   lines=3)
        self.harvest.why.set_words(CHECK_FIRST)              # F425, V5.09
        self._foods = card.add(Pair(self.fruit, self.harvest, wide=520,
                                    gap=14))
        self.eating = card.add(self._shelf(why="who is eating here", least=88,
                                           most=3))
        self.look = card.add(marked(glyphs.eye, ""))
        self.jobs = card.add(marked(glyphs.trowel, ""))
        self.col.addWidget(card)

    def _shelf(self, colour: str = "", **how) -> Shelf:
        shelf = Shelf(colour, **how)
        shelf.grid.pressed.connect(self._on_pressed)
        shelf.setVisible(False)
        return shelf

    def _build_caterpillars(self) -> None:
        self.nest_card = card = Card(
            SECTIONS[1], why=f"{year_of.CATERPILLAR_WHY} A rough estimate "
            f"from the caterpillars recorded on each plant. Sources: "
            f"{year_of.CATERPILLAR_SOURCE}.")
        self.nest_words = card.add(text("", "strong"))
        self.nest_note = card.add(text(""))
        self.nest = ChainGrid()
        self.nest.pressed.connect(self._on_pressed)
        card.add(self.nest)
        card.col.addStretch(1)

    def _build_depends(self) -> None:
        self.depends_card = card = Card(
            SECTIONS[2], why="Only animals the records say depend on a few "
            "plants; most animals have many.")
        self.depends_words = card.add(text(""))
        self.depends = TileGrid(least=80)
        self.depends.pressed.connect(self._on_pressed)
        card.add(self.depends)
        card.col.addStretch(1)
        self.stories = Pair(self.nest_card, card, wide=560)
        self.col.addWidget(self.stories)

    # ── Filling it ───────────────────────────────────────────────────────

    def show_design(self, placed: list, records=None, structures=(),
                    fed_words: str = "") -> None:
        """Draw everything for the plants ``placed``. ``fed_words`` is how
        many kinds they feed, in the Overview's words."""
        counts = year_of._counts(placed)
        rows = plant_rows(counts)
        self._rows = {r["common_name"]: r for r in rows.values()}
        self._counts = {r["common_name"]: counts.get(pid, 0)
                        for pid, r in rows.items()}
        try:
            self._year = (year_of.year(placed, records=records,
                                       structures=structures)
                          if counts else None)
        except Exception:                                  # noqa: BLE001
            self._year = None
        data = self._year
        self._animals = animal_rows(
            v["fauna_id"] for m in data["months"] for v in m["visitors"]
        ) if data else {}
        for w in (self.chart, self._month_row, self.look, self.jobs):
            w.setVisible(data is not None)
        self.stories.setVisible(bool(counts))
        said = [year_of.flowering_line(data["months"])] if data else [EMPTY]
        self.summary.setText(" ".join(said + ([fed_words] if data else [])))
        if data:
            near = (year_of.NEAR_WORDS if data["near"] else year_of.FAR_WORDS)
            self.eating.why.set_words(f"{near} {MONTH_NOTE}")
            self.chart.show_months(
                season(data["months"], self._rows.values()), now=self.now,
                chosen=self.month())
        self._show_month()
        if counts:
            self._show_caterpillars(placed)
            self._show_depends(counts, records)

    def month(self) -> int:
        """The month open: the one pressed, else this one, or in a quiet
        month the first ahead with something in it."""
        if self._picked or self._year is None:
            return self._picked
        return (year_of.next_active(self._year["months"], self.now)
                or self.now)

    def open_month(self, month: int) -> None:
        """Open ``month``, as a press on the chart would, now or when the
        page is next filled (the Overview's chart leads here)."""
        self._picked = month if 1 <= month <= 12 else 0
        if self._year is not None:
            self.chart.choose(month)
        elif self._picked:
            self.month_opened.emit(month)

    def _on_picked(self, month: int) -> None:
        self._picked = month
        self._show_month()
        self.month_opened.emit(month)

    def _on_pressed(self, key: str) -> None:
        kind, _, arg = key.partition(":")
        if arg.isdigit():
            (self.plant_requested if kind == "plant"
             else self.animal_requested).emit(int(arg))

    # ── A month ──────────────────────────────────────────────────────────

    def plants(self, names) -> list:
        """Tiles for the plants ``names``, the most planted first."""
        order = sorted(dict.fromkeys(names),
                       key=lambda n: (-self._counts.get(n, 0), n))
        return [plant_tile(self._rows.get(n) or {"common_name": n})
                for n in order]

    def _show_month(self) -> None:
        if self._year is None:
            for w in (self.gap, self.flowers, self._foods, self.eating):
                w.setVisible(False)
            return
        month = self._year["months"][self.month() - 1]
        self.month_name.setText(month["name"])
        self.month_note.setText(
            "this month" if month["month"] == self.now else
            "" if month["flowering"] or month["fruit"] or month["harvest"]
            or month["gap"] else "resting")
        self.gap.setVisible(bool(month["gap"]))
        people = [name for name, _part in month["harvest"]]
        for shelf, names, words in (
                (self.flowers, month["flowering"], "in flower"),
                (self.fruit, month["fruit"], "in fruit"),
                (self.harvest, people, "to harvest")):
            tiles = self.plants(names)
            shelf.show_shelf(f"{len(tiles)} {words}", tiles)
        self._foods.setVisible(bool(month["fruit"] or people))
        self.eating.show_shelf("Recorded eating here", [
            self._visitor(v) for v in month["visitors"]])
        for row, words in ((self.look, month["look"]),
                           (self.jobs, "; ".join(month["jobs"]))):
            row.words.setText(words)
            row.setVisible(bool(words))

    def _visitor(self, v: dict):
        """An animal, and under it what it comes for: *nectar from Wild
        Bergamot*, which opens the plant."""
        row = dict(self._animals.get(v["fauna_id"]) or {},
                   id=v["fauna_id"], taxon=v["taxon"])
        plant = self._rows.get(v["plant"])
        return animal_tile(row, v["name"], v["line"][len(v["name"]) + 2:],
                           note_key=f"plant:{plant['id']}" if plant else "")

    # ── The two stories ──────────────────────────────────────────────────

    def _show_caterpillars(self, placed: list) -> None:
        try:
            c = year_of.caterpillars(placed)
        except Exception:                                  # noqa: BLE001
            self.nest_card.setVisible(False)
            return
        self.nest_card.setVisible(True)
        self.nest_words.setText(c["headline"])
        self.nest_card.setAccessibleDescription(c["line"])
        # Which plants is what the photographs say; what to add is not.
        short = c["status"] != "clears"
        self.nest_note.setText(c["advice"] if short else "")
        self.nest_note.setVisible(short)
        tiles = [plant_tile(self._rows.get(n) or {"common_name": n})
                 for n in c["plants"]]
        bird = self._chickadee()
        if bird and tiles:
            tiles.append(animal_tile(bird, faint=c["status"]
                                     in ("none", "short")))
        self.nest.setVisible(bool(tiles))
        self.nest.show_tiles(tiles)

    @staticmethod
    def _chickadee() -> dict:
        try:
            from src.db.plants import get_connection
            conn = get_connection()
            try:
                row = conn.execute("SELECT id FROM fauna WHERE "
                                   "scientific_name = ?",
                                   (CHICKADEE,)).fetchone()
            finally:
                conn.close()
        except Exception:                                  # noqa: BLE001
            return {}
        return animal_rows([row["id"]]).get(row["id"], {}) if row else {}

    def _show_depends(self, plant_ids, records) -> None:
        try:
            d = year_of.depends(plant_ids, records=records)
        except Exception:                                  # noqa: BLE001
            d = {"served": [], "missing": []}
        self.depends_words.setText(
            "" if d["served"] else "None is fed here yet.")
        self.depends_words.setVisible(bool(self.depends_words.text()))
        animals = animal_rows(r["fauna_id"]
                              for r in d["served"] + d["missing"])
        ids = self._ids_of([r["plants"][0] for r in d["missing"]])

        def tiles(rows, faint):
            out = []
            for r in rows:
                first, more = r["plants"][0], len(r["plants"]) - 1
                pid = (self._rows.get(first) or {}).get("id") or ids.get(first)
                out.append(animal_tile(
                    dict(animals.get(r["fauna_id"]) or {}, id=r["fauna_id"],
                         taxon=r["taxon"]), r["name"],
                    f"add {first}" if faint else
                    first + (f" +{more}" if more else ""),
                    faint=faint, note_key=f"plant:{pid}" if pid else ""))
            return out
        # The ones a plant would bring are always on show, dashed, last.
        wanted = tiles(d["missing"], True)
        self.depends.show_tiles(tiles(d["served"], False) + wanted, rows=2,
                                keep=len(wanted))
        self.depends.setVisible(bool(self.depends.tiles()))

    @staticmethod
    def _ids_of(names) -> dict:
        """``{plant name: id}`` for plants the design may not have."""
        names = sorted(set(names))
        if not names:
            return {}
        try:
            from src.db.plants import get_connection
            conn = get_connection()
            try:
                return {r["common_name"]: r["id"] for r in conn.execute(
                    "SELECT id, common_name FROM plants WHERE common_name IN "
                    f"({','.join('?' * len(names))})", names)}
            finally:
                conn.close()
        except Exception:                                  # noqa: BLE001
            return {}

    # ── Whose photographs ────────────────────────────────────────────────

    def tiles(self) -> list:
        """Every photograph the page may show now, for its credits."""
        if self._year is None:
            return []
        grids = [s.grid for s in (self.flowers, self.fruit, self.harvest,
                                  self.eating) if not s.isHidden()]
        return [t for g in grids + [self.nest, self.depends]
                for t in g.tiles()]
