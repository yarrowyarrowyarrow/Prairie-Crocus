"""
scene3d_creature_list.py — the Fly door's *As:* list in the 3D window, and
the whole list typing searches (V4.03, F282 inside F327).

Design principle P5 (make the invisible ecology visible: the creatures that
visit this design, first) — see docs/DESIGN_PHILOSOPHY.md.

The list held all 721 entries (338 bees and 343 butterflies and moths under
40 headings). It now holds a dozen of the design's own visitors, by the
Overview's rule (``scene3d_picker.visitors``), then *More bees, butterflies
and moths…*, which opens every one of them in a list that typing searches
(F89's last part). A creature chosen from there joins the short list at its
top, and the person's own choice is kept across edits and designs.

**One photograph, with its credit beside it**: the chosen creature's, if the
photo cache has it (``scene3d_picker.photo``; never fetched here, none made
up). An open-licensed photo is shown with its credit, which has no state in
which it is hidden (V2.29); a dozen credits in a drop-down would crowd it, so
the short list itself is names. **The whole list has faces since V4.18**
(F282): each row's photograph with its credit as its second line, and the
list's creature's card beside it (``src/scene3d_creature_card.py``).

The window keeps the combo (``win._bee_combo``) and what it pushes when the
creature changes; this module fills it and answers the *More…* entry.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QScrollArea, QVBoxLayout, QWidget,
)

from src import scene3d_creature_card as card
from src import scene3d_creatures as creatures
from src import scene3d_picker as picker
from src import scene3d_settle_flow as settle_flow
from src import window_place

#: The last entry's data: not a creature, the way to all of them.
MORE = "more"
MORE_WORDS = "More bees, butterflies and moths…"

_SIGN = {"bee": "🐝", "butterfly": "🦋", "moth": "🌙"}

#: Where an entry keeps its row in ``scene3d_creatures.rows``.
_ROW = Qt.ItemDataRole.UserRole + 1


def words_for(creature: dict) -> str:
    """'🐝 Tricoloured Bumble Bee', '🦋 Monarch'."""
    return f"{_SIGN.get(creature.get('kind'), '🐝')} {creature.get('name', '')}"


def fill(win, plant_ids=(), records=None, *, keep: bool = False,
         picks: list = None) -> None:
    """The short list for a design with ``plant_ids`` in a yard with
    ``records``: its visitors, else the creature the tools start on, then
    *More…*. The person's own choice stays, at the top if it is not one of
    the dozen, and so does the creature of a flight or a tour
    under way (``keep``). Selects it, or the first, which the window then
    pushes. ``picks`` is :func:`_picked`'s answer where it is known."""
    rows = win._creature_rows
    combo = win._bee_combo
    kept = current(win) if (win._creature_chosen or keep) else None
    if picks is None:
        picks = _picked(rows, plant_ids, records)
    if kept is not None:
        at = _row_of(rows, kept)
        if at is not None and at not in picks:
            picks = [at] + picks
    blocked = combo.blockSignals(True)
    combo.clear()
    for index in picks:
        combo.addItem(words_for(rows[index][1]), userData=rows[index][1])
        combo.setItemData(combo.count() - 1, index, _ROW)
    if picks:
        combo.insertSeparator(combo.count())
    combo.addItem(MORE_WORDS, userData=MORE)
    combo.blockSignals(blocked)
    want = 0
    if kept is not None:
        want = next((i for i in range(combo.count())
                     if _same(combo.itemData(i), kept)), 0)
    win._creature_index = -1          # whatever is selected now is news
    if combo.currentIndex() == want:
        combo.currentIndexChanged.emit(want)
    else:
        combo.setCurrentIndex(want)


def _picked(rows, plant_ids, records) -> list:
    """Which of ``rows`` the short list is of: a design's visitors, else the
    creature the tools start on. Reads the catalogue, and no widget."""
    picks = picker.visitors(rows, plant_ids, records=records)
    if not picks:
        first = creatures.default_row(rows, plant_ids, records=records)
        picks = [first] if first is not None else []
    return picks


