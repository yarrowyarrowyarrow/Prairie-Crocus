"""
food_page.py — Design › Through the year: the design's year (``year_cards``)
and, folded at its foot, any animal looked up (V3.08; reordered V3.55, F270;
in pictures since V5.03, F408).

Design principle P10 — see docs/DESIGN_PHILOSOPHY.md.

The owner's "what it feeds" page, from the V3.05 surface audit (Analysis ›
Bees, Planning's Wildlife and Harvest calendars), and since V3.55 Over time's
*This month* too: one calendar, not two. Reviewing it, the owner: the month by
month "is far and away the most useful information", and "most people do not
know or aim to create a yard for a specific creature". So the year comes first
and the animals come to the person (``src/year_cards.py``, which draws it), and
this module keeps the page together and its last part:

  * **look up any animal**: the old page's list, folded. A bee keeps what the
    Bees page said (``bee_habitat``: tongue fit, nesting, its flight season);
    any other animal gets ``what_it_feeds.animal_plan``. *Show it on the map*
    greys every plant that does not feed it.
  * **photo credits**: whose every photograph on the page is, folded.

The arithmetic is ``src/through_the_year.py``, ``src/what_it_feeds.py`` and
``src/bee_habitat.py``; this only draws. The page fills itself when it is on
screen and the design changes (the Design tab's ``LiveRefresh``).
"""

from __future__ import annotations

from PyQt6.QtCore import QRectF, QTimer, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout,
)

from src import what_it_feeds as feeds
from src.design_cards import Card, Fold, Page, action, text
from src.photo_tiles import (
    PhotoCredits, Tile, credit, draw_photo, photos,
)
from src.pictures import Picture
from src.year_cards import SECTIONS as YEAR_SECTIONS
from src.year_cards import YearCards

#: Tongue-fit chips for a bee's floral hosts (moved with the Bees page).
_FIT_CHIP = {
    "good":      ("#1b5e20", "#a5d6a7", "good fit"),
    "plausible": ("#33450f", "#dcedc8", "workable"),
    "unknown":   ("#37474f", "#b0bec5", "—"),
}

#: The page's headings, in reading order.
SECTIONS = YEAR_SECTIONS + ("Look up any animal",)


def _month_cell(abbr: str, style: str) -> str:
    """One month of a strip. A label's rich text drops a span's padding and
    margin, so the strips read "MarAprMayJunJulAugSepOct" (V3.19, QF-7, R17):
    the room is spaces, inside the colour and between the months."""
    return f"<span style='{style}'>&nbsp;{abbr}&nbsp;</span>"


def _month_strip(cells: list) -> str:
    """The months on one line where they fit, and otherwise folded in half,
    never with one month alone on a line ("Dec" was, on a narrow panel: the
    V3.19 review of QF-7). Only the middle gap may break."""
    half = len(cells) // 2
    return "&nbsp;".join(cells[:half]) + " " + "&nbsp;".join(cells[half:])


#: A name that opens something: underlined, in the text's own light green.
_LINK = "color: #e8f5e9; text-decoration: underline;"


def _esc(text: str) -> str:
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


class _Portrait(Picture):
    """The animal looked up, cropped to its frame and never stretched."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(128, 97)
        self._tile = Tile("", "")
        photos().landed.connect(self._landed)

    def show_tile(self, tile: Tile) -> None:
        self._tile = tile
        self.say(f"Photograph of {tile.name}" if tile.url else tile.name)
        self.update()

    def _landed(self, url: str) -> None:
        if url == self._tile.url:
            self.update()

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        if self._tile.key:
            draw_photo(self._painter(), QRectF(self.rect()), self._tile)


class FoodPage(Page):
    """Design › Through the year."""

    map_overlay_requested = pyqtSignal(dict)   # {"bee": label, "styles": {pid: fit}}
    map_overlay_cleared = pyqtSignal()
    #: A plant was pressed: its page opens over the map (V3.55, the owner:
    #: "click the individual plant and be brought to the read out").
    plant_requested = pyqtSignal(int)
    #: A month was pressed: the 3D view, where it is open, goes there (F490).
    month_opened = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__("Through the year", parent)
        self._placed: list = []
        self._plant_ids: list = []
        self._site = (None, None)
        self._structures: list = []
        self._plan = None            # the bee plan or the animal plan shown
        self._plan_is_bee = False
        self._fed: list = []
        self._catalogue = None       # the catalogue's animals, read once
        self._seek = False           # show the look-up once the page is filled
        # Until a person picks one, the look-up shows the animal the design
        # feeds most; after, it keeps theirs while the design changes.
        self._user_chose = False
        self.year = YearCards()
        self.year.plant_requested.connect(self.plant_requested)
        self.year.animal_requested.connect(self._look_up)
        self.year.month_opened.connect(self.month_opened)
        self.add(self.year)
        self._build_look_up()
        self._credits = PhotoCredits(self.year.tiles)
        self.add(self._credits)
        self.col.addStretch()
        self._fill_animals()

    @property
    def _summary_line(self) -> QLabel:
        """The year's line: when it flowers, how many kinds it feeds."""
        return self.year.summary

    def open_month(self, month: int) -> None:
        """The Overview's chart leads here, at the month pressed."""
        self.year.open_month(month)
        self.verticalScrollBar().setValue(0)

    # ── Look up any animal, folded (the owner: "be more concise") ───────────

    def _build_look_up(self) -> None:
        self._lookup_fold = Fold(SECTIONS[3])
        self._lookup_btn = self._lookup_fold.button
        self._lookup = self._lookup_fold.body
        self.add(self._lookup_fold)
        col = QVBoxLayout(self._lookup)
        col.setContentsMargins(0, 0, 0, 0)
        card = Card()
        card.setAccessibleName(SECTIONS[3])
        col.addWidget(card)
        self._find = QLineEdit()
        self._find.setPlaceholderText("Find an animal…")
        self._find.setAccessibleName("Find an animal in the list")
        self._find.setClearButtonEnabled(True)
        self._find.textChanged.connect(self._chose)
        self._find.textChanged.connect(self._fill_animals)
        card.add(self._find)
        self._animal = QComboBox()
        self._animal.setAccessibleName("Animal to look at")
        self._animal.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self._animal.setMinimumContentsLength(18)
        self._animal.currentIndexChanged.connect(self._show_animal)
        self._animal.activated.connect(self._chose)
        card.add(self._animal)

        row = QHBoxLayout()
        row.setSpacing(10)
        self._photo = _Portrait()
        row.addWidget(self._photo, 0, Qt.AlignmentFlag.AlignTop)
        self._who = self._rich("What is known of it")
        row.addWidget(self._who, 1)
        card.col.addLayout(row)
        # Visible photo credit — required for CC-BY reuse (harmless for CC0).
        self._credit = card.add(text("", "note"))
        self._map_btn: QPushButton = action("Show it on the map")
        self._map_btn.setCheckable(True)
        self._map_btn.setToolTip("Grey every plant on the map that does not "
                                 "feed this animal")
        self._map_btn.toggled.connect(self._on_map_toggle)
        card.row(self._map_btn, None)
        self._plants_box = self._section(card, "Plants that feed it")
        self._needs_box = self._section(card, "What else it needs")
        self._when_box = self._section(card, "When it finds food here")
        self._footnote = card.add(text("", "note"))

    def _rich(self, name: str) -> QLabel:
        """A label whose names are links, by mouse and by keyboard; a label
        the keyboard reaches is a control, so it carries a name."""
        label = text("")
        label.setTextFormat(Qt.TextFormat.RichText)
        label.setAlignment(Qt.AlignmentFlag.AlignTop)
        label.setTextInteractionFlags(
            Qt.TextInteractionFlag.LinksAccessibleByMouse
            | Qt.TextInteractionFlag.LinksAccessibleByKeyboard)
        label.setOpenExternalLinks(False)
        label.setAccessibleName(name)
        label.linkActivated.connect(self._on_link)
        return label

    def _section(self, card: Card, title: str) -> QLabel:
        head = card.add(text(title, "head"))
        body = card.add(self._rich(title))
        body.heading = head
        return body

    def _on_link(self, href: str) -> None:
        """``plant:<id>`` opens the plant's page, ``animal:<id>`` looks the
        animal up."""
        kind, _, arg = (href or "").partition(":")
        if kind == "plant" and arg.isdigit():
            self.plant_requested.emit(int(arg))
        elif kind == "animal" and arg.isdigit():
            self._look_up(int(arg))

    def _look_up(self, fid: int) -> None:
        """Open *Look up any animal* on this animal."""
        self._lookup_fold.open()
        self._user_chose = True
        if self._find.text():
            self._find.clear()
        for i in range(self._animal.count()):
            data = self._animal.itemData(i)
            if data and data.get("fid") == fid:
                self._animal.setCurrentIndex(i)
                break
        self._seek = True
        QTimer.singleShot(0, self._show_look_up)

    def _show_look_up(self) -> None:
        """Bring the look-up into view, once what is above it has its size."""
        try:
            if self._seek and self.isVisible():
                self.verticalScrollBar().setValue(
                    self._lookup_fold.mapTo(self.body, self._lookup_fold
                                            .rect().topLeft()).y())
        except RuntimeError:             # the page went while this waited
            pass

    @staticmethod
    def _plant(name: str, pid) -> str:
        return (f"<a href='plant:{int(pid)}' style='{_LINK}'>{_esc(name)}</a>"
                if pid else _esc(name))

    # ── Inputs ───────────────────────────────────────────────────────────────

    def set_placed_plants(self, plants: list) -> None:
        """Remember the design's plants; :meth:`refresh` draws them."""
        self._placed = [p for p in plants or [] if p.get("plant_id") is not None]
        ids = []
        for p in self._placed:
            try:
                ids.append(int(p.get("plant_id")))
            except (TypeError, ValueError):
                pass
        self._plant_ids = sorted(set(ids))

    def set_structures(self, structures: list) -> None:
        """The design's features: a bee hotel's yearly job is in its month
        (V3.79)."""
        self._structures = list(structures or [])

    def set_site(self, lat, lng) -> None:
        """Where the yard is: who is eating here is read against the animals
        recorded near it (``fauna_fit``)."""
        self._site = (lat, lng)

    def _records(self):
        try:
            from src import fauna_fit
            return fauna_fit.for_point(*self._site)
        except Exception:                                  # noqa: BLE001
            return None

    def refresh(self) -> None:
        """Redraw everything against the current design."""
        try:
            self._fed = feeds.animals_fed(self._plant_ids)
        except Exception:                                  # noqa: BLE001
            self._fed = []
        records = self._records()
        self.year.show_design(self._placed, records, self._structures,
                              self._fed_words(records))
        self._fill_animals()
        self._credits.fill()
        if self._seek:
            QTimer.singleShot(0, self._show_look_up)
            QTimer.singleShot(0, lambda: setattr(self, "_seek", False))

    def _fed_words(self, records=None) -> str:
        """'Recorded as food for 742 kinds of wildlife.': the Overview's and
        Habitat's count, in their words (V3.20, OV-5), of the animals recorded
        near the yard or too thinly recorded to tell (F190, V3.79). The count
        by group went in V3.55 (the owner: "be more concise")."""
        counts: dict = {}
        for a in self._fed:
            if a["food"] and feeds.counted(records, a):
                counts[a["taxon"]] = counts.get(a["taxon"], 0) + 1
        if not counts:
            return "No animal is recorded eating these plants yet."
        words = feeds.food_words(counts)
        return words[0].upper() + words[1:] + "."

    # ── The animal list ──────────────────────────────────────────────────────

    def _entries(self) -> list:
        """``[(header, [(label, data)])]``: the design's animals first, then
        the catalogue (read once: it does not change while the app runs)."""
        out = []
        food = [a for a in self._fed if a["food"]]
        if food:
            out.append(("Fed by your design", [
                (f"{a['name']} · {len(a['plants'])} "
                 f"plant{'s' if len(a['plants']) != 1 else ''}",
                 {"fid": a["fauna_id"], "taxon": a["taxon"]})
                for a in food]))
        if self._catalogue is None:
            self._catalogue = self._catalogue_entries()
        return out + self._catalogue

    @staticmethod
    def _catalogue_entries() -> list:
        """Bees by genus (as the Bees page listed them), then each other
        group by name."""
        out = []
        try:
            from src.bee_habitat import list_target_bees
            bees = list_target_bees()
        except Exception:                                  # noqa: BLE001
            bees = []
        genus, rows = None, []
        for b in bees:
            if b["genus"] != genus:
                if rows:
                    out.append((f"Bees: {genus}", rows))
                genus, rows = b["genus"], []
            if b["is_group"]:
                label = f"{b['common_name']} (any {b['genus']})"
            elif b["common_name"] == b["scientific_name"]:
                label = b["scientific_name"]       # no English name (V3.05)
            else:
                label = f"{b['common_name']} · {b['scientific_name']}"
            rows.append((label, {"fid": b["id"], "taxon": "bee"}))
        if rows:
            out.append((f"Bees: {genus}", rows))
        try:
            from src.db.fauna import list_fauna
            for taxon, _one, plural in feeds.GROUPS:
                if taxon == "bee":
                    continue
                animals = sorted(list_fauna(taxon),
                                 key=lambda f: f["common_name"].lower())
                if animals:
                    out.append((plural.capitalize(), [
                        (f["common_name"], {"fid": f["id"], "taxon": taxon})
                        for f in animals]))
        except Exception:                                  # noqa: BLE001
            pass
        return out

    def _chose(self, *_):
        self._user_chose = True

    def _fill_animals(self, *_):
        """(Re)fill the list, narrowed by the find box, keeping the animal a
        person chose while it is still listed; else the first one, which is
        the animal the design feeds most."""
        current = self._animal.currentData() if self._user_chose else None
        words = self._find.text().strip().lower()
        combo = self._animal
        combo.blockSignals(True)
        combo.clear()
        for header, rows in self._entries():
            if words:
                rows = [r for r in rows if words in r[0].lower()]
            if not rows:
                continue
            combo.addItem(f"── {header} ──", None)
            item = combo.model().item(combo.count() - 1)
            if item is not None:
                item.setEnabled(False)
            for label, data in rows:
                combo.addItem(f"    {label}", data)
        chosen = -1
        for i in range(combo.count()):
            data = combo.itemData(i)
            if data is None:
                continue
            if chosen < 0:
                chosen = i
            if current and data == current:
                chosen = i
                break
        combo.blockSignals(False)
        if chosen >= 0:
            combo.setCurrentIndex(chosen)
        self._show_animal()

    # ── One animal ───────────────────────────────────────────────────────────

    def _show_animal(self, *_):
        data = self._animal.currentData()
        if not data:
            self._plan = None
            self._who.setText("<i>No animal matches.</i>"
                              if self._find.text().strip() else "")
            for box in (self._plants_box, self._needs_box, self._when_box):
                box.setText("—")
            self._footnote.setText("")
            return
        if data["taxon"] == "bee":
            self._show_bee(data["fid"])
        else:
            self._show_other(data["fid"])
        self._render_photo()
        if self._map_btn.isChecked():
            self.map_overlay_requested.emit(self._map_payload())

    def _show_bee(self, fid: int):
        try:
            from src.bee_habitat import build_bee_habitat_plan
            plan = build_bee_habitat_plan(fid, plant_ids=self._plant_ids)
        except Exception:                                  # noqa: BLE001
            plan = None
        self._plan, self._plan_is_bee = plan, True
        if plan is None:
            self._who.setText("<i>No data for this bee yet.</i>")
            for box in (self._plants_box, self._needs_box, self._when_box):
                box.setText("—")
            self._footnote.setText("")
            return
        self._needs_box.heading.setText("Nesting: give it a place to live")
        self._when_box.heading.setText("Food across its flight season")
        self._who.setText(self._bee_summary(plan))
        self._plants_box.setText(self._bee_floral(plan))
        self._needs_box.setText(self._bee_nesting(plan))
        self._when_box.setText(self._bee_forage(plan))
        conf = {"documented": "well-documented", "partial": "partly documented",
                "thin": "sparse"}.get(plan.data_confidence, plan.data_confidence)
        self._footnote.setText(
            f"Data confidence: {conf}. Floral matches shown as documented "
            f"(plant↔bee records) or inferred (genus-level hosts)."
            + self._sources((plan.attrs or {}).get("source")))

    def _show_other(self, fid: int):
        try:
            plan = feeds.animal_plan(fid, self._plant_ids)
        except Exception:                                  # noqa: BLE001
            plan = {}
        self._plan, self._plan_is_bee = plan or None, False
        if not plan:
            self._who.setText("<i>No data for this animal yet.</i>")
            for box in (self._plants_box, self._needs_box, self._when_box):
                box.setText("—")
            self._footnote.setText("")
            return
        f = plan["fauna"]
        self._needs_box.heading.setText("What else it needs")
        self._when_box.heading.setText("When it finds food here")
        bits = [f"<b>{f['common_name']}</b> <span style='color:#90a4ae;'>"
                f"<i>{f['scientific_name']}</i></span>"]
        if f.get("description"):
            bits.append(f"<span style='color:#c8e6c9;'>{f['description']}</span>")
        self._who.setText("<br>".join(bits))
        self._plants_box.setText(self._other_plants(plan))
        self._needs_box.setText(self._other_needs(plan))
        self._when_box.setText(self._months_strip(plan))
        self._footnote.setText(
            "When is read off the plants: flowers for nectar and pollen, fruit "
            "for fruit and seed, leaves (May to September) for larvae that eat "
            "the plant.")

    @staticmethod
    def _sources(source) -> str:
        """The works a bee's facts come from, by name as the website gives
        them (``citations.format_sources``, short form): the footnote printed
        the database keys, "anbc_alberta_native_bees,sheffield_et_al_2014_…"
        (V3.19, QF-7, R17). A placeholder names no work and is left out, as
        the 3D window's dossier leaves it out."""
        from src.citations import format_sources, is_placeholder
        keys = [k.strip() for k in (source or "").split(",") if k.strip()]
        named = format_sources(
            ",".join(k for k in keys if not is_placeholder(k)), short=True)
        return f" Sources: {named}." if named else ""

    @staticmethod
    def _kinds(kinds, taxon: str = "") -> str:
        return ", ".join(feeds.kind_words(k, taxon) for k in kinds)

    def _other_plants(self, plan) -> str:
        taxon = plan["fauna"].get("taxon") or ""
        rows = []
        if plan["here"]:
            rows.append("<b>In your design:</b>")
            rows += [f"★ {self._plant(e['name'], e['plant_id'])} "
                     f"<span style='color:#90a4ae;'>· "
                     f"{self._kinds(e['kinds'], taxon)}</span>"
                     for e in plan["here"]]
        if plan["elsewhere"]:
            more = plan["elsewhere_total"] - len(plan["elsewhere"])
            rows.append("<br><b>Would feed it too:</b>" if plan["here"]
                        else "<b>Plants that would feed it:</b>")
            rows += [f"{self._plant(e['name'], e['plant_id'])} "
                     f"<span style='color:#90a4ae;'>· "
                     f"{self._kinds(e['kinds'], taxon)}</span>"
                     for e in plan["elsewhere"]]
            if more > 0:
                rows.append(f"<span style='color:#90a4ae;'>and {more} more in "
                            f"the catalogue</span>")
        if not rows:
            return ("<i>No plant in the catalogue is recorded feeding it: a "
                    "gap in what is known, more often than a fact about it.</i>")
        return "".join(f"<div style='padding:1px 0;'>{r}</div>" for r in rows)

    @staticmethod
    def _other_needs(plan) -> str:
        if plan.get("no_host"):
            return ("<b>A caterpillar host.</b> Nothing in your design feeds its "
                    "caterpillars; the plants listed as a caterpillar host "
                    "above would.")
        if not plan["here"]:
            return "Nothing in your design serves it yet."
        return "<i>Nothing more is recorded.</i>"

    @staticmethod
    def _months_strip(plan) -> str:
        here = set(plan["months_here"])
        cells = []
        for m in range(1, 13):
            abbr = feeds.MONTH_ABBR[m - 1]
            style = ("background:#1b5e20; color:#c8e6c9; border-radius:3px;"
                     if m in here else "color:#5f7a6a;")
            cells.append(_month_cell(abbr, style))
        if not plan["here"]:
            note = "Nothing in your design feeds it yet."
        elif plan["gaps"]:
            note = (f"Growing-season months with nothing for it here: "
                    f"{feeds.span(plan['gaps'])}.")
        else:
            note = "Something for it in every growing-season month it is about."
        return _month_strip(cells) + f"<div style='padding-top:4px;'>{note}</div>"

    # ── A bee (the Bees page's renderers, moved in V3.08) ────────────────────

    @staticmethod
    def _bee_summary(plan) -> str:
        bee = plan.bee or {}
        a = plan.attrs or {}
        tongue = a.get("tongue_length")
        season = a.get("flight_season")
        cons = a.get("conservation_status")
        bits = [f"<b>{bee.get('common_name', '')}</b> <span style='color:#90a4ae;'>"
                f"<i>{bee.get('scientific_name', '')}</i></span>"]
        facts = []
        if tongue and tongue != "unknown":
            facts.append(f"{tongue}-tongued")
        elif tongue == "unknown":
            facts.append("tongue not characterised")
        if season:
            facts.append(f"flies {season}")
        if facts:
            bits.append("<span style='color:#a5d6a7;'>" + " · ".join(facts)
                        + "</span>")
        if cons:
            colour = "#ff8a65" if "risk" in cons.lower() else "#90a4ae"
            bits.append(f"<span style='color:{colour};'>{cons}</span>")
        if bee.get("description"):
            bits.append(f"<span style='color:#c8e6c9;'>{bee['description']}</span>")
        return "<br>".join(bits)

    @classmethod
    def _bee_match_row(cls, m) -> str:
        bg, fg, txt = _FIT_CHIP.get(m.tongue_form_fit, _FIT_CHIP["unknown"])
        chip = (f"<span style='background:{bg}; color:{fg}; border-radius:3px; "
                f"padding:0 4px; font-size:12px;'>{txt}</span>"
                if txt != "—" else "")     # a pill saying "—" says nothing (V3.05)
        bloom = (f" <span style='color:#90a4ae;'>· {m.bloom_period}</span>"
                 if m.bloom_period else "")
        basis = ("" if m.confidence == "documented" else
                 " <span style='color:#90a4ae; font-size:12px;'>(genus match)</span>")
        star = "★ " if m.in_users_list else ""
        return (f"{star}{cls._plant(m.common_name, m.plant_id)} "
                f"{chip}{bloom}{basis}")

    def _bee_floral(self, plan) -> str:
        matches = plan.floral_matches or []
        if not matches:
            return ("<i>No floral-host plants matched — this is often a cuckoo "
                    "bee that feeds itself by parasitising a host bee (see "
                    "Nesting).</i>")
        in_design = [m for m in matches if m.in_users_list]
        rows = []
        if in_design:
            rows.append("<b>In your design:</b>")
            rows += [self._bee_match_row(m) for m in in_design[:12]]
            rows.append("<br><b>Also good to add:</b>")
            others = [m for m in matches if not m.in_users_list]
        else:
            rows.append("<b>Plants that feed this bee:</b>")
            others = matches
        rows += [self._bee_match_row(m) for m in others[:14]]
        return "".join(f"<div style='padding:1px 0;'>{r}</div>" for r in rows)

    @staticmethod
    def _bee_nesting(plan) -> str:
        g = plan.nesting
        parts = [f"<b>{g.headline}</b>"]
        if g.structures:
            names = ", ".join(s.get("name", "") for s in g.structures)
            parts.append(f"<span style='color:#a5d6a7;'>Structures: {names}</span>")
        parts += [f"• {a}" for a in g.actions]
        return "".join(f"<div style='padding:1px 0;'>{p}</div>" for p in parts)

    @staticmethod
    def _bee_forage(plan) -> str:
        f = plan.forage
        if not f.flight_months:
            return f"<i>{f.note}</i>"
        flight, covered = set(f.flight_months), set(f.covered_months)
        cells = []
        for mo in range(3, 11):    # Mar–Oct strip
            abbr = feeds.MONTH_ABBR[mo - 1]
            if mo not in flight:
                style = "color:#5f7a6a;"
            elif mo in covered:
                style = "background:#1b5e20; color:#c8e6c9; border-radius:3px;"
            else:
                style = "background:#5d3a1a; color:#ffcc80; border-radius:3px;"
            cells.append(_month_cell(abbr, style))
        legend = ("<div style='color:#90a4ae; font-size:12px; padding-top:4px;'>"
                  "green = a plant in bloom for it · orange = flying but no "
                  "bloom (a gap to fill)</div>")
        sug = ""
        if f.suggestions:
            names = ", ".join(s.common_name for s in f.suggestions[:6])
            sug = (f"<div style='padding-top:4px; color:#a5d6a7;'>"
                   f"Fill the gap with: {names}</div>")
        return (_month_strip(cells) + f"<div style='padding-top:4px;'>{f.note}</div>"
                + legend + sug)

    # ── The photograph ───────────────────────────────────────────────────────

    def _animal_row(self) -> dict:
        if self._plan is None:
            return {}
        if self._plan_is_bee:
            return dict(self._plan.bee or {}, taxon="bee")
        fid = self._plan["fauna"]["id"]
        try:
            from src.db.fauna import get_fauna
            return get_fauna(fid) or {}
        except Exception:                                  # noqa: BLE001
            return {}

    def _render_photo(self):
        row = self._animal_row()
        tile = Tile(f"animal:{row.get('id')}" if row else "",
                    row.get("common_name") or "", "",
                    row.get("image_url") or "",
                    row.get("image_attribution") or "",
                    row.get("image_license") or "", taxon=row.get("taxon")
                    or "other_insect")
        self._photo.show_tile(tile)
        self._photo.setVisible(bool(row))
        said = credit(tile)
        self._credit.setText(f"Photograph {said}" if said else "")
        self._credit.setVisible(bool(said))

    # ── The map ──────────────────────────────────────────────────────────────

    def _map_payload(self) -> dict:
        """``{bee: label, styles: {pid: fit}}``, the map's forage view: a bee's
        floral hosts graded by tongue fit, any other animal's plants as hosts."""
        styles = {}
        label = ""
        if self._plan is not None and self._plan_is_bee:
            for m in self._plan.floral_matches:
                styles[str(m.plant_id)] = (m.tongue_form_fit if m.tongue_form_fit
                                           in ("good", "plausible") else "host")
            label = (self._plan.bee or {}).get("common_name", "")
        elif self._plan:
            for e in self._plan["here"] + self._plan["elsewhere"]:
                styles[str(e["plant_id"])] = "host"
            label = self._plan["fauna"]["common_name"]
        return {"bee": label, "styles": styles}

    def _on_map_toggle(self, on: bool):
        if on and self._plan is not None:
            self.map_overlay_requested.emit(self._map_payload())
        else:
            self.map_overlay_cleared.emit()