def filling(win, scene: dict) -> tuple:
    """The list filled for ``scene`` when what stands in it, or where, has
    changed since the last fill, as ``(work, then)``: what is read for it,
    beside the window (``scene3d_make_flow``, V4.86), and the list itself.

    The plants are this year's (``standing_plants``, the one read side for
    what is in the yard), the records the yard's by the scene's origin, as
    the plant card's are (``scene_dossier``). A slider push that changes
    neither leaves the list alone, and a flight or a tour keeps
    its creature through a refill."""
    rows, was = win._creature_rows, getattr(win, "_creature_key", None)

    def work():
        from src.scene_contract import standing_plants
        from src.what_it_feeds import yard_records
        ids = tuple(sorted({int(p["plant_id"]) for p in standing_plants(scene)
                            if p.get("plant_id")}))
        origin = (scene or {}).get("origin") or {}
        key = (origin.get("lat"), origin.get("lng"), ids)
        if key == was:
            return ()
        records = yard_records(origin.get("lat"), origin.get("lng"))
        return key, ids, records, _picked(rows, ids, records)

    def then(got) -> None:
        if not got:
            return
        win._creature_key, ids, records, picks = got
        busy = any(control.isChecked() for control in
                   (win._flying, win._tour_btn))
        fill(win, ids, records, keep=busy, picks=picks)
    return work, then


def current(win):
    """The chosen creature, or ``None`` (an empty list)."""
    data = win._bee_combo.currentData()
    return data if isinstance(data, dict) else None


def on_index_changed(win) -> bool:
    """The combo moved. True when it is on *More…*, which is not a creature
    (the person's pick of it is :func:`on_activated`'s, and a list with no
    creature in it rests there); otherwise its place is remembered."""
    combo = win._bee_combo
    if combo.currentData() == MORE:
        return True
    win._creature_index = combo.currentIndex()
    return False


def on_activated(win, index: int) -> None:
    """The person picked an entry. A creature is their choice from now on;
    *More…* puts the list back on the creature it was on and opens the
    whole list. Only a pick opens it: a list resting on *More…* never does."""
    combo = win._bee_combo
    data = combo.itemData(index)
    if isinstance(data, dict):
        win._creature_chosen = True
        return
    if data != MORE:
        return
    back = getattr(win, "_creature_index", -1)
    if back >= 0:
        blocked = combo.blockSignals(True)
        combo.setCurrentIndex(back)
        combo.blockSignals(blocked)
    QTimer.singleShot(0, lambda: open_all(win))


def open_all(win) -> None:
    """Open every creature in a list typing searches; a choice there is
    the creature (:func:`choose`). Not modal to the app: the window waits."""
    if getattr(win, "_creature_dialog", None) is not None:
        win._creature_dialog.raise_()
        return
    settle_flow.finish(win)           # the cards it reads (V4.86, F396)
    dlg = AllCreatures(win, win._creature_rows,
                       dossier=getattr(win, "_dossier", None))
    win._creature_dialog = dlg

    def _closed(result):
        win._creature_dialog = None
        index = dlg.chosen()
        if result == QDialog.DialogCode.Accepted and index is not None:
            choose(win, index)
        dlg.deleteLater()
    dlg.finished.connect(_closed)
    dlg.open()


def choose(win, row_index: int) -> None:
    """Fly as ``rows[row_index]``: it joins the short list at its top if it
    is not there, and it is the person's choice from now on."""
    rows = win._creature_rows
    creature = rows[row_index][1]
    if creature is None:
        return
    combo = win._bee_combo
    at = next((i for i in range(combo.count())
               if _same(combo.itemData(i), creature)), None)
    if at is None:
        blocked = combo.blockSignals(True)
        combo.insertItem(0, words_for(creature), userData=creature)
        combo.setItemData(0, row_index, _ROW)
        combo.blockSignals(blocked)
        at = 0
        win._creature_index = -1
    win._creature_chosen = True
    if combo.currentIndex() == at:
        combo.currentIndexChanged.emit(at)
    else:
        combo.setCurrentIndex(at)


def show_photo(win) -> None:
    """The chosen creature's photograph and its credit, or neither."""
    label, credit = win._creature_photo, win._creature_credit
    creature = current(win)
    found = picker.photo(creature["fid"]) if creature else {}
    pixmap = None
    if found:
        from PyQt6.QtGui import QPixmap
        pixmap = QPixmap(found["path"])
        if pixmap.isNull():
            pixmap = None
    if pixmap is None:
        label.clear()
        label.setVisible(False)
        credit.setVisible(False)
        return
    side = 32
    pixmap = pixmap.scaled(side, side,
                           Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                           Qt.TransformationMode.SmoothTransformation)
    pixmap = pixmap.copy((pixmap.width() - side) // 2,
                         (pixmap.height() - side) // 2, side, side)
    label.setPixmap(pixmap)
    label.setToolTip(found["attribution"])
    from src.photo_tiles import short_credit
    credit.setText(short_credit(found["attribution"], found["licence"])
                   or found["attribution"])
    label.setVisible(True)
    credit.setVisible(True)


def photo_widgets(win) -> tuple:
    """The photograph's place and its credit's, beside the list."""
    label = QLabel()
    label.setFixedSize(32, 32)
    label.setAccessibleName("Photograph of the creature")
    label.setVisible(False)
    credit = QLabel()
    credit.setStyleSheet("color: #b7c7b0; font-size: 12px;")
    credit.setVisible(False)
    win._creature_photo, win._creature_credit = label, credit
    return label, credit


def _same(data, creature: dict) -> bool:
    return isinstance(data, dict) and data.get("fid") == creature.get("fid") \
        and data.get("taxon") == creature.get("taxon")


def _row_of(rows: list, creature: dict):
    return next((i for i, (_l, c) in enumerate(rows)
                 if c is not None and _same(c, creature)), None)


#: A row's photograph and the card's, in pixels (V4.18).
ROW_PHOTO, CARD_PHOTO = 40, 160


def _square(path: str, side: int):
    """The photograph at ``path`` cropped to a ``side`` square, or None."""
    from PyQt6.QtGui import QPixmap
    pixmap = QPixmap(path)
    if pixmap.isNull():
        return None
    pixmap = pixmap.scaled(side, side,
                           Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                           Qt.TransformationMode.SmoothTransformation)
    return pixmap.copy((pixmap.width() - side) // 2,
                       (pixmap.height() - side) // 2, side, side)


class AllCreatures(QDialog):
    """Every bee, butterfly and moth, under their headings, that typing
    searches by the start of a word in either name (F89's last part); each
    row with its photograph and credit where the cache has one, and the
    list's creature's card beside it (V4.18, F282)."""

    def __init__(self, parent, rows: list, dossier=None):
        super().__init__(parent)
        self._rows = rows
        self._dossier = dossier or {}
        self._photos = card.cached_photos(
            c.get("fid") for _l, c in rows if c is not None)
        self.setWindowTitle("Fly as…")
        window_place.fit(self, 780, 560)
        outer = QHBoxLayout(self)
        left = QWidget()
        lay = QVBoxLayout(left)
        lay.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(left, 1)
        about = QLabel("Every bee, butterfly and moth the app knows. Type the "
                       "start of a name, in English or Latin.")
        about.setWordWrap(True)
        lay.addWidget(about)
        self.search = QLineEdit()
        self.search.setPlaceholderText("tricol, bombus, monarch…")
        self.search.setAccessibleName("Search the creatures")
        self.search.setMinimumHeight(28)
        lay.addWidget(self.search)
        self.list = QListWidget()
        self.list.setAccessibleName("Creatures")
        from PyQt6.QtCore import QSize
        from PyQt6.QtGui import QIcon
        self.list.setIconSize(QSize(ROW_PHOTO, ROW_PHOTO))
        for index, (label, creature) in enumerate(rows):
            found = (self._photos.get(int(creature["fid"]))
                     if creature is not None and creature.get("fid") is not None
                     else None)
            pixmap = _square(found["path"], ROW_PHOTO) if found else None
            words = self._words(label, creature)
            if pixmap is not None:
                words = card.row_words(words, card.credit_for(found))
            item = QListWidgetItem(words)
            if pixmap is not None:
                item.setIcon(QIcon(pixmap))
            item.setData(_ROW, index)
            if creature is None:
                item.setFlags(Qt.ItemFlag.NoItemFlags)
                font = item.font()
                font.setBold(True)
                item.setFont(font)
            self.list.addItem(item)
        lay.addWidget(self.list, 1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok
                                   | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(
            "Fly as this one")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)
        # The card (V4.18): the list's creature, the picture's card's words.
        self.card_photo = QLabel()
        self.card_photo.setFixedSize(CARD_PHOTO, CARD_PHOTO)
        self.card_photo.setAccessibleName("Photograph of the creature")
        self.card_text = QLabel()
        self.card_text.setWordWrap(True)
        self.card_text.setTextFormat(Qt.TextFormat.RichText)
        self.card_text.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.card_text.setAccessibleName("About the creature")
        body = QWidget()
        side = QVBoxLayout(body)
        side.addWidget(self.card_photo)
        side.addWidget(self.card_text, 1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(body)
        scroll.setMinimumWidth(320)
        outer.addWidget(scroll, 1)
        self.search.textChanged.connect(self._filter)
        self.list.currentItemChanged.connect(lambda *_: self._show_card())
        self.list.itemDoubleClicked.connect(lambda _i: self.accept())
        self._show_card()
        self.search.setFocus()

    def _show_card(self) -> None:
        """The card of the creature the list is on, or nothing."""
        index = self.chosen()
        creature = self._rows[index][1] if index is not None else None
        entry = card.entry_for(creature, self._dossier) if creature else {}
        found = (self._photos.get(int(creature["fid"]))
                 if creature and creature.get("fid") is not None else None)
        pixmap = _square(found["path"], CARD_PHOTO) if found else None
        self.card_photo.setVisible(pixmap is not None)
        if pixmap is not None:
            self.card_photo.setPixmap(pixmap)
        self.card_text.setText(card.card_html(
            entry, card.credit_for(found) if pixmap is not None else ""))

    @staticmethod
    def _words(label: str, creature) -> str:
        text = label.strip().strip("─ ").strip()
        if creature is None:
            return text
        sci = creature.get("scientific_name") or ""
        name = creature.get("name") or ""
        return f"{text}  ·  {sci}" if sci and sci != name else text

    def _filter(self, text: str) -> None:
        """Show the creatures every typed word starts a name of, and each
        heading with one of them under it."""
        shown = set(picker.matching(self._rows, text))
        heading = None
        visible_under = False
        for i in range(self.list.count()):
            item = self.list.item(i)
            index = item.data(_ROW)
            if self._rows[index][1] is None:
                if heading is not None:
                    heading.setHidden(not visible_under)
                heading, visible_under = item, False
                continue
            hide = index not in shown
            item.setHidden(hide)
            visible_under = visible_under or not hide
        if heading is not None:
            heading.setHidden(not visible_under)
        first = next((self.list.item(i) for i in range(self.list.count())
                      if not self.list.item(i).isHidden()
                      and self._rows[self.list.item(i).data(_ROW)][1]), None)
        if first is not None:
            self.list.setCurrentItem(first)

    def visible_names(self) -> list:
        """The creatures the list shows now, for a test."""
        return [self._rows[self.list.item(i).data(_ROW)][1]["name"]
                for i in range(self.list.count())
                if not self.list.item(i).isHidden()
                and self._rows[self.list.item(i).data(_ROW)][1]]

    def chosen(self):
        """The row of the creature chosen, or ``None``."""
        item = self.list.currentItem()
        if item is None or item.isHidden():
            return None
        index = item.data(_ROW)
        return index if self._rows[index][1] is not None else None
